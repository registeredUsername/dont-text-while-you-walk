import type Phaser from 'phaser';
import { PerspectiveCamera } from 'three';
import { PHOTO_MANIFEST, type PhotoEntry } from './assetManifest';
import type { PhotoStudio } from './PhotoStudio';
import { getModel, meshesOf, TOY } from './street3d/models';

/** Taille d'une photo sur sa notification (px). */
export const PHOTO = { width: 444, height: 196, radius: 18 } as const;

/** Tire les photos du manifeste. Une photo dont le modèle manque n'a que son fond. */
export function takePhotos(textures: Phaser.Textures.TextureManager, studio: PhotoStudio): void {
  for (const [key, entry] of Object.entries(PHOTO_MANIFEST)) {
    if (!textures.exists(key)) textures.addCanvas(key, takePhoto(studio, entry));
  }
}

function takePhoto(studio: PhotoStudio, entry: PhotoEntry): HTMLCanvasElement {
  const { width, height, radius } = PHOTO;
  const canvas = document.createElement('canvas');
  canvas.width = width;
  canvas.height = height;
  const ctx = canvas.getContext('2d');
  if (!ctx) return canvas;
  ctx.beginPath();
  ctx.roundRect(0, 0, width, height, radius);
  ctx.clip();

  // Le fond penche avec l'appareil.
  const { wall, floor, horizon, roll = 0 } = entry;
  ctx.save();
  ctx.fillStyle = wall;
  ctx.fillRect(0, 0, width, height);
  ctx.translate(width / 2, height * horizon);
  ctx.rotate(roll);
  ctx.fillStyle = floor;
  ctx.fillRect(-width, 0, width * 2, height * 2);
  ctx.restore();

  const model = getModel(entry.model)?.clone();
  if (model) {
    for (const mesh of meshesOf(model)) mesh.material = TOY;
    const camera = new PerspectiveCamera(entry.fov, width / height, 0.05, 600);
    camera.position.set(...entry.from);
    camera.lookAt(...entry.at);
    camera.rotateZ(roll);
    ctx.drawImage(studio.shoot(model, camera, width, height), 0, 0);
  }
  return canvas;
}
