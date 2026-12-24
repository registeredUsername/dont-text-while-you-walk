import type { GameConfig } from '@/config/gameConfig';
import { GAME_CONFIG } from '@/config/gameConfig';
import type { GameContent } from '@/content/loadContent';
import type { CityDef, NotificationDef, ObstacleDef } from '@/content/schemas';
import { Conversations } from './Conversations';
import { Director } from './Director';
import { difficultyAlong, difficultyAt, type DifficultySnapshot } from './difficulty';
import { Rng } from './rng';
import { Tutorial, type TutorialStage } from './Tutorial';
import type {
  CodeEntry,
  GameEvent,
  GameState,
  GameStats,
  Gesture,
  NotificationInstance,
  ObstacleInstance,
  SimulationOptions,
  Trip,
} from './types';

/** Les obstacles dépassés sont gardés un instant pour l'animation, puis supprimés. */
const OBSTACLE_CLEANUP_BEHIND = 6;
const DIGITS = ['0', '1', '2', '3', '4', '5', '6', '7', '8', '9'] as const;

const emptyStats = (): GameStats => ({
  notificationsAnswered: 0,
  notificationsWrong: 0,
  notificationsMissed: 0,
  collisions: 0,
  collisionsByObstacle: {},
  nearMisses: 0,
  pickups: 0,
  screenTime: 0,
});

/**
 * Toute la logique d'une partie, sans affichage.
 *
 * Utilisation :
 *   const sim = new Simulation(content, 'geneva', seed);
 *   sim.handleGesture('swipeUp');          // quand le joueur fait un geste
 *   const events = sim.step(1 / 60);       // à chaque pas de temps fixe
 *   render(sim.state, events);
 */
export class Simulation implements TutorialStage {
  readonly state: GameState;
  readonly city: CityDef;
  private rng: Rng;
  private conversations: Conversations;
  private director: Director;
  private tutorial: Tutorial | undefined;
  private readonly events: GameEvent[] = [];
  private nextUid = 1;
  private readonly startDifficulty: number;

  constructor(
    private readonly content: GameContent,
    cityId: string,
    seed: number,
    private readonly config: GameConfig = GAME_CONFIG,
    private readonly options: SimulationOptions = {},
  ) {
    const city = content.cities.get(cityId);
    if (!city) throw new Error(`Ville inconnue : ${cityId}`);
    this.city = city;
    this.rng = new Rng(seed);
    this.conversations = new Conversations(content.notifications, this.rng);
    this.director = this.createDirector(0);
    this.startDifficulty = Math.min(1, Math.max(0, options.startDifficulty ?? 0));
    const { level } = options;
    const difficulty =
      level && !options.tutorial
        ? difficultyAlong(city, level, 0)
        : difficultyAt(city, 0, options.tutorial ? 0 : this.startDifficulty);
    this.state = {
      seed,
      cityId,
      time: 0,
      distance: 0,
      speed: difficulty.speed,
      difficulty: difficulty.t,
      lane: config.startLane,
      previousLane: config.startLane,
      laneChangedAt: -Infinity,
      duckRemaining: 0,
      jumpRemaining: 0,
      phone: { position: 'down', progress: 0 },
      notifications: [],
      obstacles: [],
      lives: config.player.lives,
      invulnerableRemaining: 0,
      stress: 0,
      score: 0,
      combo: 0,
      perfectStreak: 0,
      stats: emptyStats(),
      over: false,
      trip: level ? { level, end: level.length, progress: 0 } : null,
      arrived: false,
      paused: false,
      resumeIn: 0,
      tutorial: null,
      runStart: { time: 0, distance: 0 },
    };
    if (options.tutorial && content.tutorial.length > 0) {
      this.tutorial = new Tutorial(content.tutorial, config, this);
      this.state.tutorial = this.tutorial.view(1);
    }
  }

  // ---------------------------------------------------------------- gestes

  /**
   * Traduit un geste en action selon la position du téléphone.
   * C'est ici que vit la règle centrale : le même swipe veut dire « répondre » téléphone
   * levé et « changer de couloir » téléphone baissé.
   */
  handleGesture(gesture: Gesture): void {
    const s = this.state;
    if (!this.listensTo(gesture)) return;

    switch (s.phone.position) {
      case 'down':
        if (gesture === 'swipeUp') this.setPhone('raising');
        else if (gesture === 'swipeLeft') this.changeLane(-1);
        else if (gesture === 'swipeRight') this.changeLane(1);
        else if (gesture === 'swipeDown') this.duck();
        else if (gesture === 'tap') this.jump();
        break;
      case 'up':
        if (gesture === 'swipeDown') {
          // « Batterie faible » : ranger le téléphone est justement la bonne réponse.
          if (s.notifications[0]?.def.expected === 'swipeDown') this.answer(gesture);
          this.setPhone('lowering');
        } else if (gesture !== 'swipeUp') this.answer(gesture);
        break;
      case 'raising':
        // Changer d'avis pendant l'animation est permis.
        if (gesture === 'swipeDown') this.setPhone('lowering');
        break;
      case 'lowering':
        if (gesture === 'swipeUp') this.setPhone('raising');
        break;
    }
  }

