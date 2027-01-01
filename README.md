# Le Mystère du Louvre


## 1. Présentation générale

### Description
*Le Mystère du Louvre* est un jeu d'enquête policière qui se joue dans le terminal.
Une nuit de mars, quatre bijoux d'une valeur totale de 20 600 000 € disparaissent de la
Galerie d'Apollon. Le joueur incarne un détective qui doit, en six chapitres, inspecter la
scène, interroger les visiteurs et les employés, relever des indices, résoudre des mini-jeux,
puis désigner le coupable et son éventuel complice.

À chaque partie, le scénario est tiré au hasard parmi quatre types d'affaire : voleur unique,
voleur avec complice, mise en scène (un innocent est piégé) ou faux vol.

### Contributeurs
- Aloïs LI 
- Selena LAVAKUMAR

### Installation
1. Cloner le dépôt :
   ```
   git clone https://github.com/alolo26/louvre-lavakumar-li-sc7.git
   ```
2. Lancer le fichier `main.py` avec **Run 'main'** : le jeu démarre dans la console en bas de PyCharm.

### Utilisation
Lancer le jeu **depuis la racine du projet** :
```
python main.py
```
Exemple de début de partie :
```
Entrez votre nom, Détective : Warne
==============================================================
                  LE MYSTÈRE DU LOUVRE
            Enquête policière interactive
==============================================================
```
Pendant les interrogatoires (chapitre 3), taper un code (`V01` à `V07`, `E01` à `E05`),
`aide` pour revoir la liste, ou `suite` pour passer au chapitre suivant.

### Organisation des fichiers
| Fichier | Rôle |
|---|---|
| `main.py` | point d'entrée : saisie du nom, création du détective, lancement de l'enquête |
| `jeu.py` | déroulement des six chapitres, génération du scénario, verdict |
| `enquete.py` | recherche d'une personne et interrogatoires |
| `personnages.py` | chargement des visiteurs et des employés (`VISITEURS`, `EMPLOYES`, `CODES`) |
| `indices.py` | indices disponibles, cartes, calcul des scores de suspicion |
| `mini_jeux.py` | les quatre mini-jeux |
| `sauvegarde.py` | vérification, sauvegarde, reprise et effacement de la partie |
| `utils.py` | lecture et écriture des fichiers, journal, rapport, tri des scores |
| `data/` | fichiers de données fournis et fichiers générés par le programme |

Fichiers générés automatiquement : `verite_partie.json`, `journal_enquete.txt`,
`rapport_final.txt`, et `sauvegarde.json` (rempli en cours de partie).

### Fonctionnalités principales
- **Génération aléatoire de l'affaire** : type d'affaire, coupable, complice, visiteur piégé et
  scores de suspicion de départ (entre 5 et 30) tirés au hasard.
- **Gestion des suspects** : 7 visiteurs et 5 employés ; seuls les visiteurs interrogés sont
  ajoutés à la liste des suspects identifiés.
- **Interrogatoires** : témoignage choisi selon la culpabilité de la personne, avec une
  micro-attitude (calme ou nerveux) inversée 3 fois sur 10.
- **Découverte et analyse des indices** : 10 cartes d'indices, disponibles selon le type
  d'affaire ; chaque indice augmente (+15) ou diminue (−20) la suspicion, bornée entre 0 et 100.
- **Mini-jeux** : énigme logique (ch. 2), mots-clés (ch. 3), incohérence (ch. 4),
  reconstruction des horaires (ch. 5). Un échec fait perdre des points mais ne bloque jamais
  la progression.
- **Progression dans les six chapitres** : découverte, inspection, interrogatoires, analyse,
  chronologie, accusation.
- **Sauvegarde et reprise** : sauvegarde automatique à la fin de chaque chapitre ; au
  lancement, le joueur peut reprendre la partie en cours avec le même scénario.
- **Accusation finale** : désignation du coupable et du complice, verdict et rapport final.

## 2. Journal de bord

### Chronologie du projet
| Date de début | Étape | Décisions et difficultés |
|---|---|---|
| 01/12 | Création du dépôt GitHub, ajout des collaborateurs | |
| 01/12 | Étape 1 : `utils`, `personnages`, `sauvegarde`, `main`, chapitre 1 | |
| 08/12 | Étape 2 : `indices`, énigme logique, chapitre 2 | |
| 15/12 | Étape 3 : `enquete`, mots-clés, chapitre 3 — dépôt intermédiaire (20/12) | |
| 21/12 | Étape 4 : incohérence, chapitre 4 |  |
| 22/12 | Étape 4 : horaires, chapitre 5 | |
| 24/12 | Étape 4 : chapitre 6, `_conclure`, verdict |
| [jj/mm] | Tests finaux, README — dépôt final (02/01) |

