import { readFileSync } from 'node:fs';
import { Box3, Mesh, Vector3, type Object3D } from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { describe, expect, it } from 'vitest';
import { loadContent } from '@/content/loadContent';
import type { ObstacleDef } from '@/content/schemas';
import { ASSET_MANIFEST, obstacleModels } from '@/render/assetManifest';
import {
  EYE,
  horizonY,
  METERS_PER_UNIT,
  OBSTACLE_VISUAL_OFFSET,
  PERSPECTIVE,
  projectX,
  projectY,
  VIEW,
} from '@/render/layout';
import { HANDS_MODEL } from '@/render/PhoneHands';
import { aimCamera, createCamera, depthOf } from '@/render/street3d/camera';
import { fallOf } from '@/render/street3d/falls';
import { partName } from '@/render/street3d/models';
import { LOST_PHONE_MODEL, PlayerFall } from '@/render/street3d/PlayerFall';
import { WORLD_AMBIENCES } from '@/render/street3d/ambiences';
import { CHUNK_LENGTH, sceneryModels, STREET_SETS, WORLDS } from '@/render/street3d/streetSets';

/** Lit un vrai .glb de public/ et renvoie ses variantes. */
async function readModel(url: string): Promise<Object3D[]> {
  const file = readFileSync(new URL(`../public/${url}`, import.meta.url));
  const bytes = file.buffer.slice(file.byteOffset, file.byteOffset + file.byteLength);
  const { scene } = await new GLTFLoader().parseAsync(bytes, '');
  scene.updateMatrixWorld(true);
  return scene.children;
}

/** Tous les sommets d'un objet dont le `x` tombe dans les couloirs occupés. */
function pointsWithin(object: Object3D, halfWidth: number): Vector3[] {
  const points: Vector3[] = [];
  object.traverse((node) => {
    if (!(node instanceof Mesh)) return;
    const position = node.geometry.getAttribute('position');
    for (let i = 0; i < position.count; i++) {
      const p = new Vector3().fromBufferAttribute(position, i).applyMatrix4(node.matrixWorld);
      if (Math.abs(p.x) <= halfWidth) points.push(p);
    }
  });
  return points;
}

describe('caméra de la rue 3D', () => {
  const postures = [
    { name: 'debout', eye: EYE.standing, phone: 0 },
    { name: 'accroupi', eye: EYE.ducking, phone: 0 },
    { name: 'en saut', eye: EYE.standing + EYE.jumpApex, phone: 0 },
    { name: 'téléphone à moitié levé', eye: EYE.standing, phone: 0.5 },
    { name: 'téléphone levé', eye: EYE.standing, phone: 1 },
  ];

  it.each(postures)('cadre au pixel près comme layout.ts : $name', ({ eye, phone }) => {
    const camera = createCamera();
    for (const cameraLane of [-1, 0, 1]) {
      const proj = { horizon: horizonY(phone), cameraLane, eye };
      aimCamera(camera, proj);
      camera.updateMatrixWorld();
      for (const offset of [-1.5, 0, 1]) {
        for (const d of [0, 12, 70]) {
          for (const height of [0, 1.75]) {
            const z = -(d + PERSPECTIVE.depthScale) * METERS_PER_UNIT;
            const point = new Vector3(offset, height, z).project(camera);
            expect(((point.x + 1) / 2) * VIEW.width).toBeCloseTo(projectX(proj, offset, d), 3);
            expect(((1 - point.y) / 2) * VIEW.height).toBeCloseTo(projectY(proj, d, height), 3);
          }
        }
      }
    }
  });

  it('garde la caméra derrière le point de collision', () => {
    const collision = (PERSPECTIVE.depthScale - OBSTACLE_VISUAL_OFFSET) * METERS_PER_UNIT;
    expect(depthOf(0)).toBeCloseTo(collision);
    expect(depthOf(0)).toBeGreaterThan(1);
  });
});

