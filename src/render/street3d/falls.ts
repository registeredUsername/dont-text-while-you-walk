import { Box3, Group, Vector3, type Object3D } from 'three';
import { clamp } from '../layout';
import { partName } from './models';

/**
 * Les chutes. Percuté, un obstacle quitte sa place et part en vrille comme un jouet. Rien ici ne
 * change les règles : la simulation continue pendant que le jouet vole.
 */
type Motion = keyof typeof MOTIONS;

export interface Fall {
  /** Mouvement de l'objet entier. */
  all: Motion;
  /** Hauteur et durée du vol, 1 par défaut. */
  power?: number;
  /** Pièces du modèle qui ont leur propre mouvement (nœuds du .glb). */
  parts?: Record<string, Motion>;
  /** Morceaux projetés : couleurs, nombre, taille (m). */
  debris?: { colors: number[]; count: number; size: number };
}

const GROCERIES = [0xe8b25a, 0x5fae57, 0xe2483d, 0xf58634];
const LITTER = [0xfbf8f1, 0xd9a066, 0xffc93c, 0xbfd8e8];

/** La chute de chaque obstacle, par clé d'asset. */
const FALLS: Readonly<Record<string, Fall>> = {
  'obstacle.pedestrian': { all: 'thrown', debris: { colors: [0xffe08a], count: 6, size: 0.05 } },
  'obstacle.granny': {
    all: 'thrown',
    power: 1.8,
    parts: { walker: 'tossed' },
    debris: { colors: GROCERIES, count: 12, size: 0.075 },
  },
  'obstacle.lamppost': {
    all: 'toppled',
    debris: { colors: [0xffc93c, 0x2b2f3a], count: 10, size: 0.07 },
  },
  'obstacle.trash-bin': {
    all: 'tossed',
    parts: { trash: 'gone' },
    debris: { colors: LITTER, count: 20, size: 0.08 },
  },
  'obstacle.double-stroller': { all: 'spun' },
  'obstacle.glass-pane': {
    all: 'dropped',
    parts: { glass: 'gone', shine: 'gone', worker_l: 'hopped', worker_r: 'hopped' },
    debris: { colors: [0x9fe0f7, 0xd6f3fc, 0x7cc9ea], count: 48, size: 0.075 },
  },
  'obstacle.scaffolding': {
    all: 'shaken',
    parts: { bucket: 'tossed' },
    debris: { colors: [0xf39bb0, 0xc98f55], count: 22, size: 0.07 },
  },
  'obstacle.dog-leash': {
    all: 'hopped',
    parts: { leash: 'gone', dog: 'bolted' },
    debris: { colors: [0xe2483d], count: 14, size: 0.05 },
  },
  'obstacle.puddle': {
    all: 'still',
    parts: { boat: 'tossed' },
    debris: { colors: [0x6ec1ee, 0x3e97cf, 0xfbf8f1], count: 36, size: 0.06 },
  },
  'obstacle.tourist-selfie': {
    all: 'thrown',
    parts: { stick: 'tossed' },
    debris: { colors: [0xffc93c, 0xfbf8f1], count: 8, size: 0.05 },
  },
  'obstacle.steam-vent': {
    all: 'tossed',
    parts: { puff: 'gone' },
    debris: { colors: [0xfffbf2, 0xede6da], count: 44, size: 0.11 },
  },
  'obstacle.food-cart': {
    all: 'spun',
    parts: { umbrella: 'tossed' },
    debris: { colors: [0xe8a95b, 0xb9452f, 0xffc93c], count: 26, size: 0.075 },
  },
  'obstacle.low-barrier': { all: 'flipped' },
  'obstacle.kick-rider': {
    all: 'thrown',
    power: 1.5,
    parts: { kick: 'spun' },
    debris: { colors: [0x2b2f3a, 0xffe08a], count: 8, size: 0.05 },
  },
  'obstacle.waiter': {
    all: 'thrown',
    parts: { tray: 'tossed' },
    debris: { colors: [0xe2483d, 0xffc93c, 0xfbf8f1, 0x3fa66b], count: 26, size: 0.06 },
  },
  'obstacle.baguette-man': {
    all: 'thrown',
    parts: { bread: 'tossed' },
    debris: { colors: [0xe7b062, 0xc98a3e, 0xf7e6c4], count: 34, size: 0.075 },
  },
  'obstacle.terrace': {
    all: 'spun',
    parts: { umbrella: 'tossed' },
    debris: { colors: [0x3fa66b, 0xe2483d, 0xfbf8f1, 0x5a3422], count: 30, size: 0.07 },
  },
  'obstacle.dog-mess': {
    all: 'still',
    parts: { puff: 'gone' },
    debris: { colors: [0x7a4a2a, 0x5e3a22, 0x985d35], count: 30, size: 0.07 },
  },
  'obstacle.pigeons': {
    all: 'still',
    parts: { birds: 'gone' },
    debris: { colors: [0x8c97ab, 0x77839a, 0xfbf8f1, 0xa3adbe], count: 60, size: 0.06 },
  },
  'obstacle.protester': {
    all: 'thrown',
    parts: { sign: 'tossed' },
    debris: { colors: [0xffc93c, 0xfbf8f1], count: 8, size: 0.05 },
  },
  'obstacle.flare': {
    all: 'thrown',
    parts: { flame: 'gone', puff: 'gone' },
    debris: { colors: [0xf08a7e, 0xe96c63, 0xf5a79c], count: 44, size: 0.11 },
  },
  'obstacle.protest-banner': {
    all: 'hopped',
    parts: { banner: 'dropped' },
    debris: { colors: [0xfbf8f1, 0xe2483d], count: 16, size: 0.06 },
  },
  'obstacle.pallets': {
    all: 'flipped',
    parts: { cones: 'tossed' },
    debris: { colors: [0xc98f55, 0x9e7044], count: 26, size: 0.09 },
  },
  'obstacle.escalade-guard': {
    all: 'thrown',
    parts: { flame: 'gone' },
    debris: { colors: [0xf58634, 0xffe08a], count: 14, size: 0.06 },
  },
  'obstacle.escalade-drummer': {
    all: 'thrown',
    power: 1.4,
    debris: { colors: [0xe2483d, 0xe4b23a], count: 10, size: 0.07 },
  },
  'obstacle.marmite': {
    all: 'tossed',
    parts: { greens: 'gone' },
    debris: {
      colors: [0x6b3f28, 0x905535, 0xf58634, 0x3fa66b, 0xe2483d, 0x9a5fb5],
      count: 46,
      size: 0.085,
    },
  },
  'obstacle.soup': {
    all: 'shaken',
    parts: { puff: 'gone' },
    debris: { colors: [0xf0a23c, 0xf58634, 0x3fa66b], count: 44, size: 0.07 },
  },
  'obstacle.runner': { all: 'thrown', debris: { colors: [0x6ec1ee], count: 8, size: 0.04 } },
  'obstacle.marathon-banner': {
    all: 'shaken',
    parts: { banner: 'dropped' },
    debris: { colors: [0xffc93c, 0xe2483d], count: 12, size: 0.06 },
  },
  'obstacle.water-cups': {
    all: 'flipped',
    parts: { cups: 'gone' },
    debris: { colors: [0xfbf8f1, 0x6ec1ee, 0xffe3e0], count: 48, size: 0.075 },
  },
};

