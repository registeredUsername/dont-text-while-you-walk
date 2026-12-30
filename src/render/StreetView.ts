import type Phaser from 'phaser';
import type { Object3D } from 'three';
import { GAME_CONFIG } from '@/config/gameConfig';
import type { CityDef, Light, SmearKind } from '@/content/schemas';
import type { GameState } from '@/core/types';
import { noteSlowdown } from '@/platform/slowdowns';
import {
  clamp,
  EYE,
  horizonY,
  METERS_PER_UNIT,
  PHONE,
  projectY,
  VIEW,
  type Projection,
} from './layout';
import { ambienceOf, WORLD_AMBIENCES, type Ambience } from './street3d/ambiences';
import { ArrivalGate } from './street3d/ArrivalGate';
import { Bubbles } from './street3d/Bubbles';
import { aimCamera } from './street3d/camera';
import { Landing } from './street3d/Landing';
import { ObstacleActors } from './street3d/ObstacleActors';
import { PlayerFall } from './street3d/PlayerFall';
import { Rain } from './street3d/Rain';
import { Ride } from './street3d/Ride';
import { Scenery } from './street3d/Scenery';
import { getStage, type Stage } from './street3d/Stage';
import { WORLDS } from './street3d/streetSets';
import { dressHands } from './PhoneHands';
import { GAME_FONT } from './ui';

const MAX_WARNINGS = 3;
/** Là où l'on pèse moins : ce qu'il reste de la pesanteur, à l'œil. */
const LOW_GRAVITY = 0.36;
const COFFEE = 0x6b3a16;

export interface StreetOptions {
  light?: Light;
  /** L'arrivée du niveau. */
  arrival?: string;
  /** Le monde où mène le passage secret de la ville. */
  world?: string;
}

/** Un décor et sa lumière : la ville, ou le monde derrière un passage secret. */
interface Backdrop {
  scenery: Scenery;
  ambience: Ambience;
}

/**
 * La rue vue par le joueur : une scène three.js affichée sous le canvas transparent de Phaser.
 * Ne contient aucune règle : elle lit `GameState` et dessine. Les alertes et l'assombrissement
 * restent des objets Phaser, comme le téléphone et le HUD.
 */
export class StreetView {
  /** Assombrissement de la rue quand le téléphone est levé (0 à 1). */
  dimming = 0.6;
  private readonly stage: Stage;
  private readonly city: Backdrop;
  private readonly secret: Backdrop | undefined;
  /** Ce qu'on voit en ce moment. */
  private here: Backdrop;
  private readonly gate: ArrivalGate;
  private readonly rain: Rain | undefined;
  private readonly bubbles: Bubbles | undefined;
  private readonly obstacles: ObstacleActors;
  /** Où l'on va retomber, là où un saut emmène loin. */
  private readonly landing: Landing | undefined;
  private readonly fall = new PlayerFall();
  private readonly ride = new Ride();
  private readonly warnings: Phaser.GameObjects.Text[] = [];
  private readonly peripheralDim: Phaser.GameObjects.Rectangle;
  /** Double expresso : le monde vu à travers une tasse. */
  private readonly brew: Phaser.GameObjects.Rectangle;
  private cameraLane = 0;
  private eye: number = EYE.standing;

