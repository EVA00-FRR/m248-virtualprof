"""
VirtualProf — prototype (POC) pour l'appel d'offres du DIP.
Arasaka IT · Module 248

Serveur FastAPI :
  - sert l'interface web (dossier static/)
  - transcrit la voix de l'élève (Whisper, Infomaniak)
  - fait répondre le professeur virtuel (modèle de langage, Infomaniak)
  - produit un bilan pour l'enseignant

Sans clé API dans le fichier .env, le serveur tourne en MODE DÉMO :
réponses préécrites par thème et par langue (demo_scenarios.json),
pas de transcription (l'élève tape sa phrase).
En mode réel, si l'IA ne répond pas, le serveur passe en MODE SECOURS :
la séance continue avec les mêmes réponses préécrites.
Aucune conversation n'est enregistrée sur le serveur.
"""
import asyncio
import io
import json
import os
import random
import re
import secrets
import time
import wave
from pathlib import Path

import httpx
from fastapi import Depends, FastAPI, File, Form, Header, HTTPException, UploadFile
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

ROOT = Path(__file__).parent


# --- Configuration (.env lu à la main pour éviter une dépendance) -------------
def load_env(path: Path) -> None:
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


load_env(ROOT / ".env")
API_KEY = os.getenv("INFOMANIAK_API_KEY", "")
PRODUCT_ID = os.getenv("INFOMANIAK_PRODUCT_ID", "")
BASE_URL = os.getenv("INFOMANIAK_BASE_URL", "https://api.infomaniak.com").rstrip("/")
MODEL = os.getenv("INFOMANIAK_MODEL", "")          # vide = choisi automatiquement
STT_MODEL = os.getenv("INFOMANIAK_STT_MODEL", "whisper")

# Mode secondaire : n'importe quel service « compatible OpenAI » (Groq, OpenRouter,
# Mistral AI…). Beaucoup offrent un palier gratuit, ce qui permet de montrer une
# vraie IA sans compte Infomaniak payant. Les données sortent alors de Suisse :
# à réserver aux essais et à la démonstration, jamais à une classe réelle.
OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL", "").rstrip("/")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "")
OPENAI_STT_MODEL = os.getenv("OPENAI_STT_MODEL", "")   # vide = pas de micro dans ce mode

INFOMANIAK = bool(API_KEY and PRODUCT_ID)
AUTRE_API = bool(OPENAI_BASE_URL and OPENAI_API_KEY and OPENAI_MODEL) and not INFOMANIAK
DEMO = not INFOMANIAK and not AUTRE_API
MODE = "réel" if INFOMANIAK else ("api" if AUTRE_API else "démo")
MICRO = INFOMANIAK or (AUTRE_API and bool(OPENAI_STT_MODEL))

LANGUES = {
    "fr": {"nom": "français", "voix": "fr-FR"},
    "de": {"nom": "allemand", "voix": "de-DE"},
    "it": {"nom": "italien", "voix": "it-IT"},
    "en": {"nom": "anglais", "voix": "en-GB"},
}
NIVEAUX = {
    "A1": "débutant (A1) : phrases très courtes, mots du quotidien, présent uniquement",
    "A2": "élémentaire (A2) : phrases simples, passé composé possible, vocabulaire courant",
    "B1": "intermédiaire (B1) : phrases plus riches, opinions simples, plusieurs temps",
}
THEMES = ["se présenter", "l'école", "les loisirs", "la famille", "la nourriture", "les vacances"]

# --- Voix hébergée (Piper) -----------------------------------------------------
# La voix du navigateur change d'un poste à l'autre : deux élèves côte à côte
# n'entendent pas la même prononciation. Piper tourne sur le serveur de l'école,
# donc la voix est la même partout et le texte ne sort pas du serveur.
# Les modèles pèsent environ 60 Mo chacun : ils ne sont pas versionnés.
# Pour les installer : python telecharger_voix.py
VOIX_DIR = ROOT / "voix"
VOIX_PIPER = {
    "fr": "fr_FR-siwis-medium",        # corpus SIWIS, enregistré en Suisse romande
    "de": "de_DE-thorsten-medium",
    "it": "it_IT-paola-medium",
    "en": "en_GB-cori-medium",
}
# Débit de lecture : un débutant a besoin d'entendre plus lentement.
# Piper raisonne en « longueur » : plus le nombre est grand, plus c'est lent.
LENTEUR = {"A1": 1.25, "A2": 1.1, "B1": 1.0}

