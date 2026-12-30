import { describe, expect, it } from 'vitest';
import { GAME_CONFIG } from '@/config/gameConfig';
import type { GameContent } from '@/content/loadContent';
import type { BoostId, PassageDef } from '@/content/schemas';
import { bestPath, worthOf } from '@/core/BonusRun';
import { emptyProgress, recordLevel, recordRun, type RunSummary } from '@/core/progress';
import { Simulation } from '@/core/Simulation';
import type { GameEvent, ObstacleInstance, SimulationOptions } from '@/core/types';
import { content, DT, run } from './helpers';

const { bonus: BONUS, passages: PASSAGES } = GAME_CONFIG;

const play = (
  cityId: string,
  levelId?: string,
  seed = 1,
  world = content,
  options: SimulationOptions = {},
): Simulation =>
  new Simulation(world, cityId, seed, GAME_CONFIG, {
    god: true,
    level: levelId ? content.levels.get(levelId) : undefined,
    ...options,
  });

const doorOf = (sim: Simulation): ObstacleInstance | undefined =>
  sim.state.obstacles.find((o) => o.def.kind === 'passage' && !o.resolved);

/** Marche jusqu'à voir l'entrée, à `ahead` unités ou moins. */
function walkToDoor(sim: Simulation, ahead: number): ObstacleInstance {
  for (let i = 0; i < 300 / DT; i++) {
    const door = doorOf(sim);
    if (door && door.z - sim.state.distance <= ahead) return door;
    sim.step(DT);
  }
  throw new Error('aucun passage dans cette rue');
}

function goToLane(sim: Simulation, lane: number): void {
  while (sim.state.lane !== lane) {
    sim.handleGesture(sim.state.lane < lane ? 'swipeRight' : 'swipeLeft');
  }
}

/** Fait ce qu'il faut pour entrer, selon la ville. Renvoie les événements de l'entrée. */
function enter(sim: Simulation): GameEvent[] {
  const def = sim.city.passage!;
  const door = walkToDoor(sim, 30);
  if (def.enter === 'edge') {
    goToLane(sim, 0);
    while (door.z - sim.state.distance > 2) sim.step(DT);
    sim.handleGesture('swipeLeft');
    return sim.step(DT);
  }
  const events: GameEvent[] = [];
  if (def.enter === 'dance') {
    while (door.z > sim.state.distance) sim.step(DT);
    for (const step of ['swipeLeft', 'swipeRight', 'swipeLeft'] as const) {
      sim.handleGesture(step);
      events.push(...run(sim, 0.15));
    }
    return events;
  }
  if (def.enter === 'follow') {
    while (!sim.state.bonus && sim.state.obstacles.includes(door)) {
      goToLane(sim, door.lane);
      events.push(...sim.step(DT));
    }
    return events;
  }
  goToLane(sim, door.lane);
  if (def.enter === 'scan') {
    while (door.z > sim.state.distance) sim.step(DT);
    sim.handleGesture('swipeUp');
    return run(sim, 0.2);
  }
  if (def.enter === 'land') {
    const { jumpSeconds } = sim.city.gravity!;
    const reach = (): number => sim.state.distance + jumpSeconds * sim.state.speed;
    while (reach() < door.z + door.def.length / 2) sim.step(DT);
    sim.handleGesture('tap');
    return run(sim, jumpSeconds + 0.1);
  }
  const gesture = def.enter === 'duck' ? 'swipeDown' : 'tap';
  while ((door.z - sim.state.distance) / sim.state.speed > 0.3) sim.step(DT);
  sim.handleGesture(gesture);
  events.push(...run(sim, 0.45));
  if (def.enter === 'bounce') {
    sim.handleGesture('tap');
    events.push(...sim.step(DT));
  }
  return events;
}

const giftsOf = (sim: Simulation): ObstacleInstance[] => sim.state.obstacles.filter((o) => o.gift);

/** Dans un niveau bonus, va vers ce qui remplit le mieux la jauge. `reaction` : temps entre deux gestes (s). */
function steer(sim: Simulation, reaction: number): number {
  const { obstacles, distance, lane, speed, jumpRemaining } = sim.state;
  const ahead = obstacles.filter((o) => !o.resolved && !o.gift).sort((a, b) => a.z - b.z);
  const stride = Math.max(BONUS.stride, reaction * speed);
  const [next] = bestPath(ahead, stride, { lane, z: distance });
  if (!next) return 0;
  const seconds = (next.z - distance) / speed;
  if (next.def.high && seconds < 0.2 && jumpRemaining === 0) sim.handleGesture('tap');
  else if (next.lane !== lane) sim.handleGesture(next.lane < lane ? 'swipeLeft' : 'swipeRight');
  else return 0;
  return reaction;
}

