import type Phaser from 'phaser';
import { Fog, PerspectiveCamera } from 'three';
import type { CityDef } from '@/content/schemas';
import type { PhotoStudio } from './PhotoStudio';
import { DAY, WORLD_AMBIENCES, type Ambience } from './street3d/ambiences';
import { Scenery } from './street3d/Scenery';
import { WORLDS, type Place } from './street3d/streetSets';

/** Taille d'une vue (px) : le double de sa place dans les menus, pour rester nette. */
const SIZE = { width: 912, height: 400 };

const textureKey = (placeId: string): string => `place.${placeId}`;

interface View {
  place: Place;
  ambience: Ambience;
  /** D'où la photo est prise, et ce qu'elle vise (m). */
  from: [number, number, number];
  at: [number, number, number];
}

/** Photographie les villes et les mondes secrets pour les menus, une fois au démarrage. */
export function takePlacePictures(
  textures: Phaser.Textures.TextureManager,
  studio: PhotoStudio,
  cities: Iterable<CityDef>,
): void {
  for (const city of cities) {
    const ambience = { ...DAY, sky: city.colors.sky };
    take(textures, studio, { place: city, ambience, from: [0.5, 3, 0], at: [1.5, 4.3, -20] });
  }
  for (const [id, place] of Object.entries(WORLDS)) {
    const ambience = WORLD_AMBIENCES[id];
    if (ambience) {
      take(textures, studio, { place, ambience, from: [0, 1.7, 0], at: [0.4, 2.1, -20] });
    }
  }
}

function take(textures: Phaser.Textures.TextureManager, studio: PhotoStudio, view: View): void {
  const { place, ambience, from, at } = view;
  const key = textureKey(place.id);
  if (textures.exists(key)) return;
  const { width, height } = SIZE;
  const camera = new PerspectiveCamera(34, width / height, 0.1, 500);
  camera.position.set(...from);
  camera.lookAt(...at);
  const scenery = new Scenery(place, ambience);
  scenery.update({ time: 0, distance: 14 });
  const fog = new Fog(ambience.sky, ...ambience.fog);
  const street = studio.shoot(scenery.root, camera, width, height, { fog, ambience });
  const canvas = document.createElement('canvas');
  Object.assign(canvas, SIZE);
  const ctx = canvas.getContext('2d');
  if (!ctx) return;
  ctx.fillStyle = ambience.sky;
  ctx.fillRect(0, 0, width, height);
  ctx.drawImage(street, 0, 0);
  textures.addCanvas(key, canvas);
}

/** La vue d'une ville ou d'un monde secret, si elle a pu être prise. */
export function placePicture(
  textures: Phaser.Textures.TextureManager,
  placeId: string,
): HTMLCanvasElement | undefined {
  const key = textureKey(placeId);
  return textures.exists(key)
    ? (textures.get(key).getSourceImage() as HTMLCanvasElement)
    : undefined;
}
