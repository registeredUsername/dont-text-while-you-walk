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
    invulnerableSeconds: 1.5,
    duckSeconds: 0.8,
    /** Durée d'un saut (s). On est protégé des obstacles « jump » pendant tout le saut. */
    jumpSeconds: 0.7,
  },

  answers: {
    /** Délai maximal entre les deux taps d'un « j'aime » (s). */
    doubleTapSeconds: 0.4,
    /** Code à recopier : nombre de chiffres, et nombre de touches sur le pavé. */
    codeDigits: 4,
    codeKeys: 6,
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
