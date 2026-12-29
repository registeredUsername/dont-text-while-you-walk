import { IcosahedronGeometry, InstancedMesh, Matrix4, MeshBasicMaterial } from 'three';

const COUNT = 46;
/** Volume où elles montent, devant la caméra (m). */
const ZONE = { width: 8, height: 7, depth: 15 };
/** Vitesse (m/s), et rayon (m) d'une bulle. */
const RISE = 1.5;
const SIZE = { min: 0.02, max: 0.07 };
/** Trop près des yeux (m), une bulle cacherait la rue : elle rapetisse. */
const CLOSE = 2.5;

const BUBBLE = new IcosahedronGeometry(1, 1);
const PAINT = new MeshBasicMaterial({ color: 0xe9fbff, transparent: true, opacity: 0.7 });

const wrap = (value: number, size: number): number => ((value % size) + size) % size;

/** Sous l'eau, des bulles montent autour du joueur. Un seul appel de dessin. */
export class Bubbles {
  readonly mesh = new InstancedMesh(BUBBLE, PAINT, COUNT);
  /** Place de chaque bulle à l'instant zéro. */
  private readonly origins = Array.from({ length: COUNT }, () => ({
    x: Math.random() * ZONE.width - ZONE.width / 2,
    y: Math.random() * ZONE.height,
    z: Math.random() * ZONE.depth,
    size: SIZE.min + Math.random() ** 2 * (SIZE.max - SIZE.min),
    phase: Math.random() * 7,
  }));

  constructor() {
    this.mesh.frustumCulled = false;
  }

  /** `time` : temps de jeu (s), `walked` : chemin parcouru (m). */
  update(time: number, walked: number): void {
    const at = new Matrix4();
    this.origins.forEach(({ x, y, z, size, phase }, i) => {
      // Les plus grosses montent plus vite.
      const height = wrap(y + time * RISE * (0.7 + size * 8), ZONE.height);
      const ahead = ZONE.depth - wrap(z + walked, ZONE.depth);
      const scale = size * Math.min(1, ahead / CLOSE);
      at.makeScale(scale, scale, scale);
      at.setPosition(x + 0.12 * Math.sin(time * 2.2 + phase), height, -ahead - 0.4);
      this.mesh.setMatrixAt(i, at);
    });
    this.mesh.instanceMatrix.needsUpdate = true;
  }

  /** Rend la mémoire graphique propre à cette partie. */
  dispose(): void {
    this.mesh.dispose();
  }
}
