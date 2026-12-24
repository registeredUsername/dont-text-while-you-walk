import type Phaser from 'phaser';
import { Fog, PerspectiveCamera } from 'three';
import type { CityDef } from '@/content/schemas';
import type { PhotoStudio } from './PhotoStudio';
import { DAY } from './street3d/ambiences';
import { Scenery } from './street3d/Scenery';

/** Taille d'une vue de ville (px) : le double de sa place dans les menus, pour rester nette. */
const SIZE = { width: 912, height: 400 };

const textureKey = (cityId: string): string => `city.${cityId}`;

/** Photographie chaque ville pour les menus, une fois au démarrage. */
export function takeCityPictures(
  textures: Phaser.Textures.TextureManager,
  studio: PhotoStudio,
  cities: Iterable<CityDef>,
): void {
  const { width, height } = SIZE;
  const camera = new PerspectiveCamera(34, width / height, 0.1, 500);
  camera.position.set(0.5, 3, 0);
  camera.lookAt(1.5, 4.3, -20);
  for (const city of cities) {
    const key = textureKey(city.id);
    if (textures.exists(key)) continue;
    const scenery = new Scenery(city, DAY);
    scenery.update({ time: 0, distance: 14 });
    const { sky } = city.colors;
    const street = studio.shoot(scenery.root, camera, width, height, new Fog(sky, ...DAY.fog));
    const canvas = document.createElement('canvas');
    Object.assign(canvas, SIZE);
    const ctx = canvas.getContext('2d');
    if (!ctx) continue;
    ctx.fillStyle = sky;
    ctx.fillRect(0, 0, width, height);
    ctx.drawImage(street, 0, 0);
    textures.addCanvas(key, canvas);
  }
}

export function cityPicture(
  textures: Phaser.Textures.TextureManager,
  cityId: string,
): HTMLCanvasElement | undefined {
  const key = textureKey(cityId);
  return textures.exists(key)
    ? (textures.get(key).getSourceImage() as HTMLCanvasElement)
    : undefined;
}
