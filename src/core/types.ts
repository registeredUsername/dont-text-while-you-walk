import type {
  BoostId,
  Gesture,
  LevelDef,
  NotificationDef,
  ObstacleDef,
  SmearKind,
  TutorialStepDef,
} from '@/content/schemas';

/** Gestes reconnus par le module input. Le cœur décide de leur sens selon l'état du téléphone. */
export type { Gesture };

export type PhonePosition = 'down' | 'raising' | 'up' | 'lowering';

export interface ObstacleInstance {
  /** Identifiant unique dans la partie (sert au rendu). */
  uid: number;
  def: ObstacleDef;
  /** Couloir le plus à gauche occupé (0 à 2). */
  lane: number;
  /** Position absolue le long de la rue (u). */
  z: number;
  resolved: boolean;
  /** Il traverse : -1 = depuis les façades, 1 = depuis la chaussée. */
  from?: -1 | 1;
  /** Un ballon : il croisera le joueur à hauteur de tête, et non au ras du sol. */
  high?: boolean;
  /** Il arrive de derrière, et il a klaxonné. */
  honked?: boolean;
  /** Le joueur est rentré dedans. */
  hit?: boolean;
  /** Le chat d'un passage secret, quand il trotte devant le joueur. */
  leading?: boolean;
  /** Un des trois cadeaux au bout d'un niveau bonus. */
  gift?: boolean;
}

export interface NotificationInstance {
  uid: number;
  def: NotificationDef;
  text: string;
  /** Durée de vie totale et restante (s). */
  ttl: number;
  remaining: number;
  /** Instant du dernier tap resté sans suite (s) : le premier d'un double tap. */
  tappedAt: number;
  /** Le code à recopier, si c'est la réponse attendue. */
  code?: CodeEntry;
}

/** Un code à recopier sur le pavé affiché. */
export interface CodeEntry {
  /** Chiffres à taper, dans l'ordre. */
  digits: readonly string[];
  /** Touches du pavé, dans l'ordre d'affichage. */
  keys: readonly string[];
  /** Nombre de chiffres déjà tapés. Baisser le téléphone ne les efface pas. */
  typed: number;
}

/** L'étape du tutoriel en cours, pour l'affichage. */
export interface TutorialState {
  step: TutorialStepDef;
  /** Rang de l'étape (à partir de 0), et nombre d'étapes. */
  index: number;
  count: number;
  /** C'est le moment de montrer le geste : la rue s'est presque arrêtée. */
  prompt: boolean;
}

export interface GameStats {
  notificationsAnswered: number;
  notificationsWrong: number;
  notificationsMissed: number;
  collisions: number;
  /** Collisions par type d'obstacle (ex. combien de grand-mères bousculées). */
  collisionsByObstacle: Record<string, number>;
  nearMisses: number;
  pickups: number;
  /** Temps passé téléphone levé (s). */
  screenTime: number;
  /** Passages secrets empruntés, et souvenirs rapportés. */
  passages: number;
  souvenirs: number;
}

export interface Trip {
  level: LevelDef;
  /** Où se trouve l'arrivée (u, comme `distance`). */
  end: number;
  /** Chemin parcouru, de 0 à 1. */
  progress: number;
}

export interface ActiveBoost {
  id: BoostId;
  /** Durée restante et totale (s, en temps réel). */
  remaining: number;
  total: number;
}

/** Le niveau bonus derrière un passage secret. */
export interface BonusState {
  /** Son décor. */
  world: string;
  remaining: number;
  total: number;
  /** Ce que le joueur a ramassé, et ce qu'il lui faut pour que les cadeaux s'ouvrent. */
  collected: number;
  goal: number;
  /** Les cadeaux sont ouverts, et celui que le joueur a pris. */
  open: boolean;
  gift: ObstacleDef | null;
}

export interface GameState {
  seed: number;
  cityId: string;
  /** Temps de jeu écoulé (s). */
  time: number;
  /** Distance parcourue (u). */
  distance: number;
  /** Vitesse actuelle (u/s). */
  speed: number;
  /** Difficulté de 0 (début) à 1 (maximum). */
  difficulty: number;

  lane: number;
  previousLane: number;
  laneChangedAt: number;
  duckRemaining: number;
  /** Temps restant en l'air (s). 0 = au sol. */
  jumpRemaining: number;
  /** Le saut en cours : sa durée totale (s) et sa hauteur, 1 = un saut normal. */
  leap: { seconds: number; height: number };

  phone: {
    position: PhonePosition;
    /** 0 = baissé, 1 = levé. Sert à l'animation. */
    progress: number;
  };
  /** File de notifications. Index 0 = celle du dessus, la seule interactive. */
  notifications: NotificationInstance[];
  obstacles: ObstacleInstance[];

  lives: number;
  invulnerableRemaining: number;
  stress: number;

