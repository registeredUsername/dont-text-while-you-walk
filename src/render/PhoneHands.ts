import type Phaser from 'phaser';
import { Box3, OrthographicCamera, Scene, Vector3, WebGLRenderer, type Object3D } from 'three';
import type { Gesture } from '@/core/types';
import { clamp, lerp, PHONE, VIEW } from './layout';
import { getModel, meshesOf, partName, TOY } from './street3d/models';
import { createLights } from './street3d/Stage';

export const HANDS_MODEL = 'assets/models/player/hands.glb';

/** 1 unité du modèle = 100 px du jeu. */
const PIXELS_PER_UNIT = 100;
/** Hauteur de prise sur le téléphone (px depuis son bord haut), baissé puis levé. */
const GRIP = { down: 168, up: 520 };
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

/** Fin de partie : l'index se tend vers le téléphone tombé, sans l'atteindre (px, s). */
const REACH = { x: 330, y: 830, turn: -0.25, after: 0.8, seconds: 0.45 };

const textureKey = (part: string): string => `hands.${part}`;

/**
 * Photographie les mains 3D sur fond transparent, avec la lumière de la rue, et en fait des images
 * Phaser. Appelé une fois au démarrage. En cas d'échec, le jeu se passe simplement de mains.
 */
export function photographHands(textures: Phaser.Textures.TextureManager): void {
  const model = getModel(HANDS_MODEL);
  if (!model) return;
  let renderer: WebGLRenderer;
  try {
    renderer = new WebGLRenderer({ alpha: true, antialias: true, preserveDrawingBuffer: true });
  } catch (error) {
    console.error('Les mains ne peuvent pas être dessinées sur cet appareil', error);
    return;
  }
  for (const mesh of meshesOf(model)) {
    const key = textureKey(partName(mesh));
    if (textures.exists(key)) continue;
    mesh.material = TOY;
    const { canvas, origin } = photograph(renderer, mesh);
    const texture = textures.addCanvas(key, canvas);
    if (texture) texture.customData = origin;
  }
  // Un téléphone n'accepte que quelques contextes WebGL : on rend celui-ci tout de suite.
  renderer.dispose();
  renderer.forceContextLoss();
}

function photograph(renderer: WebGLRenderer, object: Object3D) {
  const box = new Box3().setFromObject(object);
  const size = box.getSize(new Vector3()).multiplyScalar(PIXELS_PER_UNIT);
  const camera = new OrthographicCamera(box.min.x, box.max.x, box.max.y, box.min.y, 0.1, 100);
  camera.position.z = 50;
  const scene = new Scene().add(...createLights(), object.clone());
  renderer.setSize(Math.ceil(size.x), Math.ceil(size.y), false);
  renderer.render(scene, camera);
  const canvas = document.createElement('canvas');
  canvas.width = renderer.domElement.width;
  canvas.height = renderer.domElement.height;
  canvas.getContext('2d')?.drawImage(renderer.domElement, 0, 0);
  const origin = {
    x: -box.min.x / (box.max.x - box.min.x),
    y: box.max.y / (box.max.y - box.min.y),
  };
  return { canvas, origin };
}

/** La main gauche tient le téléphone, la droite répond aux notifications. */
export class PhoneHands {
  /** À dessiner sous le téléphone, puis par-dessus. */
  readonly behind: Phaser.GameObjects.Image[];
  readonly front: Phaser.GameObjects.Image[];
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
    this.behind = part('arm', 0);
    // Un peu en retrait, pour ne pas cacher le geste attendu, écrit à droite de la notification.
    const grip = [...part('thumb', 0), ...part('fingers', PHONE.width + 16)];
    const pointer = part('pointer', 0);
    this.holding = [...this.behind, ...grip];
    this.front = [...grip, ...pointer];
    this.pointer = pointer[0];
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

  /** L'index fait le geste du joueur, puis revient à sa place. */
  play(gesture: Gesture): void {
    const stroke = STROKES[gesture];
    if (!stroke) return;
    this.scene.tweens.killTweensOf(this.tip);
    Object.assign(this.tip, { x: stroke.from, y: CARD_Y, scale: 0.94 });
    this.scene.tweens.chain({
      targets: this.tip,
      tweens: [
        { x: stroke.to, duration: stroke.ms, ease: 'Sine.easeOut' },
        { ...REST, scale: 1, duration: 170, ease: 'Cubic.easeOut' },
      ],
    });
  }
}