/** Ramasse ce qu'il peut, jusqu'à avoir les cadeaux devant lui. */
function gather(sim: Simulation, reaction = 0): void {
  let wait = 0;
  while (sim.state.bonus && !giftsAhead(sim)) {
    if (wait <= 0) wait = steer(sim, reaction);
    wait -= DT;
    sim.step(DT);
  }
}

/** Plus rien à ramasser avant les cadeaux. */
const giftsAhead = (sim: Simulation): boolean =>
  giftsOf(sim).length > 0 && sim.state.obstacles.every((o) => o.gift || o.resolved);

/** Le monde de Genève, avec l'entrée d'une autre ville. */
function entrance(way: PassageDef['enter']): GameContent {
  const geneva = content.cities.get('geneva')!;
  const { door } = [...content.cities.values()].find(
    ({ passage }) => passage?.enter === way,
  )!.passage!;
  const city = { ...geneva, passage: { ...geneva.passage!, enter: way, door } };
  return { ...content, cities: new Map([...content.cities, ['geneva', city]]) };
}

const withPassage = [...content.cities.values()].filter((city) => city.passage);

describe('un passage secret', () => {
  it('chaque ville a le sien, avec un geste à elle', () => {
    expect(withPassage).toHaveLength(content.cities.size);
    const gestures = withPassage.map((city) => city.passage!.enter);
    expect(new Set(gestures).size).toBe(gestures.length);
  });

  it('se cache une fois dans chaque niveau, loin des autres obstacles', () => {
    for (const city of withPassage) {
      for (const level of city.levels) {
        const sim = play(city.id, level.id, 3);
        const doors = new Set<number>();
        while (!sim.state.arrived) {
          sim.step(DT);
          const { state } = sim;
          const door = doorOf(sim);
          if (!door) continue;
          doors.add(door.uid);
          const part = door.z / level.length;
          expect(part).toBeGreaterThanOrEqual(PASSAGES.along[0]!);
          expect(part).toBeLessThanOrEqual(PASSAGES.along[1]!);
          // À hauteur de l'entrée, il n'y a rien d'autre à éviter.
          if (Math.abs(door.z - state.distance) < 6) {
            const close = state.obstacles.filter(
              (o) => o.def.kind === 'hazard' && Math.abs(o.z - state.distance) < 4,
            );
            expect(close.map((o) => o.def.id)).toEqual([]);
          }
        }
        expect(doors.size, level.id).toBe(1);
      }
    }
  });

  it('se devine au réseau, qui faiblit quand on approche', () => {
    const sim = play('geneva', 'geneva-2');
    const bars: number[] = [];
    while (!sim.state.arrived) {
      sim.step(DT);
      if (bars.at(-1) !== sim.state.signal) bars.push(sim.state.signal);
    }
    expect(bars).toEqual([3, 2, 1, 0, 3]);
  });

  it('ne s’ouvre pas à qui passe sans le bon geste', () => {
    for (const city of withPassage) {
      const sim = play(city.id, city.levels[0]!.id);
      const door = walkToDoor(sim, 5);
      goToLane(sim, Math.max(0, door.lane));
      const events = run(sim, 3);
      expect(events.some((e) => e.type === 'bonusStarted' || e.type === 'bounced')).toBe(false);
    }
  });

  it('reste sous les pieds du joueur tant qu’il peut encore marcher dessus', () => {
    for (const city of withPassage) {
      const sim = play(city.id, city.levels[0]!.id);
      const door = walkToDoor(sim, 5);
      while (sim.state.distance < door.z + door.def.length) {
        expect(sim.state.obstacles, city.id).toContain(door);
        sim.step(DT);
      }
      run(sim, 2);
      expect(sim.state.obstacles, city.id).not.toContain(door);
    }
  });

  it('un code se scanne jusqu’à son dernier pas', () => {
    const sim = play('geneva', 'geneva-1', 1, entrance('scan'));
    const door = walkToDoor(sim, 30);
    goToLane(sim, door.lane);
    while (sim.state.distance < door.z + door.def.length - 3) sim.step(DT);
    sim.handleGesture('swipeUp');
    run(sim, 0.2);
    expect(sim.state.bonus).not.toBeNull();
  });

  it('à Genève, un seul saut ne suffit pas', () => {
    const sim = play('geneva', 'geneva-1');
    const door = walkToDoor(sim, 30);
    goToLane(sim, door.lane);
    while ((door.z - sim.state.distance) / sim.state.speed > 0.3) sim.step(DT);
    sim.handleGesture('tap');
    const events = run(sim, 3);
    expect(events.some((e) => e.type === 'bounced')).toBe(true);
    expect(sim.state.stats.passages).toBe(0);
    expect(sim.state.jumpRemaining).toBe(0);
  });

  it('à New York, pousser vers le bord ailleurs ne mène nulle part', () => {
    const sim = play('new-york', 'new-york-1');
    walkToDoor(sim, 40);
    goToLane(sim, 0);
    sim.handleGesture('swipeLeft');
    expect(sim.step(0)).toContainEqual({ type: 'laneBlocked', direction: -1 });
    expect(sim.state.bonus).toBeNull();
  });

  it('un code se lit téléphone levé, et dans son couloir', () => {
    for (const beside of [true, false]) {
      const sim = play('geneva', 'geneva-1', 1, entrance('scan'));
      const door = walkToDoor(sim, 30);
      goToLane(sim, beside ? (door.lane === 0 ? 1 : 0) : door.lane);
      while (door.z > sim.state.distance) sim.step(DT);
      if (beside) sim.handleGesture('swipeUp');
      run(sim, 1);
      expect(sim.state.bonus).toBeNull();
    }
  });

  it('la piste demande trois pas, pas deux, et on ne danse pas à côté', () => {
    const sim = play('geneva', 'geneva-1', 1, entrance('dance'));
    const door = walkToDoor(sim, 12);
    goToLane(sim, 0);
    goToLane(sim, 1); // trop tôt : on n'y est pas encore
    sim.step(DT);
    while (door.z > sim.state.distance) sim.step(DT);
    sim.handleGesture('swipeLeft');
    sim.handleGesture('swipeRight');
    const steps = sim.step(DT).flatMap((e) => (e.type === 'danced' ? [e.steps] : []));
    expect(steps).toEqual([1, 2]);
    expect(sim.state.bonus).toBeNull();
    sim.handleGesture('swipeRight');
    expect(sim.state.bonus).not.toBeNull();
  });

  it('une empreinte ne compte que si on y retombe, dans son couloir', () => {
    /** Saute de façon à retomber à `beyond` unités du début de l'empreinte. */
    const landAt = (beyond: number, beside = false): boolean => {
      const sim = play('moon', 'moon-1');
      const door = walkToDoor(sim, 30);
      goToLane(sim, beside ? (door.lane === 0 ? 1 : 0) : door.lane);
      const { jumpSeconds } = sim.city.gravity!;
      while (sim.state.distance + jumpSeconds * sim.state.speed < door.z + beyond) sim.step(DT);
      sim.handleGesture('tap');
      return run(sim, 3).some((e) => e.type === 'bonusStarted');
    };
    expect(landAt(4)).toBe(true);
    expect(landAt(4, true)).toBe(false);
    expect(landAt(-5)).toBe(false); // trop court : il y marche, sans plus
    expect(landAt(14)).toBe(false); // trop long : il est passé au-dessus
  });

  it('le chat pardonne une erreur, pas deux', () => {
    /** Suit le chat, sauf aux virages donnés. */
    const follow = (wrong: number[]): GameEvent[] => {
      const sim = play('geneva', 'geneva-1', 4, entrance('follow'));
      const cat = walkToDoor(sim, 30);
      const events: GameEvent[] = [];
      let turn = 0;
      while (!sim.state.bonus && sim.state.obstacles.includes(cat)) {
        goToLane(sim, wrong.includes(turn) ? (cat.lane + 1) % 3 : cat.lane);
        const step = sim.step(DT);
        turn += step.filter((e) => e.type === 'catTurned').length;
        events.push(...step);
      }
      return events.filter((e) => e.type === 'catTurned' || e.type === 'bonusStarted');
    };
    expect(follow([]).at(-1)?.type).toBe('bonusStarted');
    expect(follow([])).toHaveLength(PASSAGES.follow.turns + 1);
    expect(follow([1]).at(-1)?.type).toBe('bonusStarted');
    expect(follow([0, 2]).at(-1)).toEqual({ type: 'catTurned', followed: 1, lost: true });
  });

  it('le chat a la place de se promener : rien d’autre sur son chemin', () => {
    for (let seed = 1; seed <= 12; seed++) {
      const sim = play('geneva', 'geneva-3', seed, entrance('follow'));
      const cat = walkToDoor(sim, 11);
      while (!sim.state.bonus) {
        goToLane(sim, cat.lane);
        sim.step(DT);
        const { obstacles, distance } = sim.state;
        const close = obstacles.filter(
          (o) => o.def.kind === 'hazard' && !o.resolved && o.z - distance < 2,
        );
        expect(close.map((o) => o.def.id)).toEqual([]);
      }
    }
  });

  it('revient de temps en temps en mode infini', () => {
    const sim = play('geneva');
    const doors: number[] = [];
    while (sim.state.distance < 5000) {
      sim.step(DT);
      const door = doorOf(sim);
      if (door && !doors.includes(door.z)) doors.push(door.z);
    }
    expect(doors.length).toBeGreaterThanOrEqual(3);
    expect(doors[0]).toBeGreaterThanOrEqual(PASSAGES.first[0]!);
    expect(doors[1]! - doors[0]!).toBeGreaterThanOrEqual(PASSAGES.every[0]!);
  });
});

