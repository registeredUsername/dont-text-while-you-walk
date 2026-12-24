import { MathUtils, PerspectiveCamera } from 'three';
import {
  METERS_PER_UNIT,
  OBSTACLE_VISUAL_OFFSET,
  PERSPECTIVE,
  VIEW,
  type Projection,
} from '../layout';

/**
 * Focale (px) qui redonne exactement la perspective de layout.ts : un point y tombe au même
 * pixel qu'avec `projectX` et `projectY`. Tout ce qui a été réglé au ressenti (horizon, hauteur
 * des yeux, taille des couloirs) reste donc valable. Vérifié par tests/street3d.test.ts.
 */
const FOCAL = PERSPECTIVE.laneWidth * PERSPECTIVE.depthScale * METERS_PER_UNIT;

export function createCamera(): PerspectiveCamera {
  const fov = 2 * MathUtils.radToDeg(Math.atan(VIEW.height / 2 / FOCAL));
  return new PerspectiveCamera(fov, VIEW.width / VIEW.height, 0.15, 500);
}

/** Distance (m) entre la caméra et ce qui se trouve à `d` unités devant le joueur. */
export function depthOf(d: number): number {
  return (d - OBSTACLE_VISUAL_OFFSET + PERSPECTIVE.depthScale) * METERS_PER_UNIT;
}

/**
 * Cale la caméra sur l'état du joueur. L'horizon est déplacé par décalage de l'image, sans
 * incliner la caméra : les façades restent verticales quand on lève le téléphone.
 * `shakeX` et `shakeY` (px) reprennent le tremblement de la caméra Phaser, `roll` (rad) penche la
 * tête du joueur quand il perd l'équilibre.
 */
export function aimCamera(
  camera: PerspectiveCamera,
  proj: Projection,
  shakeX = 0,
  shakeY = 0,
  roll = 0,
): void {
  const { width, height } = VIEW;
  camera.position.set(proj.cameraLane, proj.eye, 0);
  camera.rotation.z = roll;
  camera.setViewOffset(width, height, shakeX, height / 2 - proj.horizon + shakeY, width, height);
}
