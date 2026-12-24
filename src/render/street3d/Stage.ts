import type Phaser from 'phaser';
import {
  Color,
  DirectionalLight,
  Fog,
  HemisphereLight,
  Scene,
  WebGLRenderer,
  type Object3D,
} from 'three';
import { createCamera } from './camera';

/** Au-delà, un écran très dense ferait calculer des pixels que personne ne voit. */
const MAX_PIXEL_RATIO = 2;

/** Le soleil vient de la droite, derrière le joueur : façades de gauche et obstacles éclairés. */
export function createLights(): Object3D[] {
  const sun = new DirectionalLight(0xfff3dc, 2);
  sun.position.set(3, 6, 5);
  return [new HemisphereLight(0xffffff, 0xd8cbb8, 2), sun];
}

/**
 * Le canvas three.js, glissé sous le canvas transparent de Phaser et calé dessus.
 * Il est créé une seule fois et sert à toutes les parties : un téléphone n'accepte que
 * quelques contextes WebGL.
 */
export class Stage {
  readonly camera = createCamera();
  private readonly scene = new Scene();
  private readonly renderer = new WebGLRenderer({
    antialias: true,
    powerPreference: 'high-performance',
  });
  private set: Object3D[] = [];

  constructor(private readonly scale: Phaser.Scale.ScaleManager) {
    const canvas = this.renderer.domElement;
    canvas.className = 'street';
    canvas.style.display = 'none';
    scale.canvas.before(canvas);
    scale.on('resize', this.fit, this);
    this.fit();

    this.scene.add(...createLights());
  }

  /** Affiche la rue avec ces objets, à la place des précédents. */
  open(sky: string, ...objects: Object3D[]): void {
    this.scene.remove(...this.set);
    this.scene.add(...objects);
    this.set = objects;
    this.scene.background = new Color(sky);
    this.scene.fog = new Fog(sky, 30, 260);
    this.renderer.domElement.style.display = 'block';
  }

  close(): void {
    this.scene.remove(...this.set);
    this.set = [];
    this.renderer.domElement.style.display = 'none';
  }

  render(): void {
    this.renderer.render(this.scene, this.camera);
  }

  /** Suit la taille et la position du canvas de Phaser (rotation, clavier, barre d'adresse). */
  private fit(): void {
    const above = this.scale.canvas.getBoundingClientRect();
    const parent = this.scale.canvas.parentElement?.getBoundingClientRect();
    const { style } = this.renderer.domElement;
    this.renderer.setPixelRatio(Math.min(window.devicePixelRatio, MAX_PIXEL_RATIO));
    this.renderer.setSize(above.width, above.height);
    style.left = `${above.left - (parent?.left ?? 0)}px`;
    style.top = `${above.top - (parent?.top ?? 0)}px`;
  }
}

let stage: Stage | undefined;

/** La scène partagée. Lève une erreur si l'appareil ne sait pas afficher de WebGL. */
export function getStage(scale: Phaser.Scale.ScaleManager): Stage {
  return (stage ??= new Stage(scale));
}
