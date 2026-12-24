# Architecture

Décisions : la stack dans [adr/0001-tech-stack.md](adr/0001-tech-stack.md), la rue en 3D dans
[adr/0002-three-js-sous-phaser.md](adr/0002-three-js-sous-phaser.md), les menus en HTML dans
[adr/0003-menus-en-html.md](adr/0003-menus-en-html.md).

## Vue d'ensemble

```text
 Doigt / clavier                         JSON (villes, obstacles, notifs)
       │                                          │
       ▼                                          ▼
 src/input/GestureRecognizer          src/content/loadContent (Zod)
       │  Gesture                                 │  GameContent
       └───────────────┐            ┌─────────────┘
                       ▼            ▼
                 src/core/Simulation  ◄── Director, Conversations, Passage, Rng (graine)
                       │
                       │  GameState + GameEvent[]   (pas fixe de 1/60 s)
                       ▼
     src/scenes/GameScene ──► src/render
                       │        ├─ PhoneView, Hud   Phaser, canvas transparent du dessus
                       │        └─ StreetView       three.js, canvas du dessous
                       │
                       ├──► src/music (l'air de la ville, arrangé selon GameState)
                       └──► src/platform (vibrations, bruitages, réglages, sauvegarde)

 MenuScene, PauseScene, ResultScene, EndingScene ──► src/ui   HTML, calque posé sur le tout
                       │
                       └──► src/core/progress   ce qui est gagné, ce qui s'ouvre
```

## Les couches

| Dossier               | Rôle                                                                                                   | Dépend de Phaser ?    | Testé ?                |
| --------------------- | ------------------------------------------------------------------------------------------------------ | --------------------- | ---------------------- |
| `src/config`          | réglages globaux (`GAME_CONFIG`)                                                                       | non                   | indirectement          |
| `src/content`         | schémas Zod, JSON, chargement et validation croisée                                                    | non                   | oui                    |
| `src/core`            | règles d'une partie (`Simulation` et ses aides), et progression d'une partie à l'autre (`progress.ts`) | **interdit**          | oui                    |
| `src/input`           | gestes à partir des pointeurs, raccourcis clavier                                                      | non                   | oui                    |
| `src/render`          | téléphone, HUD, tutoriel, manifeste d'assets, et `StreetView` qui dessine la rue                       | oui                   | en partie              |
| `src/render/street3d` | scène three.js : caméra, décor, obstacles, chutes, modèles                                             | non (types seulement) | cadrage et modèles     |
| `src/ui`              | menus, intro, fin et annonces, en HTML et CSS                                                          | non (types seulement) | non                    |
| `src/scenes`          | écrans : Boot, Menu, Game, Pause, Result, Ending                                                       | oui                   | non                    |
| `src/music`           | partitions, ambiance selon l'état de la partie, instruments synthétisés                                | non                   | partitions et ambiance |
| `src/platform`        | vibrations (Capacitor ou navigateur), contexte audio, bruitages, réglages, sauvegarde, installation    | non                   | la sauvegarde          |
| `src/offline`         | le jeu sans réseau (service worker)                                                                    | non                   | non                    |
| `src/debug`           | paramètres d'URL, overlay                                                                              | partiel               | non                    |

## Boucle de jeu

`GameScene.update()` à chaque frame :

1. Le recognizer détecte l'appui long (les swipes et taps arrivent par les événements pointeur).
2. Le temps écoulé est accumulé et la simulation avance par **pas fixes** de 1/60 s
   (`sim.step(dt)`), ce qui rend le jeu identique quel que soit le nombre d'images par seconde.
3. Chaque pas renvoie des `GameEvent` (collision, notif répondue, frôlement...). La scène les
   transforme en feedback : tremblement, son, vibration, texte qui s'envole.
4. Les vues dessinent `sim.state`. Elles ne modifient jamais l'état.

Un geste appelle `sim.handleGesture(g)` puis `sim.step(0)` pour récupérer immédiatement les
événements qu'il a produits. Un tap sur une touche du pavé appelle `sim.pressKey(chiffre)` : la vue
dit quelle touche est sous le doigt, le cœur dit si c'est la bonne.

## Pause

`sim.pause()` fige la partie : plus rien n'avance, les gestes sont ignorés. `sim.resume()` la relance
après un compte à rebours (`GAME_CONFIG.pause`), le temps de se remettre en position. Une partie
coupée par des pauses reste identique à la même partie jouée d'une traite.

