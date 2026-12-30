# Modèles 3D

Tous les modèles du jeu sont générés par ces scripts, puis exportés dans `public/assets/models`. Les
`.glb` sont versionnés : **pas besoin de Blender pour jouer ou coder**, seulement pour changer un
modèle.

| Fichier                                           | Contenu                                                         |
| ------------------------------------------------- | --------------------------------------------------------------- |
| `build.py`                                        | lance la génération                                             |
| `obstacles.py`                                    | obstacles communs, obstacles de Genève et de New York, bonus    |
| `parisians.py`                                    | obstacles de Paris, et la manif de son grand final              |
| `tokyoites.py`                                    | obstacles de Tokyo, et son matsuri                              |
| `mumbaikars.py`                                   | obstacles de Mumbai, et Holi                                    |
| `cariocas.py`                                     | obstacles de Rio, et le carnaval                                |
| `cairenes.py`                                     | obstacles du Caire, et la noce                                  |
| `lunarians.py`                                    | obstacles de la Lune, et le rappel de tous les autres           |
| `finals.py`                                       | grands finals de Genève et de New York                          |
| `boosts.py`                                       | boosts à ramasser, guidon de la trottinette                     |
| `passages.py`                                     | passages secrets de New York et de Paris, flaque de Genève      |
| `lake.py`, `cheese.py`                            | mondes secrets de Genève et de la Lune                          |
| `pixels.py`, `studio.py`, `stadium.py`, `tomb.py` | ceux de Tokyo, Mumbai, Rio et du Caire                          |
| `treasures.py`                                    | au bout des passages : cadeaux, gros lots et souvenirs          |
| `arrivals.py`                                     | arrivées des trois premières villes, et ce que toutes partagent |
| `hands.py`                                        | mains du joueur, téléphone perdu                                |
| `street.py`                                       | ce que les villes partagent : trottoir, vitrines, lettres...    |
| `geneva.py`                                       | Genève : façades, lampadaire, tram, horizon                     |
| `newyork.py`                                      | New York : façades, taxis, food truck, métro, horizon           |
| `paris.py`                                        | Paris : immeubles, colonne Morris, kiosque, horizon             |
| `tokyo.py`, `mumbai.py`, `rio.py`, `cairo.py`     | les autres villes : rue, véhicules, horizon, arrivées           |
| `moon.py`                                         | la Lune : rue, véhicules, ciel, arrivées                        |
| `ending.py`                                       | la fin : la plaine, les étoiles et la Terre                     |
| `palette.py`                                      | couleurs communes                                               |
| `toykit.py`                                       | formes de base (boîte, cylindre, boule...) et export en `.glb`  |

## Installer (une fois)

Il faut [Python 3.13](https://www.python.org/downloads/), cette version précisément, et environ 1,5 Go
libre. Les commandes se lancent depuis la racine du repo. L'environnement est créé à côté du repo,
pour que Vite ne le surveille pas.

Windows (cmd) :

```bat
py -3.13 -m venv ..\venv-blender
..\venv-blender\Scripts\pip install -r assets\source\blender\requirements.txt
```

Mac (puce Apple) ou Linux :

```bash
python3.13 -m venv ../venv-blender
../venv-blender/bin/pip install -r assets/source/blender/requirements.txt
```

## Générer

Windows (cmd) :

```bat
..\venv-blender\Scripts\python assets\source\blender\build.py
```

Mac ou Linux :

```bash
../venv-blender/bin/python assets/source/blender/build.py
```

Tout prend quelques secondes. Pour n'en refaire que certains, ajouter une partie de leur nom :
`build.py granny tram`. Les messages « Draco » et « MeshOptimizer is not available » sont sans effet.

Voir le résultat : `npm run dev`, ouvrir http://localhost:5173/?city=geneva&god=1, puis dans la
console du navigateur (F12) :

```js
window.__game.scene.getScene('Game').sim.spawnObstacle('granny', 1, 30); // id, couloir, distance
```

## Règles

- **Repère** : 1 unité = 1 mètre = 1 couloir. X = largeur, Z = hauteur, -Y = vers le joueur. La vue de
  face de Blender est donc ce que voit le joueur.
- **Origine** : au sol, au milieu, et à l'avant du modèle. Le jeu place cet avant là où la simulation
  calcule le choc, le modèle s'étend derrière (`y > 0`).
- **Une couleur par face**, ni texture ni matériau. Les obstacles sont vifs, le décor est pastel.
- **Noms de pièces** reconnus par le jeu : `leg_l`, `leg_r`, `arm_l`, `arm_r` (animées à la marche),
  `glass` (translucide), `puff-*` (bouffées qui montent), `flame` (vacille et éclaire la nuit), `fine`
  (détails dessinés seulement de près), `beacon` (dans un horizon : ne s'allume que le soir), `hop` (un
  ballon qui rebondit sur place), `crowd` (dans un monde secret : des gens qui dansent),
  `drill` (un marteau-piqueur qui vibre), `bubble` (un casque en verre), `glow` (toujours allumé), `lid`
  (le couvercle d'un paquet), `land` (dans une arrivée : le terrain autour, qui reste dans l'ombre),
  `sidewalk`, `road`, `line` (prennent les couleurs de la ville). La couleur `WARM` s'allume le soir :
  vitrines, fenêtres, lanternes. Un obstacle peut avoir d'autres
  pièces à part (`walker`, `dog`, `umbrella`...), pour qu'elles s'envolent seules lors d'un choc : voir
  `FALLS` dans `src/render/street3d/fallList.ts`.
- **Ce qui s'étend dans le sens de la marche** (une piste, un cratère) a la longueur que dit son `length`
  dans `obstacles.json`, à 0,35 m par unité.
- **Faces superposées** : deux couleurs posées exactement au même endroit clignotent dès qu'on bouge. À
  l'export, `settle` (`toykit.py`) avance de 3 mm celle qui a été ajoutée en dernier. L'ordre du script est
  donc celui de la peinture : ce qui vient après se voit par-dessus.
- **Variantes** : une fonction peut renvoyer plusieurs modèles, le jeu en choisit un par obstacle
  (les trois piétons, les deux touristes).
- **Véhicules qui doublent** (`moves` : `behind`) : retournés. Leur pare-chocs avant est en `y = 0`, ils
  s'étendent vers le joueur (`y < 0`), et on en voit l'arrière.
- **Mains** : seule exception au repère, elles sont en pixels du jeu (1 unité = 100 px).
- **Poids** : viser moins de 2 000 triangles et 50 Ko par obstacle.

## Ajouter un modèle d'obstacle

1. Écrire une fonction dans `obstacles.py`, ou dans le module de sa ville, et l'ajouter à `MODELS`, en bas
   du fichier.
2. Lancer `build.py` avec son nom.
3. Dans `src/render/assetManifest.ts`, remplacer l'entrée `placeholder` par
   `model('mon-obstacle', { width, height, elevation })`.
4. Lancer `npm test` : la forme doit respecter la règle de jeu de l'obstacle.
