/**
 * Tire les images fixes du jeu à partir des modèles 3D : les vues des villes et des mondes secrets
 * (public/assets/places), les photos des messages (public/assets/photos), et les souvenirs de l'album
 * (public/assets/souvenirs). Page de développement, absente du jeu livré : `npm run dev`, puis
 * http://localhost:5173/tools/pictures.html
 */
import { Box3, Fog, PerspectiveCamera, Vector3 } from 'three';
import { loadContent } from '@/content/loadContent';
import { ASSET_MANIFEST, PHOTO_MANIFEST, type PhotoEntry } from '@/render/assetManifest';
import { PHOTO, photoFile } from '@/render/photos';
import { PhotoStudio } from '@/render/PhotoStudio';
import { ambienceOf, WORLD_AMBIENCES, type Ambience } from '@/render/street3d/ambiences';
import { getModel, loadModels, meshesOf, partName, TOY } from '@/render/street3d/models';
import { Scenery } from '@/render/street3d/Scenery';
import { sceneryModels, WORLDS, type Place } from '@/render/street3d/streetSets';

/** Taille d'une vue (px) : le double de sa place dans les menus, pour rester nette. */
const VIEW = { width: 912, height: 400 };
const QUALITY = 0.86;
/** Côté de l'image d'un souvenir (px), le double de sa place dans l'album. */
const SOUVENIR = 240;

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
  const { model, from, at, fov, roll = 0, night = false, behind, ...room } = photo;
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
    const extra = behind && getModel(behind.model)?.clone();
    if (extra) {
      extra.position.set(...behind.at);
      extra.scale.setScalar(behind.scale);
      extra.rotation.y = behind.turn;
      // La mise au point est sur le sujet : ce qui est derrière reste flou.
      for (const mesh of meshesOf(extra)) mesh.material = TOY;
      ctx.filter = 'blur(2.5px)';
      ctx.drawImage(studio.shoot(extra, camera, width, height), 0, 0);
      ctx.filter = 'none';
    }
    ctx.drawImage(studio.shoot(subject, camera, width, height), 0, 0);
  }
  return canvas;
}

/** Un souvenir de trois quarts, sur fond transparent. */
function takeSouvenir(url: string): HTMLCanvasElement {
  const subject = getModel(url)!.clone();
  for (const mesh of meshesOf(subject)) mesh.material = TOY;
  const box = new Box3().setFromObject(subject);
  const center = box.getCenter(new Vector3());
  const size = Math.max(...box.getSize(new Vector3()).toArray());
  const camera = new PerspectiveCamera(24, 1, 0.05, 50);
  camera.position.copy(center).add(new Vector3(0.36, 0.22, 1).multiplyScalar(size * 2.45));
  camera.lookAt(center);
  return studio.shoot(subject, camera, SOUVENIR, SOUVENIR);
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

const content = loadContent();
const cities = [...content.cities.values()];
/** Le modèle de chaque souvenir, par nom de fichier. */
const souvenirs = cities.flatMap(({ passage }) => {
  const entry = ASSET_MANIFEST[content.obstacles.get(passage?.souvenir ?? '')?.assetKey ?? ''];
  return passage && entry?.type === 'model'
    ? [{ name: passage.souvenir.replace('souvenir-', ''), url: entry.url }]
    : [];
});
await loadModels([
  ...[...cities, ...Object.values(WORLDS)].flatMap(({ id }) => sceneryModels(id)),
  ...Object.values(PHOTO_MANIFEST).flatMap(({ model, behind }) => [model, behind?.model ?? model]),
  ...souvenirs.map(({ url }) => url),
]);
for (const city of cities) {
  const view = takeView(city, ambienceOf('day', city), [0.5, 3, 0], [1.5, 4.3, -20]);
  show(`assets/places/${city.id}.webp`, view);
}
for (const [id, place] of Object.entries(WORLDS)) {
  const ambience = WORLD_AMBIENCES[id];
  if (ambience) {
    show(`assets/places/${id}.webp`, takeView(place, ambience, [0, 1.7, 0], [0.4, 2.1, -20]));
  }
}
for (const [key, entry] of Object.entries(PHOTO_MANIFEST)) show(photoFile(key), takePhoto(entry));
for (const { name, url } of souvenirs) show(`assets/souvenirs/${name}.webp`, takeSouvenir(url));
document.body.dataset.ready = 'oui';
