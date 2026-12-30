import {
  Box3,
  BufferGeometry,
  CanvasTexture,
  CircleGeometry,
  Color,
  DoubleSide,
  Group,
  type Material,
  Mesh,
  MeshBasicMaterial,
  Sprite,
  SpriteMaterial,
  SRGBColorSpace,
  Vector3,
  type Object3D,
} from 'three';
import { GAME_CONFIG } from '@/config/gameConfig';
import type { ObstacleDef, SmearKind } from '@/content/schemas';
import { isCrossing, sightingOf, type Sighting } from '@/core/motion';
import type { GameState, ObstacleInstance } from '@/core/types';
import { ASSET_MANIFEST, FALLBACK_ASSET, FALLBACK_COLOR, GIFT_BOX } from '../assetManifest';
import { clamp, METERS_PER_UNIT, type Projection } from '../layout';
import { depthOf } from './camera';
import { Debris } from './Debris';
import { Falling, fallOf } from './falls';
import { BUBBLE, getModel, GLASS, LIT, meshesOf, partName, TOY, TOY_HIT } from './models';
import { paintedBox } from './Scenery';

const FLASH_MS = 320;
/** Distance (u) sur laquelle un obstacle surgit à l'horizon, puis s'écarte une fois dépassé. */
const APPEAR_UNITS = 8;
const LEAVE_UNITS = 2;
/** Longueur d'un véhicule qui double (m), par couloir de large. */
const VEHICLE_METERS = 2.7;
/** Bas de la vitre et de l'échafaudage (m) : au-dessus de cette hauteur, la caméra les toucherait. */
const DUCK_CLEARANCE = 1.1;

/** Hauteur gagnée par un bonus qu'il faut attraper en sautant (m). */
const HIGH = 0.95;
/** Le temps qu'un paquet met à s'ouvrir (s), et la profondeur d'où sort le cadeau (m). */
const UNWRAP_SECONDS = 0.55;
const INSIDE = 0.75;

const SPARKS = [0xffe08a, 0xfbf8f1, 0xffc93c];
const WATER = [0x4fc3e8, 0xbff3ff, 0xfbf8f1];
const POWDER = [0xe83e8c, 0xffc93c, 0x34b56a, 0x2f8fe0, 0x8f4fd0, 0xf5802a];
/** Hauteur d'un ballon au sommet de son rebond (m) : celle de la tête du joueur. */
const HEAD_HEIGHT = 1.32;
const CONFETTI = [0xe2483d, 0xffc93c, 0x3fa66b, 0x3b78c4, 0xf39bb0, 0xfbf8f1];

const SHADOW_SHAPE = new CircleGeometry(1, 18).rotateX(-Math.PI / 2);
const SHADOW = new MeshBasicMaterial({
  color: 0x1c2333,
  transparent: true,
  opacity: 0.2,
  depthWrite: false,
});

/** Ce qui arrive de derrière s'annonce au sol, devant le joueur : des chevrons dans son couloir. */
const CHEVRON = new BufferGeometry().setFromPoints(
  [
    [-0.36, 0, 0, -0.4, 0.36, 0],
    [0, -0.4, 0.36, 0.22, 0.36, 0],
    [0, -0.4, 0, -0.18, 0.36, 0.22],
    [0, -0.18, -0.36, 0.22, -0.36, 0],
    [0, -0.18, -0.36, 0, 0, -0.4],
  ].flatMap(([x1 = 0, z1, x2 = 0, z2, x3 = 0, z3]) => [
    new Vector3(x1, 0, z1),
    new Vector3(x2, 0, z2),
    new Vector3(x3, 0, z3),
  ]),
);
const ALERT = new MeshBasicMaterial({ color: 0xffb300, side: DoubleSide });
/** Où ils se dessinent (m devant la caméra). */
const CHEVRONS_AT = [2.1, 2.9, 3.8, 4.9];

