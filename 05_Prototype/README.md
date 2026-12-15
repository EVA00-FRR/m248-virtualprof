# VirtualProf — prototype (POC)

Arasaka IT · Module 248 · Réponse à l'appel d'offres du DIP (Genève)

Professeur virtuel avec qui l'élève **parle à voix haute** pour pratiquer une langue
(français, allemand, italien, anglais). Il répond au niveau de l'élève (A1, A2, B1),
corrige une erreur à la fois et produit un **bilan pour l'enseignant**.

C'est un **prototype vertical** : une seule fonctionnalité, la conversation orale,
qui marche de bout en bout.

## Fonctionnement

0. **Connexion simulée** : l'écran d'accueil montre le logo VirtualProf et un formulaire **identifiant + mot de passe**, comme un portail scolaire. C'est une **maquette** : n'importe quel identifiant et n'importe quel mot de passe connectent l'élève de démonstration (aucune vérification). Un bouton **« Ou choisir un compte de démonstration »** permet aussi de choisir directement un compte (3 élèves, 1 enseignant·e). Dans la vraie version, ce formulaire serait l'identification unique de l'école. Le serveur donne alors un jeton de session valable 2 heures, envoyé ensuite avec chaque requête.
1. L'élève choisit la langue, le niveau et le thème. La langue et le niveau sont préremplis selon son compte.
2. Il appuie sur **Parler** (ou maintient la touche **Espace**), dit sa phrase, puis appuie sur **Envoyer**. Un chrono s'affiche et l'enregistrement s'arrête seul après 30 secondes. Il peut aussi écrire sa phrase.
3. L'audio est transcrit par **Whisper** (Infomaniak, en Suisse).
4. Le **modèle de langage** (Mistral via Infomaniak) répond en 1 à 3 phrases et donne une correction.
5. La réponse est lue à voix haute par la **voix du serveur** (Piper), ou par la voix du navigateur si Piper n'est pas installé. La case « Lire à voix haute » coupe la voix ; le bouton 🔊 permet de réécouter. Le temps de réponse s'affiche sous la conversation.
6. S'il bloque, le bouton **💡 Indice** lui donne un coup de pouce : ce que la question demande et un début de phrase à compléter, jamais la réponse entière. Les indices demandés apparaissent dans le bilan.
7. **Terminer la séance** affiche le bilan pour l'enseignant : 4 chiffres (prises de parole, corrections, temps de réponse moyen, durée), le texte du bilan, et les boutons **Copier le bilan** et **Imprimer**. Le bilan est « envoyé » à l'enseignant·e de la classe.
8. Le compte **Enseignant·e** ouvre un **tableau de bord** : nombre de séances, élèves actifs, prises de parole, erreurs relevées, et le détail de chaque bilan. En dépliant une séance, l'enseignant·e lit aussi tout le **déroulement** : les questions posées par VirtualProf, les réponses de l'élève et les corrections, dans l'ordre. Il peut aussi faire une séance d'essai.

Pour la démo du pitch : se connecter en « Élève A », faire une séance, se déconnecter, puis se connecter en « Enseignant·e » pour montrer le bilan reçu.

Aucune conversation n'est enregistrée sur le serveur. Les données ne quittent pas la Suisse.

## Lancer le prototype

Prérequis : Python 3.10 ou plus récent.

- **Windows** : double-clic sur `lancer.bat`. Le navigateur s'ouvre sur http://localhost:8000
- **À la main** :
  ```
  python -m pip install -r requirements.txt
  python server.py
  ```

### Les quatre modes

| Mode | Quand | Ce qui marche |
|---|---|---|
| **Démo** | pas de fichier `.env` | Conversation écrite avec des **réponses préécrites par thème et par langue** : 6 questions par thème, une réaction à chaque réponse, puis un message de fin. Corrections automatiques d'erreurs fréquentes (ex. « je suis 12 ans », « Ich habe gegangen ») et astuce si la réponse est trop courte. Bilan simple avec une piste de travail. Pratique pour répéter le pitch. |
| **Réel** | `.env` rempli | Micro + transcription, vraie IA, corrections, bilan rédigé par l'IA. |
| **Api** | pas de clé Infomaniak, mais `OPENAI_BASE_URL`, `OPENAI_API_KEY` et `OPENAI_MODEL` remplis dans `.env` | Vraie IA, chez un autre service **compatible OpenAI** (Groq, Mistral AI, OpenRouter…), dont beaucoup ont un palier gratuit. Le micro marche si le service transcrit aussi (`OPENAI_STT_MODEL`, ex. `whisper-large-v3` chez Groq) ; sinon l'élève écrit. ⚠️ Les données sortent de Suisse : pour les essais et la démo, pas pour une classe. |
| **Secours** | mode réel ou api, mais l'IA ne répond pas (pas de réseau, crédits épuisés, panne) | Avant de basculer, le serveur **réessaie deux fois** si le service se dit saturé (codes 429, 500, 502, 503, 504), à 1,5 seconde d'intervalle : les paliers gratuits répondent souvent 503 aux heures de pointe, et un deuxième essai suffit presque toujours. Si ça échoue quand même, la séance continue avec les réponses préécrites du mode démo. Un message l'indique à l'élève et la console affiche l'erreur. |

