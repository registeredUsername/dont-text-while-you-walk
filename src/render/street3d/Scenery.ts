import {
  AdditiveBlending,
  BoxGeometry,
  BufferAttribute,
  BufferGeometry,
  Color,
  Group,
  Matrix4,
  Mesh,
  MeshBasicMaterial,
} from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import type { GameState } from '@/core/types';
import { clamp, METERS_PER_UNIT } from '../layout';
import { depthOf } from './camera';
import type { Ambience } from './ambiences';
import { getModel, LIT, meshesOf, partName, TOY } from './models';
import { CHUNK_LENGTH, FACADE_X, PLAIN_GROUND, STREET_SETS, type Place } from './streetSets';
import type { StreetChunk, StreetSet, Vehicle } from './streets/street';

/** Tronçons affichés en même temps : la rue se perd dans la brume avant la fin. */
const VISIBLE_CHUNKS = 8;
/** Au-delà de ce nombre de tronçons, les petits détails (nœud `fine`) ne sont plus dessinés. */
const DETAILED_CHUNKS = 3;
const CHUNK_UNITS = CHUNK_LENGTH / METERS_PER_UNIT;
/** La chaussée (m) : plus basse que les trottoirs, entre ses deux bordures. */
const ROAD_Y = -0.12;
const KERB_X = 2.8;
const FAR_KERB_X = 9.35;
/** Distance (u) entre la caméra et le joueur : ce qui est plus loin derrière ne se voit pas. */
const CAMERA_BACK_UNITS = depthOf(0) / METERS_PER_UNIT;
/** Le fond est peint une fois pour toutes, la brume ne s'y ajoute pas. */
const BACKDROP = new MeshBasicMaterial({ vertexColors: true, fog: false });
/** Ce qui s'allume au loin le soir (nœud `beacon` du fond) : la teinte de l'heure n'y change rien. */
const BEACON = new MeshBasicMaterial({
  vertexColors: true,
  fog: false,
  transparent: true,
  depthWrite: false,
  blending: AdditiveBlending,
});

/**
 * Une foule qui danse (nœud `crowd` d'un monde secret) : hauteur des sauts (m), sauts par seconde, et
 * retard d'un tronçon sur l'autre (en sauts). C'est lui qui fait passer la vague.
 */
const DANCE = { height: 0.26, perSecond: 2.2, lag: 0.16 } as const;

type Tints = Partial<Record<string, Color>>;

/** Ce qui fait avancer le décor. */
type Moment = Pick<GameState, 'time' | 'distance'>;

/** Un tronçon : ce qui reçoit la lumière, et ce qui en donne quand les vitrines sont allumées. */
interface ChunkModel {
  solid: BufferGeometry;
  lit?: BufferGeometry;
  crowd?: BufferGeometry;
}

/** Un modèle par type de tronçon, avec et sans les petits détails. */
interface ChunkModels {
  near: ChunkModel[];
  far: ChunkModel[];
}

/** Couleur des vitrines et des lanternes : `WARM` dans assets/source/blender/palette.py. */
const WARM = new Color(0xffe08a);

/** Suffixe des tronçons du soir, vitrines allumées. */
const LIT_KEY = ' allumé';

/** Tronçons déjà assemblés, par endroit : « Rejouer » repart sans rien reconstruire. */
const assembled = new Map<string, ChunkModels>();

/** Oublie les endroits assemblés qui ne sont pas dans la liste, et rend leur mémoire. */
export function forgetScenery(keep: readonly string[]): void {
  for (const [key, { near, far }] of assembled) {
    if (keep.includes(key.replace(LIT_KEY, ''))) continue;
    assembled.delete(key);
    for (const { solid, lit, crowd } of [...near, ...far]) {
      for (const geometry of [solid, lit, crowd]) geometry?.dispose();
    }
  }
}

/** Le décor : façades, sol, mobilier et circulation. Il défile, la caméra reste sur place. */
export class Scenery {
  readonly root = new Group();
  private readonly models: ChunkModels;
  private readonly chunks: Mesh[] = [];
  /** Les lumières de chaque tronçon, le soir. */
  private readonly lights: Mesh[] = [];
  private readonly crowds: Mesh[] = [];
  private readonly traffic: Array<{ vehicle: Vehicle; mesh: Mesh; depth: number }> = [];
  private readonly tint: number;
  private lastTime = 0;
  private lastDistance = 0;

  constructor(place: Place, { glow, tint }: Pick<Ambience, 'glow' | 'tint'>) {
    const set = STREET_SETS[place.id];
    const key = `${place.id}${glow ? LIT_KEY : ''}`;
    this.models = assembled.get(key) ?? assemble(place, set, glow);
    assembled.set(key, this.models);
    for (let i = 0; i < VISIBLE_CHUNKS; i++) {
      const mesh = new Mesh(this.models.near[0]?.solid, TOY);
      this.chunks.push(mesh);
      this.root.add(mesh);
      const { lit, crowd } = this.models.near[0] ?? {};
      if (lit) this.lights.push(attach(mesh, new Mesh(lit, LIT)));
      if (crowd) this.crowds.push(attach(mesh, new Mesh(crowd, TOY)));
    }
    this.tint = tint;
    this.show();
    if (set) this.addExtras(set, glow);
  }