/** Les pièces qui ne réagissent pas à la lumière comme le reste. */
const SPECIAL: Readonly<Record<string, Material>> = {
  glass: GLASS,
  bubble: BUBBLE,
  flame: LIT,
  glow: LIT,
};

interface Actor {
  def: ObstacleDef;
  root: Group;
  body: Object3D;
  /** Pièces opaques, à faire clignoter. */
  meshes: Mesh[];
  /** Jambes et bras (nœuds `leg_*` et `arm_*` du modèle). */
  limbs: Array<{ node: Object3D; phase: number; amplitude: number }>;
  /** Bouffées de vapeur (nœuds `puff-*`), et d'où elles sortent. */
  puffs: Array<{ node: Object3D; from: Vector3 }>;
  /** Ce qui rebondit sur place (nœud `hop`) : le ballon à reprendre de la tête. */
  hops: Array<{ node: Object3D; from: number }>;
  /** Flammes (nœuds `flame`) : elles vacillent, et éclairent même la nuit. */
  flames: Object3D[];
  /** Ce qui vibre (nœud `drill`) : un marteau-piqueur. */
  drills: Array<{ node: Object3D; from: number }>;
  /** Les chevrons qui l'annoncent, s'il arrive de derrière. */
  alert?: Group;
  /** Le paquet d'un cadeau, son couvercle, et à quel point il est ouvert (0 à 1). */
  wrapping?: { lid: Object3D | undefined; from: number; opened: number };
  /** Côté vers lequel il s'écarte s'il passe tout près de la caméra. */
  side: 1 | -1;
  hitTimer: number;
}

/** Les obstacles et bonus de la partie : un modèle posé dans la rue par `ObstacleInstance`. */
export class ObstacleActors {
  readonly root = new Group();
  private readonly actors = new Map<number, Actor>();
  /** Obstacles percutés : ils tombent, et ne reprennent plus leur place. */
  private readonly fallen = new Set<number>();
  private falls: Array<{ falling: Falling; actor: Actor }> = [];
  private readonly debris: Debris;
  private lastDistance = 0;
  /** Allure du joueur (m/s). */
  private speed = 0;

  /** `gravity` : 1 sur Terre. En dessous, tout ce qu'on bouscule s'envole au ralenti. */
  constructor(private readonly gravity = 1) {
    this.debris = new Debris(gravity);
    this.root.add(this.debris.mesh);
  }

  update(state: GameState, proj: Projection, deltaMs: number): void {
    const walked = (state.distance - this.lastDistance) * METERS_PER_UNIT;
    this.lastDistance = state.distance;
    this.speed = state.speed * METERS_PER_UNIT;
    this.updateFalls(deltaMs / 1000, walked, deltaMs);

    const seen = new Set<number>();
    for (const obstacle of state.obstacles) {
      const sight = sightingOf(obstacle, state.distance);
      if (sight.ahead > GAME_CONFIG.viewDistance + 1 || this.fallen.has(obstacle.uid)) continue;
      seen.add(obstacle.uid);
      const actor = this.actors.get(obstacle.uid) ?? this.spawn(obstacle, state);
      placeActor(actor, obstacle, sight, proj, deltaMs);
      if (obstacle.def.moves === 'behind') steer(actor, obstacle, state.distance, proj);
      animate(actor, obstacle, state);
      warn(actor, obstacle, state.time);
      puff(actor, state.time);
      flicker(actor, state.time);
      hop(actor, state.time);
      hammer(actor, state.time);
      unwrap(actor, state.bonus?.open ? deltaMs / 1000 : 0);
    }
    for (const [uid, actor] of this.actors) {
      if (seen.has(uid)) continue;
      this.root.remove(actor.root);
      this.actors.delete(uid);
    }
  }

