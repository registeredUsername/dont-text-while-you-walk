import type { GameConfig } from '@/config/gameConfig';
import type { TutorialStepDef } from '@/content/schemas';
import type { GameState, Gesture, ObstacleInstance, TutorialState } from './types';

/** Ce que le tutoriel demande à la simulation. */
export interface TutorialStage {
  readonly state: GameState;
  spawnObstacle(obstacleId: string, lane: number, ahead: number): ObstacleInstance;
  spawnNotification(notificationId: string): unknown;
  /** Le joueur éviterait-il cet obstacle s'il l'atteignait maintenant ? */
  avoids(obstacle: ObstacleInstance): boolean;
}

/**
 * Les 30 premières secondes d'un nouveau joueur : un geste à la fois.
 *
 * À chaque étape, un obstacle ou un message arrive, et la rue ralentit jusqu'à s'arrêter tant que
 * le joueur n'a pas fait le geste. Les autres gestes sont ignorés. On ne peut donc ni se cogner, ni
 * se tromper, ni sauter une étape. Le scénario est dans src/content/data/tutorial.json.
 */
export class Tutorial {
  private index = -1;
  /** L'obstacle de l'étape en cours, ou celui qu'une étape précédente a laissé. */
  private obstacle: ObstacleInstance | undefined;
  /** Arrêt progressif de la rue quand un message attend, de 0 à 1. */
  private hold = 0;

  constructor(
    private readonly steps: readonly TutorialStepDef[],
    private readonly config: GameConfig,
    private readonly stage: TutorialStage,
  ) {
    this.next();
  }

  /** L'étape en cours, ou undefined quand tout est joué. */
  get step(): TutorialStepDef | undefined {
    return this.steps[this.index];
  }

  accepts(gesture: Gesture): boolean {
    return this.step?.gestures.includes(gesture) ?? true;
  }

  /** Allure de la rue pour ce pas de temps : 1 = normale, 0 = à l'arrêt. */
  pace(dt: number): number {
    const { holdSeconds, slowSeconds, messageSlowSeconds } = this.config.tutorial;
    const goal = this.step?.goal;
    if (goal === 'raise' || goal === 'answer') {
      this.hold = Math.min(1, this.hold + dt / messageSlowSeconds);
      return 1 - this.hold;
    }
    this.hold = 0;
    const { obstacle } = this;
    if (!obstacle || obstacle.resolved || this.stage.avoids(obstacle)) return 1;
    const { distance, speed } = this.stage.state;
    const impactIn = (obstacle.z - distance) / (speed + obstacle.def.speed);
    return Math.min(1, Math.max(0, (impactIn - holdSeconds) / slowSeconds));
  }

  /** L'objectif de l'étape est-il atteint ? */
  get achieved(): boolean {
    const { phone, notifications } = this.stage.state;
    switch (this.step?.goal) {
      case 'raise':
        return phone.position === 'up';
      case 'lower':
        return phone.position === 'down';
      case 'answer':
        return notifications.length === 0;
      default:
        return this.obstacle?.resolved ?? true;
    }
  }

  /** Passe à l'étape suivante et fait entrer ce qu'elle prévoit. */
  next(): void {
    this.index += 1;
    const step = this.step;
    if (step?.obstacle) this.obstacle = this.enter(step.obstacle);
    if (step?.notification) this.stage.spawnNotification(step.notification);
  }

  /** Ce que l'affichage doit savoir. */
  view(pace: number): TutorialState | null {
    const { step, index } = this;
    if (!step) return null;
    const prompt = pace <= this.config.tutorial.promptPace;
    return { step, index, count: this.steps.length, prompt };
  }

  /** Fait apparaître un obstacle face au joueur, à quelques secondes de marche. */
  private enter(obstacleId: string): ObstacleInstance {
    const obstacle = this.stage.spawnObstacle(obstacleId, 0, 0);
    const { lane, distance, speed } = this.stage.state;
    obstacle.lane = Math.min(lane, this.config.lanes - obstacle.def.width);
    obstacle.z = distance + this.config.tutorial.spawnSeconds * (speed + obstacle.def.speed);
    return obstacle;
  }
}
