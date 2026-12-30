# Tester et débugger

Au quotidien : navigateur en mode mobile, puis ton vrai téléphone sur le Wi-Fi. Les simulateurs
natifs ne servent que pour l'app empaquetée.

## 1. Navigateur sur l'ordinateur (tout le temps)

```bash
npm run dev
```

Ouvrir http://localhost:5173 dans **Chrome ou Edge**, F12, puis l'icône « téléphone »
(Ctrl+Shift+M, Cmd+Shift+M sur Mac) et choisir un modèle (iPhone, Pixel). La souris simule le
doigt : cliquer-glisser = swipe. Les flèches du clavier marchent aussi.

Le code se recharge tout seul à chaque enregistrement. VS Code : la configuration
« Debug dans Chrome » permet de mettre des points d'arrêt dans le code TypeScript.

Firefox a l'équivalent (Ctrl+Shift+M). Safari : menu Développement > Mode responsive.

## 2. Ton vrai téléphone (dès qu'on règle les gestes)

`npm run dev` affiche une adresse réseau et un **QR code** dans le terminal. Le téléphone doit
être sur le même Wi-Fi que l'ordinateur. Scanner, jouer.

Si ça ne charge pas : pare-feu de l'ordinateur (autoriser Node.js sur le réseau privé), ou
réseau Wi-Fi qui isole les appareils (Wi-Fi invité, réseau d'entreprise). Partage de connexion
du téléphone en dépannage.

Pour lancer directement une partie : `http://<adresse>:5173/?city=geneva&debug=1`.

## 3. Debug sur le téléphone

- **Android** : activer les options développeur et le débogage USB, brancher le câble, ouvrir
  `chrome://inspect` sur l'ordinateur. On voit la console et on inspecte la page du téléphone.
- **iPhone** : Réglages > Safari > Avancé > Inspecteur web. Brancher sur un **Mac**, Safari >
  Développement > (ton iPhone). Pas possible depuis Windows ou Linux.

## 4. Lien de playtest pour les amis

Chaque fusion sur `main` publie le jeu sur GitHub Pages (workflow `deploy-pages.yml`).
Prérequis une fois : Settings > Pages > Source = « GitHub Actions ». Le lien est du type
`https://<compte>.github.io/dont-text-while-you-walk/`. On peut l'ajouter à l'écran d'accueil
du téléphone pour jouer en plein écran : c'est ce que propose le bouton « Installer » du menu.

**Sans réseau.** Le jeu installé, ou simplement déjà ouvert une fois, se relance hors ligne : un petit
programme (`src/offline/sw.js`) garde tous ses fichiers. Il n'existe que dans le build, pas avec
`npm run dev`. Pour l'essayer : `npm run build`, `npm run preview`, ouvrir la page une fois, puis cocher
« Offline » dans l'onglet Network de Chrome et recharger. Avec du réseau, une nouvelle version se voit
dès le lancement.

**iPhone.** Pas de bouton d'installation automatique : le menu montre les trois gestes à faire. Les
scores faits dans Safari ne suivent pas dans le jeu installé, d'où la proposition avant la première
partie.

## 5. App native (avant une version store)

L'app native est générée par Capacitor à partir du build web. Première fois :

```bash
npx cap add android   # crée le dossier android/ (à committer)
npx cap add ios       # crée le dossier ios/ (Mac uniquement pour compiler)
```

Choisir d'abord l'identifiant définitif `appId` dans `capacitor.config.ts`.

Ensuite :

| Cible             | Prérequis                                                                                                                   | Commande                                         |
| ----------------- | --------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------ |
| Émulateur Android | [Android Studio](https://developer.android.com/studio) (Windows, Mac, Linux), créer un appareil virtuel dans Device Manager | `npm run cap:android` puis ▶ dans Android Studio |
| Téléphone Android | câble USB, débogage USB activé                                                                                              | idem, choisir le téléphone                       |
| Simulateur iOS    | Mac + Xcode                                                                                                                 | `npm run cap:ios` puis ▶ dans Xcode              |
| iPhone réel       | Mac + Xcode + compte Apple (gratuit pour tester sur son propre iPhone, 99 USD/an pour publier)                              | idem                                             |

À tester en natif : vibrations (plugin Haptics), performances, zones sûres (encoche), son.

## 6. Paramètres de debug

Sur téléphone, où on ne tape pas d'URL, les mêmes réglages sont cachés dans l'appli Réglages du menu.
Appuyer **7 fois sur le numéro de version** les fait apparaître, et 7 fois de plus les remet à zéro :

- **Départ** : Normal (0), Avancé (0,6) ou Chaos (1) ;
- **Invincible** ;
- **Tout débloquer** : villes, niveaux et boosts, sans toucher à la progression.

Juste dessous, le jeu note ses derniers ralentissements : la ville, la seconde du trajet et le rythme
mesuré. Utile quand quelqu'un dit « ça a ramé une fois ».

Une partie invincible, ou avec un départ avancé, n'est pas enregistrée.

| Paramètre        | Effet                                                                       |
| ---------------- | --------------------------------------------------------------------------- |
| `?debug=1`       | overlay : FPS, graine, état du téléphone, file de notifs, prochain obstacle |
| `?start=0.6`     | difficulté de départ de 0 à 1 (1 = maximum dès la première seconde)         |
| `?seed=1234`     | rejoue exactement la même partie (la graine est affichée en fin de partie)  |
| `?god=1`         | invincible                                                                  |
| `?speed=0.5`     | ralenti (jusqu'à 4 pour accélérer)                                          |
| `?city=new-york` | mode infini direct dans une ville, sans tutoriel                            |
| `?level=paris-2` | démarre directement dans un niveau                                          |
| `?unlock=1`      | tous les boosts dans la rue, sans les étoiles                               |
| `?tuto=1`        | joue le tutoriel même s'il a déjà été vu (`?tuto=0` : jamais)               |
| `?mute=1`        | coupe le son                                                                |

En dev, l'objet Phaser est accessible dans la console : `window.__game`. Le jeu se met en pause quand
la page perd le focus, sauf avec `?debug=1` : ajouter ce paramètre pour utiliser la console en jouant.

Le tutoriel ne s'impose qu'une fois par appareil. Pour le revoir : appli « Gestes » du menu, ou
`?tuto=1`. L'intro et la fin se revoient depuis l'appli « Réglages ».

Aller vite à un endroit précis, dans la console :

```js
const { sim } = window.__game.scene.getScene('Game');
sim.spawnObstacle('scooter', 1, 20); // un boost, 20 u devant
sim.spawnNotification('login-code');
sim.passage.z = sim.state.distance + 40; // le passage secret, tout près
sim.enterPassage(sim.passage); // directement dans le niveau bonus
sim.state.distance = sim.state.trip.end - 60; // presque arrivé
```

## 7. Tests automatiques

```bash
npm test             # une fois
npm run test:watch   # en continu
```

- `tests/simulation.test.ts` : règles du jeu (couloirs, notifs, stress, collisions, déterminisme,
  5 minutes de jeu simulées, jamais de mur).
- `tests/notifications.test.ts` : double tap, code à recopier, batterie faible.
- `tests/pause.test.ts` : partie figée, compte à rebours, même partie avec ou sans pauses.
- `tests/tutorial.test.ts` : ordre des étapes, attente du joueur, jamais de choc quoi qu'il fasse.
- `tests/gestures.test.ts` : reconnaissance des swipes, taps, appuis longs.
- `tests/motion.test.ts` : foule qui traverse, ballons, véhicules de derrière, écran à essuyer.
- `tests/levels.test.ts` : arrivées, étoiles, déblocage, et chaque niveau joué par deux joueurs
  automatiques (`tests/bot.ts`). Un bon joueur doit arriver 8 fois sur 10, un joueur moyen 4 fois.
- `tests/difficulty.test.ts` : la difficulté monte par petites marches, de ville en ville.
- `tests/progress.test.ts` : classement, totaux, relecture d'une sauvegarde abîmée ou ancienne.
- `tests/conversations.test.ts` : suites et déclencheurs des messages.
- `tests/boosts.test.ts`, `tests/passages.test.ts` : boosts, passages secrets, niveaux bonus, cadeaux,
  finals.
- `tests/lull.test.ts` : la rue vide devant un code, et le stress qui retombe.
- `tests/moon.test.ts` : la pesanteur, les trous à sauter en entier, les atterrissages.
- `tests/texts.test.ts` : typographie, accords, longueur des annonces.
- `tests/music.test.ts` : partitions complètes et justes, ambiance selon l'état de la partie.
- `tests/content.test.ts` : validité de tout le contenu JSON.
- `tests/street3d.test.ts` : cadrage de la caméra 3D, chargement des modèles, gabarit des obstacles,
  chute du joueur.
- `tests/sharpness.test.ts` : quand la netteté baisse, et quand elle remonte.

**Reproduire un bug signalé** : lancer avec la graine du rapport (`?seed=...`), puis écrire un
test dans `simulation.test.ts` qui rejoue la situation avec `sim.spawnObstacle(...)` et
`sim.spawnNotification(...)`.
