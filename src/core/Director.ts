import type { GameConfig } from '@/config/gameConfig';
import type { GameContent } from '@/content/loadContent';
import { SIMULTANEOUS_DZ } from '@/content/schemas';
import type { CityDef, NotificationDef, ObstacleDef, PatternDef } from '@/content/schemas';
import type { Conversations } from './Conversations';
import type { DifficultySnapshot } from './difficulty';
import { approachSpeed, PULL_OVER_ROOM, runsOver, type PlayerMotion } from './motion';
import type { Rng } from './rng';
import type { ObstacleInstance } from './types';

export interface PlannedObstacle {
  def: ObstacleDef;
  lane: number;
  z: number;
}

/** Une accalmie : un bout de rue vide, et le code qui y attend le joueur. Positions en u. */
interface Lull {
  code: NotificationDef;
  /** Les autres messages se taisent. */
  hush: number;
  /** Plus rien ne croise le joueur entre ces deux endroits. */
  from: number;
  to: number;
  sent: boolean;
}

/** Il doit rester au moins cette part de l'accalmie pour que le code vaille la peine d'arriver. */
const LULL_LEFT = 0.7;

/**
 * Le « directeur » décide quoi faire apparaître et quand, en fonction de la difficulté.
 * Il assemble des patterns écrits à la main (JSON) plutôt que du hasard pur, et garantit
 * qu'il reste toujours un couloir libre.
 *
 * Un message demande plus qu'un geste : le code à recopier. On ne peut pas esquiver téléphone levé,
 * alors il a son propre minuteur, et une accalmie : il n'arrive qu'une fois le dernier obstacle passé,
 * et la rue reste vide le temps de le recopier.
 */
export class Director {
  /** Position (z absolu) du prochain pattern. */
  nextPatternZ: number;
  /** Secondes avant la prochaine notification. */
  notificationTimer: number;
  private lull: Lull | undefined;
  /** Secondes avant de préparer la prochaine accalmie. */
  private untilLull: number;

  constructor(
    private readonly content: GameContent,
    private readonly city: CityDef,
    private readonly rng: Rng,
    private readonly conversations: Conversations,
    private readonly lanes: number,
    private readonly lullConfig: GameConfig['lull'],
    firstObstacleAt: number,
    firstNotificationAfter: number,
    /** Le grand final d'un niveau : à partir d'ici (u), ces patterns remplacent ceux de la ville. */
    private readonly finale?: { z: number; patterns: readonly PatternDef[] },
  ) {
    this.nextPatternZ = firstObstacleAt;
    this.notificationTimer = firstNotificationAfter;
    this.untilLull = firstNotificationAfter + this.draw(lullConfig.first);
  }

  /** Le joueur s'est absenté (niveau bonus) : la rue reprend `walked` plus loin, libre au début. */
  shift(walked: number, resumeAt: number): void {
    this.nextPatternZ = Math.max(this.nextPatternZ + walked, resumeAt);
    if (this.finale) this.finale.z += walked;
    if (this.lull) {
      this.lull.hush += walked;
      this.lull.from += walked;
      this.lull.to += walked;
    }
  }

  /** Un code arrive, ou le joueur le recopie : le reste attend. */
  isHushedAt(distance: number): boolean {
    return this.lull !== undefined && distance >= this.lull.hush;
  }

  /** Part de l'accalmie qu'il reste, de 1 à 0. Tant que le code n'est pas là, elle n'a pas commencé. */
  lullLeft(distance: number): number {
    const { lull } = this;
    return lull?.sent ? Math.max(0, (lull.to - distance) / (lull.to - lull.from)) : 0;
  }

  /** La rue doit-elle rester vide à cet endroit, pour un code ? */
  isCalmAt(z: number): boolean {
    return this.lull !== undefined && z > this.lull.from && z < this.lull.to;
  }

