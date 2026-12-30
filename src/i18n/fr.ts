/** « Une perche » au milieu d'une phrase : « une perche ». */
const lowerFirst = (text: string): string => text.charAt(0).toLowerCase() + text.slice(1);

/**
 * Textes de l'interface. Une seule langue pour l'instant : pour traduire, dupliquer ce
 * fichier (en.ts) et choisir la langue au démarrage.
 * Les textes des notifications sont dans src/content/data/notifications.json.
 */
export const STRINGS = {
  title: "Don't text\nwhile you walk",
  best: 'Record',
  yes: 'oui',
  no: 'non',
  go: "C'est parti",
  endless: 'Mode infini',
  endlessGoal: 'Le plus loin possible',
  /** Où l'on en est : « Genève · 1/3 ». */
  levelOf: (city: string, rank: number, count: number): string => `${city} · ${rank}/${count}`,
  starCount: (won: number, total: number): string =>
    `${won} étoile${won > 1 ? 's' : ''} sur ${total}`,
  goals: {
    arrival: 'Arriver entier',
    phone: (percent: number): string => `Traiter ${percent} % des messages`,
    street: 'Ne bousculer personne',
  },
  levelResult: {
    arrived: (title: string): string => `${title} : arrivé !`,
    failed: 'Presque...',
    score: (score: string): string => `${score} points`,
    walked: (percent: number): string => `${percent} % du chemin`,
    next: 'Suite',
    yes: 'oui',
    no: 'non',
    hits: (count: number): string =>
      count === 0 ? 'aucun choc' : `${count} choc${count > 1 ? 's' : ''}`,
  },
  locked: 'verrouillé',
  unlockCity: (previous: string): string => `Termine ${previous} pour y aller`,
  moreCities: 'Plus loin, il n’y a plus de trottoir.',
  arrived: 'Arrivé !',
  /** Ce qui vient de s'ouvrir, annoncé au bilan. */
  news: {
    city: (city: string): string => `Nouvelle destination : ${city}`,
    endless: (city: string): string => `${city} : mode infini ouvert`,
    boost: (name: string): string => `Nouveau boost : ${name}`,
    photo: (name: string): string => `Nouvelle photo : ${name}`,
    souvenir: (name: string): string => `Nouveau souvenir : ${lowerFirst(name)}`,
  },
  apps: {
    map: 'Plan',
    photos: 'Photos',
    boosts: 'Boosts',
    records: 'Records',
    settings: 'Réglages',
    tutorial: 'Gestes',
  },
  nextTrip: 'Prochain trajet',
  travelTo: 'Direction',
  boosts: {
    airplane: { name: 'Mode avion', effect: 'Plus aucun message' },
    espresso: { name: 'Double expresso', effect: 'Tout ralentit, sauf toi' },
    scooter: { name: 'Trottinette', effect: 'Rien ne t’arrête' },
  },
  boostsPage: { tip: 'Ils traînent sur le trottoir. Passe dessus.' },
  photos: {
    tip: 'Quand ton réseau faiblit, ouvre l’œil : un passage est tout près.',
    missing: 'Pas encore trouvé',
    locked: 'Va d’abord y faire un tour.',
    noSouvenir: 'Un souvenir t’attend au bout, parmi les cadeaux.',
  },
  /** Ceux qu'on bouscule en trottinette. */
  swept: ['Pardon !', 'Désolé !', 'Oups !', 'Excusez-moi !'],
  /** Sur la flaque de Genève. */
  bounce: 'Boing !',
  bonus: {
    kicker: 'Passage secret',
    goal: 'Remplis la jauge, il y a des cadeaux au bout.',
    gauge: (collected: number, goal: number): string => `Cadeaux : ${collected}/${goal}`,
    opened: 'Jauge pleine !',
    choose: 'Choisis ton cadeau',
    souvenir: (name: string): string => `Souvenir : ${lowerFirst(name)}`,
    missing: (count: number): string => `Il en manquait ${count}`,
  },
  finale: 'Grand final',
  /** La rue s'est vidée, le temps de recopier un code. Bien recopié, il remet le stress à zéro. */
  lull: 'Voie libre',
  calmed: 'Zéro stress',
  novelty: 'Nouveau',
  /** Sur l'écran du téléphone, quand il est couvert d'eau ou de couleur. */
  wipe: '← Essuie →',
  dance: ['Un...', 'Deux...', 'Trois !'],
  intro: {
    /** Les heures du réveil. La dernière est celle où l'on se lève vraiment. */
    times: ['8:47', '8:52', '8:57', '9:05'],
    alarm: 'Réunion à 9 h',
    snooze: 'Encore 5 minutes',
    late: 'La réunion a commencé.',
    unread: (count: number): string => `${count} message${count > 1 ? 's' : ''} non lus`,
    messages: [
      { sender: 'Le chef', text: 'On t’attend.', color: '#264653', sound: 'notif.work' },
      {
        sender: 'Maman',
        text: 'Tu as pris ton écharpe ?',
        color: '#e76f51',
        sound: 'notif.family',
      },
      { sender: 'Le chef', text: 'Tu es où ?', color: '#264653', sound: 'notif.work' },
      {
        sender: 'Groupe Famille',
        text: 'Mamie : « ALLO »',
        color: '#2a9d8f',
        sound: 'notif.social',
      },
      { sender: 'Promo Flash', text: 'Dernière chance !!!', color: '#8d8d8d', sound: 'notif.spam' },
      { sender: 'Le chef', text: 'Tu es bien réveillé ?', color: '#264653', sound: 'notif.work' },
      { sender: 'Sacha', text: 'On a matché !', color: '#e63977', sound: 'notif.dating' },
      { sender: 'Maman', text: 'Réponds à ta mère', color: '#e76f51', sound: 'notif.family' },
    ],
  },
  /** La fin du jeu, sur un banc, tout au bout de la Lune. */
  ending: {
    time: '21:20',
    battery: 'Batterie : 1 %',
    message: {
      sender: 'Maman',
      text: 'Lève la tête ! Je te fais signe avec ma lampe.',
      color: '#e76f51',
    },
    lines: ['Tiens.', 'Tout le monde est là.'],
    title: 'Fin',
    summary: (distance: string, answered: string, grannies: number): string =>
      `${distance} de trottoir, ${answered} messages, ` +
      (grannies === 0
        ? 'et pas une seule grand-mère bousculée.'
        : `et ${grannies} grand-mère${grannies > 1 ? 's' : ''} bousculée${grannies > 1 ? 's' : ''}.`),
    /** Ce qu'il reste à trouver. */
    left: (stars: number, photos: number, souvenirs: number): string => {
      const missing = [
        ...(stars > 0 ? [`${stars} étoile${stars > 1 ? 's' : ''}`] : []),
        ...(photos > 0 ? [`${photos} photo${photos > 1 ? 's' : ''}`] : []),
        ...(souvenirs > 0 ? [`${souvenirs} souvenir${souvenirs > 1 ? 's' : ''}`] : []),
      ];
      const last = missing.pop();
      if (!last) return 'Tu as tout trouvé. Maintenant, va marcher.';
      return `Il te manque ${missing.length > 0 ? `${missing.join(', ')} et ${last}` : last}.`;
    },
    go: 'Rentrer à pied',
  },
  skipTutorial: 'Passer',
  tutorialEnd: 'À toi de jouer !',
  cheers: ['Bien !', 'Joli !', 'Bravo !', 'Parfait !'],
  settings: {
    sound: 'Bruitages',
    music: 'Musique',
    vibration: 'Vibrations',
    leftHanded: 'Mode gaucher',
    calm: 'Moins de secousses',
  },
  settingsPage: {
    testing: 'Réglages de test',
    startLevel: 'Départ',
    invincible: 'Invincible',
    intro: "Revoir l'intro",
    ending: 'Revoir la fin',
    erase: 'Effacer ma progression',
    eraseWarning: 'Étoiles, villes et records seront perdus, pour de bon.',
    unlockAll: 'Tout débloquer',
    slowdowns: 'Ralentissements',
    noSlowdown: 'Aucun pour l’instant.',
    slowdown: (place: string, seconds: number, fps: number): string =>
      `${place}, à ${Math.round(seconds)} s : ${Math.round(fps)} images/s`,
    eraseConfirm: 'Tout effacer',
    keep: 'Garder',
  },
  install: {
    title: 'Installe le jeu',
    short: 'Plein écran, sans réseau.',
    perks: ['Plein écran', 'Marche sans réseau', 'Tes scores restent sur ton téléphone'],
    action: 'Installer',
    later: 'Plus tard, je veux jouer',
    continue: 'Jouer',
    guideTitle: 'Encore trois gestes',
    ios: [
      { icon: 'share', text: 'Touche « Partager ». S’il se cache, il est derrière ⋯' },
      { icon: 'addHome', text: 'Fais défiler, puis « Sur l’écran d’accueil »' },
      { icon: 'check', text: 'Touche « Ajouter », puis ouvre le jeu depuis ton écran d’accueil' },
    ],
    iosNote:
      'Fais-le avant de jouer : tes scores d’ici ne suivront pas. Pas de « Sur l’écran d’accueil » ? Ouvre cette page dans Safari.',
    android: [
      { icon: 'more', text: 'Ouvre le menu ⋮ du navigateur' },
      { icon: 'addHome', text: '« Installer l’application », ou « Ajouter à l’écran d’accueil »' },
      { icon: 'check', text: 'Ouvre le jeu depuis ton écran d’accueil' },
    ],
    androidNote: 'Rien de tel dans le menu ? Ouvre cette page dans Chrome.',
    doneTitle: "C'est installé",
    done: 'Le jeu t’attend sur ton écran d’accueil. Tu peux fermer cette page, ou continuer ici.',
  },
  records: {
    empty: 'Aucun score pour l’instant. Va marcher.',
    lifetime: 'Depuis le début',
    runs: 'Trajets',
    distance: 'Distance',
    answered: 'Messages traités',
    missed: 'Messages ratés',
    collisions: 'Chocs',
    grannies: 'Grand-mères bousculées',
    screen: 'Temps passé sur l’écran',
  },
  result: {
    distance: 'Distance',
    answered: 'Messages traités',
    missed: 'Messages ratés',
    collisions: 'Chocs',
    screenTime: 'Temps d’écran',
    ranked: (rank: number): string => `${rank}e meilleur score`,
  },
  back: 'Retour',
  paused: 'Pause',
  resume: 'Reprendre',
  restart: 'Recommencer',
  quit: 'Quitter',
  gameOver: 'Fin du trajet',
  retry: 'Rejouer',
  menu: 'Accueil',
  newBest: 'Nouveau record !',
  testMode: 'Mode test : score non enregistré',
  nearMiss: 'Ouf !',
  phoneSmashed: 'Trop de stress !',
  stackFull: 'File pleine !',
  contentError: 'Erreur dans le contenu du jeu',
  loading: 'Chargement de la rue…',
  noWebgl: "Impossible d'afficher la rue en 3D sur cet appareil",
} as const;

/** Titre humoristique de fin de partie selon le style de jeu. */
export function endTitle(screenRatio: number, collisions: number, grannies: number): string {
  if (grannies >= 2) return 'Terreur des trottoirs';
  if (screenRatio > 0.6) return 'Zombie du scroll';
  if (screenRatio < 0.15) return 'Piéton modèle (mais ta mère attend ta réponse)';
  if (collisions === 0) return 'Ninja urbain';
  return 'Citadin connecté';
}