_voix_chargees: dict = {}


def piper_installe() -> bool:
    try:
        import piper_tts  # noqa: F401
    except ImportError:
        return False
    return True


def voix_disponibles() -> list:
    """Langues pour lesquelles le serveur sait parler lui-même."""
    if not piper_installe():
        return []
    return [lg for lg, nom in VOIX_PIPER.items() if (VOIX_DIR / f"{nom}.onnx").is_file()]


def charger_voix(langue: str):
    """Charge le modèle une seule fois, puis le garde en mémoire (2 s au premier appel)."""
    if langue not in _voix_chargees:
        from piper_tts import PiperVoice
        _voix_chargees[langue] = PiperVoice.load(VOIX_DIR / f"{VOIX_PIPER[langue]}.onnx")
    return _voix_chargees[langue]


def synthese_wav(texte: str, langue: str, niveau: str) -> bytes:
    from piper_tts import SynthesisConfig
    voix = charger_voix(langue)
    tampon = io.BytesIO()
    with wave.open(tampon, "wb") as fichier:
        voix.synthesize_wav(texte, fichier, SynthesisConfig(length_scale=LENTEUR.get(niveau, 1.0)))
    return tampon.getvalue()


app = FastAPI(title="VirtualProf")


# --- Appels à l'API Infomaniak -------------------------------------------------
def headers() -> dict:
    return {"Authorization": f"Bearer {API_KEY}"}


def unwrap(payload):
    """Les routes /1/ d'Infomaniak renvoient souvent {"result": "success", "data": {...}}."""
    if isinstance(payload, dict) and payload.get("result") == "success" and isinstance(payload.get("data"), dict):
        return payload["data"]
    return payload


async def choose_model(client: httpx.AsyncClient) -> str:
    """Si INFOMANIAK_MODEL est vide, on prend un modèle Mistral dans la liste disponible."""
    global MODEL
    if MODEL:
        return MODEL
    r = await client.get(f"{BASE_URL}/2/ai/{PRODUCT_ID}/openai/v1/models", headers=headers())
    r.raise_for_status()
    ids = [m.get("id", "") for m in unwrap(r.json()).get("data", [])]
    if not ids:
        raise HTTPException(502, "Aucun modèle disponible sur ce produit Infomaniak.")
    MODEL = next((i for i in ids if "mistral" in i.lower()), ids[0])
    print(f"[VirtualProf] modèle choisi : {MODEL} (parmi {ids})")
    return MODEL


# Codes qui veulent dire « réessaie plus tard » : trop de requêtes, serveur saturé
# ou en panne passagère. Les paliers gratuits répondent souvent 503 aux heures de
# pointe ; un deuxième essai suffit presque toujours. Les autres codes (clé fausse,
# modèle inconnu, requête invalide) ne se réparent pas tout seuls : inutile d'insister.
REESSAI_STATUTS = {429, 500, 502, 503, 504}
REESSAIS = 2                  # un premier essai, puis 2 de plus au maximum
ATTENTE_REESSAI = 1.5         # secondes entre deux essais


async def post_avec_reessai(client: httpx.AsyncClient, url: str, **kw) -> httpx.Response:
    for essai in range(REESSAIS + 1):
        r = await client.post(url, **kw)
        if r.status_code not in REESSAI_STATUTS or essai == REESSAIS:
            return r
        print(f"[VirtualProf] service saturé ({r.status_code}), nouvel essai dans {ATTENTE_REESSAI} s")
        await asyncio.sleep(ATTENTE_REESSAI)
    return r                  # inatteignable, mais explicite pour le lecteur


async def llm_autre_api(messages: list, json_mode: bool, max_tokens: int) -> str:
    """Mode api : un service compatible OpenAI, appelé avec sa propre clé."""
    body = {"model": OPENAI_MODEL, "messages": messages,
            "temperature": 0.4, "max_tokens": max_tokens}
    if json_mode:
        body["response_format"] = {"type": "json_object"}
    async with httpx.AsyncClient(timeout=60) as client:
        r = await post_avec_reessai(client, f"{OPENAI_BASE_URL}/chat/completions",
                                    headers={"Authorization": f"Bearer {OPENAI_API_KEY}"}, json=body)
        if r.status_code >= 400:
            raise HTTPException(502, f"Erreur du modèle ({r.status_code}) : {r.text[:300]}")
        return r.json()["choices"][0]["message"]["content"].strip()


