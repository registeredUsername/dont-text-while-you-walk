import type Phaser from 'phaser';
import {
  AdditiveBlending,
  BackSide,
  DirectionalLight,
  Group,
  Mesh,
  MeshBasicMaterial,
  MeshLambertMaterial,
  SphereGeometry,
  type Material,
  type Object3D,
} from 'three';
import { clamp, horizonY, lerp } from './layout';
import type { Ambience } from './street3d/ambiences';
import { aimCamera } from './street3d/camera';
import { BUBBLE, getModel, GLASS, LIT, meshesOf, partName, TOY } from './street3d/models';
import { getStage, type Stage } from './street3d/Stage';

const EARTH = 'assets/models/ending/earth.glb';
const PLAIN = 'assets/models/ending/lookout.glb';
/** Ce que la fin ajoute à la dernière ville. Le reste du jeu n'y fait jamais allusion. */
export const ENDING_MODELS: readonly string[] = [EARTH, PLAIN];

const DUSK: Ambience = {
  sky: '#0c0a1e',
  fog: [60, 260],
  sun: { color: 0xffd9b8, intensity: 1.5, from: [5, 3, 6] },
  air: { above: 0xb9b6e6, below: 0x6d6590, intensity: 1.15 },
  lamp: 0,
  tint: 0xffffff,
  hands: 0xffffff,
  glow: true,
  rain: false,
};

/** Tous ceux qu'on a croisés, assis là avant nous : modèle, variante, place (m) et angle (rad). */
const CROWD: ReadonlyArray<
  [model: string, variant: number, x: number, ahead: number, turn: number]
> = [
  ['space-granny', 0, -1.9, 6.0, 0.1],
  ['space-baguette', 0, 0.35, 7.6, -0.1],
  ['space-yukata', 1, 1.75, 6.4, -0.22],
  ['space-dabbawala', 0, -0.75, 6.9, 0.16],
  ['space-drummer', 1, 2.75, 7.7, -0.3],
  ['space-selfie', 0, -2.9, 7.9, 0.32],
  ['space-samba', 1, -1.75, 9.0, 0.12],
  ['space-pigeons', 0, 0.9, 5.4, 0.4],
  ['martian', 1, 1.6, 9.2, -0.16],
  ['moonwalker', 0, 3.8, 9.4, Math.PI - 0.3],
  ['honeymoon-buggy', 0, -4.1, 11.5, Math.PI + 0.25],
];

/** La vue assise : hauteur des yeux (m), et de combien on lève la tête (rad). */
const SEATED = { eye: 1.24, up: 0.3 } as const;
/** La Terre : sa distance et son rayon (m), et sa hauteur dans le ciel au début et à la fin (rad). */
const PLANET = { distance: 210, radius: 53, low: -0.26, high: 0.47 } as const;
/**
 * Elle tourne pendant qu'elle se lève : longitude qui nous fait face au début et à la fin (degrés). Elle
 * penche vers nous, pour que l'Europe soit bien en vue.
 */
const SPIN = { from: 146, to: -14, tilt: 0.8, lean: -0.16 } as const;
/** Une ville s'allume quand elle arrive à cette distance du milieu (degrés). */
const IN_VIEW = 66;
/** Le temps de baisser le téléphone, puis de lever la tête, puis de voir le lever de Terre (s). */
const SECONDS = { lower: 1.3, wait: 1.6, rise: 12 } as const;

const air = (color: number, opacity: number): MeshBasicMaterial =>
  new MeshBasicMaterial({
    color,
    opacity,
    transparent: true,
    side: BackSide,
    blending: AdditiveBlending,
    depthWrite: false,
    fog: false,
  });
/** Plus claire que tout le reste : c'est elle qui éclaire. */
const PLANET_TOY = new MeshLambertMaterial({ vertexColors: true, flatShading: true, fog: false });
PLANET_TOY.color.setScalar(1.75);
const CITY = new MeshBasicMaterial({ vertexColors: true, fog: false });
const STARS = new MeshBasicMaterial({ vertexColors: true, fog: false });
/** La lueur derrière la colline, celle qu'on voyait déjà du bout de la rue. */
const GLOW = new MeshBasicMaterial({
  vertexColors: true,
  transparent: true,
  blending: AdditiveBlending,
  depthWrite: false,
  fog: false,
});
const PLAIN_MATERIALS: Readonly<Record<string, Material>> = { sky: STARS, glow: GLOW };

const SPECIAL: Readonly<Record<string, Material>> = { glass: GLASS, bubble: BUBBLE, flame: LIT };

interface City {
  node: Object3D;
  /** Sa longitude (degrés), et depuis quand elle est allumée (s), si elle l'est. */
  longitude: number;
  lit: number;
}

/**
 * La dernière image du jeu : un banc au bout du trottoir, tout le monde assis devant, et la Terre qui
 * se lève. Une ville s'allume après l'autre.
 */
export class Lookout {
  private readonly stage: Stage;
  private readonly planet = new Group();
  private readonly globe = new Group();
  private readonly clouds = new Group();
  private readonly earthlight = new DirectionalLight(0x8ec5ff, 0);
  private readonly crowd: Array<{ body: Object3D; phase: number }> = [];
  private readonly cities: City[] = [];
  private time = 0;
  /** Secondes depuis que le téléphone s'est éteint. */
  private since: number | undefined;

