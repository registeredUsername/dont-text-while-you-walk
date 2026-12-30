# Ajouter du contenu sans coder

Tout le contenu est dans `src/content/data/`. Après une modification :

```bash
npm test      # vérifie que le contenu est valide (champs, références, patterns possibles)
npm run dev   # pour jouer avec
```

Si un JSON est invalide, le jeu affiche aussi l'erreur à l'écran au démarrage, avec le chemin
du champ fautif.

## Une notification

Dans `notifications.json`, ajouter un objet :

```json
{
  "id": "neighbour-party",
  "category": "social",
  "sender": "Le voisin",
  "texts": ["Petite fête ce soir, tu passes ?", "On a mis la musique, désolé d'avance"],
  "expected": "swipeRight",
  "hint": "→ j'arrive",
  "ttl": 7,
  "points": 20,
  "difficulty": 2
}
```

| Champ                             | Valeurs                                                | Rôle                                                            |
| --------------------------------- | ------------------------------------------------------ | --------------------------------------------------------------- |
| `id`                              | minuscules, chiffres, tirets                           | identifiant unique                                              |
| `category`                        | `family`, `work`, `spam`, `dating`, `social`, `system` | couleur et son de la notif                                      |
| `sender`                          | texte                                                  | expéditeur affiché                                              |
| `texts`                           | liste de textes                                        | une variante tirée au hasard                                    |
| `image`                           | clé de photo (optionnel)                               | photo affichée sur la carte, voir plus bas                      |
| `expected`                        | une des réponses ci-dessous                            | la bonne réponse                                                |
| `hint`                            | texte (optionnel)                                      | aide affichée sur la carte                                      |
| `ttl`                             | secondes                                               | durée de vie en début de partie (raccourcie avec la difficulté) |
| `points`                          | entier                                                 | points d'une bonne réponse (avant combo)                        |
| `difficulty`                      | 1, 2 ou 3                                              | à partir de quand elle peut apparaître                          |
| `stressOnExpire`, `stressOnWrong` | nombre (défaut 1)                                      | stress si ignorée / mauvaise réponse                            |
| `calms`                           | `true` (optionnel)                                     | bien traitée, elle remet le stress à zéro                       |
| `followUps`                       | liste (optionnel)                                      | les suites, voir plus bas                                       |
| `tag`, `trigger`                  | famille (optionnel)                                    | un message qui réagit à une habitude, voir plus bas             |

| `expected`                | Ce que fait le joueur                                                                            |
| ------------------------- | ------------------------------------------------------------------------------------------------ |
| `swipeLeft`, `swipeRight` | non / oui                                                                                        |
| `tap`                     | OK                                                                                               |
| `doubleTap`               | deux taps rapprochés, pour liker. Un tap seul ne compte ni en bien ni en mal                     |
| `longPress`               | refuser un appel, écouter un vocal                                                               |
| `swipeDown`               | ranger le téléphone                                                                              |
| `code`                    | recopier 4 chiffres sur le pavé qui apparaît. Le code est tiré au hasard, il n'y a rien à écrire |

Puis ajouter son `id` dans la liste `notifications` de chaque ville concernée (`cities/*.json`).

Un **code** n'arrive pas au hasard comme les autres : le jeu vide la rue devant lui, et sa durée ne
raccourcit pas avec la difficulté. Garder un `ttl` de 7 ou 8 secondes, la rue reste vide environ six
(`lull`, dans `src/config/gameConfig.ts`).

**Une photo** (`image`) est une clé de `PHOTO_MANIFEST`, dans `src/render/assetManifest.ts` : un
modèle 3D de la rue, l'endroit d'où un ami le photographie, et deux couleurs de fond.

**Une suite** (`followUps`) est un autre message, envoyé selon la réponse du joueur :

```json
"followUps": [
  { "on": "right", "send": "mom-dessert", "after": 7 },
  { "on": "missed", "send": "mom-missed", "after": 4 }
]
```

`on` vaut `right` (bien traité), `wrong` (mauvaise réponse) ou `missed` (ignoré), `after` est le délai en
secondes. Une suite peut avoir des suites, mais ne tourne jamais en rond. Elle ne figure dans la liste
d'aucune ville : elle n'arrive qu'en réponse.