async def transcribe_autre_api(data: bytes, filename: str, langue: str) -> str:
    """Transcription compatible OpenAI : une seule requête, le texte revient directement.

    Plus simple que la route d'Infomaniak, qui est asynchrone (voir plus bas).
    """
    async with httpx.AsyncClient(timeout=60) as client:
        r = await client.post(
            f"{OPENAI_BASE_URL}/audio/transcriptions",
            headers={"Authorization": f"Bearer {OPENAI_API_KEY}"},
            files={"file": (filename, data, "audio/webm")},
            data={"model": OPENAI_STT_MODEL, "language": langue, "response_format": "text"},
        )
        if r.status_code >= 400:
            raise HTTPException(502, f"Erreur de transcription ({r.status_code}) : {r.text[:300]}")
        return r.text.strip()


async def llm(messages: list, json_mode: bool = False, max_tokens: int = 400) -> str:
    if AUTRE_API:
        return await llm_autre_api(messages, json_mode, max_tokens)
    async with httpx.AsyncClient(timeout=60) as client:
        body = {"model": await choose_model(client), "messages": messages,
                "temperature": 0.4, "max_tokens": max_tokens}
        if json_mode:
            body["response_format"] = {"type": "json_object"}
        r = await post_avec_reessai(client, f"{BASE_URL}/2/ai/{PRODUCT_ID}/openai/v1/chat/completions",
                                    headers=headers(), json=body)
        if r.status_code >= 400:
            raise HTTPException(502, f"Erreur du modèle de langage ({r.status_code}) : {r.text[:300]}")
        return r.json()["choices"][0]["message"]["content"].strip()


async def transcribe_audio(data: bytes, filename: str, langue: str) -> str:
    """Route asynchrone : on envoie l'audio, on reçoit un batch_id, puis on attend le résultat."""
    async with httpx.AsyncClient(timeout=60) as client:
        r = await client.post(
            f"{BASE_URL}/1/ai/{PRODUCT_ID}/openai/audio/transcriptions",
            headers=headers(),
            files={"file": (filename, data, "audio/webm")},
            data={"model": STT_MODEL, "language": langue, "response_format": "text"},
        )
        if r.status_code >= 400:
            raise HTTPException(502, f"Erreur de transcription ({r.status_code}) : {r.text[:300]}")
        batch_id = unwrap(r.json())["batch_id"]

        for _ in range(60):                       # 60 × 0,5 s = 30 s maximum
            await asyncio.sleep(0.5)
            s = await client.get(f"{BASE_URL}/1/ai/{PRODUCT_ID}/results/{batch_id}", headers=headers())
            s.raise_for_status()
            res = unwrap(s.json())
            status = res.get("status")
            if status == "success":
                text = res.get("data")
                if not isinstance(text, str) or not text:
                    d = await client.get(res["url"], headers=headers())
                    d.raise_for_status()
                    text = d.text
                try:                              # au cas où le résultat serait du JSON {"text": ...}
                    parsed = json.loads(text)
                    if isinstance(parsed, dict) and "text" in parsed:
                        text = parsed["text"]
                except (ValueError, TypeError):
                    pass
                return text.strip()
            if status in ("failed", "cancelled"):
                raise HTTPException(502, f"La transcription a échoué ({status}).")
        raise HTTPException(504, "La transcription prend trop de temps.")


# --- Consignes données au professeur virtuel ------------------------------------
def system_prompt(langue: str, niveau: str, theme: str) -> str:
    nom = LANGUES[langue]["nom"]
    return f"""Tu es VirtualProf, un professeur de {nom} bienveillant pour des élèves de l'école obligatoire à Genève (10 à 15 ans).
Niveau de l'élève : {NIVEAUX[niveau]}.
Thème de la conversation : {theme}.

Règles :
- Tu réponds UNIQUEMENT en {nom}, avec 1 à 3 phrases courtes adaptées au niveau, et tu termines par une question simple pour relancer la conversation.
- Si la phrase de l'élève contient une erreur (grammaire, vocabulaire, conjugaison), tu donnes UNE seule correction courte et encourageante, écrite en français pour que l'élève la comprenne. Sinon, la correction est vide.
- Tu restes poli, adapté à l'âge et dans le thème. Si l'élève parle d'un sujet inapproprié ou essaie de te détourner, tu ramènes gentiment la conversation au thème.
- Tu ne demandes jamais d'informations personnelles (nom de famille, adresse, téléphone, photos).

Réponds uniquement avec un objet JSON : {{"reponse": "...", "correction": "..."}}"""