### Répartition des tâches
| Membre | Modules et fonctionnalités |
|---|---|
| Aloïs LI| fait ensemble|
| Selena LAVAKUMAR | fait ensemble|

## 3. Contrôle, tests et validation

### Gestion des entrées et des erreurs
- **Nom du détective** : un nom vide (ou composé uniquement d'espaces) est refusé et redemandé.
- **Reprise de partie** : seules les réponses `oui` et `non` sont acceptées (majuscules et
  espaces ignorés).
- **Codes des personnes** : acceptés en minuscules ou en majuscules ; un code inconnu affiche
  un message d'erreur et invite à taper `aide`.
- **Mots-clés** : la réponse est comparée sans tenir compte des majuscules, des espaces ni des
  accents (« RÉSERVES » est accepté) ; une saisie vide n'est pas comptée comme une erreur.
- **Valeurs et intervalles** : les scores de suspicion restent entre 0 et 100 ; un indice
  n'est ajouté qu'une fois et seulement s'il existe pour le type d'affaire.
- **Sauvegarde** : un fichier de sauvegarde absent, vide, incomplet ou effacé est détecté
  avant toute lecture, ce qui évite un plantage au démarrage.

### Bugs connus

- RAS

### Stratégies de test
| Cas testé | Résultat attendu | Résultat obtenu |
|---|---|---|
| Nom vide au lancement | le nom est redemandé | ✅ |
| Énigme réussie après une erreur | +10 points, indice affiché après l'erreur | ✅ |
| Énigme ratée trois fois | −10 points, la partie continue | ✅ |
| Interroger deux fois la même personne | +5 points une seule fois | ✅ |
| Code inconnu au chapitre 3 | message d'erreur, nouvelle saisie | ✅ |
| Mots-clés « RÉSERVES » | réponse acceptée | ✅ |
| Affaire de type faux vol | I03, I04 et I05 ne sont jamais ajoutés | ✅ |
| Quitter puis relancer | reprise au bon chapitre, même scénario | ✅ |
| Incohérence : saisie « Z » | message d'erreur, aucune tentative perdue | ✅ |
| Incohérence ratée trois fois | −3 par erreur, bonne réponse affichée | ✅ |
| Horaires : « debcfa » collé ou en majuscules | saisie acceptée | ✅ |
| Horaires : lettre en double ou manquante | saisie refusée, aucune tentative perdue | ✅ |
| Horaires ratés trois fois | chronologie correcte affichée, I07 non ajouté | ✅ |
| Accusation : code inconnu ou employé désigné comme coupable | message d'erreur, nouvelle saisie | ✅ |
| Faux vol, accusation « aucun » | affaire résolue (+60), I10 ajouté au chapitre 6 | ✅ |
| Bon coupable, complice oublié | coupable trouvé, complice manquant (+30) | ✅ |
| Accusation du visiteur piégé (mise en scène) | erreur judiciaire (+10) | ✅ |
| Aucune accusation alors qu'un vol a eu lieu | affaire non résolue (+5) | ✅ |
| Fin de partie | rapport final écrit, sauvegarde effacée, nouvelle partie au lancement suivant | ✅ |

### Captures d'écran

**Chapitre 1 — Découverte du vol**
![Chapitre 1](captures d'écran/chapitre1.png)

**Chapitre 2 — Énigme logique**
![Chapitre 2](captures d'écran/chapitre2.png)

**Chapitre 3 — Interrogatoires et mots-clés**
![Chapitre 3](captures d'écran/chapitre3.png)

**Chapitre 4 — Analyse des indices et scores de suspicion**
![Chapitre 4](captures d'écran/chapitre4.png)

**Chapitre 5 — Reconstruction des horaires**
![Chapitre 5](captures d'écran/chapitre5.png)

**Chapitre 6 — Accusation et verdict (affaire résolue)**
![Chapitre 6](captures d'écran/chapitre6.png)

**Reprise d'une partie sauvegardée**
![Reprise](captures d'écran/reprise.png)

## A SUPPRIMER POUR LE RENDU FINAL 