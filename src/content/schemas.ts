import { z } from 'zod';

/**
 * Schémas du contenu du jeu. Les fichiers JSON de src/content/data sont validés au
 * démarrage et dans les tests : une faute de frappe dans un JSON fait échouer `npm test`,
 * pas la partie d'un joueur.
 *
 * Guide pour ajouter du contenu : docs/CONTENT_GUIDE.md
 */

/** Deux obstacles plus proches que ça (u) arrivent « en même temps » pour le joueur. */
export const SIMULTANEOUS_DZ = 4;

const id = z.string().regex(/^[a-z0-9-]+$/, 'identifiant : minuscules, chiffres et tirets');
const hexColor = z.string().regex(/^#[0-9a-fA-F]{6}$/, 'couleur au format #rrggbb');

/** Gestes que le module input reconnaît. */
export const gestureSchema = z.enum([
  'swipeLeft',
  'swipeRight',
  'swipeUp',
  'swipeDown',
  'tap',
  'longPress',
]);

/**
 * Réponses qu'une notification peut attendre. Trois ne sont pas de simples gestes, et c'est le
 * cœur qui les juge :
 * - swipeDown : ranger le téléphone ;
 * - doubleTap : deux taps rapprochés ;
 * - code : recopier un code, chiffre par chiffre, sur le pavé affiché.
 */
export const answerGestureSchema = z.enum([
  'swipeLeft',
  'swipeRight',
  'swipeDown',
  'tap',
  'doubleTap',
  'longPress',
  'code',
]);

/** Les boosts, voir GAME_CONFIG.boosts. */
export const boostSchema = z.enum(['airplane', 'espresso', 'scooter']);

export const obstacleSchema = z
  .object({
    id,
    /** Nom affiché sur le placeholder et dans les stats. */
    label: z.string().min(1),
    /** hazard = à éviter, pickup = à ramasser, passage = l'entrée d'un passage secret. */
    kind: z.enum(['hazard', 'pickup', 'passage']),
    /**
     * dodge = changer de couloir, duck = se baisser, jump = sauter (ou contourner s'il
     * reste un couloir libre), collect = passer dessus, enter = sans danger, mais il y a un truc.
     */
    response: z.enum(['dodge', 'duck', 'jump', 'collect', 'enter']),
    /** Bonus en hauteur : il faut sauter pour l'attraper. */
    high: z.boolean().optional(),
    /** Nombre de couloirs occupés (1 à 3). */
    width: z.number().int().min(1).max(3),
    /** Vitesse propre vers le joueur (u/s). 0 = immobile. */
    speed: z.number().min(0).default(0),
    /**
     * Longueur (u) de ce qui s'étend dans le sens de la marche. Il compte, et reste dans la rue, jusqu'à
     * ce que sa fin soit passée : un cratère se saute en entier. 0 = tout se joue d'un coup, quand le
     * joueur arrive dessus.
     */
    length: z.number().min(0).default(0),
    /** Clé d'asset : le rendu cherche le visuel avec cette clé (voir src/render/assetManifest.ts). */
    assetKey: z.string().min(1),
    /**
     * Il ne vient pas tout droit, voir src/core/motion.ts. crosses = il traverse le trottoir, bounces =
     * un ballon (à sauter ou à laisser passer au-dessus, selon le rebond), behind = il arrive dans le
     * dos du joueur, après un coup de klaxon ; `speed` est alors la vitesse à laquelle il le rattrape.
     */
    moves: z.enum(['crosses', 'bounces', 'behind']).optional(),
    /** Son klaxon ne s'entend pas : il n'y a pas d'air. Les flèches au sol, si. */
    silent: z.boolean().optional(),
    /** Passer à côté couvre l'écran du téléphone d'eau ou de couleur. Il faut l'essuyer. */
    splash: z.enum(['water', 'color']).optional(),
    /** Texte d'alerte montré au-dessus du téléphone levé quand l'obstacle approche. */
    warning: z.string().optional(),
    /** Bousculée, elle s'ajoute aux grand-mères du bilan. */
    granny: z.boolean().optional(),
    /** Vies perdues en cas de collision. */
    damage: z.number().int().min(0).default(1),
    /** Effet d'un bonus ramassé. */
    effect: z
      .object({
        heal: z.number().int().min(0).optional(),
        stress: z.number().optional(),
        score: z.number().int().optional(),
        boost: boostSchema.optional(),
        /** Vies de plus, même quand elles y sont toutes. */
        life: z.number().int().min(1).optional(),
        /** Un souvenir de la ville, à garder dans l'album. */
        souvenir: z.boolean().optional(),
        /** Ce qu'il compte dans la jauge d'un niveau bonus (1 par défaut). */
        worth: z.number().int().min(1).optional(),
      })
      .optional(),
  })
  .superRefine((o, ctx) => {
    if (o.response === 'duck' && o.width !== 3) {
      ctx.addIssue({
        code: 'custom',
        path: ['width'],
        message: 'un obstacle « duck » occupe les 3 couloirs',
      });
    }
    if (o.response === 'dodge' && o.width > 2) {
      ctx.addIssue({
        code: 'custom',
        path: ['width'],
        message: 'un obstacle « dodge » laisse au moins un couloir libre (width ≤ 2)',
      });
    }
    if (o.moves && o.response !== 'dodge') {
      ctx.addIssue({
        code: 'custom',
        path: ['moves'],
        message: '« moves » va avec response « dodge » : on peut toujours changer de couloir',
      });
    }
    if (o.kind === 'hazard' && o.length > 0 && o.response !== 'jump') {
      ctx.addIssue({
        code: 'custom',
        path: ['length'],
        message: 'un obstacle long (« length ») se saute : response « jump »',
      });
    }
    if (o.moves === 'behind' && o.speed === 0) {
      ctx.addIssue({
        code: 'custom',
        path: ['speed'],
        message: '« moves: behind » : sans vitesse, il ne rattraperait jamais le joueur',
      });
    }
    if ((o.kind === 'pickup') !== (o.response === 'collect')) {
      ctx.addIssue({
        code: 'custom',
        path: ['response'],
        message: 'kind « pickup » va avec response « collect », et seulement lui',
      });
    }
    if ((o.kind === 'passage') !== (o.response === 'enter')) {
      ctx.addIssue({
        code: 'custom',
        path: ['response'],
        message: 'kind « passage » va avec response « enter », et seulement lui',
      });
    }
  });

export const notificationSchema = z.object({
  id,
  category: z.enum(['family', 'work', 'spam', 'dating', 'social', 'system']),
  sender: z.string().min(1),
  /** Variantes de texte, une est tirée au hasard. */
  texts: z.array(z.string().min(1)).min(1),
  /** Geste qui constitue la bonne réponse. */
  expected: answerGestureSchema,
  /** Aide affichée sur la carte (utile au début, à retirer plus tard). */
  hint: z.string().optional(),
  /** Photo affichée sur la carte : une clé de src/render/assetManifest.ts. */
  image: z.string().min(1).optional(),
  /** Durée de vie en secondes en début de partie. */
  ttl: z.number().positive(),
  points: z.number().int().min(0),
  /** 1 = dès le début, 3 = fin de partie. */
  difficulty: z.number().int().min(1).max(3),
  stressOnExpire: z.number().min(0).default(1),
  stressOnWrong: z.number().min(0).default(1),
  /** Bien traité, il remet la jauge de stress à zéro. */
  calms: z.boolean().default(false),
  /** Les suites : un autre message, qui dépend de la réponse du joueur. */
  followUps: z
    .array(
      z.object({
        /** right = bien traité, wrong = mauvaise réponse, missed = ignoré. */
        on: z.enum(['right', 'wrong', 'missed']),
        send: id,
        /** Délai avant la suite (s). */
        after: z.number().positive(),
      }),
    )
    .default([]),
  /** Famille de messages, comptée au fil de la partie : `evening`, `spam`, `like`. */
  tag: id.optional(),
  /** Arrive quand le joueur a bien traité `count` messages de cette famille. */
  trigger: z.object({ tag: id, count: z.number().int().min(2) }).optional(),
});

export const laneSchema = z.union([z.literal(0), z.literal(1), z.literal(2), z.literal('random')]);

export const patternSchema = z.object({
  id,
  /** Difficulté (0 à 1) à partir de laquelle le pattern peut sortir. */
  minDifficulty: z.number().min(0).max(1).default(0),
  weight: z.number().positive().default(1),
  spawns: z
    .array(
      z.object({
        obstacle: id,
        /** Couloir de gauche (0), du milieu (1), de droite (2), ou au hasard. */
        lane: laneSchema,
        /** Décalage en profondeur par rapport au début du pattern (u). */
        dz: z.number().min(0).default(0),
      }),
    )
    .min(1),
});

/** L'heure et le temps qu'il fait, voir src/render/street3d/ambiences.ts. */
export const lightSchema = z.enum(['day', 'rain', 'dusk', 'night']);

/** Un niveau : un trajet avec une arrivée, au lieu du mode infini. */
export const levelSchema = z
  .object({
    id,
    title: z.string().min(1),
    /** La situation, en une phrase. */
    brief: z.string().min(1),
    /** Distance jusqu'à l'arrivée (u). Compter 10 à 20 u par seconde. */
    length: z.number().min(200),
    /** Difficulté au départ et à l'arrivée, sur la courbe de la ville (0 à 1). */
    from: z.number().min(0).max(1),
    to: z.number().min(0).max(1),
    light: lightSchema.default('day'),
    /** L'heure du départ, sur le téléphone du joueur. */
    clock: z
      .string()
      .regex(/^\d{1,2}:\d{2}$/, 'une heure comme 9:05')
      .default('9:41'),
    /** Batterie du téléphone au départ et à l'arrivée (%). */
    battery: z.tuple([z.number().min(1).max(100), z.number().min(1).max(100)]).optional(),
    /** Où l'on arrive : une clé `arrival.*` de src/render/assetManifest.ts. */
    arrival: id,
    /** Part des messages à traiter pour l'étoile du téléphone (0 à 1). */
    replies: z.number().min(0).max(1),
    /** Le grand final : la rue change de foule sur la fin du trajet. */
    finale: z
      .object({
        name: z.string().min(1),
        text: z.string().min(1),
        /** Où il commence, en part du trajet. */
        from: z.number().min(0.3).max(0.95),
        patterns: z.array(patternSchema).min(1),
      })
      .optional(),
  })
  .refine(({ from, to }) => to >= from, {
    path: ['to'],
    message: 'un niveau ne devient pas plus facile en route (to ≥ from)',
  });

/** Un passage secret, et le niveau bonus où il mène. Un par ville, un geste par ville. */
export const passageSchema = z.object({
  /** Ce qu'on en voit dans la rue : un obstacle de `kind` « passage ». */
  door: id,
  /**
   * bounce = sauter dessus, puis sauter encore pendant le rebond ; edge = pousser plus loin que le
   * bord du trottoir ; duck = se baisser juste au-dessus ; scan = passer dessus téléphone levé ; dance =
   * changer de couloir plusieurs fois dessus ; header = sauter dessous ; follow = le suivre ; land =
   * sauter, et retomber pile dessus.
   */
  enter: z.enum(['bounce', 'edge', 'duck', 'scan', 'dance', 'header', 'follow', 'land']),
  /** Le nom de l'endroit, ce qu'on en dit dans l'album, et l'indice avant de l'avoir trouvé. */
  name: z.string().min(1),
  text: z.string().min(1),
  hint: z.string().min(1),
  /** Décor du niveau bonus, voir src/render/street3d/streetSets.ts. */
  world: id,
  /** Ce qu'on y ramasse, au sol et en l'air, et le gros lot. */
  item: id,
  highItem: id,
  bigItem: id,
  /** Un des trois cadeaux du bout : ce qu'on rapporte dans l'album, et ce qu'on en dit. */
  souvenir: id,
  souvenirText: z.string().min(1),
  seconds: z.number().min(10),
});

/**
 * Une figure des niveaux bonus, dessinée en texte : une ligne par pas, un caractère par couloir. `o` =
 * un objet, `^` = un objet en l'air, `*` = le gros lot, `.` = rien, et `???` = un objet quelque part sur
 * la ligne. Le jeu la retourne une fois sur deux.
 */
export const figureSchema = z.object({
  id,
  rows: z
    .array(z.string().regex(/^([.o^*]{3}|\?{3})$/, 'trois cases par ligne : . o ^ * ou ???'))
    .min(2),
});

export const citySchema = z.object({
  id,
  name: z.string().min(1),
  description: z.string(),
  colors: z.object({
    sky: hexColor,
    skyline: hexColor,
    sidewalk: hexColor,
    road: hexColor,
    laneLine: hexColor,
  }),
  curve: z.object({
    /** Secondes pour passer de la difficulté 0 à 1. */
    rampSeconds: z.number().positive(),
    speedStart: z.number().positive(),
    speedMax: z.number().positive(),
    /** Écart entre deux patterns (u), au début et au maximum de difficulté. */
    patternGapStart: z.number().positive(),
    patternGapMin: z.number().positive(),
    /** Intervalle moyen entre deux notifications (s). */
    notificationIntervalStart: z.number().positive(),
    notificationIntervalMin: z.number().positive(),
    /** Facteur appliqué aux durées de vie des notifs à difficulté maximale. */
    ttlScaleEnd: z.number().positive().max(1),
  }),
  patterns: z.array(patternSchema).min(1),
  /** Identifiants des notifications possibles dans cette ville. */
  notifications: z.array(id).min(1),
  /** Les trajets de la ville, dans l'ordre. Le dernier débloque la ville suivante. */
  levels: z.array(levelSchema).min(1),
  passage: passageSchema.optional(),
  /** Ce que cette ville a de nouveau à apprendre, annoncé tant que le premier niveau n'est pas fini. */
  novelty: z.object({ title: z.string().min(1), text: z.string().min(1) }).optional(),
  /** Quand il pleut, une rafale mouille l'écran toutes les `every` secondes (de... à...). */
  monsoon: z.object({ every: z.tuple([z.number().positive(), z.number().positive()]) }).optional(),
  /** On y pèse autre chose qu'ailleurs : durée (s) et hauteur d'un saut, 1 = la hauteur habituelle. */
  gravity: z
    .object({ jumpSeconds: z.number().min(0.4).max(3), jumpHeight: z.number().min(0.5).max(4) })
    .optional(),
});

/** Une étape du tutoriel : quelque chose arrive, le joueur apprend le geste qui va avec. */
export const tutorialStepSchema = z.object({
  id,
  /** Ce qu'il faut faire, en quelques mots. Le geste, lui, est montré par un doigt animé. */
  caption: z.string().min(1),
  /** avoid = éviter l'obstacle, raise / lower = lever / baisser le téléphone, answer = répondre. */
  goal: z.enum(['avoid', 'raise', 'answer', 'lower']),
  /** Gestes acceptés pendant l'étape, dans l'ordre où le doigt les montre. */
  gestures: z.array(gestureSchema).min(1),
  /** Obstacle ou message qui arrive au début de l'étape. Sinon, celui de l'étape d'avant reste. */
  obstacle: id.optional(),
  notification: id.optional(),
});

export type Gesture = z.infer<typeof gestureSchema>;
export type AnswerGesture = z.infer<typeof answerGestureSchema>;
export type ObstacleDef = z.infer<typeof obstacleSchema>;
export type NotificationDef = z.infer<typeof notificationSchema>;
export type PatternDef = z.infer<typeof patternSchema>;
export type CityDef = z.infer<typeof citySchema>;
export type LevelDef = z.infer<typeof levelSchema>;
export type Light = z.infer<typeof lightSchema>;
export type PassageDef = z.infer<typeof passageSchema>;
export type FigureDef = z.infer<typeof figureSchema>;
export type BoostId = z.infer<typeof boostSchema>;
export type SmearKind = NonNullable<ObstacleDef['splash']>;
export type Lane = z.infer<typeof laneSchema>;
export type TutorialStepDef = z.infer<typeof tutorialStepSchema>;