  score: number;
  combo: number;
  perfectStreak: number;
  stats: GameStats;
  /** Plus de vie : la partie est perdue. */
  over: boolean;
  /** Le trajet d'un niveau, null en mode infini. */
  trip: Trip | null;
  /** Le boost en cours. */
  boost: ActiveBoost | null;
  /** Ce qui couvre l'écran du téléphone. Tant qu'il n'est pas essuyé, il ne répond plus. */
  smear: SmearKind | null;
  /** Barres de réseau, de 0 à 3. Elles baissent à l'approche d'un passage secret. */
  signal: number;
  /** La rue s'est vidée pour un code : part du temps qu'il reste, de 1 à 0. 0 le reste du temps. */
  lull: number;
  /** Dans un niveau bonus : pas de réseau, pas de danger. */
  bonus: BonusState | null;
  /** Le grand final du trajet a commencé. */
  finale: boolean;
  /** Arrivé à destination : le joueur ralentit et s'arrête, plus rien ne peut lui arriver. */
  arrived: boolean;

  /** En pause : plus rien n'avance et les gestes sont ignorés. */
  paused: boolean;
  /** Compte à rebours avant la reprise (s). 0 quand la partie tourne. */
  resumeIn: number;
  /** null une fois le tutoriel fini, ou sans tutoriel. */
  tutorial: TutorialState | null;
  /** Quand et où la vraie partie a commencé : ce qui précède (le tutoriel) ne compte pas. */
  runStart: { time: number; distance: number };
}

/** Événements émis par la simulation à chaque pas. Le rendu s'en sert pour le feedback. */
export type GameEvent =
  | { type: 'phoneRaised' }
  | { type: 'phoneLowered' }
  | { type: 'laneChanged'; lane: number; from: number }
  | { type: 'laneBlocked'; direction: -1 | 1 }
  | { type: 'ducked' }
  | { type: 'jumped' }
  | { type: 'notificationArrived'; notification: NotificationInstance }
  | {
      type: 'notificationAnswered';
      notification: NotificationInstance;
      gesture: Gesture;
      correct: boolean;
      points: number;
    }
  /** Un pas vers la réponse : premier tap d'un « j'aime », chiffre juste ou faux d'un code. */
  | { type: 'answerProgress'; notification: NotificationInstance; correct: boolean }
  /** Le stress retombe d'un coup. */
  | { type: 'calmed' }
  | { type: 'notificationExpired'; notification: NotificationInstance }
  | { type: 'notificationOverflow' }
  | { type: 'stressOverflow' }
  | { type: 'collision'; obstacle: ObstacleInstance }
  | { type: 'nearMiss'; obstacle: ObstacleInstance; points: number }
  | { type: 'pickup'; obstacle: ObstacleInstance }
  | { type: 'lifeGained' }
  | { type: 'tutorialStepDone'; step: TutorialStepDef }
  | { type: 'tutorialEnded'; skipped: boolean }
  | { type: 'boostStarted'; boost: BoostId }
  | { type: 'boostEnded'; boost: BoostId }
  /** Un obstacle balayé par la trottinette. */
  | { type: 'swept'; obstacle: ObstacleInstance }
  /** Le joueur rebondit sur une flaque pas comme les autres. */
  | { type: 'bounced' }
  /** Quelqu'un arrive dans le dos du joueur. */
  | { type: 'honk'; obstacle: ObstacleInstance }
  /** De l'eau ou de la couleur sur l'écran, un doigt qui glisse dessus, et c'est essuyé. */
  | { type: 'smeared'; kind: SmearKind }
  | { type: 'smearTouched' }
  | { type: 'wiped'; kind: SmearKind; gesture: Gesture }
  /** Un pas de danse sur la piste, et le chat qui tourne (`followed` : virages pris avec lui). */
  | { type: 'danced'; steps: number }
  | { type: 'catTurned'; followed: number; lost: boolean }
  | { type: 'bonusStarted'; world: string }
  /** La jauge est pleine : les cadeaux du bout s'ouvrent. */
  | { type: 'giftsOpened' }
  | { type: 'giftTaken'; gift: ObstacleInstance }
  /** Retour en ville. `missing` : ce qu'il manquait pour ouvrir les cadeaux. */
  | { type: 'bonusEnded'; missing: number }
  | { type: 'finaleStarted' }
  | { type: 'arrived' }
  | { type: 'gameOver' };

export interface SimulationOptions {
  /** Invincible (debug). */
  god?: boolean;
  /**
   * Difficulté de départ, de 0 (début normal) à 1 (difficulté maximale dès la première
   * seconde). Pour tester les situations chargées sans attendre.
   */
  startDifficulty?: number;
  /** Commence par le tutoriel. La vraie partie démarre quand il se termine. */
  tutorial?: boolean;
  /** Le niveau à jouer. Sans lui : mode infini. */
  level?: LevelDef;
  /** Boosts débloqués : les seuls qu'on trouve dans la rue. */
  boosts?: readonly BoostId[];
  /** Le souvenir de la ville est déjà dans l'album. */
  hasSouvenir?: boolean;
}