describe('le niveau bonus', () => {
  it('mène au monde de la ville, sans messages ni stress', () => {
    for (const city of withPassage) {
      const sim = play(city.id, city.levels[0]!.id);
      walkToDoor(sim, 30);
      sim.state.stress = 5;
      sim.spawnNotification('spam-prize');
      const { world, seconds } = city.passage!;
      const { state } = sim;
      expect(enter(sim), city.id).toContainEqual({ type: 'bonusStarted', world });
      expect(state).toMatchObject({ stress: 0, signal: 0, notifications: [] });
      expect(state.stats.passages).toBe(1);
      const events = run(sim, seconds - 1);
      expect(state.bonus?.world).toBe(world);
      expect(events.some((e) => e.type === 'notificationArrived')).toBe(false);
      expect(state.obstacles.every((o) => o.def.kind === 'pickup')).toBe(true);
    }
  });

  it('ne compte ni dans le chemin, ni dans la difficulté', () => {
    const level = content.levels.get('geneva-2')!;
    const sim = play('geneva', level.id);
    enter(sim);
    const { progress } = sim.state.trip!;
    const { difficulty } = sim.state;
    while (sim.state.bonus) sim.step(DT);
    run(sim, 0.1);
    expect(sim.state.trip!.progress).toBeCloseTo(progress, 1);
    expect(sim.state.difficulty).toBeCloseTo(difficulty, 1);
    while (!sim.state.arrived) sim.step(DT);
    const { distance, runStart } = sim.state;
    expect(distance - runStart.distance).toBeCloseTo(level.length, -1);
  });

  it('rend la rue avec un répit, et de la place', () => {
    const sim = play('new-york', 'new-york-2');
    enter(sim);
    while (sim.state.bonus) sim.step(DT);
    expect(sim.state.invulnerableRemaining).toBe(BONUS.grace);
    const back = sim.state.distance;
    run(sim, 1);
    const first = Math.min(
      ...sim.state.obstacles.filter((o) => o.def.speed === 0).map((o) => o.z - back),
    );
    expect(first).toBeGreaterThanOrEqual(BONUS.clearDistance);
  });

  it('ne propose rien qui soit hors de portée : le meilleur parcours se fait en entier', () => {
    for (const figure of content.figures) {
      const only = { ...content, figures: [figure] };
      for (const seed of [1, 2, 3]) {
        const sim = play('geneva', 'geneva-1', seed, only);
        enter(sim);
        run(sim, 0.1);
        const items = sim.state.obstacles.filter((o) => !o.gift);
        const best = bestPath(items, BONUS.stride).reduce((sum, o) => sum + worthOf(o.def), 0);
        expect(best, figure.id).toBeGreaterThanOrEqual(4);
        gather(sim);
        expect(sim.state.bonus!.collected, figure.id).toBe(best);
      }
    }
  });

  it('change à chaque visite, mais pas pour une même graine', () => {
    const course = (seed: number): string => {
      const sim = play('geneva', 'geneva-1', seed);
      enter(sim);
      const start = sim.state.distance;
      const seen = new Map<number, string>();
      while (sim.state.bonus) {
        sim.step(DT);
        for (const { uid, lane, z, def } of sim.state.obstacles) {
          seen.set(uid, `${lane}@${Math.round(z - start)}${def.high ? '^' : ''}`);
        }
      }
      return [...seen.values()].join(' ');
    };
    const courses = Array.from({ length: 8 }, (_, i) => course(i + 1));
    expect(new Set(courses).size).toBe(8);
    expect(course(3)).toBe(courses[2]);
  });

  it('laisse la place d’au moins quatre figures avant les cadeaux', () => {
    for (let seed = 1; seed <= 20; seed++) {
      const sim = play('geneva', 'geneva-1', seed);
      enter(sim);
      const best = Math.floor(sim.state.bonus!.goal / BONUS.goal);
      expect(best).toBeGreaterThanOrEqual(18);
    }
  });

  it('un joueur un peu lent ouvre les cadeaux presque à chaque fois', () => {
    let opened = 0;
    for (let seed = 1; seed <= 40; seed++) {
      const sim = play('geneva', 'geneva-1', seed);
      enter(sim);
      gather(sim, 0.35);
      if (sim.state.bonus!.open) opened += 1;
    }
    expect(opened).toBeGreaterThanOrEqual(30);
  });
});