  /** À appeler quand ce décor passe à l'écran : le fond peint est commun à tous. */
  show(): void {
    BACKDROP.color.set(this.tint);
  }

  update(state: Moment): void {
    const first = Math.floor((state.distance - CAMERA_BACK_UNITS) / CHUNK_UNITS);
    const farthest = (VISIBLE_CHUNKS - 1) * CHUNK_LENGTH;
    this.chunks.forEach((mesh, i) => {
      const index = first + i;
      const depth = depthOf(index * CHUNK_UNITS - state.distance);
      const types = i < DETAILED_CHUNKS ? this.models.near : this.models.far;
      const { solid, lit, crowd } = types[((index % types.length) + types.length) % types.length]!;
      mesh.geometry = solid;
      if (lit) this.lights[i]!.geometry = lit;
      if (crowd) {
        const dancers = this.crowds[i]!;
        const beat = state.time * DANCE.perSecond - index * DANCE.lag;
        dancers.geometry = crowd;
        dancers.position.y = DANCE.height * Math.abs(Math.sin(Math.PI * beat));
      }
      mesh.position.z = -depth;
      // Au loin, les immeubles sortent du sol au lieu d'apparaître d'un coup.
      mesh.scale.y = clamp((farthest - depth) / CHUNK_LENGTH, 0.001, 1);
    });
    this.updateTraffic(state);
  }

  private addExtras(set: StreetSet, glow: boolean): void {
    const backdrop = getModel(set.backdrop);
    for (const part of backdrop ? meshesOf(backdrop) : []) {
      const beacon = partName(part) === 'beacon';
      if (!beacon || glow) this.root.add(new Mesh(part.geometry, beacon ? BEACON : BACKDROP));
    }
    for (const vehicle of set.traffic) {
      const model = getModel(vehicle.model, vehicle.variant);
      for (const { geometry } of model ? meshesOf(model) : []) {
        const mesh = new Mesh(geometry, TOY);
        mesh.position.set(vehicle.x, ROAD_Y, 0);
        mesh.rotation.y = vehicle.heading === 1 ? 0 : Math.PI;
        this.traffic.push({ vehicle, mesh, depth: vehicle.start });
        this.root.add(mesh);
      }
    }
  }

  /** Les véhicules roulent au rythme de la simulation : ils s'arrêtent avec elle. */
  private updateTraffic(state: Moment): void {
    const dt = state.time - this.lastTime;
    const walked = (state.distance - this.lastDistance) * METERS_PER_UNIT;
    this.lastTime = state.time;
    this.lastDistance = state.distance;
    for (const item of this.traffic) {
      const { heading, speed, every, length } = item.vehicle;
      item.depth -= walked + heading * speed * dt;
      if (heading === 1 && item.depth < -length) item.depth += every;
      if (heading === -1 && item.depth > every - length) item.depth -= every;
      item.mesh.position.z = -item.depth;
    }
  }
}

function attach(parent: Mesh, child: Mesh): Mesh {
  parent.add(child);
  return child;
}

interface Placement {
  variant?: number;
  y?: number;
  /** Rotation autour de la verticale. */
  turn?: number;
  /** Couleur de l'endroit par nom de pièce. */
  tints?: Tints;
  /** Pièces à laisser de côté, ou les seules à prendre. */
  skip?: string[];
  only?: string;
}

/** Copie les maillages d'un modèle à leur place dans le tronçon. */
function copyModel(url: string, x: number, z: number, options: Placement = {}): BufferGeometry[] {
  const { variant = 0, y = 0, turn = 0, tints = {}, skip = [], only } = options;
  const model = getModel(url, variant);
  if (!model) return [];
  const at = new Matrix4().makeRotationY(turn).setPosition(x, y, -z);
  return meshesOf(model)
    .filter((mesh) => (only ? partName(mesh) === only : !skip.includes(partName(mesh))))
    .map((mesh) => {
      const geometry = mesh.geometry.clone().applyMatrix4(at.clone().multiply(mesh.matrixWorld));
      const tint = tints[partName(mesh)];
      if (tint) multiplyColors(geometry, tint);
      return geometry;
    });
}

function multiplyColors(geometry: BufferGeometry, tint: Color): void {
  const colors = geometry.getAttribute('color');
  for (let i = 0; i < colors.count; i++) {
    colors.setXYZ(i, colors.getX(i) * tint.r, colors.getY(i) * tint.g, colors.getZ(i) * tint.b);
  }
}

const groundTints = ({ colors }: Place): Tints => ({
  sidewalk: new Color(colors.sidewalk),
  road: new Color(colors.road),
  line: new Color(colors.laneLine),
});

/** Sans réseau, une ville jamais visitée n'a pas ses modèles : des blocs gris feront l'affaire. */
function isLoaded({ ground, facades }: StreetSet): boolean {
  const fronts = Object.values(facades);
  return !!getModel(ground) && (fronts.length === 0 || fronts.some(({ model }) => getModel(model)));
}

