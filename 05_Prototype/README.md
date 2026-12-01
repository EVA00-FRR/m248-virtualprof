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
5. La réponse est lue à voix haute par la **voix du navigateur** (Web Speech API). La case « Lire à voix haute » coupe la voix ; le bouton 🔊 permet de réécouter. Le temps de réponse s'affiche sous la conversation.
6. **Terminer la séance** affiche le bilan pour l'enseignant : 4 chiffres (prises de parole, corrections, temps de réponse moyen, durée), le texte du bilan, et les boutons **Copier le bilan** et **Imprimer**. Le bilan est « envoyé » à l'enseignant·e de la classe.
7. Le compte **Enseignant·e** ouvre un **tableau de bord** : nombre de séances, élèves actifs, prises de parole, erreurs relevées, et le détail de chaque bilan. Il peut aussi faire une séance d'essai.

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

### Les trois modes

| Mode | Quand | Ce qui marche |
|---|---|---|
| **Démo** | pas de fichier `.env` | Conversation écrite avec des **réponses préécrites par thème et par langue** : 6 questions par thème, une réaction à chaque réponse, puis un message de fin. Corrections automatiques d'erreurs fréquentes (ex. « je suis 12 ans », « Ich habe gegangen ») et astuce si la réponse est trop courte. Bilan simple avec une piste de travail. Pratique pour répéter le pitch. |
| **Réel** | `.env` rempli | Micro + transcription, vraie IA, corrections, bilan rédigé par l'IA. |
| **Secours** | mode réel, mais l'IA ne répond pas (pas de réseau, crédits épuisés, panne) | La séance continue avec les réponses préécrites du mode démo. Un message l'indique à l'élève et la console affiche l'erreur. |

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

## Structure

```
server.py             serveur FastAPI (API, règles du professeur virtuel, modes démo et secours)
demo_scenarios.json   réponses préécrites par langue et par thème
static/index.html     interface élève
static/app.js         micro, conversation, synthèse vocale, bilan
static/style.css      mise en forme (clair / sombre, impression)
static/logo.svg       logo VirtualProf
static/login-bg.webp  image de fond de l'écran de connexion (à remplacer par une image libre de droits avant diffusion)
static/login-bg.svg   fond de secours (dessin original, libre de droits) — non utilisé par défaut
static/cursors/       curseurs personnalisés « fraise » (dessins originaux)
static/portail_maquette.html   maquette d'un portail scolaire fictif (pour le pitch)
.env.example          modèle de configuration
lancer.bat            installe les dépendances et lance le serveur (Windows)
```

### Curseurs personnalisés

L'interface utilise des **curseurs « fraise » en pixel-art** (dessins originaux, dans
`static/cursors/`), chacun avec son état :

| Fichier | Quand il s'affiche |
|---|---|
| `default.png` | Partout par défaut |
| `pointer.png` | Sur les liens, boutons et listes déroulantes |
| `text.png` | Dans les champs de saisie |
| `not-allowed.png` | Sur un bouton désactivé |
| `progress.png` | Pendant que VirtualProf réfléchit (classe `busy` posée par `app.js`) |

**Pour revenir aux curseurs normaux** (par exemple pour une présentation au jury) :
supprimer le bloc « Curseurs personnalisés » à la fin de `static/style.css`. Rien
d'autre à changer — chaque règle a déjà un curseur système en solution de repli.

Pour modifier les dessins : ce sont des PNG de 32 × 32 pixels. Le couple de chiffres
après `url(...)` dans le CSS est le **point actif** (la pointe du curseur) ; il faut
l'ajuster si on change la forme.

### Maquette du portail scolaire

`static/portail_maquette.html` est une page à part, **non reliée au reste** : un portail scolaire **fictif** où VirtualProf apparaît comme une tuile parmi d'autres applications. Elle illustre, pour le pitch, comment l'élève lancerait VirtualProf depuis le portail de l'école. Pour l'ouvrir : double-clic sur le fichier (le logo est dans le même dossier), ou http://localhost:8000/static/portail_maquette.html si le serveur tourne.

## Routes du serveur VirtualProf

| Route | Rôle |
|---|---|
| `GET /api/config` | Langues, niveaux, thèmes, et si le serveur est en mode démo |
| `GET /api/comptes` | Liste des comptes de démonstration |
| `POST /api/login` | Connexion simulée : renvoie un jeton de session (2 heures) |
| `GET /api/moi` | Profil du compte connecté |
| `POST /api/logout` | Déconnexion : le jeton n'est plus valable |
| `POST /api/start` | Première phrase du professeur pour la langue, le niveau et le thème choisis |
| `POST /api/chat` | Réponse et correction à la dernière phrase de l'élève |
| `POST /api/transcribe` | Audio de l'élève → texte (Whisper) ; indisponible en mode démo |
| `POST /api/bilan` | Bilan de la séance pour l'enseignant |

`/api/start`, `/api/chat`, `/api/transcribe` et `/api/bilan` demandent d'être connecté (en-tête `Authorization: Bearer <jeton>`), sinon le serveur répond 401.

Les réponses de `/api/start`, `/api/chat` et `/api/bilan` contiennent `"secours": true` quand elles viennent des réponses préécrites parce que l'IA n'a pas répondu.
```

## Routes Infomaniak utilisées

| Rôle | Route |
|---|---|
| Liste des modèles | `GET /2/ai/{product_id}/openai/v1/models` |
| Conversation | `POST /2/ai/{product_id}/openai/v1/chat/completions` |
| Transcription (asynchrone) | `POST /1/ai/{product_id}/openai/audio/transcriptions` → `batch_id` |
| Résultat de la transcription | `GET /1/ai/{product_id}/results/{batch_id}` |

## Limites connues (à mentionner dans le rapport)

- On n'a pas testé avec un vrai compte Infomaniak. Le code a été vérifié avec un faux serveur qui imite l'API documentée, y compris une panne de l'IA (mode secours).
- Le mode démo ne comprend pas le sens des réponses : il pose les questions dans l'ordre et ne reconnaît que quelques erreurs fréquentes.
- Whisper est moins précis sur les voix d'enfants : il faut tester avec de vrais élèves.
- La transcription asynchrone ajoute quelques secondes d'attente.
- La connexion est simulée : comptes fictifs dans `server.py`. Le formulaire de connexion accepte n'importe quel identifiant et mot de passe (maquette, aucune vérification). La vraie version utiliserait le compte scolaire de l'élève.
- Les bilans du tableau de bord sont gardés seulement dans le navigateur (`localStorage`) : l'enseignant·e les voit uniquement sur le même appareil. Les jetons de session sont en mémoire et disparaissent quand on relance le serveur.
- La voix du navigateur change d'un poste à l'autre. Piper est prévu pour une version suivante.