  /**
   * Touche du pavé affiché sous un code à recopier. Un chiffre juste reste acquis, même si on
   * baisse le téléphone entre-temps. Un chiffre faux efface tout, casse le combo et stresse.
   */
  pressKey(key: string): void {
    const s = this.state;
    const top = s.notifications[0];
    if (!this.listensTo('tap') || s.phone.position !== 'up' || !top?.code) return;
    const { code } = top;
    const correct = code.digits[code.typed] === key;
    code.typed = correct ? code.typed + 1 : 0;
    if (code.typed === code.digits.length) {
      this.settle(top, 'tap', true);
      return;
    }
    this.events.push({ type: 'answerProgress', notification: top, correct });
    if (!correct) {
      this.penalize(top.def.stressOnWrong);
      this.checkStress();
    }
  }

  // ---------------------------------------------------------------- pause et tutoriel

  /** Fige la partie : plus rien n'avance, et les gestes sont ignorés. */
  pause(): void {
    const s = this.state;
    if (s.over || s.arrived) return;
    s.paused = true;
    s.resumeIn = 0;
  }

  /** Relance la partie, après un compte à rebours pour se remettre en position. */
  resume(): void {
    const s = this.state;
    if (!s.paused) return;
    s.paused = false;
    s.resumeIn = this.config.pause.beats * this.config.pause.beatSeconds;
  }

  /** Abandonne le tutoriel : la vraie partie commence tout de suite. */
  skipTutorial(): void {
    if (this.tutorial) this.beginRun(true);
  }

  /** Le joueur éviterait-il cet obstacle s'il l'atteignait maintenant ? */
  avoids(obstacle: ObstacleInstance): boolean {
    const s = this.state;
    const inLane = this.occupies(obstacle, s.lane);
    switch (obstacle.def.response) {
      case 'duck':
        return s.duckRemaining > 0;
      case 'jump':
        return s.jumpRemaining > 0 || !inLane;
      default:
        return !inLane;
    }
  }

  // ---------------------------------------------------------------- boucle

  /**
   * Avance la partie de `elapsed` secondes. Renvoie les événements survenus depuis le pas
   * précédent (y compris ceux déclenchés par les gestes).
   */
  step(elapsed: number): GameEvent[] {
    const s = this.state;
    if (s.over || s.paused) return this.flushEvents();
    if (s.resumeIn > 0) {
      s.resumeIn = Math.max(0, s.resumeIn - elapsed);
      return this.flushEvents();
    }
    if (s.arrived) {
      this.slowDown(elapsed);
      return this.flushEvents();
    }

    // Le tutoriel peut ralentir la rue. La main, elle, lève et baisse le téléphone à son rythme.
    const pace = this.tutorial?.pace(elapsed) ?? 1;
    const dt = elapsed * pace;
    this.updatePhone(elapsed);

    const difficulty = this.currentDifficulty();
    s.time += dt;
    s.difficulty = difficulty.t;
    s.speed = difficulty.speed;
    s.distance += s.speed * dt;
    s.score += s.speed * dt * this.config.score.pointsPerUnit;

    s.duckRemaining = Math.max(0, s.duckRemaining - dt);
    s.jumpRemaining = Math.max(0, s.jumpRemaining - dt);
    s.invulnerableRemaining = Math.max(0, s.invulnerableRemaining - dt);

    // Obstacles : apparition, déplacement, passage à hauteur du joueur.
    if (!this.tutorial) {
      const horizon = Math.min(s.distance + this.config.viewDistance, this.lastObstacleAt);
      for (const planned of this.director.planObstacles(horizon, difficulty, s.obstacles, s)) {
        if (planned.z <= this.lastObstacleAt)
          this.addObstacle(planned.def, planned.lane, planned.z);
      }
    }
    for (const obstacle of s.obstacles) {
      obstacle.z -= obstacle.def.speed * dt;
      if (!obstacle.resolved && obstacle.z <= s.distance) this.resolveObstacle(obstacle);
    }
    s.obstacles = s.obstacles.filter((o) => o.z > s.distance - OBSTACLE_CLEANUP_BEHIND);

    // Notifications : arrivée, expiration, stress.
    if (!this.tutorial) {
      const room = s.notifications.length < this.config.phone.maxStack;
      const reply = this.conversations.tick(dt, room);
      if (reply) {
        this.pushNotification(reply, difficulty.ttlScale);
        this.director.skipNotification(difficulty);
      }
      const incoming = this.director.tickNotifications(dt, difficulty);
      if (incoming) this.pushNotification(incoming, difficulty.ttlScale);
    }
    this.updateNotifications(dt);

    if (this.tutorial) this.followTutorial(this.tutorial, pace);

    if (s.lives <= 0) {
      s.over = true;
      this.events.push({ type: 'gameOver' });
    } else if (s.trip && !this.tutorial) this.followTrip(s.trip);
    return this.flushEvents();
  }