export const fallOf = (assetKey: string): Fall => FALLS[assetKey] ?? { all: 'tossed' };

interface Pose {
  /** Déplacement (m) sur le côté, en hauteur, et vers l'avant dans le sens de la marche. */
  x?: number;
  y?: number;
  ahead?: number;
  /** Rotations (rad). */
  pitch?: number;
  yaw?: number;
  roll?: number;
}

interface Flight {
  /** Secondes depuis le choc. */
  t: number;
  /** Côté où l'objet est éjecté. */
  side: number;
  /** Élan donné vers l'avant (m/s). */
  push: number;
  power: number;
  /** Hauteur du centre de l'objet, debout puis couché (m). */
  height: number;
  lying: number;
}

const { PI, abs, exp, sin } = Math;
/** Avancement de 0 à 1 sur une durée. */
const over = (t: number, seconds: number): number => clamp(t / seconds, 0, 1);
/** Saut en cloche de hauteur `h`, suivi d'un petit rebond. */
const arc = (t: number, seconds: number, h: number): number => {
  const flight = over(t, seconds);
  const bounce = over(t - seconds, seconds * 0.4);
  return 4 * h * flight * (1 - flight) + 0.6 * h * bounce * (1 - bounce);
};
/** Glissade freinée : part à `push` m/s, s'arrête en douceur. */
const glide = (t: number, push: number): number => (push * (1 - exp(-1.6 * t))) / 1.6;
const easeOut = (t: number): number => 1 - (1 - t) ** 2;
/** Arrivée avec deux rebonds, pour ce qui bascule d'un bloc. */
const slam = (t: number): number =>
  t < 0.6 ? (t / 0.6) ** 2 : 1 - 0.12 * abs(sin(((t - 0.6) / 0.4) * 2 * PI)) * (1 - t) * 2.5;

