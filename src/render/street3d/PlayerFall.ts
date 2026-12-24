import { Group, type Object3D } from 'three';
import type { ObstacleDef } from '@/content/schemas';
import { clamp, lerp, VIEW, type Projection } from '../layout';
import { getModel, meshesOf, TOY } from './models';

export const LOST_PHONE_MODEL = 'assets/models/player/phone.glb';

/** Durée d'un faux pas (s). */
const STUMBLE_SECONDS = 0.65;
/** À terre : hauteur des yeux (m) et inclinaison (rad). */
const LYING = { eye: 0.32, roll: 1.25, horizon: VIEW.height * 0.44 } as const;
/** « Moins de secousses » : ce qui reste d'un faux pas. La chute, elle, se fait sans rouler. */
const CALM_STUMBLE = 0.2;
/** Le temps que le téléphone du premier plan (PhoneView) sorte de l'écran (s). */
const PHONE_LEAVES_AFTER = 0.15;
/** Le téléphone s'arrête à cette distance (m) : hors de portée. */
const OUT_OF_REACH = 1.9;

const { PI, abs, exp, sin } = Math;

/** Où le joueur pose les yeux pendant qu'il perd l'équilibre. */
interface View extends Projection {
  roll: number;
}

/**
 * Ce que le choc fait au joueur : un faux pas, ou la chute quand il n'a plus de vie. Il finit
 * couché sur le côté, à regarder son téléphone hors de portée. Purement visuel.
 */
export class PlayerFall {
  /** Le téléphone qui lui échappe. */
  readonly phone = new Group();
  /** « Moins de secousses » : la caméra ne penche pas et ne rebondit pas. */
  calm = false;
  private stumble: { response: ObstacleDef['response']; side: number; t: number } | undefined;
  private down = 0;
  private side = 1;

  constructor() {
    const model: Object3D | undefined = getModel(LOST_PHONE_MODEL)?.clone();
    for (const mesh of model ? meshesOf(model) : []) mesh.material = TOY;
    if (model) this.phone.add(model);
    this.phone.visible = false;
  }

  /** Avancement de la chute finale : 0 = debout, 1 = à terre. */
  get fallen(): number {
    const t = clamp(this.down / 0.62, 0, 1);
    return t * t;
  }

  /** Le joueur percute un obstacle, qui part de ce côté (-1 = gauche) : lui recule de l'autre. */
  hit(response: ObstacleDef['response'], side: number): void {
    this.stumble = { response, side, t: 0 };
    this.side = side;
  }

  /** Corrige le point de vue. `over` : plus de vie, le joueur s'étale. */
  update(view: Projection, over: boolean, dt: number): View {
    const out: View = { ...view, roll: 0 };
    if (this.stumble) this.applyStumble(out, this.stumble, dt);
    if (over) this.applyFall(out, dt);
    return out;
  }

  private applyStumble(view: View, stumble: NonNullable<PlayerFall['stumble']>, dt: number): void {
    stumble.t += dt;
    if (stumble.t >= STUMBLE_SECONDS) this.stumble = undefined;
    const { response, side, t } = stumble;
    // Le coup part vite, l'équilibre revient doucement.
    const strength = this.calm ? CALM_STUMBLE : 1;
    const k = strength * sin(PI * clamp(t / STUMBLE_SECONDS, 0, 1) ** 0.55);
    if (response === 'jump') {
      // Pris dans les pieds : le nez vers le sol.
      view.eye -= 0.6 * k;
      view.horizon -= 190 * k;
      view.roll = 0.05 * k * sin(t * 22);
    } else if (response === 'duck') {
      // Pris en pleine tête : elle part en arrière.
      view.eye -= 0.25 * k;
      view.horizon += 260 * k;
    } else {
      view.cameraLane -= side * 0.28 * k;
      view.eye -= 0.14 * k;
      view.roll = side * 0.13 * k;
    }
  }

  private applyFall(view: View, dt: number): void {
    this.down += dt;
    const { down: t, fallen, side } = this;
    // Deux petits rebonds à l'arrivée.
    const bouncing = fallen === 1 && !this.calm;
    const bounce = bouncing ? abs(sin((t - 0.62) * 13)) * exp(-7 * (t - 0.62)) : 0;
    const roll = this.calm ? 0 : side * LYING.roll;
    view.eye = lerp(view.eye, LYING.eye, fallen) + 0.2 * bounce;
    view.roll = lerp(view.roll, roll, fallen) - side * 0.22 * bounce;
    view.horizon = lerp(view.horizon, LYING.horizon, fallen);

    // Le téléphone file devant en tournoyant, retombe sur sa tranche et vibre encore.
    const flight = clamp((t - PHONE_LEAVES_AFTER) / 0.7, 0, 1);
    const ahead = 1 - (1 - flight) ** 2;
    const spin = (1 - flight) ** 1.5;
    const buzz = flight === 1 && (t * 2.2) % 1 < 0.45 ? 0.03 * sin(t * 95) : 0;
    this.phone.visible = t > PHONE_LEAVES_AFTER;
    this.phone.position.set(
      view.cameraLane + 0.12 * side * flight,
      lerp(0.5, 0.3, flight) + 3 * flight * (1 - flight),
      -lerp(0.45, OUT_OF_REACH, ahead),
    );
    this.phone.rotation.set(-0.22 - 11 * spin, side * 5 * spin + 0.15, 0.12 * side + buzz);
  }
}