`GameScene` appelle `pause()` sur le bouton, sur Échap ou P, et quand l'app passe en arrière-plan ou
perd le focus (événements `HIDDEN` et `BLUR` de Phaser). Avec `?debug=1`, la perte de focus est
ignorée, pour pouvoir cliquer dans la console. La scène Phaser s'arrête en même temps, donc les
animations aussi, et `PauseScene` se pose par-dessus. Son fond est opaque : on ne met pas en pause
pour lire tranquillement ses notifications.

## Tutoriel

`src/core/Tutorial.ts` joue le scénario de `tutorial.json` avant la vraie partie. À chaque étape, un
obstacle ou un message arrive, la rue ralentit puis s'arrête tant que le geste attendu n'est pas
fait, et les autres gestes sont ignorés. On ne peut donc ni se cogner ni rester bloqué, ce que les
tests vérifient avec des joueurs qui font n'importe quoi.

Le geste n'est montré (`state.tutorial.prompt`) que quand le faire tout de suite suffit : l'obstacle
est plus près que la durée d'un saut ou d'un accroupissement. Rien ne compte pendant le tutoriel. À
la fin, `state.runStart` marque le début de la vraie partie et le hasard repart de la graine : même
graine, avec ou sans tutoriel, même partie.

## Niveaux et progression

Un niveau (`city.levels`) est un trajet : une longueur, une portion de la courbe de difficulté de la
ville, une lumière, une arrivée. `state.trip` en suit l'avancement. À l'arrivée, `state.arrived` passe à
vrai, le joueur ralentit et plus rien ne peut lui arriver. Sans niveau, c'est le mode infini : la
difficulté dépend du temps au lieu du chemin.

`src/core/progress.ts` tient les comptes d'une partie à l'autre. Ce sont des fonctions pures : elles
reçoivent une `Progress` et en rendent une nouvelle. `accessOf` dit ce qui est ouvert (villes, niveaux,
mode infini, boosts), `newlyOpen` ce qui vient de s'ouvrir, `nextLevel` ce que le menu propose.
`src/platform/save.ts` garde le tout sur l'appareil, en un seul JSON. À la relecture, un champ abîmé ou
absent repart de zéro sans emporter les autres.

## Boosts, passages secrets, grands finals

**Boosts.** `state.boost` : un seul à la fois, avec une durée en temps réel. Le mode avion coupe
l'arrivée des messages et leur compte à rebours. L'expresso ralentit la rue mais ni la main ni le
téléphone. La trottinette accélère, et `hit` devient un `swept` sans conséquence. La simulation ne pose
dans la rue que ceux de `options.boosts`.

**Passages secrets.** `src/core/Passage.ts` en place un par trajet, dans la partie du milieu, et vide la
rue autour. `state.signal` perd une barre à chaque distance de `GAME_CONFIG.passages.signal` : c'est
l'indice. Chaque ville a son geste : sauter puis sauter encore pendant le rebond (`bounce`), pousser plus
loin que le bord (`edge`), se baisser au-dessus (`duck`). S'il est bon, `state.bonus` s'ouvre : pas de
messages, pas d'obstacles, des files d'objets à ramasser. Au retour, `followBonus` décale l'arrivée et le
directeur, pour que le détour ne compte ni dans le chemin ni dans la difficulté.

**Grands finals.** Sur la fin du dernier niveau d'une ville, le `Director` pioche dans les patterns de
`level.finale` au lieu de ceux de la ville.

## Messages qui se répondent

`src/core/Conversations.ts` choisit les messages et leurs textes sans se répéter, et tient les suites :
`followUps` dépend de la réponse du joueur, `trigger` compte les messages d'une même famille. Une suite
prend la place du prochain message au hasard : elle n'ajoute pas de travail, elle en change le sujet.

## Menus

Les menus sont le téléphone du joueur, en HTML (`src/ui`). `Phone` en est la coque, avec la même main et
les mêmes mesures que pendant la partie : quand on touche « C'est parti », il se baisse à l'endroit exact
où la partie le reprend. Chaque appli est une fonction de `src/ui/pages` qui reçoit des données et rend
un élément. Les scènes font le lien : elles lisent la progression, choisissent la page, lancent la suite.