  /**
   * Patterns à faire apparaître pour remplir la rue jusqu'à `horizonZ`.
   * Les obstacles déjà présents sont pris en compte : un piéton qui marche vers le joueur
   * ne doit pas former un mur avec un étal placé plus loin. `keepClear` : les endroits où rien
   * ne doit croiser le joueur.
   */
  planObstacles(
    horizonZ: number,
    difficulty: DifficultySnapshot,
    existing: readonly ObstacleInstance[],
    player: PlayerMotion,
    keepClear: (z: number) => boolean = () => false,
  ): PlannedObstacle[] {
    const planned: PlannedObstacle[] = [];
    while (this.nextPatternZ <= horizonZ) {
      const pattern = this.pickPattern(difficulty.t);
      const others: Placed[] = [...existing.filter((o) => !o.resolved), ...planned];
      let shift = 0;
      for (let attempt = 0; attempt < PLACEMENT_ATTEMPTS; attempt++) {
        shift = attempt * PLACEMENT_SHIFT;
        const candidate = this.instantiatePattern(
          pattern,
          this.nextPatternZ + shift,
          others,
          player,
        );
        const street = [...others, ...candidate];
        if (
          formsWall(street, player, this.lanes) ||
          blocksTraffic(candidate, street, player) ||
          walksOnAir(candidate, street, player)
        ) {
          continue;
        }
        planned.push(...candidate);
        break;
      }
      const length = Math.max(0, ...pattern.spawns.map((s) => s.dz));
      this.nextPatternZ += shift + length + difficulty.patternGap * this.rng.range(0.85, 1.25);
    }
    const isClear = (z: number): boolean => keepClear(z) || this.isCalmAt(z);
    return planned.filter((o) => {
      const at = meetingPoint(o, player);
      // Un véhicule traverse aussi ce qui suit.
      return !isClear(at) && !(o.def.moves === 'behind' && isClear(at + PULL_OVER_ROOM));
    });
  }

  /**
   * Un couloir où poser un bonus à cet endroit, sans rien d'autre à côté, ni dessous. undefined s'il n'y
   * en a pas.
   */
  freeLaneAt(z: number, clearance: number, existing: readonly Placed[]): number | undefined {
    const isNear = (o: Placed): boolean =>
      z > o.z - clearance && z < o.z + o.def.length + clearance;
    const lanes = Array.from({ length: this.lanes }, (_, lane) => lane).filter((lane) =>
      existing.every((o) => lane < o.lane || lane >= o.lane + o.def.width || !isNear(o)),
    );
    return lanes.length > 0 ? this.rng.pick(lanes) : undefined;
  }

  /**
   * Avance le minuteur des notifications. Renvoie une notification à envoyer, ou null. `isTaken` : ce
   * bout de rue a déjà un rôle, on ne peut pas y faire le vide.
   */
  tickNotifications(
    dt: number,
    difficulty: DifficultySnapshot,
    distance: number,
    isTaken: (from: number, to: number) => boolean = () => false,
  ): NotificationDef | null {
    if (this.lull) {
      const code = this.followLull(this.lull, distance);
      if (code || this.isHushedAt(distance)) return code;
    } else {
      this.untilLull -= dt;
      if (this.untilLull <= 0) this.planLull(difficulty, isTaken);
    }
    this.notificationTimer -= dt;
    if (this.notificationTimer > 0) return null;
    this.notificationTimer = difficulty.notificationInterval * this.rng.range(0.7, 1.3);
    const eligible = this.messages(difficulty).filter(({ expected }) => expected !== 'code');
    return eligible.length > 0 ? this.conversations.pick(eligible) : null;
  }

  /** Les messages que cette ville peut envoyer à ce stade. */
  private messages({ level }: DifficultySnapshot): NotificationDef[] {
    return this.city.notifications
      .map((id) => this.content.notifications.get(id))
      .filter((n): n is NotificationDef => !!n && n.difficulty <= level);
  }