### Modifier les réponses préécrites

Elles se trouvent dans `demo_scenarios.json`, pour chaque langue :
- `ouverture` : la phrase d'accueil (`{theme}` est remplacé par le nom du thème dans la langue) ;
- `reactions` : 5 réactions courtes, utilisées à tour de rôle ;
- `themes` : 6 questions par thème, posées dans l'ordre ;
- `fin` : le message quand toutes les questions ont été posées.

On peut changer les textes sans toucher au code. Les noms des thèmes doivent rester ceux de `server.py` : sinon le serveur refuse de démarrer et indique le thème manquant.

Pour passer en mode réel :
1. Créer un produit **AI Tools** dans le Manager Infomaniak (1 million de crédits offerts au départ).
2. Créer un **jeton API** avec le droit AI Tools.
3. Copier `.env.example` en `.env` et y mettre le jeton et l'identifiant du produit.
4. Relancer `server.py`. La console affiche le modèle choisi.

> Ne partagez jamais le fichier `.env` : il contient votre clé secrète.

### Mode api : la clé utilisée pour nos essais

Sans compte Infomaniak payant, nous avons fait tourner une vraie IA avec une clé
gratuite de **Google AI Studio**. C'est ce qui a servi à tester le prototype de bout
en bout ; la marche à suivre, pour la refaire :

