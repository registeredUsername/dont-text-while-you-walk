import { BufferAttribute, BufferGeometry, LineBasicMaterial, LineSegments } from 'three';

const DROPS = 260;
/** Volume où il pleut, devant la caméra (m), et longueur d'une goutte. */
const ZONE = { width: 9, height: 7, depth: 16 };
const STREAK = 0.34;
/** Vitesse de chute, et vent (m/s). */
const FALL = 11;
const WIND = 1.6;

const wrap = (value: number, size: number): number => ((value % size) + size) % size;

/** La pluie : des traits qui tombent, toujours autour du joueur. Un seul appel de dessin. */
export class Rain {
  readonly mesh: LineSegments;
  private readonly positions = new BufferAttribute(new Float32Array(DROPS * 6), 3);
  /** Place de chaque goutte à l'instant zéro. */
  private readonly origins = Array.from({ length: DROPS }, () => ({
    x: Math.random() * ZONE.width,
    y: Math.random() * ZONE.height,
    z: Math.random() * ZONE.depth,
    speed: 0.8 + Math.random() * 0.4,
  }));

  constructor() {
    const geometry = new BufferGeometry().setAttribute('position', this.positions);
    const material = new LineBasicMaterial({ color: 0xe6f1f8, transparent: true, opacity: 0.55 });
    this.mesh = new LineSegments(geometry, material);
    this.mesh.frustumCulled = false;
  }

  /** `time` : temps de jeu (s), `walked` : chemin parcouru (m). En pause, la pluie s'arrête aussi. */
  update(time: number, walked: number): void {
    this.origins.forEach(({ x, y, z, speed }, i) => {
      const fallen = time * FALL * speed;
      const px = wrap(x + time * WIND * speed, ZONE.width) - ZONE.width / 2;
      const py = ZONE.height - wrap(y + fallen, ZONE.height);
      const pz = wrap(z + walked, ZONE.depth) - ZONE.depth - 0.6;
      const tilt = (STREAK * WIND) / FALL;
      this.positions.setXYZ(i * 2, px, py, pz);
      this.positions.setXYZ(i * 2 + 1, px + tilt, py - STREAK, pz);
    });
    this.positions.needsUpdate = true;
  }

  dispose(): void {
    this.mesh.geometry.dispose();
  }
}