function assemble(place: Place, set: StreetSet | undefined, glow: boolean): ChunkModels {
  const finish = (solid: BufferGeometry): ChunkModel => (glow ? splitLights(solid) : { solid });
  if (!set || !isLoaded(set)) {
    const plain = [finish(buildPlainChunk(place))];
    return { near: plain, far: plain };
  }
  const crowds = set.chunks.map((chunk) => buildCrowd(set, chunk));
  const build = (detailed: boolean): ChunkModel[] =>
    set.chunks.map((chunk, i) => ({
      ...finish(buildChunk(place, set, chunk, detailed)),
      crowd: crowds[i],
    }));
  return { near: build(true), far: build(false) };
}

/** Le sol d'un tronçon existe en deux variantes. */
const groundVariant = (chunk: StreetChunk): number => (chunk.crosswalk ? 1 : 0);

/** Les danseurs d'un monde secret : à part, puisqu'ils bougent. */
function buildCrowd(set: StreetSet, chunk: StreetChunk): BufferGeometry | undefined {
  const parts = copyModel(set.ground, 0, 0, { variant: groundVariant(chunk), only: 'crowd' });
  return parts.length > 0 ? mergeGeometries(parts) : undefined;
}

/** Sépare les triangles des vitrines et des lanternes : le soir, ils éclairent. */
function splitLights(geometry: BufferGeometry): ChunkModel {
  const colors = geometry.getAttribute('color');
  const index = geometry.getIndex();
  const solid: number[] = [];
  const lit: number[] = [];
  const near = (a: number, b: number): boolean => Math.abs(a - b) < 0.02;
  for (let i = 0; i < (index?.count ?? colors.count); i += 3) {
    const corners = [0, 1, 2].map((k) => index?.getX(i + k) ?? i + k);
    const v = corners[0]!;
    const warm =
      near(colors.getX(v), WARM.r) && near(colors.getY(v), WARM.g) && near(colors.getZ(v), WARM.b);
    (warm ? lit : solid).push(...corners);
  }
  // Les deux partagent les mêmes sommets : rien n'est copié.
  const part = (corners: number[]): BufferGeometry => {
    const copy = new BufferGeometry();
    for (const [name, attribute] of Object.entries(geometry.attributes)) {
      copy.setAttribute(name, attribute);
    }
    copy.setIndex(corners);
    return copy;
  };
  return { solid: part(solid), lit: part(lit) };
}

/** Fusionne tout le décor fixe d'un tronçon : un seul appel de dessin. */
function buildChunk(
  place: Place,
  set: StreetSet,
  chunk: StreetChunk,
  detailed: boolean,
): BufferGeometry {
  const parts = copyModel(set.ground, 0, 0, {
    variant: groundVariant(chunk),
    tints: groundTints(place),
    skip: ['crowd'],
  });
  const skip = detailed ? [] : ['fine'];
  for (const side of ['left', 'right'] as const) {
    const turn = side === 'left' ? Math.PI / 2 : -Math.PI / 2;
    let z = 0;
    for (const name of chunk[side]) {
      const facade = set.facades[name];
      if (!facade) throw new Error(`Façade inconnue : ${name}`);
      parts.push(...copyModel(facade.model, FACADE_X[side], z + facade.width / 2, { turn, skip }));
      z += facade.width;
    }
  }
  for (const { model, x, z, variant } of chunk.props) {
    // Au-delà de la bordure, on est garé sur la chaussée, plus basse que le trottoir.
    const y = x > KERB_X && x < FAR_KERB_X ? ROAD_Y : 0;
    parts.push(...copyModel(model, x, z, { variant, y }));
  }
  return mergeGeometries(parts);
}

/** Ville sans décor : le sol à ses couleurs et des blocs gris en guise d'immeubles. */
function buildPlainChunk(place: Place): BufferGeometry {
  const parts = copyModel(PLAIN_GROUND, 0, 0, { tints: groundTints(place), skip: ['rails'] });
  const heights = [13, 19, 15, 22, 11, 17];
  heights.forEach((height, i) => {
    const left = i < heights.length / 2;
    const x = left ? FACADE_X.left - 3 : FACADE_X.right + 3;
    const z = ((i % 3) + 0.5) * (CHUNK_LENGTH / 3);
    const shade = new Color(place.colors.skyline).multiplyScalar(0.85 + 0.15 * (i % 3));
    parts.push(paintedBox(6, height, CHUNK_LENGTH / 3 - 0.15, shade).translate(x, height / 2, -z));
  });
  return mergeGeometries(parts);
}

/** Un pavé avec les mêmes attributs que les modèles exportés par Blender. */
export function paintedBox(w: number, h: number, d: number, color: Color): BufferGeometry {
  const geometry = new BoxGeometry(w, h, d);
  geometry.deleteAttribute('normal').deleteAttribute('uv');
  const colors = new BufferAttribute(
    new Uint16Array(geometry.attributes.position!.count * 4),
    4,
    true,
  );
  for (let i = 0; i < colors.count; i++) colors.setXYZW(i, color.r, color.g, color.b, 1);
  return geometry.setAttribute('color', colors);
}
