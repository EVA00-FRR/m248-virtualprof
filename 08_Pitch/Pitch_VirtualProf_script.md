# Pitch VirtualProf — script oral

Arasaka IT · Module 248 · Réponse à l'appel d'offres du DIP (Genève)

**Fichier PowerPoint :** `Pitch_VirtualProf.pptx` (dans ce dossier) — prêt à présenter, avec les notes du présentateur sur chaque diapo.
**Diapositives (en ligne) :** https://claude.ai/artifact/3Hvj5LjaxFDb2MwfNdb2m5
Le deck en ligne est privé : pour que le groupe ou le jury puisse l'ouvrir, le partager depuis le menu **Partager**.

> Note : le .pptx utilise des polices standard (Cambria/Calibri) pour s'ouvrir correctement sur n'importe quel PC. Le deck en ligne, lui, utilise Domine/Nunito Sans. Le contenu est identique.

## Réexporter les diapos depuis le deck en ligne (optionnel)

Pour régénérer un PDF ou un .pptx depuis le deck en ligne : l'ouvrir (lien ci-dessus), puis **Partager → Exporter → PDF** (ou **PowerPoint**), et enregistrer dans ce dossier.

## Déroulé et durée

9 diapositives. Compter environ **1 à 1 min 30 par diapo** (hors démo) → environ **10 à 12 minutes** avec la démonstration.

## Répartition entre les membres

L'évaluation demande que le pitch soit **réparti équitablement**. Le groupe est à deux,
Alvin et Eva, d'où ce découpage — le temps de parole est presque identique des deux côtés.

| Qui | Diapos | Contenu | Durée visée |
|---|---|---|---|
| **Alvin** | 1, 2, 3, 4 | Présentation du groupe, le problème, la solution, comment ça marche **et la démonstration en direct** | ≈ 6 min |
| **Eva** | 5, 6, 7, 8, 9 | Le choix, les données, les technologies, la suite, la demande | ≈ 5 min |

Les deux rôles s'échangent sans rien réécrire : si c'est Eva qui préfère faire la
démonstration, il suffit d'inverser les deux lignes.

Si quelqu'un se joint au groupe, couper la première ligne (diapos 1–3, puis 4 avec la démo)
ou la seconde (diapos 5–6, puis 7–9).

Celui ou celle qui fait la démonstration la lance **avant** de commencer à parler : le serveur doit déjà tourner et l'écran être partagé.

---

## Script, diapo par diapo

### 1. VirtualProf (couverture)
Bonjour. Nous sommes Arasaka IT et nous vous présentons VirtualProf, notre réponse à votre appel d'offres pour une solution web avec de l'IA destinée à l'école obligatoire. En une phrase : VirtualProf permet à chaque élève de pratiquer une langue à l'oral, à son niveau, avec des données traitées en Suisse.

### 2. Le problème
Le constat de départ, c'est la baisse du niveau en langues, surtout à l'oral. Faisons le calcul : 45 minutes divisées par 25 élèves, c'est moins de 2 minutes par élève, et seulement si l'enseignant ne parle jamais.
> À compléter : ajouter ici une source chiffrée sur la baisse du niveau en langues, si le groupe en trouve une.

### 3. La solution
VirtualProf fait trois choses. Il fait parler l'élève, à voix haute, dans la langue qu'il apprend. Il s'adapte à son niveau et corrige une erreur à la fois, sans le décourager. Et il donne à l'enseignant un bilan de la séance : l'enseignant reste au centre, VirtualProf l'aide.

### 4. Comment ça marche + DÉMONSTRATION
Voici le parcours d'une phrase. L'élève parle, Whisper transcrit, le modèle de langage répond à son niveau avec une correction, puis la réponse est lue à voix haute par une voix qui tourne sur notre serveur — donc la même prononciation pour tous les élèves, quel que soit leur poste. Si l'IA ne répond pas, la séance continue avec des réponses préparées : le cours n'est jamais bloqué. Passons à la démonstration.

**Manipulation (démo live) :**
1. Lancer `lancer.bat`, ouvrir http://localhost:8000.
2. Sur l'écran d'identification (aux couleurs VirtualProf), taper n'importe quel identifiant et mot de passe — ou cliquer « Ou choisir un compte de démonstration » puis « Élève A ».
3. Choisir un thème, écrire 3 ou 4 phrases dont une avec une erreur (par ex. « Ich bin 13 Jahre »). Montrer la correction.
4. Cliquer **💡 Indice** sur une question : montrer qu'il donne un début de phrase, jamais la réponse.
5. Terminer la séance, montrer le bilan.
6. Se déconnecter, se connecter en « Enseignant·e », montrer le bilan reçu dans le tableau de bord, puis **déplier la séance** pour montrer tout l'échange : les questions, les réponses de l'élève et les corrections.

### 5. Pourquoi VirtualProf (le choix)
Pour choisir, nous avons comparé nos quatre idées sur une matrice bénéfice/coût. LinguaFit et ExoGen sont peu coûteuses, mais elles travaillent peu l'oral. Le jeu LinguaQuest coûte cher pour un bénéfice moyen. VirtualProf a le plus grand bénéfice : il coûte plus cher, donc nous le planifions par étapes.

### 6. Protection des données
Nos utilisateurs sont des enfants : la protection des données n'est pas une option. Tout est hébergé en Suisse, chez Infomaniak à Genève. Notre serveur n'enregistre ni l'audio ni les conversations, aucun nom d'élève n'est envoyé à l'IA, et la clé d'accès ne quitte jamais le serveur. C'est conforme à l'esprit de la nouvelle loi sur la protection des données.

### 7. Technologies
Nous avons évalué chaque technologie sur quatre critères : fiabilité, actualité, pertinence et capacité de notre équipe à la maîtriser. Tout passe par Infomaniak en Suisse. Un point de vigilance : la reconnaissance vocale est moins précise sur les voix d'enfants, c'est pourquoi nous voulons la tester avec de vrais élèves en priorité.

### 8. La suite
Nous proposons d'avancer par étapes. D'abord un test réel pour mesurer la précision sur des voix d'enfants, le délai de réponse et le coût d'une séance. Ensuite un projet pilote dans deux classes : c'est notre MVP. Puis les outils pour les enseignants : connexion avec le vrai compte scolaire et tableau de bord sur un serveur en Suisse. Et enfin un déploiement progressif dans le canton.

### 9. Notre demande
Notre demande est simple : tester VirtualProf dans deux classes genevoises, pour mesurer son effet réel sur l'oral des élèves. Merci pour votre attention, nous sommes prêts à répondre à vos questions.

---

## Reste à faire
- Ajouter la source chiffrée sur la baisse du niveau en langues (diapo 2).
- Exporter le deck en PDF ou PowerPoint dans ce dossier (voir plus haut).
