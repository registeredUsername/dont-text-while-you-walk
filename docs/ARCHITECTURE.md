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
                 src/core/Simulation  ◄── Director, Conversations, Passage, BonusRun, Rng (graine)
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
l'indice. Chaque ville a son geste, `passage.enter`. L'entrée reste dans la rue tant que sa fin n'est pas
passée (`length`), et le geste compte sur toute cette longueur. S'il est bon, `state.bonus` s'ouvre : ni
messages ni obstacles. Au retour, `followBonus` décale l'arrivée et le directeur, pour que le détour ne
compte ni dans le chemin ni dans la difficulté.

| `enter`  | Le geste                                                          | Où       |
| -------- | ----------------------------------------------------------------- | -------- |
| `bounce` | sauter dessus, puis sauter encore pendant le rebond               | Genève   |
| `edge`   | pousser à gauche, plus loin que le bord                           | New York |
| `duck`   | se baisser au-dessus                                              | Paris    |
| `scan`   | passer dessus le téléphone levé                                   | Tokyo    |
| `dance`  | faire trois pas de côté dessus                                    | Mumbai   |
| `header` | sauter dessous                                                    | Rio      |
| `follow` | prendre les mêmes virages qu'un chat, qui trotte devant (`Chase`) | Le Caire |
| `land`   | sauter, et retomber pile dessus                                   | La Lune  |

**Niveaux bonus.** `src/core/BonusRun.ts` pose tout à l'entrée : des figures de `figures.json`, tirées au
sort, puis trois cadeaux côte à côte. `bestPath` calcule ce que le meilleur des joueurs pourrait ramasser,
et la jauge (`goal`) en demande une part : elle est donc toujours possible, quel que soit le tirage. Une
fois pleine, les paquets s'ouvrent (`giftsOpened`) et on n'en prend qu'un, celui de son couloir. Le cœur
passe le maximum habituel, jusqu'à `player.lifeCap`. Le boost attend d'être de retour en ville.

**Grands finals.** Sur la fin du dernier niveau d'une ville, le `Director` pioche dans les patterns de
`level.finale` au lieu de ceux de la ville.

## L'accalmie devant un code

On ne peut pas esquiver téléphone levé, et un code demande quatre touches. Le `Director` lui donne donc
son propre minuteur : il choisit un bout de rue encore vide, au-delà du dernier pattern posé, et n'y met
rien pendant `lull.seconds`. Les autres messages se taisent juste avant, et le code arrive quand le
dernier obstacle est passé. `state.lull` dit ce qu'il reste d'accalmie, de 1 à 0. Il n'y en a ni pendant un
grand final ni autour d'un passage secret. Bien recopié (`calms`), le code remet le stress à zéro.

## La pesanteur

Une ville peut avoir la sienne (`city.gravity`) : un saut y dure plus longtemps et monte plus haut. Rien
d'autre ne change dans les règles, sauf que le `Director` tient compte du temps passé en l'air
(`PlayerMotion.airtime`) : il espace un trou et un obstacle sous lequel se baisser, ou deux trous de suite.
Un trou est un obstacle `jump` avec un `length` : il faut être en l'air du début à la fin
(`motion.isAlongside`). Partout, un tap donné juste avant de retomber compte pour le saut suivant
(`player.jumpBuffer`). Côté rue, `Landing` montre où l'on va retomber, et les chutes passent au ralenti.

## Ce qui ne vient pas tout droit

`src/core/motion.ts` dit où l'on voit un obstacle quand le joueur en est à une certaine distance. Pour
les règles, rien ne change : il croise le joueur à `z`, dans son couloir.

- `crosses` : un piéton attend au bord, puis traverse. Il arrive dans son couloir au moment du choc.
- `bounces` : un ballon. Le hasard décide s'il croise le joueur au sol (on saute) ou en l'air (on se
  baisse).
- `behind` : un véhicule qui double. Il klaxonne (`honk`), des flèches s'allument au sol dans son couloir,
  il passe, puis se rabat sur la chaussée une fois devant. Se jeter dessus pendant qu'il passe fait mal
  aussi. Il ne freine pour personne : `runsOver` permet au directeur de laisser sa route libre.

**L'écran sali.** Certains obstacles (`splash`) et la mousson (`city.monsoon`) couvrent l'écran du
téléphone : `state.smear`. Un glissement sur le côté l'essuie. D'ici là, on peut baisser le téléphone,
mais pas répondre.

## Messages qui se répondent

