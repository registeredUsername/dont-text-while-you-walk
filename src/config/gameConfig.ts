/**
 * Réglages globaux du jeu. Tout ce qui se règle « au ressenti » pendant les playtests vit ici
 * (ou dans les JSON de src/content/data pour ce qui dépend d'une ville).
 *
 * Unités : les distances sont en « unités de jeu » (u), pas en mètres. Elles sont choisies
 * pour que les obstacles mettent 3 à 7 secondes à traverser l'écran.
 */
export const GAME_CONFIG = {
  /** Nombre de couloirs sur le trottoir. */
  lanes: 3,
  startLane: 1,
  /** Pas de simulation fixe (secondes). */
  fixedDt: 1 / 60,
  /** Distance devant le joueur à laquelle les obstacles apparaissent (u). */
  viewDistance: 70,
  /** Calme au démarrage : premier obstacle à cette distance (u). */
  firstObstacleAt: 60,
  /** Délai avant la première notification (s). */
  firstNotificationAfter: 2.5,

  phone: {
    /** Durée pour lever ou baisser le téléphone (s). */
    transitionSeconds: 0.15,
    /** Nombre maximum de notifications en attente. Au-delà : stress. */
    maxStack: 5,
    /** Une collision fait baisser le téléphone d'un coup. */
    collisionLowersPhone: true,
  },

  player: {
    lives: 3,
    maxLives: 3,
    /** Les cœurs offerts passent ce maximum, jusqu'ici. */
    lifeCap: 5,
    invulnerableSeconds: 1.5,
    duckSeconds: 0.8,
    /** Durée d'un saut (s). On est protégé des obstacles « jump » pendant tout le saut. */
    jumpSeconds: 0.7,
    /** Un tap juste avant de retomber compte pour le saut suivant (s). */
    jumpBuffer: 0.2,
  },

  answers: {
    /** Délai maximal entre les deux taps d'un « j'aime » (s). */
    doubleTapSeconds: 0.4,
    /** Code à recopier : nombre de chiffres, et nombre de touches sur le pavé. */
    codeDigits: 4,
    codeKeys: 6,
  },

  /** L'accalmie : la rue se vide devant un code à recopier. */
  lull: {
    /** Le temps de le recopier (s). */
    seconds: 6,
    /** Un peu avant, les autres messages se taisent (s). */
    hush: 1.5,
    /** Quand y penser pour la première fois, puis après la précédente (s). */
    first: [12, 26],
    every: [28, 45],
  },

  stress: {
    max: 10,
    /** Baisse de la jauge par seconde quand la file de notifs est vide. */
    decayPerSecond: 0.5,
    /** Stress ajouté quand une notif arrive alors que la file est pleine. */
    overflowPenalty: 1,
  },

  score: {
    /** Points par unité parcourue. */
    pointsPerUnit: 0.2,
    nearMissBonus: 25,
    /** Fenêtre (s) pour qu'un changement de couloir compte comme un frôlement. */
    nearMissWindow: 0.3,
    /** Seuils de combo et multiplicateurs associés. */
    comboSteps: [0, 5, 15, 30],
    comboMultipliers: [1, 2, 3, 5],
  },

  /** Une vie regagnée toutes les N notifs parfaites d'affilée. */
  healEveryPerfectNotifications: 10,

  /**
   * Les boosts, ramassés dans la rue. Chacun coupe un des deux mondes, ou ralentit le tout. `stars` :
   * étoiles à gagner pour qu'il apparaisse. `seconds` : durée de l'effet.
   */
  boosts: {
    /** Mode avion : plus aucun message n'arrive, et ceux qui attendent n'expirent plus. */
    airplane: { stars: 2, seconds: 8 },
    /** Double expresso : la rue passe au ralenti, pas toi. */
    espresso: { stars: 5, seconds: 6, pace: 0.5 },
    /** Trottinette : vite, et rien ne t'arrête. */
    scooter: { stars: 8, seconds: 6, speed: 1.6 },
  },
  /** Temps entre deux boosts (s), et place libre autour (u). */
  boostEvery: { min: 24, max: 38, clearance: 9 },

  /** Les passages secrets et leur niveau bonus. */
  passages: {
    /** Où se cache celui d'un niveau, en part du trajet. */
    along: [0.35, 0.58],
    /** En mode infini : distance avant le premier, puis entre deux (u). */
    first: [420, 700],
    every: [1300, 1800],
    /**
     * La rue se vide autour du passage (u avant, u après) : le temps d'y venir, et d'en retomber. Plus
     * longtemps s'il faut danser, suivre quelqu'un, ou prendre son élan.
     */
    clear: { usual: [20, 26], dance: [20, 40], follow: [20, 112], land: [38, 26] },
    /** Distances (u) où le réseau perd une barre. */
    signal: [320, 210, 110],
    /** Rebond sur la flaque : durée en l'air (s) et hauteur, 1 = un saut normal. */
    bounce: { seconds: 1.15, height: 2 },
    /** On peut se glisser dans un passage du bord un peu avant d'y être (u). */
    edge: 7,
    /** Pas de côté à faire sur la piste de danse. */
    danceSteps: 3,
    /**
     * Suivre le chat : son avance (u), la distance entre deux virages, le nombre de virages à prendre
     * avec lui, et ceux qu'on peut rater.
     */
    follow: { lead: 11, stride: 21, turns: 4, misses: 1 },
  },
  /** Un véhicule klaxonne quand il va rattraper le joueur dans cette distance (u). */
  honkDistance: 32,

  /** Le niveau bonus : on ne risque rien, on ramasse, et il y a des cadeaux au bout. */
  bonus: {
    /** Vitesse à l'entrée, et à la sortie (u/s). */
    speed: { start: 15, end: 19 },
    /** Chemin libre avant la première figure (u). */
    start: 22,
    /** Écart entre deux lignes d'une figure, et entre deux figures (u). */
    gap: 4.5,
    between: 10,
    /** Ce qu'il faut ramasser pour ouvrir les cadeaux, en part du meilleur parcours possible. */
    goal: 0.6,
    /** Le meilleur parcours change de couloir au plus tous les... (u). */
    stride: 4,
    /** Le temps de choisir son cadeau (u), puis de l'avoir en main avant de rentrer (s). */
    beforeGifts: 30,
    afterGifts: 1.1,
    /** Les cadeaux de tous les mondes, dans obstacles.json. Les points remplacent un souvenir déjà trouvé. */
    gifts: { heart: 'gift-heart', points: 'gift-points' },
    /** Répit au retour dans la rue (s), et distance libre (u). */
    grace: 2,
    clearDistance: 45,
  },

  /** Fin d'un niveau : la voie est libre sur les derniers mètres (u), puis on freine (u/s²). */
  arrival: {
    clearDistance: 26,
    braking: 11,
  },

  /** Compte à rebours avant de repartir (« 3, 2, 1 »), le temps de se remettre en position. */
  pause: {
    beats: 3,
    beatSeconds: 0.8,
  },

  /**
   * Tutoriel : la rue ralentit puis s'arrête tant que le geste n'est pas fait. Les distances sont
   * en secondes de marche avant le choc, pour convenir à toutes les villes.
   */
  tutorial: {
    /** Un obstacle apparaît à cette distance. */
    spawnSeconds: 3.2,
    /** La rue s'arrête à cette distance. Moins qu'un saut ou qu'un accroupissement. */
    holdSeconds: 0.45,
    /** Longueur du ralenti qui précède l'arrêt. */
    slowSeconds: 0.6,
    /** Quand un message attend, la rue s'arrête en douceur sur cette durée. */
    messageSlowSeconds: 1.2,
    /** Le geste à faire est montré quand l'allure tombe sous ce seuil (0 à 1). */
    promptPace: 0.25,
  },

  /**
   * Reconnaissance des gestes, en pixels du jeu (le jeu fait 720 px de large,
   * mis à l'échelle de l'écran) et en millisecondes.
   */
  gestures: {
    swipeMinDistance: 50,
    swipeMaxDuration: 400,
    tapMaxDistance: 18,
    tapMaxDuration: 250,
    longPressDuration: 450,
  },
};

export type GameConfig = typeof GAME_CONFIG;
