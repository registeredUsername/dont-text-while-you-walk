import type Phaser from 'phaser';
import {
  Color,
  DirectionalLight,
  Fog,
  HemisphereLight,
  PointLight,
  Scene,
  WebGLRenderer,
  type Object3D,
} from 'three';
import { DAY, type Ambience } from './ambiences';
import { createCamera } from './camera';

/** Au-delà, un écran très dense ferait calculer des pixels que personne ne voit. */
const MAX_PIXEL_RATIO = 2;

/** Les lumières d'une ambiance. Par défaut, celles du jour. */
export function createLights({ sun, air, lamp }: Omit<Ambience, 'sky'> = DAY): Object3D[] {
  const sunlight = new DirectionalLight(sun.color, sun.intensity);
  sunlight.position.set(...sun.from);
  const lights: Object3D[] = [new HemisphereLight(air.above, air.below, air.intensity), sunlight];
  if (lamp > 0) {
    const streetlight = new PointLight(0xffdca8, lamp, 26, 1.6);
    streetlight.position.set(0.6, 3.4, -4.5);
    lights.push(streetlight);
  }
  return lights;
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
  }

  /** Affiche la rue avec cette lumière et ces objets, à la place des précédents. */
  open(ambience: Ambience, ...objects: Object3D[]): void {
    this.scene.remove(...this.set);
    this.set = [...createLights(ambience), ...objects];
    this.scene.add(...this.set);
    this.scene.background = new Color(ambience.sky);
    this.scene.fog = new Fog(ambience.sky, ...ambience.fog);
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