`Intro` et `Ending` sont des petites mises en scène dans le même calque, par-dessus la vraie rue.

## Installer, jouer sans réseau

`src/platform/install.ts` dit comment installer le jeu sur cet appareil : bouton natif, gestes à montrer
sur iPhone, ou rien s'il l'est déjà. `src/offline/sw.js` garde tous les fichiers du build : Vite y écrit
leur liste et leurs empreintes (extension `offline` de `vite.config.ts`). Avec du réseau, la page vient du
serveur : une nouvelle version se voit dès le lancement, et seuls les fichiers changés sont téléchargés.
Sans réseau, tout vient de l'appareil.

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

**Lumières.** Une ambiance (`ambiences.ts`) fixe le ciel, la brume, le soleil et un lampadaire qui suit
le joueur. Les modèles ne changent pas : le soir, `Scenery` sépare les faces de couleur `WARM` (vitrines,
fenêtres) et leur donne un matériau qui éclaire.

**Mondes secrets.** `StreetView` prépare deux décors, la ville et le monde de son passage, et bascule de
l'un à l'autre (`visit`). Un monde se compose comme une ville, dans `STREET_SETS`, avec ses couleurs
(`WORLDS`) et sa lumière (`WORLD_AMBIENCES`).

**Mains et photos.** Les mains sont modélisées en 3D, puis photographiées une fois au démarrage avec
la lumière de la rue (`PhotoStudio.ts`). En jeu, ce sont de simples images Phaser autour du téléphone.
Les photos à liker sont prises au même moment, à partir des modèles de la rue (`PHOTO_MANIFEST`), et les
vues des villes et des mondes secrets pour les menus aussi (`placePictures.ts`).
En mode gaucher, les deux mains sont dessinées dans un repère retourné (`PhoneHands.ts`).

| Fichier de `src/render/street3d` | Rôle                                                         |
| -------------------------------- | ------------------------------------------------------------ |
| `Stage.ts`                       | canvas three.js partagé entre les parties, lumières, brume   |
| `camera.ts`                      | perspective de `layout.ts` traduite en caméra 3D             |
| `streetSets.ts`                  | composition de chaque ville et de chaque monde secret        |
| `Scenery.ts`                     | tronçons de 21 m assemblés puis répétés en boucle, véhicules |
| `ambiences.ts`, `Rain.ts`        | lumière selon l'heure et le temps, pluie                     |
| `ArrivalGate.ts`                 | l'arrivée d'un niveau                                        |
| `Ride.ts`                        | guidon et traits de vitesse de la trottinette                |
| `ObstacleActors.ts`              | obstacles et bonus : position, démarche, choc, placeholders  |
| `falls.ts`, `Debris.ts`          | chute de chaque obstacle, morceaux projetés                  |
| `PlayerFall.ts`                  | faux pas du joueur, chute finale, téléphone qui lui échappe  |
| `models.ts`                      | chargement des `.glb`, matériaux communs                     |

**Performances.** Les modèles n'ont ni texture ni matériau à eux, donc chaque tronçon de rue se
dessine en un seul appel. Les petits détails des façades (nœud `fine`) disparaissent au-delà de trois
tronçons. `?debug=1` affiche les images par seconde.

**Modèles.** Ils sont générés par les scripts de `assets/source/blender` et exportés dans
`public/assets/models`. Mode d'emploi : [assets/source/blender](../assets/source/blender/README.md).

## La musique

Aucun fichier audio : `src/music` joue des partitions avec des instruments synthétisés (Web Audio).
Chaque ville a son air, et c'est l'arrangement qui raconte la partie. `moodOf(state, multiplier)`
(`mood.ts`) traduit l'état du jeu en ambiance, sans rien y changer :

| Dans la partie            | Dans la musique                                                                |
| ------------------------- | ------------------------------------------------------------------------------ |
| la vitesse augmente       | le tempo aussi                                                                 |
| téléphone levé            | la rue s'étouffe, la même mélodie continue en sonnerie sur le téléphone        |
| combo x2, x3, x5          | percussions, puis clarinette, puis étincelles                                  |
| le stress monte           | un tic-tac s'installe, la mélodie tangue                                       |
| dernière vie              | un cœur bat                                                                    |
| passage secret            | un autre air, le même pour tous les niveaux bonus                              |
| pause, ou tutoriel arrêté | tout est étouffé                                                               |
| chute finale              | l'orchestre s'arrête comme un disque qu'on freine, il ne reste que la sonnerie |