  /**
   * L'obstacle percuté clignote et tombe, vers le milieu du trottoir. Renvoie comment il fallait
   * l'éviter, et le côté où il part.
   */
  knock(uid: number): { response: ObstacleDef['response']; side: number } | undefined {
    const actor = this.actors.get(uid);
    if (!actor) return undefined;
    const { def, root, body } = actor;
    this.actors.delete(uid);
    this.fallen.add(uid);
    this.root.remove(root);
    body.position.set(0, 0, 0);
    body.rotation.set(0, 0, 0);

    const fall = fallOf(def.assetKey);
    const side = -Math.sign(root.position.x) || actor.side;
    const falling = new Falling(body, fall, root.position, side, this.speed, this.gravity);
    this.falls.push({ falling, actor });
    this.root.add(falling.root);
    actor.hitTimer = FLASH_MS;
    if (fall.debris) {
      const { colors, count, size } = fall.debris;
      const { elevation = 0, height } = ASSET_MANIFEST[def.assetKey] ?? FALLBACK_ASSET;
      const from = root.position.clone().setY(elevation + Math.min(height, 1.8) / 2);
      this.debris.burst(from, def.width * 0.4, colors, count, size, this.speed + 2);
    }
    return { response: def.response, side };
  }

  /** Un bonus ramassé : il ne reste que des étincelles. */
  collect(uid: number): void {
    const actor = this.actors.get(uid);
    if (!actor) return;
    this.actors.delete(uid);
    this.fallen.add(uid);
    this.root.remove(actor.root);
    const from = actor.root.position.clone().setY(actor.def.high ? 1 + HIGH : 1);
    from.z = Math.min(from.z, -1.2);
    this.debris.burst(from, 0.2, SPARKS, 7, 0.05, this.speed + 2);
  }

  /** Une gerbe d'eau, ou un nuage de poudre, devant le joueur. */
  splash(kind: SmearKind = 'water'): void {
    // Moins vite que le joueur : la rue ne reste pas cachée derrière.
    const [colors, height, push] =
      kind === 'water' ? [WATER, 0.3, this.speed + 1] : [POWDER, 1.2, this.speed * 0.45];
    this.debris.burst(new Vector3(0, height, -2.4), 1.2, colors, 54, 0.055, push);
  }

  /** Une pluie de confettis devant le joueur. */
  confetti(): void {
    for (const side of [-1, 1]) {
      const from = new Vector3(side * 1.5, 1.5, -4.5);
      this.debris.burst(from, 0.8, CONFETTI, 46, 0.07, this.speed + 1);
    }
  }

  /** Rend la mémoire graphique propre à cette partie. */
  dispose(): void {
    this.debris.mesh.dispose();
  }

  private updateFalls(dt: number, walked: number, deltaMs: number): void {
    this.falls = this.falls.filter(({ falling, actor }) => {
      blink(actor, deltaMs);
      if (falling.update(dt, walked)) return true;
      this.root.remove(falling.root);
      return false;
    });
    this.debris.update(dt, walked);
  }

