import type Phaser from 'phaser';
import { Box3, Color, Mesh, OrthographicCamera, Vector3, type Object3D } from 'three';
import type { Gesture } from '@/core/types';
import { clamp, lerp, PHONE, VIEW } from './layout';
import { PhotoStudio } from './PhotoStudio';
import { getModel, meshesOf, partName, TOY } from './street3d/models';

export const HANDS_MODEL = 'assets/models/player/hands.glb';

/** 1 unité du modèle = 100 px du jeu. */
const PIXELS_PER_UNIT = 100;
/** Hauteur de prise sur le téléphone (px depuis son bord haut), baissé puis levé. */
export const GRIP = { down: 168, up: 520 } as const;
/** Où attend le bout de l'index quand il n'a rien à faire (px dans le téléphone). */
const REST = { x: 520, y: 860 };
/** Bas de la notification du dessus : la main ne cache pas le texte. */
const CARD_Y = 236;

/** Trajet de l'index pour chaque réponse, de l'appui au relâchement. */
const STROKES: Partial<Record<Gesture, { from: number; to: number; ms: number }>> = {
  swipeLeft: { from: 440, to: 150, ms: 130 },
  swipeRight: { from: 180, to: 470, ms: 130 },
  tap: { from: 430, to: 430, ms: 80 },
  longPress: { from: 430, to: 430, ms: 200 },
};
/** Main retournée (mode gaucher), une réponse vers la droite se dessine avec l'autre trajet. */
const MIRRORED: Partial<Record<Gesture, Gesture>> = {
  swipeLeft: 'swipeRight',
  swipeRight: 'swipeLeft',
};

/** Fin de partie : l'index se tend vers le téléphone tombé, sans l'atteindre (px, s). */
const REACH = { x: 330, y: VIEW.height * 0.44 + 267, turn: -0.25, after: 0.8, seconds: 0.45 };

/** En scaphandre, les mêmes mains sont repeintes : peau, ongles, manche et revers (voir hands.py). */
const GLOVES = [
  [0xebb48a, 0xf4f3f8],
  [0xfad9c2, 0xcfcbe0],
  [0x4c7fbf, 0xe4e2ee],
  [0xf4efe4, 0xf58634],
].map((pair) => pair.map((hex) => new Color(hex)) as [skin: Color, glove: Color]);

/** Ce que le joueur a sur les mains en ce moment : rien, ou les gants de son scaphandre. */
let gloved = false;

const textureKey = (part: string): string => `${gloved ? 'gloves' : 'hands'}.${part}`;

/** Écart entre le bord droit du téléphone et les doigts : un peu en retrait des notifications. */
const FINGERS_X = PHONE.width + 16;

export type HandPart = 'arm' | 'thumb' | 'fingers' | 'pointer';

/**
 * L'image d'une pièce des mains, et sa place dans le téléphone levé (px). Celle de l'index est donnée
 * depuis le bout du doigt, puisqu'il bouge.
 */
export function handPlaces(
  textures: Phaser.Textures.TextureManager,
  part: HandPart,
): { source: HTMLCanvasElement; x: number; y: number } | undefined {
  const key = textureKey(part);
  if (!textures.exists(key)) return undefined;
  const texture = textures.get(key);
  const source = texture.getSourceImage() as HTMLCanvasElement;
  const origin = texture.customData as { x: number; y: number };
  const at = { x: part === 'fingers' ? FINGERS_X : 0, y: part === 'pointer' ? 0 : GRIP.up };
  return { source, x: at.x - origin.x * source.width, y: at.y - origin.y * source.height };
}

/** Met ou enlève les gants. Les mains dessinées ensuite, en jeu comme dans les menus, suivent. */
export function dressHands(textures: Phaser.Textures.TextureManager, gloves: boolean): void {
  gloved = gloves;
  photographHands(textures);
}

/** Fait des mains 3D des images Phaser, une fois par tenue. Si c'est impossible, on s'en passe. */
export function photographHands(textures: Phaser.Textures.TextureManager): void {
  const model = getModel(HANDS_MODEL);
  const missing = (model ? meshesOf(model) : []).filter(
    (mesh) => !textures.exists(textureKey(partName(mesh))),
  );
  if (missing.length === 0) return;
  try {
    const studio = new PhotoStudio();
    for (const mesh of missing) {
      mesh.material = TOY;
      const { canvas, origin } = photograph(studio, gloved ? inGloves(mesh) : mesh);
      const texture = textures.addCanvas(textureKey(partName(mesh)), canvas);
      if (texture) texture.customData = origin;
    }
    studio.close();
  } catch (error) {
    console.error('Les mains ne peuvent pas être dessinées sur cet appareil', error);
  }
}

