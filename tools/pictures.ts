/**
 * Tire les images fixes du jeu à partir des modèles 3D : les vues des villes et des mondes secrets
 * (public/assets/places), et les photos des messages (public/assets/photos). Page de développement,
 * absente du jeu livré : `npm run dev`, puis http://localhost:5173/tools/pictures.html
 */
import { Fog, PerspectiveCamera } from 'three';
import { loadContent } from '@/content/loadContent';
import { PHOTO_MANIFEST, type PhotoEntry } from '@/render/assetManifest';
import { PHOTO, photoFile } from '@/render/photos';
import { PhotoStudio } from '@/render/PhotoStudio';
import { DAY, WORLD_AMBIENCES, type Ambience } from '@/render/street3d/ambiences';
import { getModel, loadModels, meshesOf, partName, TOY } from '@/render/street3d/models';
import { Scenery } from '@/render/street3d/Scenery';
import { sceneryModels, WORLDS, type Place } from '@/render/street3d/streetSets';

/** Taille d'une vue (px) : le double de sa place dans les menus, pour rester nette. */
const VIEW = { width: 912, height: 400 };
const QUALITY = 0.86;

type Point = [number, number, number];

const studio = new PhotoStudio();

/** Une feuille blanche, et de quoi dessiner dessus. */
function sheet(width: number, height: number) {
  const canvas = Object.assign(document.createElement('canvas'), { width, height });
  return { canvas, ctx: canvas.getContext('2d')! };
}

function takeView(place: Place, ambience: Ambience, from: Point, at: Point): HTMLCanvasElement {
  const { width, height } = VIEW;
  const camera = new PerspectiveCamera(34, width / height, 0.1, 500);
  camera.position.set(...from);
  camera.lookAt(...at);
  const scenery = new Scenery(place, ambience);
  scenery.update({ time: 0, distance: 14 });
  const fog = new Fog(ambience.sky, ...ambience.fog);
  const { canvas, ctx } = sheet(width, height);
  ctx.fillStyle = ambience.sky;
  ctx.fillRect(0, 0, width, height);
  ctx.drawImage(studio.shoot(scenery.root, camera, width, height, { fog, ambience }), 0, 0);
  return canvas;
}

function takePhoto(photo: PhotoEntry): HTMLCanvasElement {
  const { model, from, at, fov, roll = 0, night = false, ...room } = photo;
  const { width, height, radius } = PHOTO;
  const { canvas, ctx } = sheet(width, height);
  ctx.beginPath();
  ctx.roundRect(0, 0, width, height, radius);
  ctx.clip();
  // Le fond penche avec l'appareil.
  ctx.save();
  ctx.fillStyle = room.wall;
  ctx.fillRect(0, 0, width, height);
  ctx.translate(width / 2, height * room.horizon);
  ctx.rotate(roll);
  ctx.fillStyle = room.floor;
  ctx.fillRect(-width, 0, width * 2, height * 2);
  ctx.restore();

  const subject = getModel(model)?.clone();
  if (subject) {
    for (const mesh of meshesOf(subject)) {
      mesh.material = TOY;
      mesh.visible = night || partName(mesh) !== 'beacon';
    }
    const camera = new PerspectiveCamera(fov, width / height, 0.05, 600);
    camera.position.set(...from);
    camera.lookAt(...at);
    camera.rotateZ(roll);
    ctx.drawImage(studio.shoot(subject, camera, width, height), 0, 0);
  }
  return canvas;
}

function show(file: string, canvas: HTMLCanvasElement): void {
  const link = Object.assign(document.createElement('a'), {
    href: canvas.toDataURL('image/webp', QUALITY),
    download: file.split('/').at(-1) ?? file,
    textContent: file,
  });
  const caption = document.createElement('figcaption');
  caption.append(link);
  const figure = document.createElement('figure');
  figure.append(canvas, caption);
  document.querySelector('main')?.append(figure);
}

const cities = [...loadContent().cities.values()];
await loadModels([
  ...[...cities, ...Object.values(WORLDS)].flatMap(({ id }) => sceneryModels(id)),
  ...Object.values(PHOTO_MANIFEST).map(({ model }) => model),
]);
for (const city of cities) {
  const view = takeView(city, { ...DAY, sky: city.colors.sky }, [0.5, 3, 0], [1.5, 4.3, -20]);
  show(`assets/places/${city.id}.webp`, view);
}
for (const [id, place] of Object.entries(WORLDS)) {
  const ambience = WORLD_AMBIENCES[id];
  if (ambience) {
    show(`assets/places/${id}.webp`, takeView(place, ambience, [0, 1.7, 0], [0.4, 2.1, -20]));
  }
}
for (const [key, entry] of Object.entries(PHOTO_MANIFEST)) show(photoFile(key), takePhoto(entry));
document.body.dataset.ready = 'oui';