1. Aller sur **[aistudio.google.com](https://aistudio.google.com/apikey)** et se connecter avec un compte Google.
2. Cliquer sur **« Create API key »**, choisir ou créer un projet, puis copier la clé.
3. Copier `.env.example` en `.env` et remplir **uniquement** le bloc « Mode api » :

   ```
   OPENAI_BASE_URL=https://generativelanguage.googleapis.com/v1beta/openai
   OPENAI_API_KEY=<la clé copiée>
   OPENAI_MODEL=gemini-3.5-flash-lite
   OPENAI_STT_MODEL=
   ```

4. Laisser `INFOMANIAK_API_KEY` vide : la clé Infomaniak est prioritaire, elle
   désactiverait le mode api.
5. Relancer `server.py`. La console doit afficher
   `[VirtualProf] mode API https://generativelanguage.googleapis.com/v1beta/openai · modèle gemini-3.5-flash-lite · pas de micro`,
   et l'interface un badge **Mode api**.

| Détail | Valeur |
|---|---|
| Service | Google AI Studio (palier gratuit, pas de carte bancaire) |
| Adresse compatible OpenAI | `https://generativelanguage.googleapis.com/v1beta/openai` |
| Modèle | `gemini-3.5-flash-lite` |
| Micro | **désactivé** : ce service ne transcrit pas via cette adresse, donc l'élève écrit |
| Mesuré | 7 appels sur 8 aboutissent, de 1,7 à 30 secondes par réponse |

> **Si le modèle répond 404**, c'est qu'il a été remplacé : le message d'erreur de Google
> donne le nom du nouveau, à recopier dans `OPENAI_MODEL`. C'est ce qui nous est arrivé
> avec `gemini-2.5-flash`.

> **Une clé se révoque** : si elle a été collée dans un message, un ticket ou une capture
> d'écran, elle n'est plus secrète — la supprimer dans AI Studio et en créer une autre.

## Structure

```
server.py             serveur FastAPI (API, règles du professeur virtuel, les quatre modes)
demo_scenarios.json   réponses préécrites par langue et par thème
static/index.html     interface élève
static/app.js         micro, conversation, synthèse vocale, bilan
static/style.css      mise en forme (palette claire, version imprimable)
static/logo.svg       logo VirtualProf
static/login-bg.webp  image de fond de l'écran de connexion (à remplacer par une image libre de droits avant diffusion)
static/login-bg.svg   fond de secours (dessin original, libre de droits) — non utilisé par défaut
static/portail_maquette.html   maquette d'un portail scolaire fictif (pour le pitch)
telecharger_voix.py   installe les voix Piper dans voix/ (facultatif)
requirements-voix.txt dépendance de la voix hébergée (facultatif)
voix/                 modèles Piper, ~60 Mo chacun — pas dans le dépôt Git
.env.example          modèle de configuration
lancer.bat            installe les dépendances et lance le serveur (Windows)
```

### La voix : serveur d'abord, navigateur en secours

La voix du navigateur n'est pas la même d'un poste à l'autre : deux élèves côte à côte
n'entendent pas la même prononciation, et sur un vieux Windows la voix est très robotique.
**Piper** règle ça : il tourne sur le serveur de l'école, donc la voix est identique partout
et le texte ne sort pas du serveur.

Installation (une seule fois) :

```
python -m pip install -r requirements-voix.txt
python telecharger_voix.py
```

| Langue | Modèle | Pourquoi |
|---|---|---|
| français | `fr_FR-siwis-medium` | corpus SIWIS, enregistré en Suisse romande |
| allemand | `de_DE-thorsten-medium` | la voix allemande la plus propre du catalogue |
| italien | `it_IT-paola-medium` | — |
| anglais | `en_GB-cori-medium` | anglais britannique, comme le réglage de la langue |

Le serveur charge un modèle au début de la séance (2 secondes), puis chaque phrase
prend environ **0,1 seconde** à fabriquer. Au niveau A1, la voix parle 25 % plus lentement.

**Si Piper n'est pas installé, rien ne casse** : `/api/config` annonce une liste de voix
vide et le navigateur parle, comme avant. Même chose si le serveur tombe en panne pendant
une séance : le navigateur prend le relais sans message d'erreur.

### Maquette du portail scolaire

`static/portail_maquette.html` est une page à part, **non reliée au reste** : un portail scolaire **fictif** où VirtualProf apparaît comme une tuile parmi d'autres applications. Elle illustre, pour le pitch, comment l'élève lancerait VirtualProf depuis le portail de l'école. Pour l'ouvrir : double-clic sur le fichier (le logo est dans le même dossier), ou http://localhost:8000/static/portail_maquette.html si le serveur tourne.

## Routes du serveur VirtualProf

| Route | Rôle |
|---|---|
| `GET /api/config` | Langues, niveaux, thèmes, mode en cours (`démo`, `réel`, `api`), micro disponible ou non, et les langues dont le serveur a la voix |
| `GET /api/comptes` | Liste des comptes de démonstration |
| `POST /api/login` | Connexion simulée : renvoie un jeton de session (2 heures) |
| `GET /api/moi` | Profil du compte connecté |
| `POST /api/logout` | Déconnexion : le jeton n'est plus valable |
| `POST /api/start` | Première phrase du professeur pour la langue, le niveau et le thème choisis |
| `POST /api/chat` | Réponse et correction à la dernière phrase de l'élève |
| `POST /api/transcribe` | Audio de l'élève → texte (Whisper) ; indisponible en mode démo |
| `POST /api/voix` | Texte → audio WAV avec la voix du serveur (Piper) ; 503 si elle n'est pas installée |
| `POST /api/indice` | Coup de pouce quand l'élève bloque, sans donner la réponse |
| `POST /api/bilan` | Bilan de la séance pour l'enseignant |

`/api/start`, `/api/chat`, `/api/indice`, `/api/transcribe` et `/api/bilan` demandent d'être connecté (en-tête `Authorization: Bearer <jeton>`), sinon le serveur répond 401.

Les réponses de `/api/start`, `/api/chat` et `/api/bilan` contiennent `"secours": true` quand elles viennent des réponses préécrites parce que l'IA n'a pas répondu.

## Routes Infomaniak utilisées

| Rôle | Route |
|---|---|
| Liste des modèles | `GET /2/ai/{product_id}/openai/v1/models` |
| Conversation | `POST /2/ai/{product_id}/openai/v1/chat/completions` |
| Transcription (asynchrone) | `POST /1/ai/{product_id}/openai/audio/transcriptions` → `batch_id` |
| Résultat de la transcription | `GET /1/ai/{product_id}/results/{batch_id}` |

## Limites connues (à mentionner dans le rapport)

- On n'a pas testé avec un vrai compte Infomaniak. Le mode réel suit la documentation de l'API, mais il n'a jamais tourné contre le vrai service. Ce qui a été vérifié avec une **vraie clé**, c'est le mode api (Google AI Studio, voir plus haut) : conversation, correction, indice et bilan fonctionnent de bout en bout, et le mode secours a pris le relais quand le service était saturé.
- Le palier gratuit utilisé pour ces essais est lent et irrégulier : de **1,7 à 30 secondes** par réponse, et un appel sur huit échoue malgré les deux réessais. Pour le pitch, mieux vaut le mode démo ; une clé Infomaniak payante n'a pas ce problème.
- Le mode démo ne comprend pas le sens des réponses : il pose les questions dans l'ordre et ne reconnaît que quelques erreurs fréquentes.
- Whisper est moins précis sur les voix d'enfants : il faut tester avec de vrais élèves.
- La transcription asynchrone ajoute quelques secondes d'attente.
- La connexion est simulée : comptes fictifs dans `server.py`. Le formulaire de connexion accepte n'importe quel identifiant et mot de passe (maquette, aucune vérification). La vraie version utiliserait le compte scolaire de l'élève.
- Les bilans du tableau de bord, échange complet compris, sont gardés seulement dans le navigateur (`localStorage`) : l'enseignant·e les voit uniquement sur le même appareil. Rien ne part sur le serveur. Les jetons de session sont en mémoire et disparaissent quand on relance le serveur.
- La voix est celle du serveur (Piper), donc la même partout — à condition d'avoir installé
  les modèles. Sans eux, on retombe sur la voix du navigateur, qui change d'un poste à l'autre ;
  le prototype choisit alors la meilleure voix installée (il préfère les voix « Natural »,
  « Neural » ou Google), mais sur un vieux Windows il n'y a rien de mieux à prendre.
