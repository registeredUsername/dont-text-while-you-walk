import type { CityDef, Light } from '@/content/schemas';

/** L'heure et le temps qu'il fait : ciel, brume, lumières. Les modèles, eux, ne changent pas. */
export interface Ambience {
  sky: string;
  /** Où la brume commence et où elle cache tout (m). */
  fog: [near: number, far: number];
  sun: { color: number; intensity: number; from: [x: number, y: number, z: number] };
  /** Lumière diffuse : celle du ciel, et celle que renvoie le sol. */
  air: { above: number; below: number; intensity: number };
  /** Un lampadaire au-dessus du joueur (0 = éteint) : la nuit, on doit voir les obstacles. */
  lamp: number;
  /** Teinte du fond peint. */
  tint: number;
  /** Teinte des mains du joueur, que l'écran du téléphone éclaire aussi. */
  hands: number;
  /** Vitrines, fenêtres et enseignes allumées. */
  glow: boolean;
  rain: boolean;
  /** Sous l'eau : des bulles montent. */
  bubbles?: boolean;
  /** Dessiné en gros pixels : nombre de points en largeur. */
  pixels?: number;
}

/** Le soleil vient de la droite, derrière le joueur : façades de gauche et obstacles éclairés. */
export const DAY: Omit<Ambience, 'sky'> = {
  fog: [30, 260],
  sun: { color: 0xfff3dc, intensity: 2, from: [3, 6, 5] },
  air: { above: 0xffffff, below: 0xd8cbb8, intensity: 2 },
  lamp: 0,
  tint: 0xffffff,
  hands: 0xffffff,
  glow: false,
  rain: false,
};

const AMBIENCES: Readonly<Record<Exclude<Light, 'day'>, Ambience>> = {
  rain: {
    sky: '#93a5b3',
    fog: [12, 150],
    sun: { color: 0xdfeaf2, intensity: 0.7, from: [2, 6, 3] },
    air: { above: 0xd5e1ea, below: 0x8d8f98, intensity: 2.3 },
    lamp: 0,
    tint: 0xb9c7d2,
    hands: 0xdde5ec,
    glow: true,
    rain: true,
  },
  dusk: {
    sky: '#f4ab86',
    fog: [24, 230],
    sun: { color: 0xffa266, intensity: 2.3, from: [5, 2.4, 3] },
    air: { above: 0xffdcc8, below: 0x9a7f98, intensity: 1.7 },
    lamp: 0,
    tint: 0xffcdb4,
    hands: 0xffdcc6,
    glow: true,
    rain: false,
  },
  night: {
    sky: '#212d52',
    fog: [16, 170],
    sun: { color: 0xc4cfff, intensity: 1.25, from: [-1.5, 3.5, 5] },
    air: { above: 0x7d90cc, below: 0x3a3d58, intensity: 1.6 },
    lamp: 18,
    tint: 0x5d6da6,
    hands: 0xa9b4de,
    glow: true,
    rain: false,
  },
};

/** Le soleil de la Lune : rien ne l'adoucit, et le ciel reste noir. On allume donc à toute heure. */
const AIRLESS: Ambience = {
  sky: '#0b0e20',
  fog: [44, 210],
  sun: { color: 0xfffaf0, intensity: 2.5, from: [4, 5, 4] },
  air: { above: 0xc9ccec, below: 0x8f8bb0, intensity: 1.35 },
  lamp: 0,
  tint: 0xffffff,
  hands: 0xffffff,
  glow: true,
  rain: false,
};

/** Là où l'heure ne fait pas ce qu'elle fait ailleurs. */
const PECULIAR: Readonly<Record<string, Partial<Record<Light, Ambience>>>> = {
  moon: {
    day: AIRLESS,
    dusk: {
      ...AIRLESS,
      sky: '#170f2b',
      sun: { color: 0xffc58c, intensity: 3, from: [5, 2.6, 3] },
      air: { above: 0xc6bff2, below: 0x9a80b4, intensity: 1.6 },
      tint: 0xf6dce4,
      hands: 0xffe6d4,
    },
    night: {
      ...AIRLESS,
      sky: '#060814',
      fog: [30, 170],
      sun: { color: 0xa9b8ff, intensity: 0.95, from: [-2, 4, 5] },
      air: { above: 0x7f8bd0, below: 0x4a4672, intensity: 1.5 },
      lamp: 20,
      tint: 0x7078b4,
      hands: 0xb3bce6,
    },
  },
};