  private spawn(obstacle: ObstacleInstance, { bonus }: GameState): Actor {
    const { def, uid } = obstacle;
    const entry = ASSET_MANIFEST[def.assetKey] ?? FALLBACK_ASSET;
    const model = entry.type === 'model' ? getModel(entry.url, uid) : undefined;
    const body = (model ?? getPlaceholder(def)).clone();
    const meshes = meshesOf(body).filter((mesh) => {
      const special = SPECIAL[partName(mesh)];
      mesh.material = special ?? TOY;
      return !special;
    });
    const limbs = body.children.flatMap((node) => {
      const [kind, side] = partName(node).split('_');
      if (kind !== 'leg' && kind !== 'arm') return [];
      // Bras et jambes opposés avancent ensemble.
      const phase = (side === 'l') === (kind === 'leg') ? 0 : Math.PI;
      return [{ node, phase, amplitude: kind === 'leg' ? 1 : 0.7 }];
    });
    const named = (name: string) => body.children.filter((node) => partName(node) === name);
    const puffs = named('puff').map((node) => ({ node, from: node.position.clone() }));
    const hops = named('hop').map((node) => ({ node, from: node.position.y }));
    const flames = named('flame');
    const drills = named('drill').map((node) => ({ node, from: node.position.y }));
    const shadow = layShadow(meshes);
    // Pleine largeur, il n'y a rien de posé au milieu ; une flaque n'a pas d'ombre.
    shadow.visible = def.width < GAME_CONFIG.lanes && entry.height > 0.1;
    const root = new Group().add(body, shadow);
    const side = uid % 2 === 0 ? 1 : -1;
    const alert = def.moves === 'behind' ? layChevrons() : undefined;
    if (alert) root.add(alert);
    const box = obstacle.gift ? getModel(GIFT_BOX, obstacle.lane)?.clone() : undefined;
    for (const mesh of box ? meshesOf(box) : []) mesh.material = TOY;
    const lid = box?.children.find((node) => partName(node) === 'lid');
    if (box) root.add(box);
    const actor: Actor = {
      def,
      root,
      body,
      meshes,
      limbs,
      puffs,
      hops,
      flames,
      drills,
      alert,
      // La jauge était déjà pleine quand il est apparu : il attend grand ouvert.
      wrapping: box && { lid, from: lid?.position.y ?? 0, opened: bonus?.open ? 1 : 0 },
      side,
      hitTimer: 0,
    };
    this.actors.set(uid, actor);
    this.root.add(root);
    return actor;
  }
}

function placeActor(
  actor: Actor,
  obstacle: ObstacleInstance,
  { ahead: d, side, lift }: Sighting,
  proj: Projection,
  deltaMs: number,
): void {
  const { def } = obstacle;
  const center = obstacle.lane + side + def.width / 2 - GAME_CONFIG.lanes / 2;
  let x = center;
  let y = def.high ? HIGH : lift * HEAD_HEIGHT;
  let scale = clamp((GAME_CONFIG.viewDistance - d) / APPEAR_UNITS, 0.001, 1);
  let tilt = 0;

  // Une fois dépassé, l'obstacle s'écarte : la caméra ne doit pas passer au travers.
  const past = clamp(-d / LEAVE_UNITS, 0, 1);
  if (past > 0 && def.moves !== 'behind') {
    const reach = def.width / 2 + 0.5;
    const offset = center - proj.cameraLane;
    const overlap = clamp((reach - Math.abs(offset)) / 0.4, 0, 1) * past;
    if (def.response === 'duck') {
      y = past * Math.max(0, proj.eye - DUCK_CLEARANCE);
    } else if (def.response === 'collect') {
      scale = Math.max(0.001, 1 - overlap);
    } else if (def.response === 'dodge') {
      const side = Math.abs(offset) > 0.1 ? Math.sign(offset) : actor.side;
      x += side * overlap * reach;
      tilt = -side * overlap * 0.5;
    }
  }
  if (obstacle.leading) {
    // Le chat change de couloir en trottant, et regarde où il va.
    const last = actor.root.position.x;
    x = last + (x - last) * clamp(deltaMs / 160, 0, 1);
    actor.body.rotation.y = Math.PI + clamp((last - center) * 1.2, -0.9, 0.9);
  }
  actor.root.position.set(x, 0, -depthOf(d));
  actor.root.scale.setScalar(scale);
  actor.body.position.y = y;
  actor.body.rotation.z = tilt;
}