  // ---------------------------------------------------------------- outils publics (debug, tests)

  /** Fait apparaître un obstacle à `ahead` unités devant le joueur. */
  spawnObstacle(obstacleId: string, lane: number, ahead: number): ObstacleInstance {
    const def = this.content.obstacles.get(obstacleId);
    if (!def) throw new Error(`Obstacle inconnu : ${obstacleId}`);
    return this.addObstacle(def, lane, this.state.distance + ahead);
  }

  /** Envoie immédiatement une notification. */
  spawnNotification(notificationId: string): NotificationInstance | null {
    const def = this.content.notifications.get(notificationId);
    if (!def) throw new Error(`Notification inconnue : ${notificationId}`);
    return this.pushNotification(def, 1);
  }

  /** Multiplicateur de score pour le combo actuel. */
  get multiplier(): number {
    const { comboSteps, comboMultipliers } = this.config.score;
    let m = 1;
    comboSteps.forEach((step, i) => {
      if (this.state.combo >= step) m = comboMultipliers[i] ?? m;
    });
    return m;
  }

  // ---------------------------------------------------------------- interne

  private flushEvents(): GameEvent[] {
    const out = [...this.events];
    this.events.length = 0;
    return out;
  }

  private currentDifficulty(): DifficultySnapshot {
    const { trip, time, runStart } = this.state;
    if (this.tutorial) return difficultyAt(this.city, 0);
    if (trip) return difficultyAlong(this.city, trip.level, trip.progress);
    return difficultyAt(this.city, time - runStart.time, this.startDifficulty);
  }

  /** Au-delà, la voie est libre jusqu'à l'arrivée. */
  private get lastObstacleAt(): number {
    const { trip } = this.state;
    return trip ? trip.end - this.config.arrival.clearDistance : Infinity;
  }

  private followTrip(trip: Trip): void {
    const s = this.state;
    trip.progress = Math.min(1, (s.distance - s.runStart.distance) / trip.level.length);
    if (s.distance < trip.end) return;
    s.arrived = true;
    s.notifications = []; // on lira ça à l'intérieur
    if (s.phone.position !== 'down') s.phone.position = 'lowering';
    this.events.push({ type: 'arrived' });
  }

  /** Les derniers pas, une fois la porte passée. */
  private slowDown(elapsed: number): void {
    const s = this.state;
    s.speed = Math.max(0, s.speed - this.config.arrival.braking * elapsed);
    s.distance += s.speed * elapsed;
    s.time += elapsed;
    s.duckRemaining = Math.max(0, s.duckRemaining - elapsed);
    s.jumpRemaining = Math.max(0, s.jumpRemaining - elapsed);
    this.updatePhone(elapsed);
  }

  private createDirector(from: number): Director {
    const { lanes, firstObstacleAt, firstNotificationAfter } = this.config;
    return new Director(
      this.content,
      this.city,
      this.rng,
      this.conversations,
      lanes,
      from + firstObstacleAt,
      firstNotificationAfter,
    );
  }

  /** Les gestes ne comptent que si la partie tourne, et que le tutoriel les attend. */
  private listensTo(gesture: Gesture): boolean {
    const { over, arrived, paused, resumeIn } = this.state;
    if (over || arrived || paused || resumeIn > 0) return false;
    return this.tutorial?.accepts(gesture) ?? true;
  }

  private followTutorial(tutorial: Tutorial, pace: number): void {
    if (tutorial.achieved && tutorial.step) {
      this.events.push({ type: 'tutorialStepDone', step: tutorial.step });
      tutorial.next();
      pace = tutorial.pace(0);
    }
    this.state.tutorial = tutorial.view(pace);
    if (!tutorial.step) this.beginRun(false);
  }