const MOTIONS = {
  /** Un personnage : un salto arrière (ou deux), atterrissage sur le dos. */
  thrown: ({ t, side, push, power, height, lying }: Flight): Pose => {
    const seconds = 0.85 * Math.sqrt(power);
    return {
      x: side * 1.15 * (1 - exp(-1.5 * t)),
      y: arc(t, seconds, 1.35 * power) + (lying - height) * over(t, seconds),
      ahead: glide(t, push),
      pitch: -(2 * Math.round(power) + 0.5) * PI * easeOut(over(t, seconds)),
      roll: -side * 0.35 * sin(PI * over(t, seconds)),
    };
  },
  /** Un objet léger : plus haut, plus vite, de l'autre côté. */
  tossed: ({ t, side, push, height, lying }: Flight): Pose => ({
    x: -side * 1.1 * (1 - exp(-1.3 * t)),
    y: arc(t, 0.95, 1.7) + (lying - height) * over(t, 0.95),
    ahead: glide(t, push * 1.12),
    pitch: -4.5 * PI * easeOut(over(t, 0.95)),
    roll: side * 1.2 * PI * over(t, 0.95),
  }),
  /** Un poteau : il s'abat d'un bloc devant le joueur. */
  toppled: ({ t, side }: Flight): Pose => ({
    x: side * 0.95 * (1 - exp(-9 * t)),
    pitch: -(PI / 2) * slam(over(t, 0.75)),
  }),
  /** Une poussette, un chariot : la toupie, toutes roues au sol. */
  spun: ({ t, side, push }: Flight): Pose => ({
    x: side * 2.2 * (1 - exp(-1.8 * t)),
    y: arc(t, 0.4, 0.18),
    ahead: glide(t, push * 1.15),
    yaw: side * 3 * PI * easeOut(over(t, 1.3)),
  }),
  /** Un cadre vide qui tombe à plat. */
  dropped: ({ t, push, height }: Flight): Pose => ({
    y: (0.06 - height) * slam(over(t, 0.7)),
    ahead: glide(t, push * 0.9),
    pitch: -(PI / 2) * easeOut(over(t, 0.5)),
  }),
  /** Une barrière prise dans les tibias : un tour complet, et elle retombe sur ses pieds. */
  flipped: ({ t, push }: Flight): Pose => ({
    y: arc(t, 0.6, 0.7),
    ahead: glide(t, push * 0.8),
    pitch: -2 * PI * easeOut(over(t, 0.6)),
  }),
  /** Quelqu'un qui sursaute. */
  hopped: ({ t }: Flight): Pose => ({
    y: arc(t, 0.42, 0.5),
    yaw: 0.25 * sin(26 * t) * exp(-3 * t),
  }),
  /** Le teckel, enfin libre : il file devant, au milieu du trottoir. */
  bolted: ({ t, push }: Flight): Pose => ({
    x: 1.5 * (1 - exp(-2.5 * t)),
    y: 0.2 * abs(sin(11 * t)),
    ahead: (push - 2.5) * t,
    pitch: 0.18 * sin(22 * t),
    yaw: -(PI / 2) * over(t, 0.2),
  }),
  /** Ce qui est trop lourd pour tomber : ça tremble, et ça passe au-dessus de la tête. */
  shaken: ({ t }: Flight): Pose => ({
    y: 0.6 * over(t, 0.18),
    roll: 0.07 * sin(46 * t) * exp(-3.5 * t),
  }),
  still: (): Pose => ({}),
  gone: (): Pose => ({}),
};

