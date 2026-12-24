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

| `expected`                | Ce que fait le joueur                                                                            |
| ------------------------- | ------------------------------------------------------------------------------------------------ |
| `swipeLeft`, `swipeRight` | non / oui                                                                                        |
| `tap`                     | OK                                                                                               |
| `doubleTap`               | deux taps rapprochés, pour liker. Un tap seul ne compte ni en bien ni en mal                     |
| `longPress`               | refuser un appel, écouter un vocal                                                               |
| `swipeDown`               | ranger le téléphone                                                                              |
| `code`                    | recopier 4 chiffres sur le pavé qui apparaît. Le code est tiré au hasard, il n'y a rien à écrire |

Puis ajouter son `id` dans la liste `notifications` de chaque ville concernée (`cities/*.json`).

**Une photo** (`image`) est une clé de `PHOTO_MANIFEST`, dans `src/render/assetManifest.ts` : un
modèle 3D de la rue, l'endroit d'où un ami le photographie, et deux couleurs de fond. Les photos
actuelles : `photo.coffee`, `photo.dog`, `photo.granny`.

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

| Champ      | Valeurs                                                                                                             | Rôle                                                                       |
| ---------- | ------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------- |
| `kind`     | `hazard` ou `pickup`                                                                                                | à éviter ou à ramasser                                                     |
| `response` | `dodge` (changer de couloir), `duck` (se baisser), `jump` (sauter, ou contourner si largeur < 3), `collect` (bonus) |                                                                            |
| `width`    | 1 ou 2 pour `dodge`, 3 pour `duck`, 1 à 3 pour `jump`                                                               | couloirs occupés                                                           |
| `speed`    | u/s, 0 = immobile                                                                                                   | vitesse propre vers le joueur                                              |
| `assetKey` | clé                                                                                                                 | doit exister dans `src/render/assetManifest.ts` (placeholder ou modèle 3D) |
| `warning`  | texte (optionnel)                                                                                                   | alerte affichée quand on a le téléphone levé                               |
| `damage`   | entier (défaut 1)                                                                                                   | vies perdues                                                               |
| `effect`   | `{ "heal": 1, "stress": -5, "score": 50 }`                                                                          | effet d'un bonus                                                           |

Ajouter l'entrée correspondante dans `src/render/assetManifest.ts` (une ligne : couleur, largeur,
hauteur), puis utiliser l'obstacle dans un pattern. Il apparaît comme une boîte de couleur avec son
nom, et s'envole en tournoyant si on le percute. Pour lui donner un vrai modèle :
[assets/source/blender](../assets/source/blender/README.md).

## Un pattern (séquence d'obstacles)

Dans une ville, `patterns` :

```json
{
  "id": "slalom",
  "minDifficulty": 0.3,
  "weight": 1,
  "spawns": [
    { "obstacle": "lamppost", "lane": 0, "dz": 0 },
    { "obstacle": "trash-bin", "lane": 2, "dz": 12 },
    { "obstacle": "lamppost", "lane": "random", "dz": 24 }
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

## Une ville

Copier `cities/geneva.json`, changer `id`, `name`, couleurs, courbe et patterns, puis
l'ajouter dans `RAW_CONTENT` en bas de `src/content/loadContent.ts` (deux lignes). La rue prend ses
couleurs, avec des blocs gris en guise d'immeubles tant que la ville n'a pas de décor dans
`src/render/street3d/streetSets.ts`. Elle joue l'air de Genève tant qu'elle n'a pas le sien dans
`src/music/tunes.ts`.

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
