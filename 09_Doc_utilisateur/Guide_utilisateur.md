# VirtualProf — Guide d'utilisation

Arasaka IT · Module 248

Ce guide explique comment installer et utiliser VirtualProf. Il est en trois parties :
**[installer](#partie-0--installer-virtualprof)**, **[pour l'élève](#partie-1--pour-lélève)**
et **[pour l'enseignant·e](#partie-2--pour-lenseignante)**.
À la fin : **[que faire si ça ne marche pas](#en-cas-de-problème)**.

> **À savoir avant de commencer**
> VirtualProf est un **prototype**. La connexion est une **maquette** : n'importe quel
> identifiant et mot de passe fonctionnent. Ne mets jamais ton vrai mot de passe d'école.

---

## Partie 0 — Installer VirtualProf

Cette partie s'adresse à la personne qui **reçoit le dossier zippé** et veut faire tourner
le prototype sur son ordinateur. Un élève qui utilise VirtualProf en classe n'a rien à
installer : il reçoit un lien et passe directement à la [partie 1](#partie-1--pour-lélève).

### Ce qu'il faut télécharger

| Quoi | Où | Taille | Obligatoire ? |
|---|---|---|---|
| **Python 3.10 ou plus récent** | [python.org/downloads](https://www.python.org/downloads/) | ≈ 25 Mo | **Oui** — c'est le seul programme à installer |
| **Le dossier VirtualProf** | le fichier `.zip` rendu avec ce guide | ≈ 2 Mo | **Oui** |
| Les bibliothèques (FastAPI, uvicorn, httpx, python-multipart) | téléchargées toutes seules au premier lancement | ≈ 30 Mo | Oui, mais automatique — il faut juste **internet la première fois** |
| La voix du serveur (Piper + 4 modèles de voix) | `python telecharger_voix.py`, voir plus bas | ≈ 240 Mo | Non — sans elle, c'est le navigateur qui lit à voix haute |
| Une clé d'IA | voir `05_Prototype/README.md` | — | Non — sans clé, VirtualProf tourne en **mode démo** |

Navigateurs testés : Chrome, Edge, Firefox. Un **casque avec micro** est utile pour parler,
mais pas nécessaire : on peut écrire ses phrases.

### Installer en trois étapes (Windows)

1. **Installer Python.** Télécharger la dernière version sur
   [python.org/downloads](https://www.python.org/downloads/), lancer le fichier, et —
   c'est le point important — **cocher « Add python.exe to PATH »** sur le premier écran
   avant de cliquer sur *Install Now*. Sans cette case, rien ne marchera ensuite.
2. **Dézipper le dossier.** Clic droit sur le `.zip` → **Extraire tout**, puis choisir un
   endroit simple (le Bureau, par exemple). Il faut bien **extraire** : un programme lancé
   depuis l'intérieur du zip ne fonctionne pas.
3. **Lancer.** Ouvrir le dossier `05_Prototype` et double-cliquer sur **`lancer.bat`**.
   Une fenêtre noire s'ouvre, installe les bibliothèques la première fois (une minute
   environ), puis le navigateur s'ouvre sur **http://localhost:8000**.

> La fenêtre noire **doit rester ouverte** : c'est le serveur. Si la page du navigateur
> s'affiche avant que le serveur soit prêt, il suffit de la recharger (F5).
> Pour arrêter VirtualProf : **Ctrl+C** dans cette fenêtre, ou la fermer.

### Sur Mac, sur Linux, ou à la main

`lancer.bat` ne marche que sous Windows. Ailleurs, ouvrir un terminal dans le dossier
`05_Prototype` et taper :

```
python -m pip install -r requirements.txt
python server.py
```

Puis ouvrir **http://localhost:8000** dans le navigateur.

### Vérifier que l'installation a réussi

L'écran de connexion VirtualProf s'affiche, et une fois connecté on lit
**« Mode démo — réponses préécrites par thème »**. Une conversation écrite complète est
alors possible, sans aucune clé : c'est le signe que tout est en place.

### Facultatif : la voix du serveur

Sans cette étape, les réponses sont lues par la voix du navigateur, qui change d'un
ordinateur à l'autre. Pour avoir la même voix partout, dans le dossier `05_Prototype` :

```
python -m pip install -r requirements-voix.txt
python telecharger_voix.py
```

Le téléchargement fait environ **240 Mo** (quatre langues, une voix chacune) et ne se fait
qu'une fois. Relancer ensuite `server.py`.

### Préparer le dossier à rendre (pour le groupe)

Avant de zipper le projet, **supprimer quatre choses** :

| À supprimer | Pourquoi |
|---|---|
| `05_Prototype/.env` | Il contient la **clé d'API secrète**. Elle ne doit jamais être partagée. |
| `05_Prototype/voix/` | 242 Mo de modèles de voix, qui se retéléchargent avec `telecharger_voix.py`. |
| `05_Prototype/static/login-bg.webp` | Image dont la licence n'est pas vérifiée. Sans elle, le dessin original `login-bg.svg` s'affiche. |
| `01_Cours/` | Supports du cours, pas notre travail. |

Le zip fait alors environ **2 Mo** au lieu de 244.

> **Plus sûr et plus rapide** : laisser Git faire le zip, puisque ces quatre éléments sont
> déjà exclus du dépôt. Dans le dossier du projet :
>
> ```
> git archive --format=zip HEAD -o VirtualProf.zip
> ```
>
> Le fichier obtenu (1,6 Mo) contient exactement ce qui est publié sur GitHub — donc
> jamais la clé d'API, même par distraction. Vérifié : extrait dans un dossier vierge,
> `python server.py` démarre en mode démo et l'interface répond.

---

## Partie 1 — Pour l'élève

### 1. Se connecter

![Écran de connexion](../docs/01-connexion.jpg)

1. Ouvre VirtualProf dans ton navigateur.
2. Saisis ton **identifiant** et ton **mot de passe**, puis clique sur **Se connecter**.

> Dans cette maquette, n'importe quoi fonctionne. Tu peux aussi cliquer sur
> **« Ou choisir un compte de démonstration »** et prendre un compte tout prêt :

![Comptes de démonstration](../docs/04-comptes.jpg)

| Compte | Classe | Langue et niveau |
|---|---|---|
| Élève A | 9B | Allemand A1 |
| Élève B | 9B | Anglais A2 |
| Élève C | 10A | Italien B1 |
| Enseignant·e de langues | 9B | Accès au tableau de bord |

Ta session dure **2 heures**. Après, il faut se reconnecter.

### 2. Choisir sa séance

Trois choix, déjà préremplis selon ton compte :

- **Langue** — français, allemand, italien ou anglais
- **Niveau** — A1 (débutant), A2 (je me débrouille), B1 (je discute)
- **Thème** — se présenter, l'école, les loisirs, la famille, la nourriture, les vacances

Puis clique sur **Commencer la conversation**.

> **Conseil** : choisis le niveau où tu es vraiment, pas celui où tu voudrais être.
> VirtualProf parle plus lentement et plus simplement en A1.

### 3. Parler (ou écrire)

![Conversation avec correction](../docs/02-conversation.jpg)

VirtualProf commence par te poser une question. À toi de répondre :

**Pour parler :**
1. Clique sur **🎤 Parler** — ou maintiens la touche **Espace** enfoncée.
2. Dis ta phrase à voix haute.
3. Clique sur **Envoyer** (ou relâche **Espace**).

Un chronomètre s'affiche. L'enregistrement s'arrête tout seul après **30 secondes**.

**Pour écrire :** tape ta phrase dans le champ en bas, puis **Envoyer**.

**Pour réécouter** une réponse : clique sur **🔊 Réécouter** sous le message.
Pour couper la voix, décoche **Lire à voix haute**.

### 4. Comprendre les corrections

Quand tu fais une erreur, une petite bulle jaune apparaît :

> ✏️ Il manque « alt » : « Ich bin 13 Jahre **alt** ».

Trois choses à savoir :

- VirtualProf corrige **une seule erreur à la fois**, pour ne pas te décourager.
- Il **continue la conversation** malgré l'erreur : tu n'es jamais bloqué·e.
- Si ta réponse est très courte, il te donne une **astuce** pour en dire plus.

> **Conseil** : fais des phrases complètes. « Ja » compte comme une prise de parole,
> mais tu n'apprends rien. Vise au moins **5 prises de parole** par séance.

### 5. Si tu bloques : le bouton Indice

Tu ne sais pas quoi répondre ? Clique sur **💡 Indice**. VirtualProf t'explique ce que
la question demande et te donne un **début de phrase à compléter** — par exemple :

> 💡 Cette question te demande ton prénom en allemand. Commence par « Ich heiße… ».

- Il ne donne **jamais la réponse entière** : c'est à toi de finir la phrase.
- Tu peux en demander plusieurs, mais ils sont **comptés dans le bilan**.
  Si tu en demandes trois ou plus, ton enseignant·e verra que le niveau ou le thème
  était peut-être trop difficile.

### 6. Terminer et voir son bilan

![Bilan de séance](../docs/03-bilan.jpg)

Clique sur **Terminer la séance**. Tu vois alors :

| Chiffre | Ce que ça veut dire |
|---|---|
| **Prises de parole** | Combien de fois tu as répondu |
| **Corrections** | Combien d'erreurs ont été relevées |
| **Temps de réponse moyen** | La rapidité de VirtualProf (pas ta note !) |
| **Durée de la séance** | Le temps total |

En dessous : le **texte du bilan**, avec les points relevés, le nombre d'**indices
demandés** et une **piste de travail**.

Deux boutons : **Copier le bilan** et **Imprimer**.
Le bilan est aussi **envoyé à ton enseignant·e**.

Pour enchaîner : **Nouvelle séance**. Pour partir : **Se déconnecter** en haut à droite.

---

## Partie 2 — Pour l'enseignant·e

### 1. Le tableau de bord

Connecte-toi avec le compte **Enseignant·e de langues**. Tu arrives directement
sur les bilans de ta classe :

![Tableau de bord enseignant](../docs/05-tableau-de-bord.jpg)

Quatre indicateurs en haut :

| Indicateur | Lecture |
|---|---|
| **Séances** | Nombre de séances faites par la classe |
| **Élèves actifs** | Combien d'élèves différents ont pratiqué |
| **Prises de parole** | Total des prises de parole de la classe |
| **Erreurs relevées** | Total des erreurs corrigées |

### 2. Lire un bilan

Clique sur la ligne d'un élève pour la **déplier**. Tu obtiens :

- les chiffres de la séance (prises de parole, corrections, durée) ;
- le **résumé** de la séance (langue, niveau, thème) ;
- les **points relevés** — les erreurs précises, avec la correction ;
- le nombre d'**indices demandés** par l'élève ;
- une **piste de travail** à reprendre en classe ;
- le **déroulement complet de la séance** : les questions posées par VirtualProf, les
  réponses de l'élève, les corrections et les indices demandés, dans l'ordre.

> **Comment s'en servir** : repère les erreurs qui reviennent chez plusieurs élèves.
> C'est le signe d'un point de grammaire à retravailler avec toute la classe.
> Le déroulement te montre *comment* l'élève s'est exprimé, pas seulement ses chiffres :
> des réponses d'un mot ou trois indices sur la même question valent un coup d'œil.

> Les séances enregistrées avant cette version n'ont que le bilan : un message le signale
> à la place du déroulement.

### 3. Faire une séance d'essai

Le bouton **Essayer une séance** te permet de tester l'outil toi-même, comme un élève.
Ces séances d'essai **ne sont pas ajoutées** au tableau de bord.

### 4. Effacer les bilans

Le bouton **Effacer les bilans** supprime les bilans de ta classe **sur cet appareil**.
Une confirmation est demandée. ⚠️ C'est **définitif**.

> **Important** : dans ce prototype, les bilans sont gardés **uniquement dans le
> navigateur de l'appareil** (`localStorage`). Tu ne les verras pas depuis un autre
> ordinateur. Dans la version finale, ils seraient sur un serveur en Suisse.

---

## En cas de problème

### Pendant l'installation

| Problème | Que faire |
|---|---|
| **« python n'est pas reconnu… »** | La case « Add python.exe to PATH » n'a pas été cochée. Relancer l'installateur de Python, choisir *Modify* ou réinstaller en cochant la case. |
| **La fenêtre noire s'ouvre et se referme aussitôt** | Ouvrir l'invite de commandes, taper `cd ` puis glisser le dossier `05_Prototype` dedans, Entrée, puis `python server.py` : le message d'erreur reste affiché et devient lisible. |
| **L'installation des bibliothèques échoue** | Il faut internet au premier lancement. Derrière un pare-feu d'école, essayer depuis une autre connexion : une fois installées, elles le restent. |
| **« address already in use » ou page blanche** | Le port 8000 est déjà pris. Dans l'invite de commandes : `set PORT=8001` puis `python server.py`, et ouvrir `http://localhost:8001`. |
| **Le pare-feu Windows demande une autorisation** | Accepter pour les **réseaux privés**. Le serveur ne sort pas de l'ordinateur. |
| **Le navigateur affiche « site inaccessible »** | Le serveur n'est pas encore prêt ou la fenêtre noire a été fermée. La rouvrir avec `lancer.bat`, puis recharger la page. |

### Pendant une séance

| Problème | Que faire |
|---|---|
| **Le bouton Parler est grisé** | Le serveur tourne sans transcription (mode démo, ou service d'IA qui ne transcrit pas). Écris ta phrase à la place. |
| **VirtualProf met longtemps à répondre** | Aux heures de pointe, un service gratuit peut être saturé : le serveur réessaie deux fois avant de basculer sur les réponses préécrites. Patiente, la séance n'est pas bloquée. |
| **« Micro inaccessible »** | Autorise le micro dans le navigateur (icône 🔒 à gauche de l'adresse), puis recharge la page. |
| **« Je n'ai rien entendu »** | Parle plus fort et plus près du micro ; vérifie que le casque est bien branché. |
| **« Enregistrement trop court »** | Parle au moins 1 seconde avant d'envoyer. |
| **« L'IA ne répond pas : réponse préécrite »** | Normal : le **mode secours** a pris le relais, la séance continue. Préviens la personne responsable. |
| **Aucune voix ne se fait entendre** | Vérifie que **Lire à voix haute** est coché et que le son n'est pas coupé. La voix vient du serveur de l'école : si elle n'est pas installée, c'est celle du navigateur, qui peut être différente d'un poste à l'autre. |
| **On me redemande de me connecter** | La session de 2 heures a expiré. Reconnecte-toi. |
| **Le tableau de bord est vide** | Les bilans sont liés à l'appareil. Vérifie que tu es sur le même ordinateur, et que l'élève est bien de ta classe. |

---

## Protection des données

- Les conversations **ne sont pas enregistrées** sur le serveur.
- **Aucun nom d'élève** n'est envoyé à l'IA : elle ne sait pas qui lui parle.
- La transcription et l'IA tournent chez **Infomaniak, en Suisse**.
- La clé d'accès à l'IA **ne quitte jamais le serveur** de l'école.

> ⚠️ Le prototype sait aussi tourner avec un service d'IA gratuit étranger (**mode api**),
> utilisé pour les essais : là, les phrases de l'élève sortent de Suisse. Pour une classe,
> c'est Infomaniak.

---

## Limites de ce prototype

- La **connexion est simulée** : ce n'est pas une authentification réelle.
- Le **mode démo** ne comprend pas le sens des réponses : il déroule des questions
  préparées et ne reconnaît que quelques erreurs fréquentes.
- La reconnaissance vocale est **moins précise sur les voix d'enfants** — c'est le
  premier point à tester avec de vrais élèves.
- La **voix de lecture** vient du serveur de l'école (identique partout) ; si elle n'y est
  pas installée, c'est celle du navigateur, qui change d'un ordinateur à l'autre.
- Les bilans restent **dans le navigateur**, pas sur un serveur.

---

Documentation technique et installation : [`../05_Prototype/README.md`](../05_Prototype/README.md)

*Arasaka IT · Module 248 — Réponse à l'appel d'offres du DIP (exercice)*