| Fichier     | Rôle                                                                                |
| ----------- | ----------------------------------------------------------------------------------- |
| `tunes.ts`  | les partitions, en texte : accords, mélodie, basse, percussions, tempo              |
| `mood.ts`   | l'ambiance selon l'état de la partie                                                |
| `Band.ts`   | les instruments, la « porte » qui étouffe la rue, l'écho des façades                |
| `player.ts` | le lecteur : place les notes 0,2 s à l'avance, enchaîne les airs, freine à la chute |

Les bruitages passent devant : `playSfx` baisse la musique un instant (`duckMusic`), parce que les
notifications doivent se reconnaître à l'oreille. Il n'y a qu'un contexte audio
(`src/platform/audio.ts`), ouvert au premier geste du joueur et suspendu en arrière-plan.

## Ajouter...

- **Un obstacle, une notif, une ville** : [CONTENT_GUIDE.md](CONTENT_GUIDE.md), sans toucher au code.
- **Un nouveau type de réponse** (sauter, s'arrêter) : ajouter la valeur dans `obstacleSchema.response`
  (`src/content/schemas.ts`), le geste dans `Simulation.handleGesture`, la règle dans
  `resolveObstacle`, puis un test.
- **Un nouveau geste** (diagonale) : `GestureRecognizer` + `gestureSchema` et `answerGestureSchema`
  dans `src/content/schemas.ts` + tests.
- **Une réponse faite de plusieurs gestes** : le double tap et le code ne sont pas des gestes, sinon
  il faudrait attendre avant chaque tap de savoir si un second arrive. Le recognizer envoie des taps,
  et `Simulation.answer` ou `pressKey` les juge selon ce que la notification attend. L'événement
  `answerProgress` signale un pas vers la réponse.
- **Un modèle 3D pour un obstacle** : écrire sa fonction dans `assets/source/blender/obstacles.py`,
  lancer `build.py`, puis passer l'entrée du manifeste en `model(...)`. `npm test` vérifie que sa
  forme respecte sa règle : un obstacle à sauter reste au ras du sol, un obstacle à esquiver ne
  déborde pas de ses couloirs, on passe accroupi sous les autres.
- **Une chute** : une entrée dans `FALLS` (`street3d/falls.ts`). Sans elle, l'obstacle s'envole en
  tournoyant.
- **Un décor pour une ville** : une entrée dans `STREET_SETS` (`street3d/streetSets.ts`). Sans elle,
  la ville a des blocs gris à ses couleurs.
- **Un air pour une ville** : une entrée dans `TUNES` (`src/music/tunes.ts`). Sans elle, la ville
  joue celui de Genève. `npm test` vérifie que les mesures sont complètes et que les notes tenues
  vont avec leur accord.
- **Un réglage du joueur** : un champ dans `Settings` (`src/platform/settings.ts`), son nom dans
  `STRINGS.settings`, et une clé dans `src/ui/settings.ts`.
- **Une appli du menu** : une page dans `src/ui/pages`, un pictogramme dans `src/ui/icons.ts`, et une
  ligne dans `MenuScene.home`.
- **Un boost** : son nom dans `boostSchema`, ses chiffres dans `GAME_CONFIG.boosts`, son objet dans
  `obstacles.json` (`effect.boost`), son effet dans `Simulation`, puis un test.
- **Un monde secret** : deux tronçons et un horizon dans `assets/source/blender/passages.py`, une entrée
  dans `STREET_SETS`, `WORLDS` et `WORLD_AMBIENCES`.
- **Une langue** : dupliquer `src/i18n/fr.ts`, puis traduire les `texts` des notifications et les
  `caption` du tutoriel.

## Choix assumés du prototype

- Un seul doigt suivi à la fois.
- L'aide sur le geste attendu est affichée sur chaque notification (`hint`), à retirer ou
  rendre optionnelle après les playtests.
- Les unités de distance sont des « unités de jeu » (u), réglées au ressenti.
- Tous les modèles sont chargés d'un coup au démarrage (4 Mo), avec une barre de progression. À découper
  par ville s'il en vient une quatrième.
- Pas d'ombres portées : un rond sombre sous chaque obstacle suffit à le poser au sol.
