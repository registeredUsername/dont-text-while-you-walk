/**
 * Composition du décor, ville par ville. La rue est faite de tronçons de 21 m qui reviennent en
 * boucle. Une ville sans décor à elle reçoit des blocs gris à ses couleurs (New York).
 *
 * Positions en mètres : `x` depuis le milieu du trottoir, `z` depuis le début du tronçon.
 */
export const CHUNK_LENGTH = 21;

/** Où se posent les façades : à gauche au bord du trottoir, à droite de l'autre côté de la rue. */
export const FACADE_X = { left: -2.7, right: 11.6 } as const;

export const GROUND_MODEL = 'assets/models/street/ground.glb';

export interface Prop {
  model: string;
  x: number;
  z: number;
  variant?: number;
}

export interface StreetChunk {
  /** Façades de chaque côté, dans l'ordre où on les croise. Leurs largeurs totalisent 21 m. */
  left: string[];
  right: string[];
  props: Prop[];
  crosswalk?: boolean;
}

export interface Tram {
  x: number;
  /** 1 = vient vers le joueur, -1 = part devant lui. */
  heading: 1 | -1;
  /** Vitesse (m/s), distance de départ et distance entre deux passages (m). */
  speed: number;
  start: number;
  every: number;
}

export interface StreetSet {
  /** Modèle et largeur (m) de chaque façade. */
  facades: Record<string, { model: string; width: number }>;
  chunks: StreetChunk[];
  tram: { model: string; length: number; lines: Tram[] };
  backdrop: string;
}

const geneva = (name: string): string => `assets/models/geneva/${name}.glb`;

/** Platanes et candélabres en alternance, entre le trottoir et la chaussée. */
const kerb = (firstVariant: 0 | 1): Prop[] => [
  { model: geneva('tree'), x: 2.08, z: 3, variant: firstVariant },
  { model: geneva('street-lamp'), x: 2.08, z: 8.2 },
  { model: geneva('tree'), x: 2.08, z: 13.5, variant: 1 - firstVariant },
  { model: geneva('street-lamp'), x: 2.08, z: 18.7 },
  { model: geneva('tree'), x: 10.1, z: 6, variant: firstVariant },
  { model: geneva('tree'), x: 10.1, z: 16.5, variant: firstVariant },
];

export const STREET_SETS: Readonly<Record<string, StreetSet>> = {
  geneva: {
    facades: {
      pink: { model: geneva('facade-pink'), width: 8.4 },
      cream: { model: geneva('facade-cream'), width: 8.4 },
      green: { model: geneva('facade-green'), width: 8.4 },
      yellow: { model: geneva('facade-yellow'), width: 6.3 },
      blue: { model: geneva('facade-blue'), width: 6.3 },
      salmon: { model: geneva('facade-salmon'), width: 6.3 },
    },
    chunks: [
      {
        left: ['yellow', 'pink', 'blue'],
        right: ['green', 'salmon', 'blue'],
        props: kerb(0),
      },
      {
        left: ['cream', 'salmon', 'yellow'],
        right: ['yellow', 'pink', 'salmon'],
        props: kerb(1),
        crosswalk: true,
      },
      {
        left: ['blue', 'green', 'salmon'],
        right: ['cream', 'yellow', 'blue'],
        props: kerb(0),
      },
    ],
    tram: {
      model: geneva('tram'),
      length: 14.6,
      lines: [
        { x: 4.35, heading: 1, speed: 8, start: 80, every: 190 },
        { x: 7.75, heading: -1, speed: 10, start: 26, every: 260 },
      ],
    },
    backdrop: geneva('backdrop'),
  },
};

/** Tous les modèles de décor, à charger au démarrage. */
export function sceneryModels(): string[] {
  const own = Object.values(STREET_SETS).flatMap((set) => [
    ...Object.values(set.facades).map((f) => f.model),
    ...set.chunks.flatMap((chunk) => chunk.props.map((prop) => prop.model)),
    set.tram.model,
    set.backdrop,
  ]);
  return [GROUND_MODEL, ...own];
}