describe('les cadeaux du niveau bonus', () => {
  /** Entre, ramasse tout ou rien, puis prend le cadeau qui a cet effet. */
  function take(
    effect: 'life' | 'boost' | 'souvenir' | 'score',
    options: SimulationOptions = {},
    idle = false,
  ): { sim: Simulation; events: GameEvent[]; gifts: ObstacleInstance[] } {
    const sim = play('geneva', 'geneva-1', 2, content, options);
    enter(sim);
    if (idle) {
      while (!giftsOf(sim).length) sim.step(DT);
      sim.state.bonus!.collected = 0;
      sim.state.bonus!.open = false;
    } else gather(sim);
    const gifts = giftsOf(sim);
    goToLane(sim, gifts.find(({ def }) => def.effect?.[effect] !== undefined)!.lane);
    const events: GameEvent[] = [];
    while (!gifts[0]!.resolved) events.push(...sim.step(DT));
    return { sim, events, gifts };
  }

  it('sont trois, un par couloir, et leur ordre change', () => {
    const orders = new Set<string>();
    for (let seed = 1; seed <= 12; seed++) {
      const sim = play('geneva', 'geneva-1', seed);
      enter(sim);
      while (!giftsOf(sim).length) sim.step(DT);
      const gifts = giftsOf(sim);
      expect(gifts.map(({ lane }) => lane).sort()).toEqual([0, 1, 2]);
      expect(new Set(gifts.map(({ z }) => z)).size).toBe(1);
      orders.add(gifts.map(({ def }) => def.id).join());
    }
    expect(orders.size).toBeGreaterThan(2);
  });

  it('s’ouvrent quand la jauge est pleine, une seule fois', () => {
    const sim = play('geneva', 'geneva-1', 2);
    enter(sim);
    const { bonus } = sim.state;
    const events: GameEvent[] = [];
    while (sim.state.bonus) {
      steer(sim, 0);
      const step = sim.step(DT);
      if (step.some((e) => e.type === 'giftsOpened')) {
        expect(bonus!.collected).toBeGreaterThanOrEqual(bonus!.goal);
      } else if (!bonus!.open) expect(bonus!.collected).toBeLessThan(bonus!.goal);
      events.push(...step);
    }
    expect(events.filter((e) => e.type === 'giftsOpened')).toHaveLength(1);
    expect(events).toContainEqual({ type: 'bonusEnded', missing: 0 });
  });

  it('restent fermés sinon, et on sait combien il en manquait', () => {
    const { sim, events } = take('life', {}, true);
    const { goal, collected } = sim.state.bonus!;
    expect(events.some((e) => e.type === 'giftTaken')).toBe(false);
    expect(sim.state.lives).toBe(GAME_CONFIG.player.lives);
    expect(run(sim, 2)).toContainEqual({ type: 'bonusEnded', missing: goal - collected });
  });

  it('on n’en prend qu’un', () => {
    const { sim, events, gifts } = take('life');
    expect(gifts).toHaveLength(3);
    // Même en se jetant sur celui d'à côté.
    const beside = gifts.find((gift) => gift.lane !== sim.state.lane)!;
    beside.resolved = false;
    goToLane(sim, beside.lane);
    events.push(...run(sim, 2));
    expect(beside.resolved).toBe(true);
    expect(events.filter((e) => e.type === 'giftTaken')).toHaveLength(1);
  });

  it('le cœur s’ajoute même à un joueur en pleine forme, mais pas sans fin', () => {
    const { maxLives, lifeCap } = GAME_CONFIG.player;
    const { sim, gifts } = take('life');
    expect(sim.state.lives).toBe(maxLives + 1);
    const { state } = sim;
    state.lives = lifeCap;
    state.bonus!.gift = null;
    gifts.find((o) => o.def.effect?.life)!.resolved = false;
    expect(sim.step(DT).some((e) => e.type === 'giftTaken')).toBe(true);
    expect(state.lives).toBe(lifeCap);
  });

  it('le boost attend d’être rentré, et vient de ceux qu’on a', () => {
    const boosts: BoostId[] = ['scooter'];
    const { sim, events } = take('boost', { boosts });
    expect(sim.state.boost).toBeNull();
    expect(events.some((e) => e.type === 'boostStarted')).toBe(false);
    while (sim.state.bonus) events.push(...sim.step(DT));
    expect(sim.state.boost?.id).toBe('scooter');
    expect(events.at(-1)).toEqual({ type: 'boostStarted', boost: 'scooter' });
  });

  it('fait essayer un boost à qui n’en a pas encore', () => {
    const { sim } = take('boost');
    while (sim.state.bonus) sim.step(DT);
    expect(sim.state.boost).not.toBeNull();
  });

  it('le souvenir ne se gagne qu’une fois : ensuite, ce sont des points', () => {
    const first = take('souvenir');
    expect(first.sim.state.stats.souvenirs).toBe(1);
    expect(first.gifts.some(({ def }) => def.effect?.score)).toBe(false);
    const { sim, gifts } = take('score', { hasSouvenir: true });
    expect(gifts.some(({ def }) => def.effect?.souvenir)).toBe(false);
    expect(sim.state.stats.souvenirs).toBe(0);
    expect(sim.state.score).toBeGreaterThan(500);
  });

  it('en mode infini, le deuxième passage ne redonne pas le même souvenir', () => {
    const sim = play('geneva', undefined, 2);
    const kinds: boolean[] = [];
    for (let visit = 0; visit < 2; visit++) {
      enter(sim);
      gather(sim);
      const souvenir = giftsOf(sim).find(({ def }) => def.effect?.souvenir);
      kinds.push(!!souvenir);
      if (souvenir) goToLane(sim, souvenir.lane);
      while (sim.state.bonus) sim.step(DT);
    }
    expect(kinds).toEqual([true, false]);
    expect(sim.state.stats).toMatchObject({ passages: 2, souvenirs: 1 });
  });

  it('laisse un souvenir, même si le trajet finit mal', () => {
    const run: RunSummary = {
      cityId: 'geneva',
      score: 10,
      distance: 10,
      time: 10,
      answered: 0,
      missed: 0,
      collisions: 3,
      grannies: 0,
      screenTime: 0,
      passage: true,
      souvenir: true,
    };
    const once = recordLevel(emptyProgress(), 'geneva-1', run, []);
    expect(once).toMatchObject({ passages: ['geneva'], souvenirs: ['geneva'] });
    expect(recordRun(once, run).progress).toMatchObject({
      passages: ['geneva'],
      souvenirs: ['geneva'],
    });
    const nothing = { ...run, passage: false, souvenir: false };
    expect(recordRun(emptyProgress(), nothing).progress).toMatchObject({
      passages: [],
      souvenirs: [],
    });
  });
});

describe('le grand final', () => {
  it('change la foule sur la fin du trajet, et s’annonce une fois', () => {
    for (const city of withPassage) {
      const level = city.levels.find((l) => l.finale)!;
      const { from, patterns } = level.finale!;
      const crowd = new Set(patterns.flatMap((p) => p.spawns.map((s) => s.obstacle)));
      const usual = new Set(city.patterns.flatMap((p) => p.spawns.map((s) => s.obstacle)));
      const sim = play(city.id, level.id, 2);
      const events: GameEvent[] = [];
      const seen = new Map<number, ObstacleInstance>();
      while (!sim.state.arrived) {
        events.push(...sim.step(DT));
        for (const o of sim.state.obstacles) seen.set(o.uid, o);
      }
      expect(events.filter((e) => e.type === 'finaleStarted')).toHaveLength(1);
      const all = [...seen.values()].filter((o) => o.def.kind === 'hazard');
      const extras = all.filter((o) => crowd.has(o.def.id) && !usual.has(o.def.id));
      expect(extras.length, level.id).toBeGreaterThan(4);
      for (const o of extras) expect(o.uid).toBeGreaterThan(0);
      expect(from).toBeGreaterThan(PASSAGES.along[1]!);
    }
  });
});