/** De jour, chaque ville a son ciel. */
export const ambienceOf = (
  light: Light,
  { id, colors }: Pick<CityDef, 'id' | 'colors'>,
): Ambience =>
  PECULIAR[id]?.[light] ?? (light === 'day' ? { ...DAY, sky: colors.sky } : AMBIENCES[light]);

/** Les mondes des passages secrets ont chacun leur lumière, quelle que soit l'heure en ville. */
export const WORLD_AMBIENCES: Readonly<Record<string, Ambience>> = {
  rade: {
    sky: '#2f9db6',
    fog: [10, 105],
    // Le sable renvoie la lumière : le ventre des cygnes doit rester blanc.
    sun: { color: 0xf0fcff, intensity: 1.5, from: [1.5, 5, 4] },
    air: { above: 0xcdf1f4, below: 0xa9dfe6, intensity: 1.95 },
    lamp: 0,
    tint: 0xffffff,
    hands: 0xbfe4ea,
    glow: true,
    rain: false,
    bubbles: true,
  },
  subway: {
    sky: '#1b1c22',
    fog: [14, 95],
    sun: { color: 0xffe3b0, intensity: 0.9, from: [1, 6, 4] },
    air: { above: 0xf3dfba, below: 0x54483c, intensity: 1.35 },
    lamp: 18,
    tint: 0xffffff,
    hands: 0xd9c09a,
    glow: true,
    rain: false,
  },
  catacombs: {
    sky: '#1e1813',
    fog: [10, 70],
    sun: { color: 0xffc476, intensity: 1.1, from: [1, 5, 4] },
    air: { above: 0xf0c48c, below: 0x5a3f28, intensity: 1.25 },
    lamp: 22,
    tint: 0xffffff,
    hands: 0xe0b483,
    glow: true,
    rain: false,
  },
  arcade: {
    sky: '#150f35',
    fog: [34, 220],
    sun: { color: 0xffffff, intensity: 1.5, from: [2, 5, 5] },
    air: { above: 0xd9d2ff, below: 0x5a3fc0, intensity: 1.8 },
    lamp: 0,
    tint: 0xffffff,
    hands: 0xffffff,
    glow: true,
    rain: false,
    pixels: 132,
  },
  studio: {
    sky: '#2a1740',
    fog: [40, 260],
    sun: { color: 0xfff0cf, intensity: 2.1, from: [2.5, 5, 5] },
    air: { above: 0xffe3f0, below: 0x9a4a8a, intensity: 1.7 },
    lamp: 0,
    tint: 0xffffff,
    hands: 0xffffff,
    glow: true,
    rain: false,
  },
  stadium: {
    sky: '#141d38',
    fog: [40, 280],
    sun: { color: 0xf4f8ff, intensity: 2.1, from: [-3, 6, 4] },
    air: { above: 0xdfe8ff, below: 0x4a6b52, intensity: 1.7 },
    lamp: 0,
    tint: 0xffffff,
    hands: 0xffffff,
    glow: true,
    rain: false,
  },
  pyramid: {
    sky: '#3a2716',
    fog: [26, 170],
    sun: { color: 0xffd08a, intensity: 1.7, from: [1.5, 5, 4] },
    air: { above: 0xffdfae, below: 0x7a4f2a, intensity: 1.5 },
    lamp: 14,
    tint: 0xffffff,
    hands: 0xf0c891,
    glow: true,
    rain: false,
  },
  cheese: {
    sky: '#e8a52e',
    fog: [22, 150],
    sun: { color: 0xfff6dc, intensity: 1.6, from: [2, 5, 4] },
    air: { above: 0xfff0c8, below: 0xe0a24a, intensity: 1.7 },
    lamp: 0,
    tint: 0xffffff,
    hands: 0xffe2ac,
    glow: true,
    rain: false,
  },
};