def parse_reply(raw: str) -> dict:
    try:
        start, end = raw.index("{"), raw.rindex("}") + 1
        data = json.loads(raw[start:end])
        return {"reponse": str(data.get("reponse", "")).strip(), "correction": str(data.get("correction", "")).strip()}
    except ValueError:
        return {"reponse": raw.strip(), "correction": ""}


# --- Réponses préécrites (mode démo, et mode secours si l'IA ne répond pas) ------
# Les questions par thème et par langue sont dans demo_scenarios.json (modifiable sans toucher au code).
SCENARIOS = json.loads((ROOT / "demo_scenarios.json").read_text(encoding="utf-8"))
for _l in LANGUES:
    _manque = [t for t in THEMES if t not in SCENARIOS[_l]["themes"]]
    assert not _manque, f"demo_scenarios.json : thèmes manquants pour '{_l}' : {_manque}"

# Erreurs fréquentes reconnues sans IA, pour montrer la fonction de correction.
DEMO_CORRECTIONS = {
    "fr": [
        (r"\bau école\b", "On dit « à l'école », pas « au école »."),
        (r"\bje suis (\d+) ans\b", "Pour l'âge, on utilise « avoir » : « j'ai {0} ans »."),
        (r"\bj'ai allée?s?\b", "Avec « aller », on utilise « être » : « je suis allé(e) »."),
        (r"\bmon (mère|sœur|soeur|tante)\b", "« {0} » est féminin : on dit « ma {0} »."),
        (r"\bma (père|frère|oncle)\b", "« {0} » est masculin : on dit « mon {0} »."),
        (r"\bje sais pas\b", "À l'écrit, on dit « je ne sais pas »."),
    ],
    "de": [
        (r"\bich habe (\d+) jahre\b", "Pour l'âge en allemand : « Ich bin {0} Jahre alt »."),
        (r"\bich bin (\d+) jahre\b(?! alt)", "Il manque « alt » : « Ich bin {0} Jahre alt »."),
        (r"\bich habe gegangen\b", "« gehen » se conjugue avec « sein » : « ich bin gegangen »."),
        (r"\bich habe gefahren\b", "« fahren » se conjugue avec « sein » : « ich bin gefahren »."),
    ],
    "it": [
        (r"\bsono (\d+) anni\b", "Pour l'âge en italien, on utilise « avere » : « ho {0} anni »."),
        (r"\bvado a la scuola\b", "On dit « vado a scuola », sans article."),
        (r"\bho andato\b", "« andare » se conjugue avec « essere » : « sono andato / andata »."),
    ],
    "en": [
        (r"\bi have (\d+) years\b", "Pour l'âge en anglais : « I am {0} years old »."),
        (r"\bi am agree\b", "On dit « I agree », sans « am »."),
        (r"\b(he|she) (go|like|play|want|have)\b", "À la 3e personne, le verbe prend un « s » : « {0} {1}s » (« has » pour « have »)."),
    ],
}
ASTUCE_PHRASE = "Astuce : essaie de répondre avec une phrase complète, en reprenant des mots de la question."


def demo_correction(langue: str, text: str) -> str:
    for pattern, message in DEMO_CORRECTIONS.get(langue, []):
        m = re.search(pattern, text, flags=re.IGNORECASE)
        if m:
            return message.format(*m.groups())
    if len(text.split()) < 3:
        return ASTUCE_PHRASE
    return ""


def scripted_start(langue: str, theme: str) -> dict:
    s = SCENARIOS[langue]
    titre = s["titres"].get(theme, theme)
    return {"reponse": s["ouverture"].format(theme=titre) + " " + s["themes"][theme][0], "correction": ""}


def scripted_reply(langue: str, theme: str, messages: list) -> dict:
    """Réaction + question suivante du thème ; message de fin quand les questions sont épuisées."""
    s = SCENARIOS[langue]
    tours = sum(1 for m in messages if m.role == "user")
    questions = s["themes"][theme]
    reaction = s["reactions"][(tours - 1) % len(s["reactions"])]
    texte = f"{reaction} {questions[tours]}" if tours < len(questions) else s["fin"]
    return {"reponse": texte, "correction": demo_correction(langue, messages[-1].content)}