/** Un véhicule braque pour se rabattre, puis redresse. */
function steer(
  { body, root, def }: Actor,
  obstacle: ObstacleInstance,
  distance: number,
  { cameraLane }: Projection,
): void {
  const now = sightingOf(obstacle, distance);
  const next = sightingOf(obstacle, distance + 1);
  const advance = (1 + next.ahead - now.ahead) * METERS_PER_UNIT;
  body.rotation.y = -Math.atan2(next.side - now.side, advance);
  // Il part de derrière la caméra. Si elle est dans sa file (rien ne l'a arrêté), on ne le montre
  // qu'une fois passé, plutôt que de l'intérieur.
  const front = -root.position.z;
  const inside = Math.abs(root.position.x - cameraLane) < def.width / 2 + 0.1;
  body.visible = front > (inside ? def.width * VEHICLE_METERS : 0);
}

/** Démarche de jouet : jambes et bras battent, le corps se dandine. Les bonus flottent. */
function animate(actor: Actor, obstacle: ObstacleInstance, { time, distance }: GameState): void {
  const { def, uid } = obstacle;
  const crossing = isCrossing(obstacle, distance);
  const pace = crossing ? 4 : obstacle.leading ? 7 : def.speed;
  if (def.moves === 'crosses') {
    // Il se tourne vers l'autre côté quand il se lance.
    const heading = crossing ? -(obstacle.from ?? 1) * 1.25 : 0;
    actor.body.rotation.y += (heading - actor.body.rotation.y) * 0.18;
  }
  if (def.moves === 'bounces') {
    actor.body.rotation.x = time * 5 + uid;
    return;
  }
  if (def.kind === 'pickup') {
    actor.body.position.y += 0.06 * Math.sin(time * 3 + uid);
    actor.body.rotation.y = 0.6 * Math.sin(time * 2 + uid);
  } else if (pace > 0) {
    const phase = time * (5 + pace) + uid;
    const swing = Math.min(0.55, 0.15 + pace * 0.1);
    for (const limb of actor.limbs) {
      limb.node.rotation.x = Math.sin(phase + limb.phase) * swing * limb.amplitude;
    }
    actor.body.rotation.z += 0.04 * Math.sin(phase);
    actor.body.position.y += 0.025 * Math.abs(Math.cos(phase));
  }
}

/** Les chevrons clignotent dans son couloir, du coup de klaxon jusqu'à ce qu'il passe. */
function warn({ alert, root, def }: Actor, obstacle: ObstacleInstance, time: number): void {
  if (!alert) return;
  alert.visible = !!obstacle.honked && !obstacle.resolved;
  if (!alert.visible) return;
  alert.position.set(0, 0, -root.position.z); // devant le joueur, pas à côté du véhicule
  alert.children.forEach((chevron, i) => {
    const size = 0.75 + 0.35 * Math.max(0, Math.sin(time * 14 - i * 1.3));
    chevron.scale.set(size * def.width, 1, size);
  });
}

function layChevrons(): Group {
  const group = new Group();
  for (const depth of CHEVRONS_AT) {
    const chevron = new Mesh(CHEVRON, ALERT);
    chevron.position.set(0, 0.03, -depth);
    group.add(chevron);
  }
  return group;
}

/** La vapeur sort par bouffées, qui montent, gonflent puis s'effacent. */
function puff({ puffs }: Actor, time: number): void {
  puffs.forEach(({ node, from }, i) => {
    const rise = (time * 0.55 + i / puffs.length) % 1;
    node.position.y = from.y + rise * 0.95;
    node.position.x = from.x + 0.12 * Math.sin(rise * 5 + i);
    node.scale.setScalar(0.35 + 0.8 * Math.sin(Math.PI * Math.min(1, rise * 1.05)) ** 0.7);
  });
}

/** Un ballon qui monte, redescend, et n'arrive jamais jusqu'au sol. */
function hop({ hops }: Actor, time: number): void {
  for (const { node, from } of hops) {
    node.position.y = from + 0.45 * Math.abs(Math.sin(time * 3.2));
    node.rotation.x = -time * 3;
  }
}