  /**
   * Fin du tutoriel. Tout repart de zéro sauf la position : même graine, avec ou sans tutoriel,
   * même partie.
   */
  private beginRun(skipped: boolean): void {
    const s = this.state;
    this.tutorial = undefined;
    s.tutorial = null;
    s.obstacles = s.obstacles.filter((o) => o.resolved);
    s.notifications = [];
    s.stress = 0;
    s.score = 0;
    s.combo = 0;
    s.perfectStreak = 0;
    s.stats = emptyStats();
    s.runStart = { time: s.time, distance: s.distance };
    if (s.trip) s.trip.end = s.distance + s.trip.level.length;
    this.rng = new Rng(s.seed);
    this.conversations = new Conversations(this.content.notifications, this.rng);
    this.director = this.createDirector(s.distance);
    this.events.push({ type: 'tutorialEnded', skipped });
  }

  private setPhone(position: 'raising' | 'lowering'): void {
    this.state.phone.position = position;
  }

  private updatePhone(dt: number): void {
    const phone = this.state.phone;
    const rate = dt / this.config.phone.transitionSeconds;
    if (phone.position === 'raising') {
      phone.progress = Math.min(1, phone.progress + rate);
      if (phone.progress >= 1) {
        phone.position = 'up';
        this.events.push({ type: 'phoneRaised' });
      }
    } else if (phone.position === 'lowering') {
      phone.progress = Math.max(0, phone.progress - rate);
      if (phone.progress <= 0) {
        phone.position = 'down';
        this.events.push({ type: 'phoneLowered' });
      }
    }
    if (phone.position !== 'down') this.state.stats.screenTime += dt;
  }

  private changeLane(direction: -1 | 1): void {
    const s = this.state;
    const target = s.lane + direction;
    if (target < 0 || target >= this.config.lanes) {
      this.events.push({ type: 'laneBlocked', direction });
      return;
    }
    s.previousLane = s.lane;
    s.lane = target;
    s.laneChangedAt = s.time;
    this.events.push({ type: 'laneChanged', lane: target, from: s.previousLane });
  }

  private duck(): void {
    // Pas de changement de posture en plein saut.
    if (this.state.jumpRemaining > 0) return;
    this.state.duckRemaining = this.config.player.duckSeconds;
    this.events.push({ type: 'ducked' });
  }

  private jump(): void {
    const s = this.state;
    if (s.jumpRemaining > 0) return;
    s.duckRemaining = 0; // on se relève pour sauter
    s.jumpRemaining = this.config.player.jumpSeconds;
    this.events.push({ type: 'jumped' });
  }

  private answer(gesture: Gesture): void {
    const s = this.state;
    const top = s.notifications[0];
    if (!top) return;
    const { expected } = top.def;
    // Code à recopier : un tap à côté des touches, ou qui s'attarde, ne compte pas.
    if (expected === 'code' && (gesture === 'tap' || gesture === 'longPress')) return;
    if (expected === 'doubleTap' && gesture === 'tap') {
      const quick = s.time - top.tappedAt <= this.config.answers.doubleTapSeconds;
      if (quick) this.settle(top, gesture, true);
      else {
        // Le premier des deux taps, ou un second trop tardif : on attend la suite.
        top.tappedAt = s.time;
        this.events.push({ type: 'answerProgress', notification: top, correct: true });
      }
      return;
    }
    this.settle(top, gesture, expected === gesture);
  }

  /** La notification du dessus est réglée, bien ou mal. */
  private settle(top: NotificationInstance, gesture: Gesture, correct: boolean): void {
    const s = this.state;
    s.notifications.shift();
    let points = 0;
    if (correct) {
      s.combo += 1;
      s.perfectStreak += 1;
      points = top.def.points * this.multiplier;
      s.score += points;
      s.stats.notificationsAnswered += 1;
      const healEvery = this.config.healEveryPerfectNotifications;
      if (s.perfectStreak % healEvery === 0) this.gainLife();
    } else {
      this.penalize(top.def.stressOnWrong);
      s.stats.notificationsWrong += 1;
    }
    this.events.push({ type: 'notificationAnswered', notification: top, gesture, correct, points });
    if (!this.tutorial) this.conversations.settled(top.def, correct ? 'right' : 'wrong');
    this.checkStress();
  }

  /** Une erreur : du stress, et le combo repart de zéro. */
  private penalize(stress: number): void {
    const s = this.state;
    s.stress += stress;
    s.combo = 0;
    s.perfectStreak = 0;
  }

  private addObstacle(def: ObstacleDef, lane: number, z: number): ObstacleInstance {
    const obstacle: ObstacleInstance = { uid: this.nextUid++, def, lane, z, resolved: false };
    this.state.obstacles.push(obstacle);
    return obstacle;
  }

