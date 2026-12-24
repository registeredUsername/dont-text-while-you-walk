# Architecture

Décisions : la stack dans [adr/0001-tech-stack.md](adr/0001-tech-stack.md), la rue en 3D dans
[adr/0002-three-js-sous-phaser.md](adr/0002-three-js-sous-phaser.md).

## Vue d'ensemble

```text
 Doigt / clavier                         JSON (villes, obstacles, notifs)
       │                                          │
       ▼                                          ▼
 src/input/GestureRecognizer          src/content/loadContent (Zod)
       │  Gesture                                 │  GameContent
       └───────────────┐            ┌─────────────┘
                       ▼            ▼
                 src/core/Simulation  ◄── Director (patterns, difficulté), Rng (graine)
                       │
                       │  GameState + GameEvent[]   (pas fixe de 1/60 s)
                       ▼
     src/scenes/GameScene ──► src/render
                       │        ├─ PhoneView, Hud   Phaser, canvas transparent du dessus
                       │        └─ StreetView       three.js, canvas du dessous
                       │
                       └──► src/platform (vibrations, sons, sauvegarde)
```

## Les couches

| Dossier               | Rôle                                                                    | Dépend de Phaser ?    | Testé ?            |
| --------------------- | ----------------------------------------------------------------------- | --------------------- | ------------------ |
| `src/config`          | réglages globaux (`GAME_CONFIG`)                                        | non                   | indirectement      |
| `src/content`         | schémas Zod, JSON, chargement et validation croisée                     | non                   | oui                |
| `src/core`            | règles : `Simulation`, `Director`, `difficultyAt`, `Rng`                | **interdit**          | oui                |
| `src/input`           | gestes à partir des pointeurs, raccourcis clavier                       | non                   | oui                |
| `src/render`          | téléphone, HUD, manifeste d'assets, et `StreetView` qui dessine la rue  | oui                   | en partie          |
| `src/render/street3d` | scène three.js : caméra, décor, obstacles, chutes, modèles              | non (types seulement) | cadrage et modèles |
| `src/scenes`          | écrans Phaser : Boot, Menu, Game, GameOver                              | oui                   | non                |
| `src/platform`        | vibrations (Capacitor ou navigateur), sons placeholders, stockage local | non                   | non                |
| `src/debug`           | paramètres d'URL, overlay                                               | partiel               | non                |

## Boucle de jeu

`GameScene.update()` à chaque frame :

1. Le recognizer détecte l'appui long (les swipes et taps arrivent par les événements pointeur).
2. Le temps écoulé est accumulé et la simulation avance par **pas fixes** de 1/60 s
   (`sim.step(dt)`), ce qui rend le jeu identique quel que soit le nombre d'images par seconde.
3. Chaque pas renvoie des `GameEvent` (collision, notif répondue, frôlement...). La scène les
   transforme en feedback : tremblement, son, vibration, texte qui s'envole.
4. Les vues dessinent `sim.state`. Elles ne modifient jamais l'état.

Un geste appelle `sim.handleGesture(g)` puis `sim.step(0)` pour récupérer immédiatement les
événements qu'il a produits.

## La rue en 3D

Deux canvas superposés, calés l'un sur l'autre : three.js dessine la rue, Phaser dessine le reste
par-dessus sur fond transparent. `StreetView.update(state, deltaMs)` lit l'état, règle la caméra et
rend une image. `StreetView.flash(uid)` déclenche la chute d'un obstacle percuté.

**Cadrage.** `src/render/layout.ts` reste la seule référence. Un objet à la distance `d` y a
l'échelle `p = 1 / (1 + d / 8)`, et lever le téléphone remonte l'horizon (on baisse la tête) : la rue
proche passe derrière le téléphone. `street3d/camera.ts` en déduit la focale et le décalage de
l'image, au pixel près. Pour recadrer, on change `layout.ts` et la 3D suit.

**Repère.** 1 unité three.js = 1 mètre = 1 couloir. En profondeur, 1 u de la simulation vaut 0,35 m
(`METERS_PER_UNIT`). La caméra suit le couloir et la hauteur des yeux (debout, accroupi, en saut)
mais n'avance pas : c'est la rue qui défile.