/** La jauge est pleine : le couvercle saute, et le cadeau sort de son paquet. */
function unwrap({ body, wrapping }: Actor, seconds: number): void {
  if (!wrapping) return;
  const { lid, from } = wrapping;
  const t = (wrapping.opened = clamp(wrapping.opened + seconds / UNWRAP_SECONDS, 0, 1));
  if (lid) {
    lid.position.y = from + 1.7 * t * (2 - t);
    lid.rotation.set(-2.4 * t, 0, 1.6 * t);
    lid.scale.setScalar(Math.max(0.001, 1 - t ** 3));
  }
  // Il dépasse un peu sa taille avant de se poser, comme un diable qui sort de sa boîte.
  const out = 1 + 2.7 * (t - 1) ** 3 + 1.7 * (t - 1) ** 2;
  body.scale.setScalar(Math.max(0.001, out));
  body.position.y -= INSIDE * (1 - out);
}

/** Il travaille par à-coups : une longue rafale, une petite pause. */
function hammer({ drills }: Actor, time: number): void {
  const working = time % 1.7 < 1.35;
  for (const { node, from } of drills) {
    node.position.y = from + (working ? 0.028 * Math.abs(Math.sin(time * 58)) : 0);
    node.rotation.z = working ? 0.025 * Math.sin(time * 71) : 0;
  }
}

function flicker({ flames }: Actor, time: number): void {
  flames.forEach((node, i) => {
    node.scale.set(1, 1 + 0.16 * Math.sin(time * 19 + i) + 0.1 * Math.sin(time * 31), 1);
  });
}

function blink(actor: Actor, deltaMs: number): void {
  if (actor.hitTimer <= 0) return;
  actor.hitTimer -= deltaMs;
  const red = actor.hitTimer > 0 && Math.floor(actor.hitTimer / 80) % 2 === 0;
  for (const mesh of actor.meshes) mesh.material = red ? TOY_HIT : TOY;
}

/** Un rond sombre sous l'objet, à la taille de son emprise au sol. */
function layShadow(meshes: Mesh[]): Mesh {
  const box = new Box3();
  for (const mesh of meshes) box.expandByObject(mesh);
  const size = box.getSize(new Vector3());
  const shadow = new Mesh(SHADOW_SHAPE, SHADOW);
  box.getCenter(shadow.position).setY(0.015);
  shadow.scale.set(size.x * 0.55, 1, size.z * 0.6);
  return shadow;
}

const placeholders = new Map<string, Group>();

/** Boîte d'un obstacle sans modèle, construite une fois puis copiée. */
function getPlaceholder(def: ObstacleDef): Group {
  const box = placeholders.get(def.id) ?? buildPlaceholder(def);
  placeholders.set(def.id, box);
  return box;
}

/** Une boîte de couleur avec le nom de l'obstacle dessus. */
function buildPlaceholder(def: ObstacleDef): Group {
  const entry = ASSET_MANIFEST[def.assetKey] ?? FALLBACK_ASSET;
  const { width, height, elevation = 0 } = entry;
  const color = new Color(entry.type === 'placeholder' ? entry.color : FALLBACK_COLOR);
  const depth = Math.min(width, 0.4);
  const box = new Mesh(paintedBox(width, height, depth, color));
  box.position.set(0, elevation + height / 2, -depth / 2);

  const canvas = document.createElement('canvas');
  canvas.width = 512;
  canvas.height = 96;
  const ctx = canvas.getContext('2d');
  if (ctx) {
    ctx.font = 'bold 56px system-ui, sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.lineWidth = 10;
    ctx.strokeText(def.label, 256, 48, 500);
    ctx.fillStyle = '#ffffff';
    ctx.fillText(def.label, 256, 48, 500);
  }
  const map = new CanvasTexture(canvas);
  map.colorSpace = SRGBColorSpace;
  const label = new Sprite(new SpriteMaterial({ map }));
  label.scale.set(1.6, 0.3, 1);
  label.position.set(0, elevation + height / 2, 0.1);
  return new Group().add(box, label);
}