  private occupies(obstacle: ObstacleInstance, lane: number): boolean {
    return lane >= obstacle.lane && lane < obstacle.lane + obstacle.def.width;
  }

  private resolveObstacle(obstacle: ObstacleInstance): void {
    const s = this.state;
    obstacle.resolved = true;
    const def = obstacle.def;

    if (def.response === 'collect') {
      if (this.occupies(obstacle, s.lane)) this.collect(obstacle);
      return;
    }
    if (!this.avoids(obstacle)) {
      this.hit(obstacle);
      return;
    }

    const justDodged =
      def.response === 'dodge' &&
      this.occupies(obstacle, s.previousLane) &&
      s.time - s.laneChangedAt <= this.config.score.nearMissWindow;
    if (justDodged) {
      const points = this.config.score.nearMissBonus * this.multiplier;
      s.score += points;
      s.combo += 1;
      s.stats.nearMisses += 1;
      this.events.push({ type: 'nearMiss', obstacle, points });
    }
  }

  private hit(obstacle: ObstacleInstance): void {
    const s = this.state;
    if (this.options.god || s.invulnerableRemaining > 0) return;
    s.lives -= obstacle.def.damage;
    s.invulnerableRemaining = this.config.player.invulnerableSeconds;
    s.combo = 0;
    s.stats.collisions += 1;
    s.stats.collisionsByObstacle[obstacle.def.id] =
      (s.stats.collisionsByObstacle[obstacle.def.id] ?? 0) + 1;
    if (this.config.phone.collisionLowersPhone && s.phone.position !== 'down') {
      s.phone.position = 'down';
      s.phone.progress = 0;
      this.events.push({ type: 'phoneLowered' });
    }
    this.events.push({ type: 'collision', obstacle });
  }

  private collect(obstacle: ObstacleInstance): void {
    const s = this.state;
    const effect = obstacle.def.effect ?? {};
    if (effect.heal) for (let i = 0; i < effect.heal; i++) this.gainLife();
    if (effect.stress) s.stress = Math.max(0, s.stress + effect.stress);
    if (effect.score) s.score += effect.score;
    s.stats.pickups += 1;
    this.events.push({ type: 'pickup', obstacle });
  }

  private gainLife(): void {
    const s = this.state;
    if (s.lives >= this.config.player.maxLives) return;
    s.lives += 1;
    this.events.push({ type: 'lifeGained' });
  }

  private pushNotification(def: NotificationDef, ttlScale: number): NotificationInstance | null {
    const s = this.state;
    if (s.notifications.length >= this.config.phone.maxStack) {
      s.stress += this.config.stress.overflowPenalty;
      this.events.push({ type: 'notificationOverflow' });
      this.checkStress();
      return null;
    }
    const ttl = def.ttl * ttlScale;
    const notification: NotificationInstance = {
      uid: this.nextUid++,
      def,
      text: this.conversations.textOf(def),
      ttl,
      remaining: ttl,
      tappedAt: -Infinity,
      ...(def.expected === 'code' ? { code: this.drawCode() } : {}),
    };
    s.notifications.push(notification);
    this.events.push({ type: 'notificationArrived', notification });
    return notification;
  }

  /** Un code au hasard, et un pavé qui contient ses chiffres et quelques intrus. */
  private drawCode(): CodeEntry {
    const { codeDigits, codeKeys } = this.config.answers;
    const keys = this.rng.shuffle(DIGITS).slice(0, codeKeys);
    return { digits: this.rng.shuffle(keys).slice(0, codeDigits), keys, typed: 0 };
  }

  private updateNotifications(dt: number): void {
    const s = this.state;
    for (const n of s.notifications) n.remaining -= dt;
    const expired = s.notifications.filter((n) => n.remaining <= 0);
    if (expired.length > 0) {
      s.notifications = s.notifications.filter((n) => n.remaining > 0);
      for (const n of expired) {
        this.penalize(n.def.stressOnExpire);
        s.stats.notificationsMissed += 1;
        this.events.push({ type: 'notificationExpired', notification: n });
        this.conversations.settled(n.def, 'missed');
      }
    }
    if (s.notifications.length === 0) {
      s.stress = Math.max(0, s.stress - this.config.stress.decayPerSecond * dt);
    }
    this.checkStress();
  }

  private checkStress(): void {
    const s = this.state;
    if (s.stress < this.config.stress.max) return;
    s.stress = 0;
    s.notifications = [];
    this.events.push({ type: 'stressOverflow' });
    if (!this.options.god) s.lives -= 1;
  }
}