  constructor(
    private readonly scene: Phaser.Scene,
    private readonly place: CityDef,
    { light = 'day', arrival, world }: StreetOptions = {},
  ) {
    const ambience = ambienceOf(light, place);
    this.obstacles = new ObstacleActors(place.gravity ? LOW_GRAVITY : 1);
    this.landing = place.gravity && new Landing();
    dressHands(scene.textures, place.gravity !== undefined);
    this.stage = getStage(scene.scale);
    // Le monde secret est prêt d'avance : on y entre en pleine course.
    this.secret = secretBackdrop(world);
    this.city = { scenery: new Scenery(place, ambience), ambience };
    this.gate = new ArrivalGate(arrival, ambience.glow);
    this.rain = ambience.rain ? new Rain() : undefined;
    this.bubbles = this.secret?.ambience.bubbles ? new Bubbles() : undefined;
    this.here = this.city;
    if (this.secret) {
      // Dessiné une fois tout de suite, pour que le téléphone n'ait rien à préparer en y entrant.
      this.show(this.secret);
      this.stage.render();
    }
    this.show(this.city);
    scene.events.once('shutdown', () => {
      this.stage.close();
      this.obstacles.dispose();
      this.ride.dispose();
      this.rain?.dispose();
      this.bubbles?.dispose();
    });

    // Téléphone levé, la rue n'est vue que du coin de l'œil : on l'assombrit.
    this.peripheralDim = scene.add
      .rectangle(0, 0, VIEW.width, VIEW.height, 0x0b0c0e, 0)
      .setOrigin(0)
      .setDepth(1400);
    this.brew = scene.add
      .rectangle(0, 0, VIEW.width, VIEW.height, COFFEE)
      .setOrigin(0)
      .setDepth(1390)
      .setAlpha(0);
    for (let k = 0; k < MAX_WARNINGS; k++) {
      this.warnings.push(
        scene.add
          .text(0, 0, '', {
            fontFamily: GAME_FONT,
            fontSize: '30px',
            fontStyle: 'bold',
            color: '#ffffff',
            backgroundColor: '#c0392b',
            padding: { x: 12, y: 6 },
          })
          .setOrigin(0.5)
          .setDepth(1500)
          .setVisible(false),
      );
    }
  }

  /** La lumière du moment, pour ce qui n'est pas dans la rue : les mains. */
  get ambience(): Ambience {
    return this.here.ambience;
  }

  /** Passe dans le monde secret, ou revient en ville. */
  visit(secret: boolean): void {
    this.show((secret && this.secret) || this.city);
  }

  private show(backdrop: Backdrop): void {
    this.here = backdrop;
    backdrop.scenery.show();
    const inTown = backdrop === this.city;
    const extras: Array<Object3D | undefined> = [
      inTown ? this.gate.root : undefined,
      inTown ? this.rain?.mesh : this.bubbles?.mesh,
      this.landing?.root,
    ];
    this.stage.open(
      backdrop.ambience,
      backdrop.scenery.root,
      this.obstacles.root,
      this.fall.phone,
      this.ride.root,
      ...extras.filter((object) => object !== undefined),
    );
  }

  update(state: GameState, deltaMs: number): void {
    // Caméra : suit le couloir du joueur avec un lissage (le changement de couloir reste instantané en jeu).
    const targetLane = state.lane - (GAME_CONFIG.lanes - 1) / 2;
    this.cameraLane += (targetLane - this.cameraLane) * clamp(deltaMs / 70, 0, 1);
    // Hauteur des yeux : saut en cloche, accroupissement rapide mais lissé.
    if (state.jumpRemaining > 0) {
      const { seconds, height } = state.leap;
      const t = 1 - state.jumpRemaining / seconds;
      const top = EYE.standing + EYE.jumpApex * height * Math.sin(Math.PI * t);
      // Un rebond part d'un saut déjà en cours : il le rattrape au lieu de repartir du sol.
      this.eye = height > 1 ? this.eye + (top - this.eye) * clamp(deltaMs / 90, 0, 1) : top;
    } else {
      const target = state.duckRemaining > 0 ? EYE.ducking : EYE.standing;
      this.eye += (target - this.eye) * clamp(deltaMs / 45, 0, 1);
    }
    // À terre, le joueur n'a plus son téléphone sous les yeux.
    const absorbed = state.phone.progress * (1 - this.fall.fallen);
    const { roll, ...proj } = this.fall.update(
      { horizon: horizonY(absorbed), cameraLane: this.cameraLane, eye: this.eye },
      state.over,
      deltaMs / 1000,
    );
    this.peripheralDim.setFillStyle(0x0b0c0e, this.dimming * absorbed);
    const wired = state.boost?.id === 'espresso' ? 0.2 + 0.05 * Math.sin(state.time * 9) : 0;
    this.brew.alpha += (wired - this.brew.alpha) * clamp(deltaMs / 120, 0, 1);
    this.here.scenery.update(state);
    this.gate.update(state);
    this.rain?.update(state.time, state.distance * METERS_PER_UNIT);
    this.bubbles?.update(state.time, state.distance * METERS_PER_UNIT);
    this.landing?.update(state);
    this.obstacles.update(state, proj, deltaMs);
    const riding = state.boost?.id === 'scooter' && !state.over;
    this.ride.update(
      riding,
      proj.cameraLane,
      proj.eye,
      targetLane - this.cameraLane,
      deltaMs / 1000,
    );
    this.drawWarnings(state, proj);

    // La rue n'est pas dans la caméra Phaser : elle reprend son tremblement (chocs, bord du trottoir).
    const { isRunning, intensity } = this.scene.cameras.main.shakeEffect;
    const jolt = (amount: number, size: number): number =>
      isRunning ? (Math.random() * 2 - 1) * amount * size : 0;
    aimCamera(
      this.stage.camera,
      proj,
      jolt(intensity.x, VIEW.width),
      jolt(intensity.y, VIEW.height),
      roll,
    );
    const slowFps = this.stage.render();
    if (slowFps) noteSlowdown({ place: this.place.name, time: state.time, fps: slowFps });
  }

