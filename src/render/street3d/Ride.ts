import { BoxGeometry, Group, InstancedMesh, Matrix4, MeshBasicMaterial } from 'three';
import { clamp } from '../layout';
import { getModel, meshesOf, TOY } from './models';

export const HANDLEBAR_MODEL = 'assets/models/player/handlebar.glb';

/** Le guidon, devant et sous les yeux (m). */
const GRIP = { below: 0.62, ahead: 0.92, hidden: 0.9 } as const;
/** Le temps de monter en selle, et d'en descendre (s). */
const MOUNT_SECONDS = 0.28;

/** Traits de vitesse : nombre, volume où ils filent (m), longueur, et vitesse (m/s). */
const STREAKS = { count: 42, width: 6.4, height: 3.4, depth: 16, length: 2.2, speed: 26 } as const;
/** Épaisseur d'un trait (m). */
const THIN = 0.02;
const STREAK = new BoxGeometry(THIN, THIN, STREAKS.length);
const STREAK_PAINT = new MeshBasicMaterial({
  color: 0xffffff,
  transparent: true,
  opacity: 0.55,
  depthWrite: false,
});
/** Pas de trait juste devant les yeux. */
const CLEAR = 0.9;

/** La trottinette, vue par celui qui la conduit : un guidon qui penche, et la rue qui file. */
export class Ride {
  readonly root = new Group();
  /** « Moins de secousses » : sans traits de vitesse, et le guidon reste droit. */
  calm = false;
  private readonly bar = new Group();
  private readonly streaks = new InstancedMesh(STREAK, STREAK_PAINT, STREAKS.count);
  private readonly lines = Array.from({ length: STREAKS.count }, () => {
    const side = Math.random() < 0.5 ? -1 : 1;
    return {
      x: side * (CLEAR + (Math.random() * (STREAKS.width - CLEAR)) / 2),
      y: Math.random() * STREAKS.height,
      z: Math.random() * STREAKS.depth,
    };
  });
  private time = 0;
  /** 0 = à pied, 1 = en selle. */
  private mounted = 0;

  constructor() {
    const model = getModel(HANDLEBAR_MODEL)?.clone();
    for (const mesh of model ? meshesOf(model) : []) mesh.material = TOY;
    if (model) this.bar.add(model);
    this.streaks.frustumCulled = false;
    this.root.add(this.bar, this.streaks);
    this.root.visible = false;
  }

  /** `x`, `eye` : la tête du joueur (m). `drift` : ce qu'il lui reste à parcourir de côté (couloirs). */
  update(riding: boolean, x: number, eye: number, drift: number, dt: number): void {
    this.mounted = clamp(this.mounted + (riding ? dt : -dt) / MOUNT_SECONDS, 0, 1);
    this.root.visible = this.mounted > 0;
    if (!this.root.visible) return;
    this.time += dt;
    this.root.position.x = x;
    const up = 1 - (1 - this.mounted) ** 2;
    const shiver = this.calm ? 0 : 0.004 * Math.sin(this.time * 47);
    this.bar.position.set(0, eye - GRIP.below - (1 - up) * GRIP.hidden + shiver, -GRIP.ahead);
    this.bar.rotation.set(0, this.calm ? 0 : -0.35 * drift, this.calm ? 0 : -0.22 * drift);
    this.streaks.visible = !this.calm && this.mounted === 1;
    if (!this.streaks.visible) return;
    const at = new Matrix4();
    this.lines.forEach((line, i) => {
      const z = ((line.z + this.time * STREAKS.speed) % STREAKS.depth) - STREAKS.depth;
      this.streaks.setMatrixAt(i, at.makeTranslation(line.x, line.y, z));
    });
    this.streaks.instanceMatrix.needsUpdate = true;
  }

  /** Rend la mémoire graphique propre à cette partie. */
  dispose(): void {
    this.streaks.dispose();
  }
}