**Un message qui réagit à une habitude** : donner un même `tag` à plusieurs messages (`evening`, `spam`,
`like`), puis écrire `"trigger": { "tag": "evening", "count": 3 }` sur celui qui doit arriver une fois
trois d'entre eux bien traités. Exemple : trois dîners acceptés le même soir, et l'agenda proteste.

**Règle d'or** : le joueur doit pouvoir deviner la bonne réponse en une seconde, à partir de
l'expéditeur et du texte.

## Un obstacle

Dans `obstacles.json` :

```json
{
  "id": "dog-walker",
  "label": "Promeneur de chiens",
  "kind": "hazard",
  "response": "dodge",
  "width": 2,
  "speed": 1.5,
  "assetKey": "obstacle.dog-walker",
  "warning": "Wouf wouf !"
}
```

| Champ      | Valeurs                                                                                                                                | Rôle                                                                       |
| ---------- | -------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------- |
| `kind`     | `hazard`, `pickup` ou `passage`                                                                                                        | à éviter, à ramasser, ou l'entrée d'un passage secret                      |
| `response` | `dodge` (changer de couloir), `duck` (se baisser), `jump` (sauter, ou contourner si largeur < 3), `collect` (bonus), `enter` (passage) |                                                                            |
| `width`    | 1 ou 2 pour `dodge`, 3 pour `duck`, 1 à 3 pour `jump`                                                                                  | couloirs occupés                                                           |
| `speed`    | u/s, 0 = immobile                                                                                                                      | vitesse propre vers le joueur                                              |
| `assetKey` | clé                                                                                                                                    | doit exister dans `src/render/assetManifest.ts` (placeholder ou modèle 3D) |
| `warning`  | texte (optionnel)                                                                                                                      | alerte affichée quand on a le téléphone levé                               |
| `damage`   | entier (défaut 1)                                                                                                                      | vies perdues                                                               |
| `effect`   | `{ "heal": 1, "stress": -5, "score": 50, "boost": "scooter" }`                                                                         | effet d'un bonus. Les cadeaux ont aussi `life` et `souvenir`               |
| `high`     | `true` (optionnel)                                                                                                                     | bonus en l'air : il faut sauter pour l'attraper                            |
| `moves`    | `crosses`, `bounces`, `behind` (optionnel, avec `dodge`)                                                                               | il ne vient pas tout droit, voir plus bas                                  |
| `splash`   | `water`, `color` (optionnel)                                                                                                           | passer à côté salit l'écran du téléphone, il faut l'essuyer                |
| `length`   | u (optionnel)                                                                                                                          | ce qui s'étend dans le sens de la marche : il reste là jusqu'à sa fin      |
| `silent`   | `true` (optionnel, avec `behind`)                                                                                                      | son klaxon ne s'entend pas, seules les flèches préviennent                 |
| `granny`   | `true` (optionnel)                                                                                                                     | bousculée, elle s'ajoute aux grand-mères du bilan                          |

Ajouter l'entrée correspondante dans `src/render/assetManifest.ts` (une ligne : couleur, largeur,
hauteur), puis utiliser l'obstacle dans un pattern. Il apparaît comme une boîte de couleur avec son
nom, et s'envole en tournoyant si on le percute. Pour lui donner un vrai modèle :
[assets/source/blender](../assets/source/blender/README.md).

**Une trajectoire** (`moves`), pour surprendre :

- `crosses` : il attend au bord du trottoir, puis traverse. Le couloir du pattern est celui où il croise
  le joueur.
- `bounces` : un ballon. Une fois sur deux il arrive au sol, une fois sur deux à hauteur de tête.
- `behind` : il arrive dans le dos du joueur, après un coup de klaxon. `speed` est la vitesse à laquelle
  il le rattrape, compter 20 à 26. Une fois devant, il lui faut une trentaine d'unités de rue libre pour
  regagner la chaussée : dans un pattern, ne rien mettre juste après lui.

**Un trou** : `jump` avec un `length`. Il faut être en l'air jusqu'au bout. Un saut dure 0,7 s, soit 7 à
14 u selon la vitesse : ailleurs que sur la Lune, rester sous 4 u. Le modèle doit avoir cette longueur
(1 u = 0,35 m).

## Un pattern (séquence d'obstacles)

Dans une ville, `patterns` :

```json
{
  "id": "slalom",
  "minDifficulty": 0.3,
  "weight": 1,
  "spawns": [
    { "obstacle": "jackhammer", "lane": 0, "dz": 0 },
    { "obstacle": "trash-bin", "lane": 2, "dz": 12 },
    { "obstacle": "menu-board", "lane": "random", "dz": 24 }
  ]
}
```