  /** « Moins de secousses » : la tête du joueur ne bascule plus. */
  setCalm(calm: boolean): void {
    this.fall.calm = calm;
    this.ride.calm = calm;
  }

  /** L'arrivée : des confettis. */
  celebrate(): void {
    this.obstacles.confetti();
  }

  /** Un choc : l'obstacle clignote et valse, le joueur trébuche. */
  flash(uid: number): void {
    const hit = this.obstacles.knock(uid);
    if (hit) this.fall.hit(hit.response, hit.side);
  }

  /** Balayé par la trottinette : l'obstacle valse, le joueur ne sent rien. */
  sweep(uid: number): void {
    this.obstacles.knock(uid);
  }

  /** Un bonus ramassé disparaît dans un éclat. */
  collect(uid: number): void {
    this.obstacles.collect(uid);
  }

  /** De l'eau ou de la poudre plein la vue. */
  splash(kind?: SmearKind): void {
    this.obstacles.splash(kind);
  }

  /**
   * Téléphone levé, la rue proche est cachée : on affiche les alertes des obstacles
   * qui approchent derrière le téléphone (le joueur les « sent venir »).
   */
  private drawWarnings(state: GameState, proj: Projection): void {
    const phoneTop = PHONE.downTop + (PHONE.upTop - PHONE.downTop) * state.phone.progress;
    const hidden = state.obstacles
      .filter((o) => !state.over && !o.resolved && o.def.warning && o.def.kind === 'hazard')
      .map((o) => ({ o, d: o.z - state.distance }))
      .filter(({ o, d }) =>
        // Ce qui arrive de derrière ne se voit jamais : on l'annonce toujours.
        o.def.moves === 'behind'
          ? o.honked
          : d > 0 && projectY(proj, d) > phoneTop && state.phone.progress > 0.5,
      )
      .sort((a, b) => a.d - b.d)
      .slice(0, MAX_WARNINGS);
    this.warnings.forEach((text, i) => {
      const item = hidden[i];
      if (!item) {
        text.setVisible(false);
        return;
      }
      const laneCenter =
        item.o.lane + item.o.def.width / 2 - GAME_CONFIG.lanes / 2 - this.cameraLane;
      const urgency = 1 - clamp(item.d / 30, 0, 1);
      text.setText(`⚠ ${item.o.def.warning}`).setScale(0.85 + urgency * 0.25);
      // Du côté du danger, mais en entier.
      const reach = (VIEW.width - text.displayWidth) / 2 - 12;
      text
        .setPosition(
          VIEW.width / 2 + clamp(laneCenter * 200, -reach, reach),
          phoneTop - 50 - i * 56,
        )
        .setAlpha(0.6 + 0.4 * Math.abs(Math.sin(state.time * (4 + urgency * 8))))
        .setVisible(true);
    });
  }
}

function secretBackdrop(world: string | undefined): Backdrop | undefined {
  const place = world ? WORLDS[world] : undefined;
  const ambience = world ? WORLD_AMBIENCES[world] : undefined;
  return place && ambience ? { scenery: new Scenery(place, ambience), ambience } : undefined;
}