describe('modèles 3D', () => {
  const content = loadContent();
  const modelled = [...content.obstacles.values()].flatMap((def) => {
    const entry = ASSET_MANIFEST[def.assetKey];
    return entry?.type === 'model' ? [{ id: def.id, def, url: entry.url }] : [];
  });
  const withResponse = (response: ObstacleDef['response']) =>
    modelled.filter(({ def }) => def.response === response);

  const scenery = Object.keys(STREET_SETS).flatMap(sceneryModels);
  const all = new Set([...obstacleModels(), ...scenery, HANDS_MODEL, LOST_PHONE_MODEL]);

  it.each([...all])('%s se charge', async (url) => {
    const variants = await readModel(url);
    expect(variants.length).toBeGreaterThan(0);
    for (const variant of variants) {
      expect(new Box3().setFromObject(variant).isEmpty()).toBe(false);
    }
  });

  it.each(modelled)('$id : ses pièces volantes existent', async ({ def, url }) => {
    const flying = Object.keys(fallOf(def.assetKey).parts ?? {});
    for (const variant of await readModel(url)) {
      expect(variant.children.map(partName)).toEqual(expect.arrayContaining(flying));
    }
  });

  /** La règle dit jusqu'où un objet compte (`length`), le modèle jusqu'où on le voit. */
  it.each(modelled.filter(({ def }) => def.length > 0))(
    '$id est aussi long que sa règle',
    async ({ def, url }) => {
      for (const variant of await readModel(url)) {
        const { min } = new Box3().setFromObject(variant);
        expect(Math.abs(-min.z / METERS_PER_UNIT - def.length)).toBeLessThan(1);
      }
    },
  );

  it.each(withResponse('dodge'))('$id ne déborde pas de ses couloirs', async ({ def, url }) => {
    for (const variant of await readModel(url)) {
      const box = new Box3().setFromObject(variant);
      expect(box.min.x).toBeGreaterThanOrEqual(-def.width / 2);
      expect(box.max.x).toBeLessThanOrEqual(def.width / 2);
    }
  });

  it.each(withResponse('duck'))('$id passe au-dessus des yeux, accroupi', async ({ def, url }) => {
    for (const variant of await readModel(url)) {
      const lowest = Math.min(...pointsWithin(variant, def.width / 2).map((p) => p.y));
      expect(lowest).toBeGreaterThan(EYE.ducking + 0.3);
      expect(lowest).toBeLessThan(EYE.standing);
    }
  });

  it.each(withResponse('jump'))('$id reste au ras du sol', async ({ def, url }) => {
    for (const variant of await readModel(url)) {
      const highest = Math.max(...pointsWithin(variant, def.width / 2).map((p) => p.y));
      expect(highest).toBeLessThan(0.6);
    }
  });
});

describe('chute du joueur', () => {
  const view = { horizon: horizonY(0), cameraLane: 0, eye: EYE.standing };
  const upright = { ...view, roll: 0 };

  it('ne touche pas au cadrage tant que rien ne cogne', () => {
    expect(new PlayerFall().update(view, false, 0.1)).toEqual(upright);
  });

  it.each(['dodge', 'jump', 'duck'] as const)('un choc (%s) le fait trébucher', (response) => {
    const player = new PlayerFall();
    player.hit(response, 1);
    expect(player.update(view, false, 0.2)).not.toEqual(upright);
    player.update(view, false, 1);
    expect(player.update(view, false, 0.1)).toEqual(upright);
  });

  it('« Moins de secousses » : il tombe sans que la tête bascule', () => {
    const player = new PlayerFall();
    player.calm = true;
    player.update(view, true, 3);
    const lying = player.update(view, true, 0.1);
    expect(lying.eye).toBeLessThan(0.5);
    expect(lying.roll).toBe(0);
  });

  it('la dernière vie le couche par terre, le téléphone hors de portée', () => {
    const player = new PlayerFall();
    player.update(view, true, 3);
    const lying = player.update(view, true, 0.1);
    expect(lying.eye).toBeLessThan(0.5);
    expect(Math.abs(lying.roll)).toBeGreaterThan(1);
    expect(player.phone.position.z).toBeLessThan(-1.5);
  });
});

describe('décor', () => {
  const streets = Object.entries(STREET_SETS).filter(([id]) => !(id in WORLDS));
  it.each(streets)('%s : les façades remplissent exactement chaque tronçon', (_, set) => {
    for (const chunk of set.chunks) {
      for (const names of [chunk.left, chunk.right]) {
        const length = names.reduce((sum, name) => sum + (set.facades[name]?.width ?? NaN), 0);
        expect(length).toBeCloseTo(CHUNK_LENGTH);
      }
    }
  });

  it('chaque passage secret mène à un monde qui a son décor et sa lumière', () => {
    for (const { passage } of loadContent().cities.values()) {
      if (!passage) continue;
      expect(WORLDS[passage.world], passage.world).toBeDefined();
      expect(WORLD_AMBIENCES[passage.world], passage.world).toBeDefined();
      expect(STREET_SETS[passage.world], passage.world).toBeDefined();
    }
  });
});