  /** Choisit un code, et l'endroit où la rue se videra pour lui. Si la place est prise, plus tard. */
  private planLull(
    difficulty: DifficultySnapshot,
    isTaken: (from: number, to: number) => boolean,
  ): void {
    const codes = this.messages(difficulty).filter(({ expected }) => expected === 'code');
    if (codes.length === 0) return;
    const { seconds, hush } = this.lullConfig;
    const { speed, patternGap } = difficulty;
    // Rien n'est encore posé au-delà du prochain pattern : c'est là qu'on peut faire le vide.
    const from = this.nextPatternZ - patternGap / 2;
    const to = from + seconds * speed;
    if (to > (this.finale?.z ?? Infinity) || isTaken(from, to)) return;
    const code = this.conversations.pick(codes);
    this.lull = { code, hush: from - hush * speed, from, to, sent: false };
    this.nextPatternZ = to;
  }

  /** Le code arrive quand la rue est vide. Après, tout reprend. */
  private followLull(lull: Lull, distance: number): NotificationDef | null {
    const { code, from, to, sent } = lull;
    if (distance < from) return null;
    // En mode avion, le joueur a pu passer sans rien recevoir : trop tard pour ce code.
    const missed = !sent && to - distance < LULL_LEFT * (to - from);
    if (missed || distance >= to) {
      this.lull = undefined;
      this.untilLull = this.draw(this.lullConfig.every);
      return null;
    }
    lull.sent = true;
    return sent ? null : code;
  }

  private draw([min = 0, max = 0]: readonly number[]): number {
    return this.rng.range(min, max);
  }

  /** Une suite vient d'arriver : elle prend la place du prochain message au hasard. */
  skipNotification(difficulty: DifficultySnapshot): void {
    this.notificationTimer = Math.max(this.notificationTimer, difficulty.notificationInterval);
  }

  private pickPattern(t: number): PatternDef {
    const { finale } = this;
    const patterns = finale && this.nextPatternZ >= finale.z ? finale.patterns : this.city.patterns;
    const eligible = patterns.filter((p) => p.minDifficulty <= t);
    return this.rng.weighted(eligible, (p) => p.weight);
  }

  private instantiatePattern(
    pattern: PatternDef,
    baseZ: number,
    others: readonly Placed[],
    player: PlayerMotion,
  ): PlannedObstacle[] {
    const result: PlannedObstacle[] = [];
    for (const spawn of pattern.spawns) {
      const def = this.content.obstacles.get(spawn.obstacle);
      if (!def) continue; // impossible : le contenu est validé au chargement
      const z = baseZ + spawn.dz;
      let lane: number;
      if (def.width >= this.lanes) {
        lane = 0;
      } else if (spawn.lane === 'random') {
        lane = this.pickFreeLane(def, z, [...others, ...result], player);
      } else {
        lane = spawn.lane;
      }
      result.push({ def, lane, z });
    }
    return result;
  }

  /** Choisit un couloir au hasard qui ne bouche pas tous les couloirs au moment du passage. */
  private pickFreeLane(
    def: ObstacleDef,
    z: number,
    others: readonly Placed[],
    player: PlayerMotion,
  ): number {
    const candidates: number[] = [];
    for (let lane = 0; lane + def.width <= this.lanes; lane++) {
      const probe: Placed = { def, lane, z };
      if (def.response !== 'dodge' || !formsWall([...others, probe], player, this.lanes, probe)) {
        candidates.push(lane);
      }
    }
    return candidates.length > 0 ? this.rng.pick(candidates) : 0;
  }
}

/** Un obstacle placé ou prévu : assez pour calculer quand il croisera le joueur. */
type Placed = Pick<ObstacleInstance, 'def' | 'lane' | 'z'>;

const PLACEMENT_ATTEMPTS = 6;
const PLACEMENT_SHIFT = 6;

/** Instant (s) où l'obstacle croisera le joueur, à vitesse constante. */
function arrivalTime(o: Placed, player: PlayerMotion): number {
  return (o.z - player.distance) / (player.speed + approachSpeed(o.def));
}