  /** `onCity` : une ville vient de s'allumer. Son rang, de 0 à 6. */
  constructor(
    scene: Phaser.Scene,
    private readonly onCity: (rank: number) => void,
  ) {
    this.stage = getStage(scene.scale);
    this.stage.open(
      DUSK,
      this.buildPlain(),
      this.buildCrowd(),
      this.buildPlanet(),
      this.earthlight,
    );
    this.aim();
    scene.events.once('shutdown', () => {
      this.stage.camera.rotation.x = 0; // la caméra sert à toutes les scènes
      this.stage.close();
    });
  }

  /** Le téléphone est éteint : on lève les yeux. */
  lookUp(): void {
    this.since ??= 0;
  }

  update(deltaMs: number): void {
    const dt = Math.min(deltaMs, 100) / 1000;
    this.time += dt;
    if (this.since !== undefined) this.since += dt;
    for (const { body, phase } of this.crowd) {
      body.position.y = 0.012 * Math.sin(this.time * 1.4 + phase);
      body.rotation.z = 0.012 * Math.sin(this.time * 0.9 + phase);
    }
    this.turnPlanet();
    this.aim();
    this.stage.render();
  }

  /** Avancement du lever de Terre, de 0 à 1. */
  private get risen(): number {
    const { lower, wait, rise } = SECONDS;
    return easeOut(clamp(((this.since ?? 0) - lower - wait) / rise, 0, 1));
  }

  private aim(): void {
    const { lower, wait, rise } = SECONDS;
    const since = this.since ?? 0;
    const phone = 1 - easeInOut(clamp(since / lower, 0, 1));
    const up = easeInOut(clamp((since - lower - wait) / (rise * 0.6), 0, 1));
    const { camera } = this.stage;
    aimCamera(camera, { horizon: horizonY(phone), cameraLane: 0, eye: SEATED.eye });
    camera.rotation.x = SEATED.up * up;
  }

  private turnPlanet(): void {
    const { distance, low, high } = PLANET;
    const { risen } = this;
    const height = lerp(low, high, risen);
    this.planet.position.set(0, distance * Math.sin(height), -distance * Math.cos(height));
    const facing = lerp(SPIN.from, SPIN.to, risen);
    this.globe.rotation.y = -(facing * Math.PI) / 180;
    this.clouds.rotation.y = this.globe.rotation.y * 1.12;
    this.earthlight.position.copy(this.planet.position);
    this.earthlight.intensity = 1.5 * risen;
    if (this.since === undefined || risen === 0) return;
    this.cities.forEach((city, rank) => {
      if (city.lit === 0 && facing - city.longitude < IN_VIEW) {
        city.lit = this.time;
        this.onCity(rank);
      }
      city.node.scale.setScalar(this.shine(city));
    });
  }

  /** Taille d'une ville : elle s'allume d'un coup. À la fin, il y en a une qui fait signe. */
  private shine({ node, lit }: City): number {
    if (lit === 0) return 0.001;
    const age = clamp((this.time - lit) / 0.5, 0, 1);
    const pop = 1 + 1.6 * Math.sin(Math.PI * age) * (1 - age);
    if (node.name !== HOME || this.risen < 1) return pop * age;
    return Math.sin(this.time * 5.2) > -0.2 ? 1.9 : 0.35;
  }

  private buildPlain(): Object3D {
    const plain = new Group();
    for (const mesh of meshesOf(getModel(PLAIN) ?? new Group())) {
      plain.add(new Mesh(mesh.geometry, PLAIN_MATERIALS[partName(mesh)] ?? TOY));
    }
    return plain;
  }

  private buildCrowd(): Object3D {
    const crowd = new Group();
    CROWD.forEach(([name, variant, x, ahead, turn], i) => {
      const body = getModel(`assets/models/obstacles/${name}.glb`, variant)?.clone();
      if (!body) return;
      for (const mesh of meshesOf(body)) mesh.material = SPECIAL[partName(mesh)] ?? TOY;
      body.rotation.y = Math.PI + turn;
      const place = new Group().add(body);
      place.position.set(x, 0, -ahead);
      crowd.add(place);
      this.crowd.push({ body, phase: i * 1.7 });
    });
    return crowd;
  }

  private buildPlanet(): Object3D {
    const { planet, globe, clouds } = this;
    const model = getModel(EARTH);
    for (const node of [...(model?.children ?? [])]) {
      const mesh = node.clone();
      const name = partName(mesh);
      const isCity = name.startsWith('city_');
      for (const part of meshesOf(mesh)) part.material = isCity ? CITY : PLANET_TOY;
      (name === 'clouds' ? clouds : globe).add(mesh);
      if (!isCity) continue;
      const { x, z } = mesh.position;
      mesh.scale.setScalar(0.001);
      this.cities.push({ node: mesh, longitude: (Math.atan2(x, z) * 180) / Math.PI, lit: 0 });
    }
    // Celle du premier jour passe en premier : la Terre tourne vers l'est.
    this.cities.sort((a, b) => b.longitude - a.longitude);
    const axis = new Group().add(globe, clouds);
    axis.rotation.set(SPIN.tilt, 0, SPIN.lean);
    const halo = [air(0x4f9dff, 0.34), air(0x3b7fe0, 0.14)].map(
      (material, i) => new Mesh(new SphereGeometry(1.045 + 0.075 * i, 48, 32), material),
    );
    planet.add(axis, ...halo).scale.setScalar(PLANET.radius);
    planet.position.set(0, -PLANET.distance, 0);
    return planet;
  }
}

/** Là où Maman agite sa lampe. */
const HOME = 'city_geneva';

const easeOut = (t: number): number => 1 - (1 - t) ** 2.4;
const easeInOut = (t: number): number => t * t * (3 - 2 * t);
