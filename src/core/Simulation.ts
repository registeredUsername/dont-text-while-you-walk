import type { GameConfig } from '@/config/gameConfig';
import { GAME_CONFIG } from '@/config/gameConfig';
import type { GameContent } from '@/content/loadContent';
import type {
  BoostId,
  CityDef,
  NotificationDef,
  ObstacleDef,
  PassageDef,
  SmearKind,
} from '@/content/schemas';
import { BonusRun, bonusSpeed, worthOf } from './BonusRun';
import { Conversations } from './Conversations';
import { Director } from './Director';
import { difficultyAlong, difficultyAt, type DifficultySnapshot } from './difficulty';
import { approachSpeed, isAlongside, PULL_OVER_ROOM } from './motion';
import { Chase, Passage } from './Passage';
import { BOOSTS } from './progress';
import { Rng } from './rng';
import { Tutorial, type TutorialStage } from './Tutorial';
import type {
  BonusState,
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

/** Un saut fini depuis moins longtemps (s) compte encore : on atterrit juste sur la flaque. */
const LANDING_GRACE = 0.2;
/** Un obstacle dont la fin est passée est gardé un instant pour l'animation, puis supprimé. */
const OBSTACLE_CLEANUP_BEHIND = 6;
/** Un véhicule parti de derrière reste visible devant : on le garde jusqu'au bout de la rue. */
const keptBehind = ({ moves, length }: ObstacleDef): number =>
  moves === 'behind' ? 90 : length + OBSTACLE_CLEANUP_BEHIND;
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
  passages: 0,
  souvenirs: 0,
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
  private rng!: Rng;
  private conversations!: Conversations;
  private director!: Director;
  private passage: Passage | undefined;
  /** Le niveau bonus en cours, où le joueur a quitté la rue, et le boost qu'il en rapporte. */
  private bonus:
    { run: BonusRun; time: number; distance: number; boost?: BoostId | undefined } | undefined;
  /** Il vient de rebondir : un saut de plus et il s'envole. */
  private bouncing = false;
  private airborneAt = -Infinity;
  /** Dernier tap donné en l'air (s). */
  private jumpAskedAt = -Infinity;
  /** Pas de danse faits sur la piste, et le chat qu'on suit. */
  private danceSteps = 0;
  private chase: Chase | undefined;
  /** Secondes avant la prochaine rafale de pluie. */
  private gustIn = Infinity;
  /** Secondes avant le prochain boost, et le dernier trouvé. */
  private boostIn = 0;
  private lastBoost: BoostId | undefined;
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
      leap: { seconds: config.player.jumpSeconds, height: 1 },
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
      boost: null,
      smear: null,
      signal: 3,
      lull: 0,
      bonus: null,
      finale: false,
      arrived: false,
      paused: false,
      resumeIn: 0,
      tutorial: null,
      runStart: { time: 0, distance: 0 },
    };
    this.prepareStreet(seed, 0);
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
        } else if (gesture !== 'swipeUp') {
          if (s.smear) this.wipe(s.smear, gesture);
          else this.answer(gesture);
        }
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
   * baisse le téléphone entre-temps. Un chiffre faux efface tout : c'est déjà bien assez puni.
   */
  pressKey(key: string): void {
    const s = this.state;
    const top = s.notifications[0];
    if (!this.listensTo('tap') || s.phone.position !== 'up' || !top?.code) return;
    if (s.smear) return this.wipe(s.smear, 'tap');
    const { code } = top;
    const correct = code.digits[code.typed] === key;
    code.typed = correct ? code.typed + 1 : 0;
    if (code.typed === code.digits.length) {
      this.settle(top, 'tap', true);
      return;
    }
    this.events.push({ type: 'answerProgress', notification: top, correct });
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
        if (obstacle.def.moves !== 'bounces' || !inLane) return !inLane;
        return obstacle.high ? s.duckRemaining > 0 : s.jumpRemaining > 0;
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

    // Le tutoriel et l'expresso ralentissent la rue. La main, elle, garde son rythme.
    const pace = (this.tutorial?.pace(elapsed) ?? 1) * this.boostPace;
    const dt = elapsed * pace;
    this.updatePhone(elapsed);
    this.updateBoost(elapsed);

    const difficulty = this.currentDifficulty();
    s.time += dt;
    s.difficulty = difficulty.t;
    s.speed = this.speedFor(difficulty);
    s.distance += s.speed * dt;
    s.score += s.speed * dt * this.config.score.pointsPerUnit;

    s.duckRemaining = Math.max(0, s.duckRemaining - dt);
    if (s.jumpRemaining > 0) this.airborneAt = s.time;
    const airborne = s.jumpRemaining > 0;
    s.jumpRemaining = Math.max(0, s.jumpRemaining - dt);
    if (airborne && s.jumpRemaining === 0) this.land();
    s.invulnerableRemaining = Math.max(0, s.invulnerableRemaining - dt);

    // Obstacles : apparition, déplacement, passage à hauteur du joueur.
    if (this.bonus) this.fillBonus(this.bonus.run);
    else if (!this.tutorial) this.fillStreet(dt, difficulty);
    const street = s.obstacles;
    for (const obstacle of street) {
      if (s.obstacles !== street) break; // un passage vient de l'emmener ailleurs
      obstacle.z -= approachSpeed(obstacle.def) * dt;
      if (obstacle.def.moves === 'behind') this.honk(obstacle);
      if (!obstacle.resolved && obstacle.z <= s.distance) this.resolveObstacle(obstacle);
      else if (!obstacle.hit && isAlongside(obstacle, s.distance) && !this.avoids(obstacle)) {
        this.hit(obstacle);
      }
    }
    if (this.passage && !this.bonus) this.explore(this.passage);
    s.obstacles = s.obstacles.filter((o) => o.z > s.distance - keptBehind(o.def));
    this.blow(dt);

    // Notifications : arrivée, expiration, stress. En mode avion, tout attend.
    const quiet = s.boost?.id === 'airplane';
    if (!this.tutorial && !this.bonus && !quiet) this.receiveNotifications(dt, difficulty);
    s.lull = this.bonus || quiet ? 0 : this.director.lullLeft(s.distance);
    this.updateNotifications(quiet ? 0 : dt);
    if (quiet) this.relax(dt);
    if (s.bonus) this.followBonus(s.bonus, dt);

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
    if (s.bonus) return; // là-bas, on n'avance pas vers l'arrivée
    trip.progress = Math.min(1, (s.distance - s.runStart.distance) / trip.level.length);
    if (!s.finale && trip.level.finale && trip.progress >= trip.level.finale.from) {
      s.finale = true;
      this.events.push({ type: 'finaleStarted' });
    }
    if (s.distance < trip.end) return;
    s.arrived = true;
    this.stopBoost();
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

  /** Tout ce que la graine décide, à partir d'ici : même graine, même rue. */
  private prepareStreet(seed: number, from: number): void {
    const { config, content, city } = this;
    const level = this.options.level;
    this.rng = new Rng(seed);
    this.conversations = new Conversations(content.notifications, this.rng);
    const finale = level?.finale && {
      z: from + level.finale.from * level.length,
      patterns: level.finale.patterns,
    };
    this.director = new Director(
      content,
      city,
      this.rng,
      this.conversations,
      config.lanes,
      config.lull,
      from + config.firstObstacleAt,
      config.firstNotificationAfter,
      finale,
    );
    this.chase = undefined;
    const door = content.obstacles.get(city.passage?.door ?? '');
    this.passage =
      city.passage &&
      door &&
      new Passage(city.passage, door, config.passages, this.rng, from, level?.length);
    this.boostIn = this.rng.range(config.boostEvery.min, config.boostEvery.max) / 2;
    this.gustIn =
      city.monsoon && level?.light === 'rain' ? this.rng.range(...city.monsoon.every) : Infinity;
  }

  /** Fait avancer la rue : obstacles, boosts et passage secret. */
  private fillStreet(dt: number, difficulty: DifficultySnapshot): void {
    const s = this.state;
    const { passage } = this;
    const horizon = Math.min(s.distance + this.config.viewDistance, this.lastObstacleAt);
    // À l'allure normale : celle de la trottinette ne durera pas, et rien ne l'arrête.
    const planned = this.director.planObstacles(
      horizon,
      difficulty,
      s.obstacles,
      // Là où l'on pèse autant qu'ailleurs, un saut n'engage à rien.
      {
        distance: s.distance,
        speed: difficulty.speed,
        airtime: this.city.gravity && this.jumpSeconds,
      },
      (z) => passage?.isClearedAt(z) ?? false,
    );
    for (const { def, lane, z } of planned) {
      const room = def.moves === 'behind' ? PULL_OVER_ROOM : 0;
      if (z <= this.lastObstacleAt - room) this.addObstacle(def, lane, z);
    }
    this.placeBoost(dt, horizon);
    if (!passage) return;
    if (!passage.placed && passage.z <= s.distance + this.config.viewDistance) {
      passage.placed = true;
      this.danceSteps = 0;
      const { door } = passage;
      const { follow } = this.config.passages;
      const entrance = this.addObstacle(door, door.width > 1 ? 0 : passage.lane, passage.z);
      const cat = passage.def.enter === 'follow' ? entrance : undefined;
      this.chase = cat && new Chase(cat, follow, this.rng);
    }
    if (passage.isPast(s.distance)) passage.moveOn(s.distance);
    s.signal = passage.signalAt(s.distance);
  }

  // ---------------------------------------------------------------- boosts

  private placeBoost(dt: number, z: number): void {
    const { boosts = [] } = this.options;
    if (boosts.length === 0) return;
    this.boostIn -= dt;
    if (this.boostIn > 0 || z >= this.lastObstacleAt) return;
    if (this.passage?.isClearedAt(z) || this.director.isCalmAt(z)) return;
    const { min, max, clearance } = this.config.boostEvery;
    const lane = this.director.freeLaneAt(z, clearance, this.state.obstacles);
    if (lane === undefined) return; // la place est prise : on réessaie au pas suivant
    // Pas deux fois le même de suite, sauf s'il n'y en a qu'un.
    const others = boosts.filter((id) => id !== this.lastBoost);
    const id = this.rng.pick(others.length > 0 ? others : boosts);
    const def = this.boostItem(id);
    if (def) this.addObstacle(def, lane, z);
    this.lastBoost = id;
    this.boostIn = this.rng.range(min, max);
  }

  /** L'objet qui donne ce boost. */
  private boostItem(id: BoostId): ObstacleDef | undefined {
    return [...this.content.obstacles.values()].find(({ effect }) => effect?.boost === id);
  }

  private startBoost(id: BoostId): void {
    const { seconds } = this.config.boosts[id];
    this.stopBoost();
    this.state.boost = { id, remaining: seconds, total: seconds };
    this.events.push({ type: 'boostStarted', boost: id });
  }

  private stopBoost(): void {
    const { boost } = this.state;
    if (!boost) return;
    this.state.boost = null;
    this.events.push({ type: 'boostEnded', boost: boost.id });
  }

  private updateBoost(elapsed: number): void {
    const { boost } = this.state;
    if (!boost) return;
    boost.remaining -= elapsed;
    if (boost.remaining > 0) return;
    this.stopBoost();
    // On ne redevient pas fragile au milieu de quelqu'un.
    if (boost.id === 'scooter') this.state.invulnerableRemaining = 0.8;
  }

  private get boostPace(): number {
    return this.state.boost?.id === 'espresso' ? this.config.boosts.espresso.pace : 1;
  }

  private speedFor(difficulty: DifficultySnapshot): number {
    const { bonus } = this.state;
    if (bonus) return bonusSpeed(this.config.bonus, bonus.total - bonus.remaining, bonus.total);
    const riding = this.state.boost?.id === 'scooter';
    return difficulty.speed * (riding ? this.config.boosts.scooter.speed : 1);
  }

  // ---------------------------------------------------------------- passage secret

  /** Le joueur a trouvé : le voilà ailleurs, sans réseau et sans danger. */
  private enterPassage(passage: Passage): void {
    const s = this.state;
    const { def } = passage;
    const { world, seconds } = def;
    const { bonus: config } = this.config;
    this.stopBoost();
    this.bouncing = false;
    this.chase = undefined;
    const gifts = this.chooseGifts(def);
    const run = new BonusRun(this.content, def, config, this.rng, s.distance, gifts);
    this.bonus = { run, time: s.time, distance: s.distance };
    s.bonus = {
      world,
      remaining: seconds,
      total: seconds,
      collected: 0,
      goal: run.goal,
      open: false,
      gift: null,
    };
    s.obstacles = [];
    s.notifications = [];
    s.stress = 0;
    s.smear = null;
    s.signal = 0;
    s.lane = this.config.startLane;
    s.stats.passages += 1;
    if (s.phone.position !== 'down') s.phone.position = 'lowering';
    this.events.push({ type: 'bonusStarted', world });
  }

  /**
   * Trois cadeaux : un cœur, un boost, et le souvenir de la ville, ou des points si on l'a déjà. Qui n'a
   * encore débloqué aucun boost essaie le premier.
   */
  private chooseGifts({ souvenir }: PassageDef): ObstacleDef[] {
    const { boosts = [], hasSouvenir = false } = this.options;
    const found = hasSouvenir || this.state.stats.souvenirs > 0;
    const { heart, points } = this.config.bonus.gifts;
    const { obstacles } = this.content;
    const boost = boosts.length > 0 ? this.rng.pick(boosts) : BOOSTS[0]!;
    return [
      obstacles.get(heart),
      this.boostItem(boost),
      obstacles.get(found ? points : souvenir),
    ].filter((def) => def !== undefined);
  }

  private fillBonus(run: BonusRun): void {
    const horizon = this.state.distance + this.config.viewDistance;
    for (const { def, lane, z, gift } of run.plan(horizon)) {
      const item = this.addObstacle(def, lane, z);
      if (gift) item.gift = true;
    }
  }

  /** Un cadeau : on n'en prend qu'un, il y en a un par couloir. Le boost attendra d'être en ville. */
  private unwrap(gift: ObstacleInstance): void {
    const s = this.state;
    if (!this.bonus || !s.bonus?.open || s.bonus.gift) return;
    s.bonus.gift = gift.def;
    const { effect = {} } = gift.def;
    this.events.push({ type: 'giftTaken', gift });
    for (let i = 0; i < (effect.life ?? 0); i++) this.gainLife(this.config.player.lifeCap);
    if (effect.score) s.score += effect.score;
    if (effect.souvenir) s.stats.souvenirs += 1;
    this.bonus.boost = effect.boost;
  }

  private followBonus(bonus: BonusState, dt: number): void {
    const s = this.state;
    bonus.remaining -= dt;
    if (bonus.remaining > 0 || !this.bonus) return;
    // Le détour ne compte ni dans le chemin, ni dans la difficulté.
    const walked = s.distance - this.bonus.distance;
    s.runStart.time += s.time - this.bonus.time;
    s.runStart.distance += walked;
    if (s.trip) s.trip.end += walked;
    const { grace, clearDistance } = this.config.bonus;
    this.director.shift(walked, s.distance + clearDistance);
    this.passage?.moveOn(s.distance);
    const { boost } = this.bonus;
    this.bonus = undefined;
    s.bonus = null;
    s.obstacles = [];
    s.invulnerableRemaining = grace;
    this.events.push({ type: 'bonusEnded', missing: Math.max(0, bonus.goal - bonus.collected) });
    if (boost) this.startBoost(boost);
  }

  /** Le joueur passe sur l'entrée. Sans le bon geste, il ne se passe rien. */
  private passDoor(obstacle: ObstacleInstance): void {
    const s = this.state;
    const { passage } = this;
    if (!passage || !this.occupies(obstacle, s.lane)) return;
    const { enter } = passage.def;
    const airborne = s.time - this.airborneAt <= LANDING_GRACE;
    if (enter === 'duck' && s.duckRemaining > 0) this.enterPassage(passage);
    if (enter === 'header' && airborne) this.enterPassage(passage);
    if (enter === 'bounce' && airborne) {
      const { seconds, height } = this.config.passages.bounce;
      s.jumpRemaining = seconds;
      s.leap = { seconds, height };
      this.bouncing = true;
      this.events.push({ type: 'bounced' });
    }
  }

  /** Les entrées qui se méritent sur plusieurs mètres : un code à scanner, un chat à suivre. */
  private explore(passage: Passage): void {
    const s = this.state;
    if (passage.def.enter === 'scan') {
      const reading = s.lane === passage.lane && s.phone.progress > 0.5;
      if (reading && passage.isOn(s.distance)) this.enterPassage(passage);
    }
    if (!passage.placed) return;
    const turn = this.chase?.update(s.distance, s.lane);
    if (!turn) return;
    this.events.push({ type: 'catTurned', followed: turn.followed, lost: turn.lost });
    if (turn.found) this.enterPassage(passage);
  }

  /** Un pas de côté sur la piste. Au troisième, on fait partie du spectacle. */
  private dance(): void {
    const { passage } = this;
    if (this.bonus || passage?.def.enter !== 'dance' || !passage.isOn(this.state.distance)) return;
    this.danceSteps += 1;
    this.events.push({ type: 'danced', steps: this.danceSteps });
    if (this.danceSteps >= this.config.passages.danceSteps) this.enterPassage(passage);
  }

  // ---------------------------------------------------------------- dans le dos, et sur l'écran

  /** Un véhicule qui arrive de derrière prévient, une fois. */
  private honk(obstacle: ObstacleInstance): void {
    if (obstacle.honked || obstacle.z - this.state.distance > this.config.honkDistance) return;
    obstacle.honked = true;
    this.events.push({ type: 'honk', obstacle });
  }

  /** Sous la mousson, une rafale mouille l'écran de temps en temps. */
  private blow(dt: number): void {
    if (this.tutorial || this.bonus || this.director.isHushedAt(this.state.distance)) return;
    this.gustIn -= dt;
    if (this.gustIn > 0) return;
    this.gustIn = this.rng.range(...(this.city.monsoon?.every ?? [Infinity, Infinity]));
    this.smear('water');
  }

  private smear(kind: SmearKind): void {
    this.state.smear = kind;
    this.events.push({ type: 'smeared', kind });
  }

  /** L'écran est couvert : un glissement sur le côté l'essuie, le reste ne fait rien. */
  private wipe(kind: SmearKind, gesture: Gesture): void {
    if (gesture !== 'swipeLeft' && gesture !== 'swipeRight') {
      this.events.push({ type: 'smearTouched' });
      return;
    }
    this.state.smear = null;
    this.events.push({ type: 'wiped', kind, gesture });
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
    this.prepareStreet(s.seed, s.distance);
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
      const { passage } = this;
      if (passage && target === passage.lane && !s.bonus && passage.isBeside(s.distance)) {
        this.enterPassage(passage);
      } else this.events.push({ type: 'laneBlocked', direction });
      return;
    }
    s.previousLane = s.lane;
    s.lane = target;
    s.laneChangedAt = s.time;
    this.events.push({ type: 'laneChanged', lane: target, from: s.previousLane });
    this.dance();
  }

  private duck(): void {
    // Pas de changement de posture en plein saut.
    if (this.state.jumpRemaining > 0) return;
    this.state.duckRemaining = this.config.player.duckSeconds;
    this.events.push({ type: 'ducked' });
  }

  private jump(): void {
    const s = this.state;
    if (s.jumpRemaining > 0) {
      this.jumpAskedAt = s.time;
      if (this.bouncing && this.passage) this.enterPassage(this.passage);
      return;
    }
    s.duckRemaining = 0; // on se relève pour sauter
    s.jumpRemaining = this.jumpSeconds;
    s.leap = { seconds: s.jumpRemaining, height: this.city.gravity?.jumpHeight ?? 1 };
    this.events.push({ type: 'jumped' });
  }

  private get jumpSeconds(): number {
    return this.city.gravity?.jumpSeconds ?? this.config.player.jumpSeconds;
  }

  /** Le joueur retombe : pile au bon endroit, ou pour repartir aussitôt. */
  private land(): void {
    const s = this.state;
    const { passage } = this;
    const eager = s.time - this.jumpAskedAt <= this.config.player.jumpBuffer;
    this.bouncing = false;
    this.jumpAskedAt = -Infinity;
    const onSpot = !this.bonus && s.lane === passage?.lane && passage.isOn(s.distance);
    if (passage?.def.enter === 'land' && onSpot) this.enterPassage(passage);
    else if (eager && s.phone.position === 'down') this.jump();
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
      if (top.def.calms && s.stress > 0) {
        s.stress = 0;
        this.events.push({ type: 'calmed' });
      }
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
    if (def.moves === 'crosses') obstacle.from = this.rng.pick([-1, 1] as const);
    if (def.moves === 'bounces') obstacle.high = this.rng.pick([true, false]);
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

    if (def.response === 'enter') return this.passDoor(obstacle);
    if (def.response === 'collect') {
      const reached = (!def.high || s.jumpRemaining > 0) && this.occupies(obstacle, s.lane);
      if (reached && obstacle.gift) this.unwrap(obstacle);
      else if (reached) this.collect(obstacle);
      return;
    }
    // Un pas de côté ne suffit pas à rester au sec : il en faut deux.
    const beside = s.lane >= obstacle.lane - 1 && s.lane <= obstacle.lane + def.width;
    if (def.splash && beside) this.smear(def.splash);
    if (!this.avoids(obstacle)) {
      this.hit(obstacle);
      return;
    }

    // Frôlé au dernier moment, ou ballon laissé passer par-dessus ou par-dessous.
    const justDodged =
      this.occupies(obstacle, s.previousLane) &&
      s.time - s.laneChangedAt <= this.config.score.nearMissWindow;
    if (def.response === 'dodge' && (justDodged || this.occupies(obstacle, s.lane))) {
      const points = this.config.score.nearMissBonus * this.multiplier;
      s.score += points;
      s.combo += 1;
      s.stats.nearMisses += 1;
      this.events.push({ type: 'nearMiss', obstacle, points });
    }
  }

  private hit(obstacle: ObstacleInstance): void {
    const s = this.state;
    obstacle.hit = true;
    if (s.boost?.id === 'scooter') {
      this.events.push({ type: 'swept', obstacle });
      return;
    }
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
    if (s.bonus) s.bonus.collected += worthOf(obstacle.def);
    this.events.push({ type: 'pickup', obstacle });
    if (effect.boost) this.startBoost(effect.boost);
    if (s.bonus && !s.bonus.open && s.bonus.collected >= s.bonus.goal) {
      s.bonus.open = true;
      this.events.push({ type: 'giftsOpened' });
    }
  }

  private gainLife(max = this.config.player.maxLives): void {
    const s = this.state;
    if (s.lives >= max) return;
    s.lives += 1;
    this.events.push({ type: 'lifeGained' });
  }

  private pushNotification(def: NotificationDef, ttlScale: number): NotificationInstance | null {
    const s = this.state;
    const isCode = def.expected === 'code';
    // La pile est pleine. Un code passe quand même : c'est là qu'on a le plus besoin de lui.
    if (!isCode && s.notifications.length >= this.config.phone.maxStack) {
      s.stress += this.config.stress.overflowPenalty;
      this.events.push({ type: 'notificationOverflow' });
      this.checkStress();
      return null;
    }
    // Le temps d'un code est celui de l'accalmie : la vitesse n'y change rien.
    const ttl = isCode ? def.ttl : def.ttl * ttlScale;
    const notification: NotificationInstance = {
      uid: this.nextUid++,
      def,
      text: this.conversations.textOf(def),
      ttl,
      remaining: ttl,
      tappedAt: -Infinity,
      ...(isCode ? { code: this.drawCode() } : {}),
    };
    // Un code n'attend pas derrière les autres. Mais on ne le glisse pas sous un doigt qui répond.
    const rank = !isCode ? s.notifications.length : s.phone.position === 'down' ? 0 : 1;
    s.notifications.splice(rank, 0, notification);
    this.events.push({ type: 'notificationArrived', notification });
    return notification;
  }

  /** Un code au hasard, et un pavé qui contient ses chiffres et quelques intrus. */
  private drawCode(): CodeEntry {
    const { codeDigits, codeKeys } = this.config.answers;
    const keys = this.rng.shuffle(DIGITS).slice(0, codeKeys);
    return { digits: this.rng.shuffle(keys).slice(0, codeDigits), keys, typed: 0 };
  }

  /** Les suites d'abord, puis le hasard. */
  private receiveNotifications(dt: number, difficulty: DifficultySnapshot): void {
    const { distance, notifications } = this.state;
    const hushed = this.director.isHushedAt(distance);
    const room = !hushed && notifications.length < this.config.phone.maxStack;
    const reply = this.conversations.tick(dt, room);
    if (reply) {
      this.pushNotification(reply, difficulty.ttlScale);
      this.director.skipNotification(difficulty);
    }
    const incoming = this.director.tickNotifications(
      dt,
      difficulty,
      distance,
      (from, to) => to > this.lastObstacleAt || (this.passage?.isBetween(from, to) ?? false),
    );
    if (incoming) this.pushNotification(incoming, difficulty.ttlScale);
  }

  private relax(dt: number): void {
    const s = this.state;
    s.stress = Math.max(0, s.stress - this.config.stress.decayPerSecond * dt);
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
    if (s.notifications.length === 0) this.relax(dt);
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