**Obstacles.** Ils sont dessinés 4 u plus près que leur position réelle (`OBSTACLE_VISUAL_OFFSET`),
pour que le choc arrive quand ils remplissent l'écran. Une fois dépassés, ils s'écartent de la
caméra au lieu d'être traversés.

**Chutes.** Un choc ne change rien aux règles, c'est du spectacle. L'obstacle percuté sort de la
circulation et joue sa chute (`FALLS` dans `falls.ts` : salto, toupie, vitre brisée...), certaines de
ses pièces partent de leur côté, des morceaux giclent. Le joueur trébuche selon ce qu'il a percuté.
En fin de partie, la caméra se couche et le téléphone file sur le trottoir : `GameScene` attend 1,7 s
avant l'écran de fin. Les chutes avancent au temps réel, elles continuent quand la simulation s'arrête.

**Mains.** Elles sont modélisées en 3D, puis photographiées une fois au démarrage avec la lumière de
la rue (`src/render/PhoneHands.ts`). En jeu, ce sont de simples images Phaser autour du téléphone.

| Fichier de `src/render/street3d` | Rôle                                                         |
| -------------------------------- | ------------------------------------------------------------ |
| `Stage.ts`                       | canvas three.js partagé entre les parties, lumières, brume   |
| `camera.ts`                      | perspective de `layout.ts` traduite en caméra 3D             |
| `streetSets.ts`                  | composition de chaque ville : façades, mobilier, circulation |
| `Scenery.ts`                     | tronçons de 21 m assemblés puis répétés en boucle, véhicules |
| `ObstacleActors.ts`              | obstacles et bonus : position, démarche, choc, placeholders  |
| `falls.ts`, `Debris.ts`          | chute de chaque obstacle, morceaux projetés                  |
| `PlayerFall.ts`                  | faux pas du joueur, chute finale, téléphone qui lui échappe  |
| `models.ts`                      | chargement des `.glb`, matériaux communs                     |

**Performances.** Les modèles n'ont ni texture ni matériau à eux, donc chaque tronçon de rue se
dessine en un seul appel. Les petits détails des façades (nœud `fine`) disparaissent au-delà de trois
tronçons. `?debug=1` affiche les images par seconde.

**Modèles.** Ils sont générés par les scripts de `assets/source/blender` et exportés dans
`public/assets/models`. Mode d'emploi : [assets/source/blender](../assets/source/blender/README.md).

## Ajouter...

- **Un obstacle, une notif, une ville** : [CONTENT_GUIDE.md](CONTENT_GUIDE.md), sans toucher au code.
- **Un nouveau type de réponse** (sauter, s'arrêter) : ajouter la valeur dans `obstacleSchema.response`
  (`src/content/schemas.ts`), le geste dans `Simulation.handleGesture`, la règle dans
  `resolveObstacle`, puis un test.
- **Un nouveau geste** (double tap, diagonale) : `GestureRecognizer` + `Gesture` dans
  `src/core/types.ts` + `answerGestureSchema` + tests.
- **Un modèle 3D pour un obstacle** : écrire sa fonction dans `assets/source/blender/obstacles.py`,
  lancer `build.py`, puis passer l'entrée du manifeste en `model(...)`. `npm test` vérifie que sa
  forme respecte sa règle : un obstacle à sauter reste au ras du sol, un obstacle à esquiver ne
  déborde pas de ses couloirs, on passe accroupi sous les autres.
- **Une chute** : une entrée dans `FALLS` (`street3d/falls.ts`). Sans elle, l'obstacle s'envole en
  tournoyant.
- **Un décor pour une ville** : une entrée dans `STREET_SETS` (`street3d/streetSets.ts`). Sans elle,
  la ville a des blocs gris à ses couleurs.
- **Une langue** : dupliquer `src/i18n/fr.ts`, puis traduire les `texts` des notifications.

## Choix assumés du prototype

- Un seul doigt suivi à la fois.
- L'aide sur le geste attendu est affichée sur chaque notification (`hint`), à retirer ou
  rendre optionnelle après les playtests.
- Les unités de distance sont des « unités de jeu » (u), réglées au ressenti.
- Les modèles des deux villes sont chargés d'un coup au démarrage (1,5 Mo). À découper par ville
  quand il y en aura davantage.
- Pas d'ombres portées : un rond sombre sous chaque obstacle suffit à le poser au sol.