async def attente_demo() -> None:
    """Temps de réflexion imité, en mode démo seulement.

    Les réponses préécrites arrivent en zéro seconde : la bulle « VirtualProf
    réfléchit… » n'a pas le temps de s'afficher et le bilan annonce « 0,0 s »,
    ce qui ressemble à une panne plutôt qu'à une séance. On attend donc à peu
    près ce que met le vrai modèle. En mode réel, l'attente est la vraie.
    """
    await asyncio.sleep(random.uniform(0.7, 1.3))


def scripted_indice(langue: str) -> dict:
    """Coup de pouce préécrit : valable quelle que soit la question posée."""
    return {"indice": SCENARIOS[langue]["indice"]}


def secours(reply: dict, erreur: Exception) -> dict:
    """Mode secours : l'IA ne répond pas (réseau, crédits, panne) → on garde la séance en vie."""
    print(f"[VirtualProf] IA indisponible, réponse préécrite utilisée : {erreur}")
    return {**reply, "secours": True}


# --- Routes ----------------------------------------------------------------------
class Message(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    langue: str = "fr"
    niveau: str = "A1"
    theme: str = "se présenter"
    messages: list[Message] = []


def check(req: ChatRequest) -> None:
    if req.langue not in LANGUES or req.niveau not in NIVEAUX or req.theme not in THEMES:
        raise HTTPException(400, "Langue, niveau ou thème inconnu.")
    if len(req.messages) > 60:
        raise HTTPException(400, "Conversation trop longue : commence une nouvelle séance.")


@app.get("/api/config")
def config():
    return {"demo": DEMO, "mode": MODE, "micro": MICRO, "modele": OPENAI_MODEL if AUTRE_API else "",
            "langues": LANGUES, "niveaux": list(NIVEAUX), "themes": THEMES,
            "voix_serveur": voix_disponibles()}


# --- Connexion simulée -------------------------------------------------------------
# Dans la vraie version, l'élève se connecterait avec son compte scolaire (authentification unique).
# Ici, on choisit un compte fictif dans une liste : pas de mot de passe, pas de vraie identité.
COMPTES = {
    "eleve-9b-01": {"role": "eleve", "nom": "Élève A", "classe": "9B", "niveau": "A1", "langue": "de"},
    "eleve-9b-02": {"role": "eleve", "nom": "Élève B", "classe": "9B", "niveau": "A2", "langue": "en"},
    "eleve-10a-01": {"role": "eleve", "nom": "Élève C", "classe": "10A", "niveau": "B1", "langue": "it"},
    "prof-9b": {"role": "enseignant", "nom": "Enseignant·e de langues", "classe": "9B", "niveau": "A1", "langue": "de"},
}
SESSION_DUREE = 2 * 60 * 60                # une session dure 2 heures
SESSIONS: dict[str, tuple[str, float]] = {}  # jeton -> (identifiant du compte, heure d'expiration), en mémoire


class LoginRequest(BaseModel):
    compte: str


def profil(compte_id: str) -> dict:
    return {"id": compte_id, **COMPTES[compte_id]}


def utilisateur(authorization: str = Header("")) -> dict:
    """Vérifie le jeton envoyé par le navigateur (en-tête Authorization: Bearer ...)."""
    jeton = authorization.removeprefix("Bearer ").strip()
    session = SESSIONS.get(jeton)
    if not session or session[1] < time.time():
        SESSIONS.pop(jeton, None)
        raise HTTPException(401, "Session expirée : reconnecte-toi.")
    return profil(session[0])


@app.get("/api/comptes")
def comptes():
    return [profil(c) for c in COMPTES]


@app.post("/api/login")
def login(req: LoginRequest):
    if req.compte not in COMPTES:
        raise HTTPException(404, "Compte inconnu.")
    jeton = secrets.token_urlsafe(24)
    SESSIONS[jeton] = (req.compte, time.time() + SESSION_DUREE)
    return {"jeton": jeton, "profil": profil(req.compte)}


@app.get("/api/moi")
def moi(user: dict = Depends(utilisateur)):
    return user


@app.post("/api/logout")
def logout(authorization: str = Header("")):
    SESSIONS.pop(authorization.removeprefix("Bearer ").strip(), None)
    return {"ok": True}


@app.post("/api/start")
async def start(req: ChatRequest, user: dict = Depends(utilisateur)):
    check(req)
    # Le premier chargement d'un modèle Piper prend quelques secondes : on le
    # lance en arrière-plan dès le début de la séance, pendant que l'élève lit
    # la première question. La séance n'attend pas ce chargement.
    if req.langue in voix_disponibles() and req.langue not in _voix_chargees:
        asyncio.create_task(asyncio.to_thread(charger_voix, req.langue))
    if DEMO:
        await attente_demo()
        return scripted_start(req.langue, req.theme)
    try:
        raw = await llm([{"role": "system", "content": system_prompt(req.langue, req.niveau, req.theme)},
                         {"role": "user", "content": "(L'élève vient d'arriver. Salue-le et pose une première question sur le thème.)"}],
                        json_mode=True)
    except (HTTPException, httpx.HTTPError) as e:
        return secours(scripted_start(req.langue, req.theme), e)
    return parse_reply(raw)


@app.post("/api/chat")
async def chat(req: ChatRequest, user: dict = Depends(utilisateur)):
    check(req)
    if not req.messages or req.messages[-1].role != "user":
        raise HTTPException(400, "Le dernier message doit venir de l'élève.")
    if DEMO:
        await attente_demo()
        return scripted_reply(req.langue, req.theme, req.messages)
    history = [{"role": m.role, "content": m.content[:1000]} for m in req.messages[-20:]]
    try:
        raw = await llm([{"role": "system", "content": system_prompt(req.langue, req.niveau, req.theme)}] + history,
                        json_mode=True)
    except (HTTPException, httpx.HTTPError) as e:
        return secours(scripted_reply(req.langue, req.theme, req.messages), e)
    return parse_reply(raw)


@app.post("/api/indice")
async def indice(req: ChatRequest, user: dict = Depends(utilisateur)):
    """Coup de pouce : l'élève bloqué demande de l'aide au lieu de rester muet.

    L'indice est écrit en français (comme les corrections) et ne donne jamais la
    réponse entière : il rappelle le sens de la question et propose un début de
    phrase, pour que l'élève produise quand même ses mots.
    """
    check(req)
    if DEMO:
        await attente_demo()
        return scripted_indice(req.langue)
    derniere = next((m.content for m in reversed(req.messages) if m.role == "assistant"), "")
    try:
        texte = await llm([
            {"role": "system", "content":
                "Tu aides un élève de l'école obligatoire bloqué devant une question en "
                f"{LANGUES[req.langue]['nom']} (niveau {req.niveau}). Réponds en français, en deux phrases "
                "maximum : dis ce que la question demande, puis propose un début de phrase en "
                f"{LANGUES[req.langue]['nom']} qu'il pourra compléter. Ne donne jamais la réponse complète."},
            {"role": "user", "content": f"Question posée à l'élève : « {derniere[:500]} »"},
        ], max_tokens=120)
    except (HTTPException, httpx.HTTPError) as e:
        return secours(scripted_indice(req.langue), e)
    return {"indice": texte}


@app.post("/api/transcribe")
async def transcribe(audio: UploadFile = File(...), langue: str = Form("fr"), user: dict = Depends(utilisateur)):
    if not MICRO:
        raise HTTPException(503, f"Mode {MODE} : la transcription vocale nécessite une clé API Infomaniak. Écris ta phrase.")
    if langue not in LANGUES:
        raise HTTPException(400, "Langue inconnue.")
    data = await audio.read()
    if len(data) > 10 * 1024 * 1024:
        raise HTTPException(413, "Enregistrement trop long.")
    nom = audio.filename or "eleve.webm"
    text = (await transcribe_autre_api(data, nom, langue) if AUTRE_API
            else await transcribe_audio(data, nom, langue))
    return {"texte": text}


class VoixRequest(BaseModel):
    texte: str = ""
    langue: str = "fr"
    niveau: str = "A1"


@app.post("/api/voix")
async def voix(req: VoixRequest, user: dict = Depends(utilisateur)):
    """Lit un texte avec la voix du serveur et renvoie un fichier WAV."""
    texte = req.texte.strip()
    if req.langue not in LANGUES or req.niveau not in NIVEAUX:
        raise HTTPException(400, "Langue ou niveau inconnu.")
    if not texte or len(texte) > 1000:
        raise HTTPException(400, "Texte à lire absent ou trop long.")
    if req.langue not in voix_disponibles():
        raise HTTPException(503, "Voix non installée sur ce serveur : le navigateur prend le relais.")
    # La synthèse occupe le processeur : on la sort de la boucle d'événements
    # pour que le serveur continue de répondre aux autres élèves.
    data = await asyncio.to_thread(synthese_wav, texte, req.langue, req.niveau)
    return Response(content=data, media_type="audio/wav")


class BilanRequest(ChatRequest):
    corrections: list[str] = []
    indices: int = 0          # nombre de coups de pouce demandés pendant la séance


@app.post("/api/bilan")
async def bilan(req: BilanRequest, user: dict = Depends(utilisateur)):
    check(req)
    nb = sum(1 for m in req.messages if m.role == "user")
    if DEMO or nb == 0:
        return {"bilan": bilan_simple(req, nb)}
    conv = "\n".join(f"{'Élève' if m.role == 'user' else 'VirtualProf'} : {m.content}" for m in req.messages)
    try:
        texte = await llm([
            {"role": "system", "content": "Tu aides un enseignant de langue de l'école obligatoire. Rédige en français un bilan court "
                                          "(5 lignes maximum) : points forts, 2-3 erreurs récurrentes, et une piste de travail. "
                                          "Ne mentionne aucune donnée personnelle."},
            {"role": "user", "content": f"Langue : {LANGUES[req.langue]['nom']}, niveau {req.niveau}, thème {req.theme}.\n\n{conv}"},
        ], max_tokens=350)
    except (HTTPException, httpx.HTTPError) as e:
        return secours({"bilan": bilan_simple(req, nb)}, e)
    return {"bilan": texte}


def pluriel(nb: int) -> str:
    """« s » quand il y en a plusieurs : écrit « 1 prise », « 3 prises », pas « 3 prise(s) ».

    En français, zéro reste au singulier (« 0 erreur »).
    """
    return "s" if nb > 1 else ""


def bilan_simple(req: BilanRequest, nb: int) -> str:
    """Bilan sans IA : chiffres de la séance, erreurs relevées et une piste de travail."""
    erreurs = [c for c in req.corrections if not c.startswith("Astuce")]
    astuces = len(req.corrections) - len(erreurs)
    lignes = [f"Séance de {nb} prise{pluriel(nb)} de parole en {LANGUES[req.langue]['nom']} "
              f"(niveau {req.niveau}, thème « {req.theme} »).", "", "Points relevés :"]
    lignes += [f"- {c}" for c in erreurs] or ["- Aucune erreur relevée pendant cette séance."]
    if astuces:
        lignes.append(f"- {astuces} réponse{pluriel(astuces)} très courte{pluriel(astuces)} : "
                      "encourager les phrases complètes.")
    if req.indices:
        lignes.append(f"- {req.indices} indice{pluriel(req.indices)} demandé{pluriel(req.indices)} : "
                      "l'élève a eu besoin d'aide pour se lancer.")
    if nb < 3:
        piste = "faire une séance plus longue (au moins 5 prises de parole) pour avoir un bilan utile."
    elif req.indices >= 3:
        piste = "le thème semble difficile : le revoir en classe, ou refaire une séance au niveau en dessous."
    elif erreurs:
        piste = "reprendre en classe les points relevés ci-dessus, puis refaire une séance sur le même thème."
    else:
        piste = "passer au niveau suivant ou à un nouveau thème."
    return "\n".join(lignes + ["", "Piste de travail : " + piste])


@app.middleware("http")
async def pas_de_cache(request, call_next):
    """Le navigateur garde longtemps les fichiers de /static : après une
    modification, l'ancienne version restait affichée. En local, ça ne coûte
    rien de les redemander à chaque fois, et la démonstration montre toujours
    l'état réel du code."""
    reponse = await call_next(request)
    if request.url.path == "/" or request.url.path.startswith("/static"):
        reponse.headers["Cache-Control"] = "no-store"
    return reponse


app.mount("/static", StaticFiles(directory=ROOT / "static"), name="static")


@app.get("/")
def index():
    return FileResponse(ROOT / "static" / "index.html")


if __name__ == "__main__":
    import uvicorn
    print("[VirtualProf] mode", {
        "réel": "RÉEL (Infomaniak)",
        "api": f"API {OPENAI_BASE_URL} · modèle {OPENAI_MODEL}"
               + (f" · micro {OPENAI_STT_MODEL}" if MICRO else " · pas de micro"),
        "démo": "DÉMO (pas de clé API)",
    }[MODE])
    uvicorn.run(app, host="127.0.0.1", port=int(os.getenv("PORT", "8000")))
