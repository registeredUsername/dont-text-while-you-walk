# Don't Text While You Walk

Runner mobile à la première personne : tu marches dans la rue en gérant ton téléphone.
Téléphone levé, tu réponds aux notifications mais tu ne vois plus la rue. Téléphone baissé,
tu vois la grand-mère arriver mais les notifs s'accumulent. À toi de choisir, en permanence.

> Statut : **prototype**, jalon M0. Genève et New York sont en 3D low-poly, avec chacune sa musique. Les menus et les bruitages restent provisoires. Voir [docs/ROADMAP.md](docs/ROADMAP.md).

## Démarrer en 5 minutes

Prérequis : [Node.js](https://nodejs.org) 22 ou plus récent (la version est fixée dans `.nvmrc`) et Git.

```bash
git clone <url-du-repo>
cd dont-text-while-you-walk
npm install
npm run dev
```

- Sur l'ordinateur : ouvrir http://localhost:5173, puis F12 → mode appareil (Ctrl+Shift+M) → choisir un téléphone.
- Sur ton téléphone (même Wi-Fi) : scanner le QR code affiché dans le terminal.

Toutes les options de test (simulateurs, debug sur téléphone, apps natives) : [docs/TESTING.md](docs/TESTING.md).

## Commandes de jeu

| Geste      | Téléphone baissé   | Téléphone levé                            |
| ---------- | ------------------ | ----------------------------------------- |
| Swipe ↑    | lever le téléphone |                                           |
| Swipe ↓    | se baisser         | baisser le téléphone                      |
| Swipe ← →  | changer de couloir | répondre à la notif (non / oui)           |
| Tap        | sauter             | répondre OK, ou taper un code sur le pavé |
| Double tap |                    | liker une photo                           |
| Appui long |                    | refuser un appel, écouter un vocal        |

Au clavier : flèches (ou WASD), espace = tap, L = appui long, chiffres = taper un code, Échap ou
P = pause.

La première partie commence par un tutoriel, qu'on peut passer, et rejouer depuis le menu. Le jeu se
met en pause tout seul quand l'app passe en arrière-plan. Les réglages (bruitages, musique,
vibrations, mode gaucher, moins de secousses) sont dans le menu et sur l'écran de pause.

## Scripts

| Commande                                  | Rôle                                                                        |
| ----------------------------------------- | --------------------------------------------------------------------------- |
| `npm run dev`                             | serveur de dev avec rechargement instantané, accessible sur le réseau local |
| `npm test`                                | tests (règles du jeu, gestes, validation du contenu)                        |
| `npm run test:watch`                      | tests en continu pendant qu'on code                                         |
| `npm run lint` / `npm run format`         | qualité et formatage du code                                                |
| `npm run typecheck`                       | vérification TypeScript                                                     |
| `npm run check`                           | tout ce que la CI vérifie, à lancer avant une PR                            |
| `npm run build` / `npm run preview`       | build de production et aperçu local                                         |
| `npm run cap:android` / `npm run cap:ios` | app native (voir docs/TESTING.md)                                           |

## Debug

Paramètres d'URL, combinables : `?debug=1` (overlay), `?seed=42` (rejouer la même partie),
`?god=1` (invincible), `?start=1` (difficulté maximale dès le départ), `?speed=0.5` (ralenti),
`?city=new-york` (démarrage direct, sans tutoriel), `?tuto=1` (tutoriel imposé), `?mute=1`.

Dans le menu, deux réglages de test : **Départ** (Normal, Avancé, Chaos) pour démarrer directement
dans une situation chargée, et **Invincible**. En mode test, le record n'est pas enregistré.

## Organisation

```text
src/core/      règles du jeu, sans Phaser, testées      → docs/ARCHITECTURE.md
src/content/   villes, obstacles, notifs en JSON         → docs/CONTENT_GUIDE.md
src/input/     gestes tactiles et clavier
src/music/     un air par ville, dont l'arrangement suit la partie
src/render/    rue en 3D (three.js), téléphone et HUD, src/scenes/ écrans Phaser
assets/source/ scripts Blender des modèles 3D            → assets/source/blender/README.md
docs/          GDD, architecture, tests, roadmap, décisions (adr/)
```

## Contribuer

Lire [CONTRIBUTING.md](CONTRIBUTING.md). Ajouter un obstacle ou une notification ne demande pas
de coder : [docs/CONTENT_GUIDE.md](docs/CONTENT_GUIDE.md).

## Licence

Pas encore de licence : tous droits réservés aux membres du projet en attendant une décision
(voir les questions ouvertes du GDD).
