/** Ce que vaut chaque cran : la part de la définition de l'écran, en largeur comme en hauteur. */
const STEPS = [1, 0.84, 0.7, 0.58] as const;
/** On juge par tranches d'une seconde (ms). */
const WINDOW_MS = 1000;
/** Sous ce rythme (images/s), ça se voit. Au-dessus de l'autre, le téléphone respire. */
const SLOW_FPS = 48;
const SMOOTH_FPS = 56;
/** Tranches lentes d'affilée avant de baisser : un simple à-coup ne compte pas. */
const SLOW_WINDOWS = 2;
/** Tranches fluides avant de remonter. L'attente triple si la remontée était de trop. */
const PATIENCE = { first: 20, max: 240 } as const;
/** Une image plus longue que ça (ms) n'est pas un ralentissement : chargement, onglet caché. */
const GAP_MS = 300;
/** Baisser doit raccourcir les images au moins d'autant, sinon la netteté n'y est pour rien. */
const WORTH = 0.9;
/** Et dans ce cas on n'y touche plus pendant ce temps (tranches). */
const GIVE_UP = 60;

/**
 * La netteté de la rue. Quand le téléphone ne suit plus (il chauffe, une autre appli travaille), on
 * dessine un peu moins de points, et on remonte dès qu'il respire. Le rythme du jeu passe avant.
 */
export class Sharpness {
  private step = 0;
  private frames = 0;
  private elapsed = 0;
  private slow = 0;
  private smooth = 0;
  /** Tranches à ne pas juger, le temps que le changement se fasse sentir. */
  private rest = 0;
  private patience: number = PATIENCE.first;
  /** On vient de remonter : si ça rame à nouveau, c'était trop tôt. */
  private hopeful = false;
  /** Durée d'une image avant de baisser (ms), pour savoir si ça a servi. */
  private before: number | undefined;
  /** Rythme de la dernière tranche (images/s). */
  fps = 60;

  /** Part de la définition de l'écran à dessiner. */
  get scale(): number {
    return STEPS[this.step] ?? 1;
  }

  /** Compte une image. Renvoie vrai si la netteté vient de changer. */
  measure(deltaMs: number): boolean {
    if (deltaMs > GAP_MS) return false;
    this.frames += 1;
    this.elapsed += deltaMs;
    if (this.elapsed < WINDOW_MS) return false;
    const frame = this.elapsed / this.frames;
    this.frames = 0;
    this.elapsed = 0;
    this.fps = 1000 / frame;
    if (this.rest > 0) {
      this.rest -= 1;
      return false;
    }
    return this.judge(frame);
  }

  private judge(frame: number): boolean {
    const { before } = this;
    this.before = undefined;
    if (before !== undefined && frame > before * WORTH) return this.move(-1, GIVE_UP);
    if (this.fps < SLOW_FPS) {
      this.smooth = 0;
      this.slow += 1;
      if (this.slow < SLOW_WINDOWS || this.step === STEPS.length - 1) return false;
      if (this.hopeful) this.patience = Math.min(PATIENCE.max, this.patience * 3);
      this.before = frame;
      return this.move(1, 1);
    }
    this.slow = 0;
    this.smooth = this.fps > SMOOTH_FPS ? this.smooth + 1 : 0;
    if (this.step === 0 || this.smooth < this.patience) return false;
    this.hopeful = true;
    return this.move(-1, 1);
  }

  private move(steps: 1 | -1, rest: number): true {
    this.step += steps;
    this.rest = rest;
    this.slow = 0;
    this.smooth = 0;
    if (steps === 1) this.hopeful = false;
    return true;
  }
}
