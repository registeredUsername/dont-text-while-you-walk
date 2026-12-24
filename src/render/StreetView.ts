import type Phaser from 'phaser';
import { GAME_CONFIG } from '@/config/gameConfig';
import type { CityDef, Light } from '@/content/schemas';
import type { GameState } from '@/core/types';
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
import { ambienceOf, type Ambience } from './street3d/ambiences';
import { ArrivalGate } from './street3d/ArrivalGate';
import { aimCamera } from './street3d/camera';
import { ObstacleActors } from './street3d/ObstacleActors';
import { PlayerFall } from './street3d/PlayerFall';
import { Rain } from './street3d/Rain';
import { Scenery } from './street3d/Scenery';
import { getStage, type Stage } from './street3d/Stage';
import { GAME_FONT } from './ui';

const MAX_WARNINGS = 3;

/**
 * La rue vue par le joueur : une scène three.js affichée sous le canvas transparent de Phaser.
 * Ne contient aucune règle : elle lit `GameState` et dessine. Les alertes et l'assombrissement
 * restent des objets Phaser, comme le téléphone et le HUD.
 */
export class StreetView {
  /** Assombrissement de la rue quand le téléphone est levé (0 à 1). */
  dimming = 0.6;
  readonly ambience: Ambience;
  private readonly stage: Stage;
  private readonly scenery: Scenery;
  private readonly gate: ArrivalGate;
  private readonly rain: Rain | undefined;
  private readonly obstacles = new ObstacleActors();
  private readonly fall = new PlayerFall();
  private readonly warnings: Phaser.GameObjects.Text[] = [];
  private readonly peripheralDim: Phaser.GameObjects.Rectangle;
  private cameraLane = 0;
  private eye: number = EYE.standing;

  constructor(
    private readonly scene: Phaser.Scene,
    city: CityDef,
    { light = 'day', arrival }: { light?: Light; arrival?: string } = {},
  ) {
    const ambience = ambienceOf(light, city.colors.sky);
    this.ambience = ambience;
    this.stage = getStage(scene.scale);
    this.scenery = new Scenery(city, ambience);
    this.gate = new ArrivalGate(arrival, ambience.glow);
    this.rain = ambience.rain ? new Rain() : undefined;
    this.stage.open(
      ambience,
      this.scenery.root,
      this.gate.root,
      this.obstacles.root,
      this.fall.phone,
      ...(this.rain ? [this.rain.mesh] : []),
    );
    scene.events.once('shutdown', () => {
      this.stage.close();
      this.obstacles.dispose();
      this.rain?.dispose();
    });

    // Téléphone levé, la rue n'est vue que du coin de l'œil : on l'assombrit.
    this.peripheralDim = scene.add
      .rectangle(0, 0, VIEW.width, VIEW.height, 0x0b0c0e, 0)
      .setOrigin(0)
      .setDepth(1400);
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

  update(state: GameState, deltaMs: number): void {
    // Caméra : suit le couloir du joueur avec un lissage (le changement de couloir reste instantané en jeu).
    const targetLane = state.lane - (GAME_CONFIG.lanes - 1) / 2;
    this.cameraLane += (targetLane - this.cameraLane) * clamp(deltaMs / 70, 0, 1);
    // Hauteur des yeux : saut en cloche, accroupissement rapide mais lissé.
    if (state.jumpRemaining > 0) {
      const t = 1 - state.jumpRemaining / GAME_CONFIG.player.jumpSeconds;
      this.eye = EYE.standing + EYE.jumpApex * Math.sin(Math.PI * t);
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
    this.scenery.update(state);
    this.gate.update(state);
    this.rain?.update(state.time, state.distance * METERS_PER_UNIT);
    this.obstacles.update(state, proj, deltaMs);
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
    this.stage.render();
  }

  /** « Moins de secousses » : la tête du joueur ne bascule plus. */
  setCalm(calm: boolean): void {
    this.fall.calm = calm;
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

  /**
   * Téléphone levé, la rue proche est cachée : on affiche les alertes des obstacles
   * qui approchent derrière le téléphone (le joueur les « sent venir »).
   */
  private drawWarnings(state: GameState, proj: Projection): void {
    const phoneTop = PHONE.downTop + (PHONE.upTop - PHONE.downTop) * state.phone.progress;
    const hidden = state.obstacles
      .filter((o) => !state.over && !o.resolved && o.def.warning && o.def.kind === 'hazard')
      .map((o) => ({ o, d: o.z - state.distance }))
      .filter(({ d }) => d > 0 && projectY(proj, d) > phoneTop && state.phone.progress > 0.5)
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
      text
        .setText(`⚠ ${item.o.def.warning}`)
        .setPosition(VIEW.width / 2 + laneCenter * 200, phoneTop - 50 - i * 56)
        .setScale(0.85 + urgency * 0.25)
        .setAlpha(0.6 + 0.4 * Math.abs(Math.sin(state.time * (4 + urgency * 8))))
        .setVisible(true);
    });
  }
}