`src/core/Conversations.ts` choisit les messages et leurs textes sans se répéter, et tient les suites :
`followUps` dépend de la réponse du joueur, `trigger` compte les messages d'une même famille. Une suite
prend la place du prochain message au hasard : elle n'ajoute pas de travail, elle en change le sujet.

## Menus

Les menus sont le téléphone du joueur, en HTML (`src/ui`). `Phone` en est la coque, avec la même main et
les mêmes mesures que pendant la partie : quand on touche « C'est parti », il se baisse à l'endroit exact
où la partie le reprend. Chaque appli est une fonction de `src/ui/pages` qui reçoit des données et rend
un élément. Les scènes font le lien : elles lisent la progression, choisissent la page, lancent la suite.

`Intro` et `Ending` sont des petites mises en scène dans le même calque. L'intro joue par-dessus la vraie
rue. La fin a son décor à elle, `src/render/Lookout.ts` : la foule du jeu vue de dos, et la Terre qui se
lève. `EndingScene` leur donne la même horloge, pour que les phrases attendent les images. Avant la fin, le
jeu ne montre jamais la Terre : juste une lueur au bout de la rue, et un coin bleu sur une photo mal cadrée.

## Installer, jouer sans réseau

`src/platform/install.ts` dit comment installer le jeu sur cet appareil : bouton natif, gestes à montrer
sur iPhone, ou rien s'il l'est déjà. `src/offline/sw.js` garde tous les fichiers du build : Vite y écrit
leur liste et leurs empreintes (extension `offline` de `vite.config.ts`). Avec du réseau, la page vient du
serveur : une nouvelle version se voit dès le lancement, et seuls les fichiers changés sont téléchargés.
Sans réseau, tout vient de l'appareil. `BootScene` lance ce rangement une fois la première ville chargée,
pour ne pas retarder le menu, et `playOffline` demande aussitôt s'il y a du nouveau : sans cela, Chrome
attend que le jeu soit fermé.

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
circulation et joue sa chute (`FALLS` dans `fallList.ts` : salto, toupie, vitre brisée...), certaines de
ses pièces partent de leur côté, des morceaux giclent. Le joueur trébuche selon ce qu'il a percuté.
En fin de partie, la caméra se couche et le téléphone file sur le trottoir : `GameScene` attend 1,7 s
avant l'écran de fin. Les chutes avancent au temps réel, elles continuent quand la simulation s'arrête.

**Lumières.** Une ambiance (`ambiences.ts`) fixe le ciel, la brume, le soleil et un lampadaire qui suit
le joueur. Les modèles ne changent pas : le soir, `Scenery` sépare les faces de couleur `WARM` (vitrines,
fenêtres) et leur donne un matériau qui éclaire.

