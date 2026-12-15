<div align="center">

<img src="05_Prototype/static/logo.svg" alt="VirtualProf" height="80">

### Chaque élève parle. À son niveau. Avec des données qui restent en Suisse.

Un **professeur de langue virtuel** avec qui l'élève pratique l'oral —
français, allemand, italien et anglais.

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat-square&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?style=flat-square&logo=javascript&logoColor=black)
![Statut](https://img.shields.io/badge/statut-prototype_fonctionnel-F2B544?style=flat-square)
![Module](https://img.shields.io/badge/CFC-Module_248-14213D?style=flat-square)

</div>

---

## Le problème

> Sur une leçon de 45 minutes avec 25 élèves, chacun parle **moins de 2 minutes**.
> Et encore : seulement si l'enseignant ne parle jamais.

Une langue s'apprend en la parlant. **VirtualProf** donne à chaque élève un
interlocuteur infatigable, qui s'adapte à son niveau et corrige sans décourager —
pendant que l'enseignant garde la main grâce à un bilan de chaque séance.

## Ce que ça fait

|  | |
|---|---|
| 🗣️ **Parler** | L'élève converse à voix haute, en temps réel, dans la langue qu'il apprend |
| 📈 **Progresser** | Réponses calibrées sur le niveau A1, A2 ou B1 — et **une seule** correction à la fois |
| 💡 **Débloquer** | Le bouton **Indice** donne un coup de pouce quand l'élève sèche — jamais la réponse entière |
| 📋 **Suivre** | À la fin de la séance, l'enseignant reçoit un bilan : prises de parole, erreurs, piste de travail |
| 🇨🇭 **Protéger** | Transcription et IA chez Infomaniak, en Suisse. Aucune conversation enregistrée, aucun nom envoyé à l'IA |

## Aperçu

**Connexion** — écran d'identification façon portail scolaire

<img src="docs/01-connexion.jpg" alt="Écran de connexion VirtualProf" width="100%">

**Conversation** — l'élève parle ou écrit, VirtualProf répond et corrige une erreur à la fois

<img src="docs/02-conversation.jpg" alt="Conversation en allemand avec correction" width="100%">

**Bilan** — ce que l'enseignant reçoit à la fin de la séance

<img src="docs/03-bilan.jpg" alt="Bilan de séance pour l'enseignant" width="100%">

**Tableau de bord** — l'enseignant·e relit tout l'échange : les questions de VirtualProf, les réponses de l'élève et les corrections

<img src="docs/06-echange.jpg" alt="Déroulement complet d'une séance dans le tableau de bord de l'enseignant" width="100%">

## Démarrage rapide

```bash
cd 05_Prototype
python -m pip install -r requirements.txt
python server.py
```

Puis → **http://localhost:8000**
*(Windows : double-clic sur `05_Prototype/lancer.bat`)*

Sans clé API, le prototype démarre en **mode démo** : conversation écrite avec des
réponses préécrites par thème et correction des erreurs fréquentes. Rien à configurer.

### Les quatre modes

| Mode | Quand | Ce qui marche |
|---|---|---|
| **Démo** | pas de `.env` | Conversation écrite, réponses préécrites par thème, corrections automatiques |
| **Réel** | clé Infomaniak dans `.env` | Micro, transcription Whisper, vraie IA, bilan rédigé par l'IA |
| **Api** | un autre service **compatible OpenAI** dans `.env` | Vraie IA chez un service à palier gratuit (Groq, Mistral AI, Google AI Studio…). ⚠️ Les données sortent de Suisse : pour les essais, pas pour une classe |
| **Secours** | l'IA ne répond pas | Le serveur réessaie deux fois quand le service se dit saturé, puis la séance continue avec les réponses préécrites — le cours n'est jamais bloqué |

 **Comment s'en servir** → [Guide d'utilisation](09_Doc_utilisateur/Guide_utilisateur.md) — installation, élève, enseignant·e ([version PDF](09_Doc_utilisateur/Guide_utilisateur.pdf))
 Installation et configuration → [`05_Prototype/README.md`](05_Prototype/README.md)

## Architecture

<img src="docs/architecture.svg" alt="Le navigateur de l'élève parle au serveur de l'école, qui seul contacte Whisper et Mistral chez Infomaniak en Suisse" width="100%">

La **clé API ne quitte jamais le serveur** : le navigateur ne parle qu'à FastAPI.

## Technologies

| Brique | Choix | Pourquoi |
|---|---|---|
| Voix → texte | Whisper (Infomaniak) | Référence en transcription multilingue |
| Conversation | Mistral (Infomaniak) | IA européenne, traitement en Suisse |
| Texte → voix | Piper (sur le serveur) | Libre, gratuite, même voix sur tous les postes ; la voix du navigateur reste en secours |
| Interface | HTML, CSS, JavaScript | Un simple lien sur les portables de l'école |
| Serveur | Python, FastAPI | Protège la clé et applique les consignes pédagogiques |

## Contenu du dépôt

| Dossier | Contenu |
|---|---|
| [`02_Probleme`](02_Probleme) | QQOQCP et questions « Comment pourrions-nous… ? » |
| [`03_Idees_et_choix`](03_Idees_et_choix) | Les 4 idées, la matrice bénéfice/coût, le choix de VirtualProf |
| [`04_Technologies`](04_Technologies) | Évaluation des technologies selon les 4 critères du cours |
| [`05_Prototype`](05_Prototype) | **Le prototype** — serveur, interface, scénarios de démo |
| [`06_Rendus`](06_Rendus) | Rapport de projet (Word + PDF) |
| [`08_Pitch`](08_Pitch) | Pitch PowerPoint et script oral |
| [`09_Doc_utilisateur`](09_Doc_utilisateur) | **Guide d'utilisation** — installation, élève, enseignant·e, dépannage |

Index détaillé : [`LISEZMOI.md`](LISEZMOI.md)

## À savoir

- La **connexion est une maquette** : n'importe quel identifiant et mot de passe
  fonctionnent. Ce n'est pas un service d'authentification réel.
- Le prototype a été testé avec une **vraie IA**, mais via un service gratuit
  (mode api : une clé Google AI Studio, modèle `gemini-3.5-flash-lite`), pas encore avec
  une clé Infomaniak ni avec de vrais élèves — c'est la première étape du déploiement prévu.
- **Le micro n'est pas actif aujourd'hui** : la transcription de la parole passe par
  Infomaniak, que nous n'avons pas pu activer, et le service gratuit utilisé pour les
  essais ne transcrit pas. L'élève écrit sa phrase ; VirtualProf lui répond à voix haute.
- Les supports de cours et une image de fond non libre de droits sont exclus du
  dépôt (voir [`.gitignore`](.gitignore)) ; l'interface utilise alors une
  illustration originale.

---

<div align="center">

**Arasaka IT** · Module 248 — *Réaliser des solutions ICT avec des technologies actuelles*

<sub>L'appel d'offres et le client (DIP) sont fictifs, dans le cadre de l'exercice.</sub>

</div>