/** Une copie de la pièce, chaque couleur échangée contre celle du scaphandre. */
function inGloves(mesh: Mesh): Mesh {
  const geometry = mesh.geometry.clone();
  const colors = geometry.getAttribute('color');
  const color = new Color();
  const gap = (a: Color, b: Color): number =>
    Math.abs(a.r - b.r) + Math.abs(a.g - b.g) + Math.abs(a.b - b.b);
  for (let i = 0; i < colors.count; i++) {
    color.setRGB(colors.getX(i), colors.getY(i), colors.getZ(i));
    const [, glove] = GLOVES.reduce((a, b) => (gap(b[0], color) < gap(a[0], color) ? b : a));
    colors.setXYZ(i, glove.r, glove.g, glove.b);
  }
  return new Mesh(geometry, mesh.material);
}

function photograph(studio: PhotoStudio, object: Object3D) {
  const box = new Box3().setFromObject(object);
  const size = box.getSize(new Vector3()).multiplyScalar(PIXELS_PER_UNIT);
  const camera = new OrthographicCamera(box.min.x, box.max.x, box.max.y, box.min.y, 0.1, 100);
  camera.position.z = 50;
  const origin = {
    x: -box.min.x / (box.max.x - box.min.x),
    y: box.max.y / (box.max.y - box.min.y),
  };
  return { canvas: studio.shoot(object, camera, size.x, size.y), origin };
}

/**
 * La main gauche tient le téléphone, la droite répond aux notifications. En mode gaucher, tout est
 * vu dans un miroir : les positions ci-dessous restent celles d'un droitier.
 */
export class PhoneHands {
  /** À dessiner sous le téléphone, puis par-dessus. */
  readonly behind: Phaser.GameObjects.Container;
  readonly front: Phaser.GameObjects.Container;
  private mirrored = false;
  private readonly holding: Phaser.GameObjects.Image[];
  private readonly pointer?: Phaser.GameObjects.Image;
  /** Position de l'index, animée par les réponses. */
  private readonly tip = { ...REST, scale: 1 };

  constructor(private readonly scene: Phaser.Scene) {
    const part = (name: string, x: number): Phaser.GameObjects.Image[] => {
      const key = textureKey(name);
      if (!scene.textures.exists(key)) return [];
      const { x: ox, y: oy } = scene.textures.get(key).customData as { x: number; y: number };
      return [scene.add.image(x, 0, key).setOrigin(ox, oy)];
    };
    const arm = part('arm', 0);
    const grip = [...part('thumb', 0), ...part('fingers', FINGERS_X)];
    const pointer = part('pointer', 0);
    this.behind = scene.add.container(0, 0, arm);
    this.front = scene.add.container(0, 0, [...grip, ...pointer]);
    this.holding = [...arm, ...grip];
    this.pointer = pointer[0];
  }

  /** Les mains prennent la lumière de la rue. */
  setTint(tint: number): void {
    for (const image of [...this.holding, this.pointer]) image?.setTint(tint);
  }

  /** Échange les mains : la droite tient, la gauche répond. */
  setLeftHanded(leftHanded: boolean): void {
    this.mirrored = leftHanded;
    for (const layer of [this.behind, this.front]) {
      layer.setScale(leftHanded ? -1 : 1, 1).setX(leftHanded ? PHONE.width : 0);
    }
  }

  update(progress: number): void {
    for (const image of this.holding) image.y = lerp(GRIP.down, GRIP.up, progress);
    // Téléphone baissé, la main droite n'est pas dans le champ.
    this.pointer
      ?.setPosition(this.tip.x + (1 - progress) * 260, this.tip.y + (1 - progress) * 700)
      .setScale(this.tip.scale);
  }

  /** Le téléphone est parti (depuis `t` s) : la main gauche retombe, la droite se tend vers lui. */
  reachOut(t: number, drop: number, parent: { x: number; y: number }): void {
    for (const image of this.holding) image.y += drop;
    const reach = clamp((t - REACH.after) / REACH.seconds, 0, 1);
    const tremble = reach === 1 ? 5 * Math.sin(t * 40) : 0;
    this.pointer
      ?.setPosition(
        REACH.x - parent.x + tremble,
        lerp(VIEW.height + 60, REACH.y, 1 - (1 - reach) ** 3) - parent.y,
      )
      .setRotation(REACH.turn)
      .setScale(1);
  }

  /**
   * L'index fait le geste du joueur, puis revient à sa place. Un tap peut viser un point précis du
   * téléphone : une photo, une touche.
   */
  play(gesture: Gesture, target?: { x: number; y: number }): void {
    const stroke = STROKES[(this.mirrored && MIRRORED[gesture]) || gesture];
    if (!stroke) return;
    const aim = target && (this.mirrored ? PHONE.width - target.x : target.x);
    this.scene.tweens.killTweensOf(this.tip);
    Object.assign(this.tip, { x: aim ?? stroke.from, y: target?.y ?? CARD_Y, scale: 0.94 });
    this.scene.tweens.chain({
      targets: this.tip,
      tweens: [
        { x: aim ?? stroke.to, duration: stroke.ms, ease: 'Sine.easeOut' },
        { ...REST, scale: 1, duration: 170, ease: 'Cubic.easeOut' },
      ],
    });
  }
}
