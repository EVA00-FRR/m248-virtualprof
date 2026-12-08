# Pense-bête — ce qui reste à faire avant le rendu

Tout le reste est fait. Ces points-là demandent une information que seul le groupe a,
ou une action à faire le jour même. Ils sont classés du plus coûteux en points au moins grave.

---

## 1. Les noms sur la page de garde — *indispensable*

La page de garde affiche encore **« à compléter »** à deux endroits :

| Champ | Valeur actuelle |
|---|---|
| Groupe | `à compléter (noms des membres)` |
| Enseignant | `à compléter` |

**Où :** `06_Rendus/Rapport_VirtualProf.docx`, première page.
Ouvrir le fichier dans Word, remplacer les deux lignes, enregistrer, puis réenregistrer en PDF
(*Fichier → Exporter → Créer PDF/XPS*) pour que `Rapport_VirtualProf.pdf` soit à jour aussi.

> ⚠️ Cette modification se fait **dans le fichier Word**, pas dans le rapport en ligne.
> Si quelqu'un réexporte le rapport depuis Claude, les noms sont à remettre.

Vérifier aussi la **date** : elle indique le 1er décembre 2026.

---

## 2. Les prénoms dans la répartition du pitch — *indispensable*

Le critère demande un pitch **réparti équitablement entre les membres**. Le découpage est prêt,
il manque qui fait quoi.

**Où :** `08_Pitch/Pitch_VirtualProf_script.md`, section « Répartition entre les membres ».
Remplacer les `…` de la première colonne par les prénoms. Un découpage à deux et à quatre
est proposé juste en dessous si vous n'êtes pas trois.

---

## 3. La source chiffrée sur la baisse du niveau en langues — *recommandé*

Tout le projet part du constat que le niveau baisse, surtout à l'oral. Ce constat n'est
appuyé par aucun chiffre : c'est le point le plus facile à attaquer pour un jury.

Chercher un chiffre dans une de ces sources :

- PISA (OCDE) — compréhension de l'écrit, résultats suisses
- Rapport annuel du DIP ou du SRED (Service de la recherche en éducation, Genève)
- CDIP / IRDP — épreuves romandes de langues

Il suffit d'**une** phrase avec un chiffre et sa source.

**À mettre à deux endroits :**
- rapport, section « Définition du problème » (une note le signale déjà)
- notes de la diapo 2 du pitch (`08_Pitch/Pitch_VirtualProf_script.md`, § 2. Le problème)

---

## 4. Vérifier la concurrence — *rapide*

Le tableau « Concurrence » cite Duolingo Max, le mode vocal de ChatGPT et Babbel/Speak.
Les offres bougent vite. Jeter un œil aux pages officielles et corriger si besoin —
une offre périmée citée devant un jury, ça se voit.

**Où :** rapport, section « Concurrence » (une note le signale déjà).

---

## 5. Partager les documents en ligne — *avant la présentation*

Le rapport et les diapos en ligne sont **privés** : personne d'autre que leur auteur
ne peut les ouvrir.

- Rapport : https://claude.ai/artifact/BGuPLHAXKhtK4T7LaHLf3n
- Diapos : https://claude.ai/artifact/3Hvj5LjaxFDb2MwfNdb2m5

Les ouvrir et utiliser le menu **Partager**. Pas obligatoire si vous rendez le Word et
présentez le `.pptx`, mais pratique pour travailler à plusieurs.

---

## 6. Répéter le pitch en conditions réelles — *le jour J se prépare avant*

- Chronométrer : la cible est **10 à 12 minutes**, démonstration comprise.
- Faire tourner la démo **sur la machine qui présentera**, pas sur une autre.
- Lancer le serveur **avant** de commencer à parler (`05_Prototype/lancer.bat`,
  puis http://localhost:8000), écran déjà partagé.
- Le mode démo fonctionne **sans clé API et sans internet** : c'est ce mode qu'il faut
  utiliser pour la présentation, il ne peut pas tomber en panne devant le jury.
- **Installer la voix sur la machine qui présentera.** Les modèles Piper ne sont pas dans
  le dépôt (250 Mo). Sans eux, la démo utilise la voix du navigateur, beaucoup moins jolie :

  ```
  cd 05_Prototype
  python -m pip install -r requirements-voix.txt
  python telecharger_voix.py
  ```

  Puis faire parler VirtualProf une fois avant le pitch : le premier chargement prend
  2 secondes, les suivants sont instantanés.

Les 5 étapes exactes de la manipulation sont écrites dans le script du pitch, diapo 4.

---

## 7. Tester avec une vraie clé Infomaniak — *optionnel*

Le prototype n'a jamais parlé à la vraie API : il a été vérifié contre un faux serveur
qui imite Infomaniak. Le rapport le dit honnêtement, donc ce n'est pas une faute.

Si vous voulez le faire : copier `05_Prototype/.env.example` en `05_Prototype/.env`,
y mettre la clé, relancer. Infomaniak offre un million de crédits au départ.

Attention : le micro ne marche que sur `localhost` ou en HTTPS (sécurité du navigateur).

---

## 8. Calculer le coût d'une séance — *optionnel*

Le rapport laisse une question ouverte : combien coûte une séance de 45 minutes pour
une classe de 20 élèves. Ça se mesure avec le prototype en mode réel et les tarifs
Infomaniak du moment. Un chiffre ici impressionnerait, mais son absence est assumée
dans le texte.