- `lane` : 0 (gauche), 1 (milieu), 2 (droite) ou `"random"`.
- `dz` : décalage en profondeur dans le pattern (12 u ≈ 1 s au début).
- `minDifficulty` : 0 = dès le début, 1 = fin de courbe. `weight` : fréquence relative.
- Les tests refusent un pattern qui bouche les 3 couloirs en même temps, ou qui demande de se
  baisser et de sauter au même moment.
- Hauteurs dans `assetManifest.ts` (en mètres, 1 couloir ≈ 1 m, yeux à 1,6) : un obstacle
  « duck » doit être à hauteur de tête (`elevation` ≈ 1,4), un « jump » au ras du sol.

## Un niveau

Dans une ville, `levels`, dans l'ordre où on les joue :

```json
{
  "id": "paris-2",
  "title": "Le rendez-vous",
  "brief": "Sacha t'attend en terrasse. Ton match t'écrit.",
  "length": 1650,
  "from": 0.12,
  "to": 0.5,
  "light": "dusk",
  "clock": "19:58",
  "arrival": "cafe",
  "replies": 0.8
}
```

| Champ            | Valeurs                        | Rôle                                                   |
| ---------------- | ------------------------------ | ------------------------------------------------------ |
| `title`, `brief` | 18 et 60 caractères au plus    | l'annonce au départ et la fiche du niveau              |
| `length`         | u                              | compter 10 à 20 u par seconde : 1200 u ≈ 1 min 20      |
| `from`, `to`     | 0 à 1                          | portion de la courbe de difficulté de la ville         |
| `light`          | `day`, `rain`, `dusk`, `night` | l'heure et le temps qu'il fait                         |
| `clock`          | `"19:58"`                      | l'heure affichée au départ                             |
| `arrival`        | clé de `ARRIVALS`              | le portique de l'arrivée                               |
| `replies`        | 0 à 1                          | part des messages à traiter pour l'étoile du téléphone |
| `battery`        | `[3, 1]` (optionnel)           | batterie affichée au départ et à l'arrivée (%)         |
| `finale`         | optionnel                      | le grand final, voir plus bas                          |

`npm test` fait jouer chaque niveau à deux joueurs automatiques, un bon et un moyen, et refuse un niveau
où ils arrivent trop rarement.

**Un grand final** remplace les patterns de la ville sur la fin du trajet :

```json
"finale": { "name": "La manif", "text": "Ils arrivent en face.", "from": 0.7, "patterns": [] }
```

`from` est la part du trajet où il commence. Ses `patterns` s'écrivent comme ceux de la ville.

**Régler la difficulté** : `to` est le bouton principal. `tests/difficulty.test.ts` vérifie que les
derniers niveaux se corsent un peu de ville en ville, et que chaque ville commence plus doucement que la
fin de la précédente.

## Un passage secret

Un par ville, dans `passage` :

| Champ                         | Rôle                                                                                                                                                        |
| ----------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `door`                        | l'entrée qu'on voit dans la rue : un obstacle de `kind` `passage`. S'il est long, lui donner son `length`                                                   |
| `enter`                       | le geste : `bounce`, `edge`, `duck`, `scan`, `dance`, `header`, `follow` ou `land`, décrits dans [ARCHITECTURE.md](ARCHITECTURE.md). Chaque ville a le sien |
| `name`, `text`, `hint`        | le nom du lieu, sa légende dans l'album, et l'indice avant de l'avoir trouvé                                                                                |
| `world`                       | le décor : une clé de `WORLDS` dans `streetSets.ts`                                                                                                         |
| `item`, `highItem`, `bigItem` | ce qu'on y ramasse, au sol et en l'air, et le gros lot, qui compte triple (`effect.worth`)                                                                  |
| `souvenir`, `souvenirText`    | un des trois cadeaux du bout : ce qu'on rapporte dans l'album, et ce qu'on en dit                                                                           |
| `seconds`                     | durée de la visite, une quinzaine de secondes                                                                                                               |

Le jeu choisit où le cacher, vide la rue autour et fait baisser le réseau à l'approche.

**Les parcours** sont communs à tous les mondes. `figures.json` est une liste de figures, dessinées en
texte : une ligne par pas, un caractère par couloir.