**Mondes secrets.** `StreetView` prépare deux décors, la ville et le monde de son passage, et bascule de
l'un à l'autre (`visit`). Un monde se compose comme une ville, dans `STREET_SETS`, avec ses couleurs
(`WORLDS`) et sa lumière (`WORLD_AMBIENCES`). Le nœud `crowd` de ses modèles danse, et `pixels` dessine
le tout en gros carrés (la borne d'arcade de Tokyo).

**Mains et photos.** Les mains sont modélisées en 3D, puis photographiées une fois au démarrage avec
la lumière de la rue (`PhotoStudio.ts`). En jeu, ce sont de simples images Phaser autour du téléphone.
En mode gaucher, elles sont dessinées dans un repère retourné (`PhoneHands.ts`). Là où la pesanteur
change, `dressHands` leur met des gants : les mêmes modèles, repeints.
Les photos à liker (`PHOTO_MANIFEST`) et les vues des villes pour les menus sont tirées d'avance, avec la
page `tools/pictures.html`, et rangées dans `public/assets`. Les fabriquer en jeu demanderait de charger
toutes les villes.

| Fichier de `src/render/street3d` | Rôle                                                         |
| -------------------------------- | ------------------------------------------------------------ |
| `Stage.ts`                       | canvas three.js partagé entre les parties, lumières, brume   |
| `camera.ts`                      | perspective de `layout.ts` traduite en caméra 3D             |
| `streets/`, `streetSets.ts`      | composition de chaque ville, et des mondes secrets           |
| `Scenery.ts`                     | tronçons de 21 m assemblés puis répétés en boucle, véhicules |
| `ambiences.ts`, `Rain.ts`        | lumière selon l'heure et le temps, pluie                     |
| `ArrivalGate.ts`                 | l'arrivée d'un niveau                                        |
| `Ride.ts`                        | guidon et traits de vitesse de la trottinette                |
| `Landing.ts`                     | le rond qui dit où l'on va retomber, sur la Lune             |
| `Bubbles.ts`                     | les bulles du fond du lac                                    |
| `ObstacleActors.ts`              | obstacles et bonus : position, démarche, choc, placeholders  |
| `fallList.ts`                    | la chute de chaque obstacle, et ses morceaux                 |
| `falls.ts`, `Debris.ts`          | les mouvements des chutes, les morceaux projetés             |
| `PlayerFall.ts`                  | faux pas du joueur, chute finale, téléphone qui lui échappe  |
| `models.ts`                      | chargement des `.glb`, matériaux communs                     |
| `sharpness.ts`                   | netteté de l'image selon ce que le téléphone arrive à suivre |

**Performances.** Les modèles n'ont ni texture ni matériau à eux, donc chaque tronçon de rue se
dessine en un seul appel. Les petits détails des façades (nœud `fine`) disparaissent au-delà de trois
tronçons. `?debug=1` affiche les images par seconde. Viser 120 000 triangles à l'écran au plus
(Paris en a 150 000, c'est la limite).

**Une ville à la fois.** `loadCity` (`src/render/cityModels.ts`) charge ce qu'il faut pour jouer dans une
ville, passage et final compris. `travel` (`src/scenes/travel.ts`) passe d'une scène à l'autre : il dit
où l'on va si le chargement se voit, puis rend la mémoire de la ville quittée.

**Netteté.** Quand le jeu passe sous 48 images par seconde pendant deux secondes, `Sharpness` dessine un
peu moins de points. Il remonte quand le téléphone respire, et n'insiste pas si ça n'a servi à rien.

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
| passage secret            | un autre air, commun aux niveaux bonus, sauf si le monde a le sien             |
| pause, ou tutoriel arrêté | tout est étouffé                                                               |
| chute finale              | l'orchestre s'arrête comme un disque qu'on freine, il ne reste que la sonnerie |

| Fichier     | Rôle                                                                                |
| ----------- | ----------------------------------------------------------------------------------- |
| `scores/`   | les partitions, une par ville, en texte : accords, mélodie, basse, percussions      |
| `tunes.ts`  | leur format, leur liste, et comment on les déroule                                  |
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
- **Une chute** : une entrée dans `FALLS` (`street3d/fallList.ts`). Sans elle, l'obstacle s'envole en
  tournoyant.
- **Un décor pour une ville** : un fichier dans `street3d/streets`, et sa ligne dans `STREET_SETS`
  (`street3d/streetSets.ts`). Sans lui, la ville a des blocs gris à ses couleurs.
- **Un air pour une ville** : un fichier dans `src/music/scores`, et sa ligne dans `TUNES`
  (`src/music/tunes.ts`). Sans lui, la ville joue celui de Genève. `npm test` vérifie que les mesures sont complètes et que les notes tenues
  vont avec leur accord.
- **Un réglage du joueur** : un champ dans `Settings` (`src/platform/settings.ts`), son nom dans
  `STRINGS.settings`, et une clé dans `src/ui/settings.ts`.
- **Une appli du menu** : une page dans `src/ui/pages`, un pictogramme dans `src/ui/icons.ts`, et une
  ligne dans `MenuScene.home`.
- **Un boost** : son nom dans `boostSchema`, ses chiffres dans `GAME_CONFIG.boosts`, son objet dans
  `obstacles.json` (`effect.boost`), son effet dans `Simulation`, puis un test.
- **Un monde secret** : deux tronçons et un horizon modélisés dans `assets/source/blender`, une entrée
  dans `STREET_SETS`, `WORLDS` et `WORLD_AMBIENCES`, un gros lot et un souvenir (`treasures.py`).
- **Une figure à ramasser** dans les mondes secrets : une entrée dans `figures.json`, sans code.
- **Une trajectoire** (`moves`) : sa valeur dans `obstacleSchema`, son chemin dans `sightingOf`
  (`src/core/motion.ts`), puis un test.
- **Une langue** : dupliquer `src/i18n/fr.ts`, puis traduire les `texts` des notifications et les
  `caption` du tutoriel.

## Choix assumés du prototype

- Un seul doigt suivi à la fois.
- L'aide sur le geste attendu est affichée sur chaque notification (`hint`), à retirer ou
  rendre optionnelle après les playtests.
- Les unités de distance sont des « unités de jeu » (u), réglées au ressenti.
- Pas d'ombres portées : un rond sombre sous chaque obstacle suffit à le poser au sol.
