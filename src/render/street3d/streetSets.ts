import type { CityDef } from '@/content/schemas';

/**
 * Composition du décor, ville par ville. La rue est faite de tronçons de 21 m qui reviennent en
 * boucle. Une ville sans décor à elle reçoit des blocs gris à ses couleurs. Les mondes des passages
 * secrets se composent de la même façon.
 *
 * Positions en mètres : `x` depuis le milieu du trottoir, `z` depuis le début du tronçon.
 */
export const CHUNK_LENGTH = 21;

/** Où se posent les façades : à gauche au bord du trottoir, à droite de l'autre côté de la rue. */
export const FACADE_X = { left: -2.7, right: 11.6 } as const;

/** Le sol de Genève, prêté aux villes sans décor. */
export const PLAIN_GROUND = 'assets/models/geneva/ground.glb';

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

/** Un véhicule qui repasse en boucle : tram, taxi, bus. */
export interface Vehicle {
  model: string;
  variant?: number;
  length: number;
  x: number;
  /** 1 = vient vers le joueur, -1 = part devant lui. */
  heading: 1 | -1;
  /** Vitesse (m/s), distance de départ et distance entre deux passages (m). */
  speed: number;
  start: number;
  every: number;
}

export interface StreetSet {
  /** Deux variantes : sans et avec passage piéton. */
  ground: string;
  /** Modèle et largeur (m) de chaque façade. */
  facades: Record<string, { model: string; width: number }>;
  chunks: StreetChunk[];
  traffic: Vehicle[];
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

const tram = { model: geneva('tram'), length: 14.6 };

/** Un monde secret : tout son décor tient dans deux tronçons, qui alternent. */
const world = (name: string): StreetSet => ({
  ground: `assets/models/worlds/${name}.glb`,
  facades: {},
  chunks: [
    { left: [], right: [], props: [] },
    { left: [], right: [], props: [], crosswalk: true },
  ],
  traffic: [],
  backdrop: `assets/models/worlds/${name}-horizon.glb`,
});

/** Ce qu'il faut savoir d'un endroit pour en dresser le décor. */
export type Place = Pick<CityDef, 'id'> & {
  colors: Pick<CityDef['colors'], 'sidewalk' | 'road' | 'laneLine' | 'skyline'>;
};

/** Les couleurs du sol des mondes secrets. Leur lumière est dans ambiences.ts. */
export const WORLDS: Readonly<Record<string, Place>> = {
  cloud: {
    id: 'cloud',
    colors: { sidewalk: '#e4f1fb', road: '#ffffff', laneLine: '#7fbfe8', skyline: '#ffffff' },
  },
  subway: {
    id: 'subway',
    colors: { sidewalk: '#c9beab', road: '#4c5058', laneLine: '#f2c94c', skyline: '#3a3d46' },
  },
  catacombs: {
    id: 'catacombs',
    colors: { sidewalk: '#b7a284', road: '#6b5b46', laneLine: '#e9c988', skyline: '#3a2c1c' },
  },
};

const newYork = (name: string): string => `assets/models/newyork/${name}.glb`;

/** Lampadaires en crosse et arbres roux, en bordure d'avenue. */
const avenue = (variant: 0 | 1): Prop[] => [
  { model: newYork('street-lamp'), x: 2.2, z: 3.4 },
  { model: newYork('tree'), x: 2.08, z: 13.6, variant },
  { model: newYork('street-lamp'), x: 2.2, z: 19.4 },
  { model: newYork('tree'), x: 10.3, z: 4.5, variant: 1 - variant },
  { model: newYork('tree'), x: 10.3, z: 15, variant },
];

const taxi = { model: newYork('taxi'), length: 4.5 };
const car = { model: newYork('car'), length: 4.5 };
const bus = { model: newYork('bus'), length: 9.3 };

const paris = (name: string): string => `assets/models/paris/${name}.glb`;

/** Platanes et candélabres, et sur l'autre trottoir la même chose en décalé. */
const boulevard = (variant: 0 | 1): Prop[] => [
  { model: paris('tree'), x: 2.08, z: 2.6, variant },
  { model: paris('street-lamp'), x: 2.12, z: 9.6 },
  { model: paris('tree'), x: 2.08, z: 14.6, variant: 1 - variant },
  { model: paris('tree'), x: 10.3, z: 5.4, variant },
  { model: paris('street-lamp'), x: 10.1, z: 11 },
  { model: paris('tree'), x: 10.3, z: 16.4, variant: 1 - variant },
];

const parisBus = { model: paris('bus'), length: 9.3 };
const roundCar = { model: paris('round-car'), length: 3.8 };
const parisCar = { model: paris('car'), length: 4.5 };

export const STREET_SETS: Readonly<Record<string, StreetSet>> = {
  geneva: {
    ground: geneva('ground'),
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
    traffic: [
      { ...tram, x: 4.35, heading: 1, speed: 8, start: 80, every: 190 },
      { ...tram, x: 7.75, heading: -1, speed: 10, start: 26, every: 260 },
    ],
    backdrop: geneva('backdrop'),
  },

  'new-york': {
    ground: newYork('ground'),
    facades: {
      tenement: { model: newYork('facade-tenement'), width: 8.4 },
      glass: { model: newYork('facade-glass'), width: 8.4 },
      deco: { model: newYork('facade-deco'), width: 8.4 },
      brownstone: { model: newYork('facade-brownstone'), width: 6.3 },
      loft: { model: newYork('facade-loft'), width: 6.3 },
      jazz: { model: newYork('facade-jazz'), width: 6.3 },
      corner: { model: newYork('facade-corner'), width: 6.3 },
    },
    chunks: [
      {
        left: ['brownstone', 'tenement', 'jazz'],
        right: ['loft', 'glass', 'corner'],
        props: [
          ...avenue(0),
          { model: newYork('hydrant'), x: 2.12, z: 6.2 },
          { model: newYork('trash-bags'), x: 2.2, z: 10.4 },
          { model: newYork('food-truck'), x: 3.95, z: 4.6 },
          { model: newYork('taxi'), x: 3.8, z: 14.6 },
        ],
      },
      {
        left: ['loft', 'deco', 'corner'],
        right: ['brownstone', 'tenement', 'jazz'],
        props: [
          ...avenue(1),
          { model: newYork('traffic-light'), x: 2.2, z: 7.4 },
          { model: newYork('news-boxes'), x: 2.2, z: 5 },
          { model: newYork('trash-bags'), x: 2.2, z: 17.2 },
          { model: newYork('car'), x: 3.8, z: 0.8, variant: 1 },
          { model: newYork('car'), x: 3.8, z: 14.2, variant: 2 },
        ],
        crosswalk: true,
      },
      {
        left: ['corner', 'glass', 'brownstone'],
        right: ['brownstone', 'deco', 'loft'],
        props: [
          ...avenue(0),
          { model: newYork('subway'), x: 2.08, z: 5.6 },
          { model: newYork('hydrant'), x: 2.12, z: 18.2 },
          { model: newYork('taxi'), x: 3.8, z: 2 },
          { model: newYork('car'), x: 3.8, z: 8.6, variant: 0 },
        ],
      },
    ],
    traffic: [
      { ...taxi, x: 5.95, heading: 1, speed: 9, start: 24, every: 130 },
      { ...car, x: 5.95, heading: 1, speed: 9, start: 46, every: 130, variant: 1 },
      { ...taxi, x: 5.95, heading: 1, speed: 9, start: 74, every: 130 },
      { ...bus, x: 5.95, heading: 1, speed: 9, start: 100, every: 130 },
      { ...taxi, x: 8.15, heading: -1, speed: 11, start: 12, every: 120 },
      { ...taxi, x: 8.15, heading: -1, speed: 11, start: 30, every: 120 },
      { ...car, x: 8.15, heading: -1, speed: 11, start: 62, every: 120, variant: 2 },
      { ...taxi, x: 8.15, heading: -1, speed: 11, start: 92, every: 120 },
    ],
    backdrop: newYork('backdrop'),
  },

  paris: {
    ground: paris('ground'),
    facades: {
      boulangerie: { model: paris('facade-boulangerie'), width: 8.4 },
      cafe: { model: paris('facade-cafe'), width: 8.4 },
      fromager: { model: paris('facade-fromager'), width: 6.3 },
      fleuriste: { model: paris('facade-fleuriste'), width: 6.3 },
      pharmacie: { model: paris('facade-pharmacie'), width: 6.3 },
      tabac: { model: paris('facade-tabac'), width: 6.3 },
    },
    chunks: [
      {
        left: ['fromager', 'boulangerie', 'tabac'],
        right: ['fleuriste', 'cafe', 'pharmacie'],
        props: [
          ...boulevard(0),
          { model: paris('morris'), x: 2.08, z: 5.4 },
          { model: paris('bench'), x: 2.1, z: 17 },
          { model: paris('round-car'), x: 3.75, z: 2.4, variant: 0 },
          { model: paris('car'), x: 3.8, z: 13.6, variant: 0 },
        ],
      },
      {
        left: ['fleuriste', 'cafe', 'pharmacie'],
        right: ['tabac', 'fromager', 'boulangerie'],
        props: [
          ...boulevard(1),
          { model: paris('fountain'), x: 2.12, z: 6.2 },
          { model: paris('kiosk'), x: 2.1, z: 17 },
          { model: paris('round-car'), x: 3.75, z: 3.6, variant: 1 },
          { model: paris('car'), x: 3.8, z: 14.4, variant: 1 },
        ],
        crosswalk: true,
      },
      {
        left: ['tabac', 'pharmacie', 'boulangerie'],
        right: ['cafe', 'tabac', 'fleuriste'],
        props: [
          ...boulevard(0),
          { model: paris('bench'), x: 2.1, z: 5.2 },
          { model: paris('morris'), x: 2.08, z: 18 },
          { model: paris('terrace'), x: -2.25, z: 8 },
          { model: paris('round-car'), x: 3.75, z: 9.4, variant: 2 },
        ],
      },
    ],
    traffic: [
      { ...parisBus, x: 5.95, heading: 1, speed: 8, start: 60, every: 170 },
      { ...roundCar, x: 5.95, heading: 1, speed: 8, start: 24, every: 170, variant: 0 },
      { ...parisCar, x: 5.95, heading: 1, speed: 8, start: 110, every: 170, variant: 1 },
      { ...roundCar, x: 8.15, heading: -1, speed: 10, start: 18, every: 140, variant: 1 },
      { ...parisCar, x: 8.15, heading: -1, speed: 10, start: 52, every: 140, variant: 0 },
      { ...roundCar, x: 8.15, heading: -1, speed: 10, start: 96, every: 140, variant: 2 },
    ],
    backdrop: paris('backdrop'),
  },

  cloud: world('cloud'),
  subway: world('subway'),
  catacombs: world('catacombs'),
};

/** Tous les modèles de décor, à charger au démarrage. */
export function sceneryModels(): string[] {
  const own = Object.values(STREET_SETS).flatMap((set) => [
    set.ground,
    ...Object.values(set.facades).map((f) => f.model),
    ...set.chunks.flatMap((chunk) => chunk.props.map((prop) => prop.model)),
    ...set.traffic.map((vehicle) => vehicle.model),
    set.backdrop,
  ]);
  return [PLAIN_GROUND, ...own];
}
