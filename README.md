# VirtualProf — Arasaka IT · Module 248

Réponse à l'appel d'offres du DIP (Genève) : une solution web avec de l'IA pour l'école obligatoire.

**VirtualProf** est un professeur de langue virtuel avec qui l'élève **parle à voix haute**
pour pratiquer le français, l'allemand, l'italien ou l'anglais. Il répond au niveau de
l'élève (A1, A2, B1), corrige une erreur à la fois, et produit un **bilan pour l'enseignant**.

> Projet scolaire — Module 248, « Réaliser des solutions ICT avec des technologies actuelles ».
> L'appel d'offres et le client (DIP) sont fictifs dans le cadre de l'exercice.

## Lancer le prototype

Prérequis : Python 3.10 ou plus récent.

```
cd 05_Prototype
python -m pip install -r requirements.txt
python server.py
```

Puis ouvrir http://localhost:8000 (sous Windows : double-clic sur `05_Prototype/lancer.bat`).

Sans fichier `.env`, le prototype tourne en **mode démo** : conversation écrite avec des
réponses préécrites par thème, sans clé API. Voir [`05_Prototype/README.md`](05_Prototype/README.md)
pour les trois modes et la configuration.

> La connexion du prototype est une **maquette** : n'importe quel identifiant et mot de passe
> fonctionnent. Ce n'est pas un vrai service d'authentification.

## Contenu du dépôt

| Dossier | Contenu |
|---|---|
| `01_Cours` | Supports du cours |
| `02_Probleme` | QQOQCP et questions « Comment pourrions-nous… ? » |
| `03_Idees_et_choix` | Les 4 idées, la matrice bénéfice/coût et le choix de VirtualProf |
| `04_Technologies` | Évaluation des technologies selon les 4 critères du cours |
| `05_Prototype` | Le prototype VirtualProf (Python / FastAPI + HTML, CSS, JS) |
| `06_Rendus` | Rapport de projet en Word et en PDF |
| `08_Pitch` | Pitch : PowerPoint et script oral |

Index détaillé du projet : [`LISEZMOI.md`](LISEZMOI.md).

## Technologies

| Brique | Technologie |
|---|---|
| Voix → texte | Whisper (Infomaniak, Suisse) |
| Conversation | Modèle Mistral (Infomaniak, Suisse) |
| Texte → voix | Web Speech API du navigateur |
| Interface | HTML, CSS, JavaScript |
| Serveur | Python, FastAPI |

Aucune conversation n'est enregistrée sur le serveur, et la clé API ne quitte jamais le serveur.

## Licence et contenus

Code écrit pour le module 248. Certaines ressources visuelles
(notamment l'image de fond `05_Prototype/static/login-bg.webp`) proviennent de sources
externes dont la licence doit être vérifiée avant toute diffusion publique.