```json
{ "id": "fork", "rows": [".o.", "o.o", "o..", "o..", "o.*"] }
```

`o` est un objet, `^` un objet en l'air, `*` le gros lot, `.` rien, et `???` un objet quelque part sur la
ligne. À chaque visite, le jeu en tire cinq ou six au hasard et en retourne certaines. Il calcule ce
que le meilleur des joueurs ramasserait, et en demande 60 % pour ouvrir les cadeaux.

**Les cadeaux** : un cœur (il peut dépasser le maximum), un boost pour la suite du trajet, et le souvenir
de la ville, ou des points quand on l'a déjà.

## Une ville

Copier `cities/geneva.json`, changer `id`, `name`, couleurs, courbe, patterns et niveaux, puis l'ajouter
dans `RAW_CONTENT` en bas de `src/content/loadContent.ts` (deux lignes, l'ordre est celui du jeu : finir
une ville ouvre la suivante). Elle est déjà jouable, avec des blocs gris en guise d'immeubles et l'air de
Genève. Pour la finir :

1. **Une nouveauté**, dans `novelty` : ce que la ville apprend au joueur, en un titre et une phrase. Elle
   est annoncée tant que le premier niveau n'est pas fini.
2. **Une quinzaine de messages** à elle, et une douzaine d'obstacles.
3. **Des modèles** : façades, mobilier, véhicules, horizon, obstacles, arrivées. Un module Blender pour la
   rue, un pour les gens. Voir [assets/source/blender](../assets/source/blender/README.md).
4. **Un décor** : un fichier dans `src/render/street3d/streets`, et sa ligne dans `streetSets.ts`.
5. **Les obstacles** dans `assetManifest.ts`, leurs chutes dans `street3d/fallList.ts`, et trois arrivées
   dans `ARRIVALS`.
6. **Un air** : un fichier dans `src/music/scores`, et sa ligne dans `tunes.ts`.
7. **Un passage secret** et son monde (`WORLDS`, `WORLD_AMBIENCES`), **un grand final**.
8. **Sa vue** pour le menu, celle du monde secret, ses photos et son souvenir : `npm run dev`, ouvrir
   http://localhost:5173/tools/pictures.html, toucher les noms des fichiers et les ranger dans
   `public/assets`.

Les autres villes sont déjà passées par là : `rio.ts`, `rio.py` et `cariocas.py` font un bon point de
départ. Une nouvelle ville se place avant la Lune, qui reste la dernière : la fin du jeu s'y passe.

Ce qu'on raconte d'une ville vient de sa vie quotidienne et du téléphone, pas de ses clichés. La faire
relire par quelqu'un qui y a vécu.

**La mousson** (`"monsoon": { "every": [9, 15] }`) mouille l'écran toutes les 9 à 15 secondes, dans les
niveaux où il pleut (`light` : `rain`).

**La pesanteur** (`"gravity": { "jumpSeconds": 1.5, "jumpHeight": 1.9 }`) change la durée et la hauteur
des sauts. Un rond au sol montre alors où l'on va retomber, et le jeu espace ce qu'on ne pourrait pas
enchaîner.

## Le tutoriel

`tutorial.json` est la liste des étapes, jouées dans l'ordre :

```json
{
  "id": "duck",
  "caption": "Baisse-toi !",
  "goal": "avoid",
  "gestures": ["swipeDown"],
  "obstacle": "glass-pane"
}
```

| Champ          | Valeurs                             | Rôle                                                                        |
| -------------- | ----------------------------------- | --------------------------------------------------------------------------- |
| `caption`      | trois ou quatre mots                | ce qu'il faut faire. Le geste, lui, est montré par un doigt animé           |
| `goal`         | `avoid`, `raise`, `answer`, `lower` | éviter l'obstacle, lever le téléphone, répondre, baisser le téléphone       |
| `gestures`     | liste de gestes                     | les seuls gestes acceptés pendant l'étape, dans l'ordre où ils sont montrés |
| `obstacle`     | `id` d'un obstacle (optionnel)      | arrive face au joueur au début de l'étape                                   |
| `notification` | `id` d'une notification (optionnel) | arrive au début de l'étape                                                  |

Sans `obstacle` ni `notification`, l'étape continue avec ce que la précédente a laissé. `npm test`
refuse une étape impossible à réussir avec ses gestes. Une notification réservée au tutoriel n'est
dans la liste d'aucune ville (`tutorial-mom`).