/** Où le joueur croisera l'obstacle, qui marche peut-être vers lui (u). */
const meetingPoint = (o: Placed, player: PlayerMotion): number =>
  player.distance + player.speed * arrivalTime(o, player);

/** Vrai si un de ces obstacles se trouve sur la route d'un véhicule, ou en est un qui n'a pas la place. */
export const blocksTraffic = (
  candidates: readonly Placed[],
  street: readonly Placed[],
  player: PlayerMotion,
): boolean =>
  candidates.some((a) =>
    street.some((b) => a !== b && (runsOver(a, b, player) || runsOver(b, a, player))),
  );

/** Vrai si quelqu'un devrait marcher sur un trou, ou s'y tenir, avant de croiser le joueur. */
export const walksOnAir = (
  candidates: readonly Placed[],
  street: readonly Placed[],
  player: PlayerMotion,
): boolean =>
  candidates.some((a) =>
    street.some((b) => a !== b && (stepsOver(a, b, player) || stepsOver(b, a, player))),
  );

/** Un ballon rebondit où il veut, et un véhicule ne quitte pas sa route : seuls les autres comptent. */
function stepsOver(walker: Placed, pit: Placed, player: PlayerMotion): boolean {
  const { response, moves, width } = walker.def;
  if (pit.def.kind !== 'hazard' || pit.def.length === 0) return false;
  if (response !== 'dodge' || moves === 'bounces' || moves === 'behind') return false;
  // Qui traverse passe par tous les couloirs.
  const beside =
    moves !== 'crosses' &&
    (walker.lane >= pit.lane + pit.def.width || pit.lane >= walker.lane + width);
  if (beside) return false;
  return walker.z > pit.z - RIM && meetingPoint(walker, player) < pit.z + pit.def.length + RIM;
}
/** Le bord d'un trou (u) : on ne s'y tient pas non plus. */
const RIM = 1.5;

/**
 * Vrai si, à un moment, les obstacles « dodge » qui arrivent ensemble bouchent tous les couloirs.
 * Si `only` est fourni, on ne vérifie que les groupes qui contiennent cet obstacle.
 */
export function formsWall(
  obstacles: readonly Placed[],
  player: PlayerMotion,
  lanes: number,
  only?: Placed,
): boolean {
  const window = SIMULTANEOUS_DZ / player.speed;
  const { airtime = 0 } = player;
  // Se baisser et sauter en même temps est impossible. Et là où un saut engage, il faut le temps de
  // retomber, même devant un trou qu'on aurait pu contourner.
  const ducks = obstacles.filter((o) => o.def.response === 'duck');
  const jumps = obstacles.filter(
    (o) => o.def.response === 'jump' && (o.def.width >= lanes || airtime > 0),
  );
  const checkPosture = only ? ducks.includes(only) || jumps.includes(only) : true;
  const after = (o: Placed, jump: Placed): number =>
    arrivalTime(o, player) - arrivalTime(jump, player);
  if (
    checkPosture &&
    jumps.some(
      (jump) =>
        ducks.some((duck) => {
          const wait = after(duck, jump);
          return wait > -window && wait < Math.max(window, airtime);
        }) || jumps.some((next) => next !== jump && Math.abs(after(next, jump)) < airtime),
    )
  ) {
    return true;
  }
  const dodgers = obstacles.filter((o) => o.def.response === 'dodge');
  const anchors = only ? [only] : dodgers;
  for (const anchor of anchors) {
    const t = arrivalTime(anchor, player);
    const blocked = new Set<number>();
    for (const o of dodgers) {
      if (Math.abs(arrivalTime(o, player) - t) >= window) continue;
      for (let l = o.lane; l < o.lane + o.def.width; l++) blocked.add(l);
    }
    if (blocked.size >= lanes) return true;
  }
  return false;
}