/** Un groupe de pièces qui partage le même mouvement. */
interface Piece {
  group: Group;
  motion: Motion;
  center: Vector3;
  lying: number;
  limbs: Object3D[];
}

/** Un obstacle en train de tomber. */
export class Falling {
  readonly root = new Group();
  private readonly pieces: Piece[];
  private t = 0;

  /**
   * `body` est le modèle, encore à sa place dans la rue. `speed` est l'allure du joueur (m/s) :
   * l'objet part un peu plus vite que lui, pour rester dans son champ de vision.
   */
  constructor(
    body: Object3D,
    private readonly fall: Fall,
    at: Vector3,
    private readonly side: number,
    private readonly speed: number,
  ) {
    this.root.position.copy(at);
    const byMotion = new Map<Motion, Object3D[]>();
    for (const node of [...body.children]) {
      const motion = fall.parts?.[partName(node)] ?? fall.all;
      byMotion.set(motion, [...(byMotion.get(motion) ?? []), node]);
    }
    this.pieces = [...byMotion]
      .filter(([motion]) => motion !== 'gone')
      .map(([motion, nodes]) => this.gather(motion, nodes));
  }

  /** Fait avancer la chute. Renvoie faux quand tout est passé derrière le joueur. */
  update(dt: number, walked: number): boolean {
    this.t += dt;
    this.root.position.z += walked;
    for (const { group, motion, center, lying, limbs } of this.pieces) {
      const flight: Flight = {
        t: this.t,
        side: this.side,
        push: this.speed + 6,
        power: this.fall.power ?? 1,
        height: center.y,
        lying,
      };
      const {
        x = 0,
        y = 0,
        ahead = 0,
        pitch = 0,
        yaw = 0,
        roll = 0,
      }: Pose = MOTIONS[motion](flight);
      group.position.set(center.x + x, center.y + y, center.z - ahead);
      group.rotation.set(pitch, yaw, roll);
      if (motion === 'spun') {
        // Encore debout quand on le rattrape : il rapetisse avant de traverser la caméra.
        const depth = ahead - center.z - this.root.position.z;
        group.scale.setScalar(clamp((depth - 0.5) / 0.8, 0.001, 1));
      }
      // Bras et jambes moulinent en l'air.
      const flail = motion === 'thrown' ? 1.2 * (1 - over(this.t, 1.2)) : 0;
      limbs.forEach((limb, i) => (limb.rotation.x = flail * sin(this.t * 24 + i * 1.7)));
    }
    return this.root.position.z < 9;
  }

  /** Regroupe des pièces autour de leur centre (ou de leur pied, pour ce qui bascule). */
  private gather(motion: Motion, nodes: Object3D[]): Piece {
    const group = new Group().add(...nodes);
    const box = new Box3().setFromObject(group);
    const center = box.getCenter(new Vector3());
    const lying = box.getSize(new Vector3()).z / 2;
    if (motion === 'toppled') center.y = 0;
    for (const node of nodes) node.position.sub(center);
    group.position.copy(center);
    this.root.add(group);
    const limbs = nodes.filter((node) => /^(leg|arm)_/.test(partName(node)));
    return { group, motion, center, lying, limbs };
  }
}
