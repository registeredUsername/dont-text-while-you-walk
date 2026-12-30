import { BoxGeometry, Color, InstancedMesh, MeshLambertMaterial, Object3D, Vector3 } from 'three';

const MAX_PIECES = 96;
const GRAVITY = 11;
const LIFE_SECONDS = 1.5;
/** Plus près de la caméra que ça (m), un morceau rapetisse : il cacherait la rue. */
const CLOSE = 1.6;
const CRUMB = new BoxGeometry(1.5, 1.5, 1.5);
const CRUMB_MATERIAL = new MeshLambertMaterial({ flatShading: true });

interface Crumb {
  position: Vector3;
  velocity: Vector3;
  spin: Vector3;
  turn: Vector3;
  /** Côtés du morceau (m) : chacun a ses proportions. */
  size: Vector3;
  color: Color;
  age: number;
}

/** Les morceaux projetés par un choc : verre, courses, ordures, gouttes. Un seul appel de dessin. */
export class Debris {
  readonly mesh = new InstancedMesh(CRUMB, CRUMB_MATERIAL, MAX_PIECES);
  private crumbs: Crumb[] = [];
  private readonly dummy = new Object3D();
  private readonly life: number;

  /** `gravity` : 1 sur Terre. En dessous, les morceaux flottent plus longtemps. */
  constructor(private readonly gravity = 1) {
    this.life = LIFE_SECONDS / Math.sqrt(gravity);
    this.mesh.count = 0;
    this.mesh.frustumCulled = false;
  }

  /** Éclate `count` morceaux autour d'un point. `push` : élan vers l'avant (m/s). */
  burst(at: Vector3, spread: number, colors: number[], count: number, size: number, push: number) {
    const random = (range: number): number => (Math.random() - 0.5) * 2 * range;
    for (let i = 0; i < count; i++) {
      this.crumbs.push({
        position: at.clone().add(new Vector3(random(spread), random(0.3), random(0.15))),
        velocity: new Vector3(
          random(2.6),
          1.6 + Math.random() * 3.4,
          -push * (0.5 + Math.random()),
        ),
        spin: new Vector3(random(14), random(14), random(14)),
        turn: new Vector3(random(3), random(3), random(3)),
        size: new Vector3(
          size * (0.7 + Math.random() * 0.6),
          size * (0.25 + Math.random() * 0.5),
          size * (0.7 + Math.random() * 0.6),
        ),
        color: new Color(colors[i % colors.length]),
        age: 0,
      });
    }
    this.crumbs = this.crumbs.slice(-MAX_PIECES);
  }

  update(dt: number, walked: number): void {
    this.crumbs = this.crumbs.filter((crumb) => (crumb.age += dt) < this.life);
    this.crumbs.forEach((crumb, i) => {
      const { position, velocity, spin, turn, size, color, age } = crumb;
      velocity.y -= GRAVITY * this.gravity * dt;
      position.addScaledVector(velocity, dt);
      position.z += walked;
      if (position.y < size.y) {
        // Rebond mou, puis glissade.
        position.y = size.y;
        velocity.set(velocity.x * 0.6, -velocity.y * 0.35, velocity.z * 0.6);
        spin.multiplyScalar(0.5);
      }
      turn.addScaledVector(spin, dt);
      this.dummy.position.copy(position);
      this.dummy.rotation.set(turn.x, turn.y, turn.z);
      const fading = Math.min(1, (this.life - age) * 4);
      const near = Math.min(1, Math.max(0, -position.z / CLOSE));
      this.dummy.scale.copy(size).multiplyScalar(fading * near);
      this.dummy.updateMatrix();
      this.mesh.setMatrixAt(i, this.dummy.matrix);
      this.mesh.setColorAt(i, color);
    });
    this.mesh.count = this.crumbs.length;
    this.mesh.instanceMatrix.needsUpdate = true;
    if (this.mesh.instanceColor) this.mesh.instanceColor.needsUpdate = true;
  }
}
