import { describe, expect, it } from 'vitest';
import { GAME_CONFIG } from '@/config/gameConfig';
import { parseContent, RAW_CONTENT } from '@/content/loadContent';
import type { ObstacleDef } from '@/content/schemas';
import { formsWall } from '@/core/Director';
import { sightingOf } from '@/core/motion';
import { BOOSTS } from '@/core/progress';
import { Simulation } from '@/core/Simulation';
import type { GameEvent } from '@/core/types';
import { content, DT, QUIET, run } from './helpers';

const moon = content.cities.get('moon')!;
const gravity = moon.gravity!;
const crater = content.obstacles.get('crevasse')!;

const onTheMoon = (seed = 1): Simulation => new Simulation(content, 'moon', seed, QUIET);
const hits = (events: GameEvent[]): number => events.filter((e) => e.type === 'collision').length;

describe('la pesanteur', () => {
  it('un saut y dure plus longtemps, et monte plus haut', () => {
    const [here, there] = ['geneva', 'moon'].map((city) => {
      const sim = new Simulation(content, city, 1, QUIET);
      sim.handleGesture('tap');
      return sim.state;
    });
    expect(here!.jumpRemaining).toBe(GAME_CONFIG.player.jumpSeconds);
    expect(there!.jumpRemaining).toBe(gravity.jumpSeconds);
    expect(there!.leap.height).toBeGreaterThan(here!.leap.height);
  });

  it('en l’air, on change encore de couloir, mais on ne se baisse pas', () => {
    const sim = onTheMoon();
    sim.handleGesture('tap');
    run(sim, 0.8);
    sim.handleGesture('swipeLeft');
    sim.handleGesture('swipeDown');
    expect(sim.state.lane).toBe(GAME_CONFIG.startLane - 1);
    expect(sim.state.duckRemaining).toBe(0);
  });
});

describe('un cratère', () => {
  /** Saute `before` unités avant le bord (jamais si indéfini), et compte les chocs. */
  const cross = (before?: number): { sim: Simulation; events: GameEvent[] } => {
    const sim = onTheMoon();
    const { z } = sim.spawnObstacle(crater.id, 0, 50);
    const events: GameEvent[] = [];
    let jumped = before === undefined;
    while (sim.state.distance < z + crater.length + 20) {
      if (!jumped && z - sim.state.distance <= before!) {
        sim.handleGesture('tap');
        jumped = true;
      }
      events.push(...sim.step(DT));
    }
    return { sim, events };
  };

  it('se saute en entier : retomber dedans compte comme y marcher', () => {
    expect(hits(cross().events)).toBe(1);
    expect(hits(cross(2).events)).toBe(0);
    const reach = gravity.jumpSeconds * onTheMoon().state.speed;
    expect(hits(cross(reach - crater.length / 2).events)).toBe(1);
  });

  it('ne fait tomber qu’une fois', () => {
    const { sim } = cross();
    expect(sim.state.lives).toBe(GAME_CONFIG.player.lives - 1);
  });

  it('s’il laisse un couloir, on peut s’y jeter par le côté', () => {
    const sim = onTheMoon();
    const { def, z } = sim.spawnObstacle('crater', 0, 12); // couloirs 0 et 1
    sim.handleGesture('swipeRight');
    const events: GameEvent[] = [];
    while (sim.state.distance < z + def.length / 2) events.push(...sim.step(DT));
    expect(hits(events)).toBe(0);
    sim.handleGesture('swipeLeft');
    expect(hits(sim.step(DT))).toBe(1);
  });

  it('un obstacle long qui ne se saute pas est refusé', () => {
    const obstacles = structuredClone(RAW_CONTENT.obstacles) as Array<Record<string, unknown>>;
    Object.assign(
      obstacles.find(({ id }) => id === 'rover')!,
      { length: 5 },
    );
    expect(() => parseContent({ ...RAW_CONTENT, obstacles })).toThrow(/un obstacle long/);
  });
});

/** Une météorite rebondit où elle veut, et les mariés suivent leur route. */
const floating = ({ moves }: ObstacleDef): boolean => moves === 'bounces' || moves === 'behind';

describe('la rue, là-haut', () => {
  it('laisse le temps de retomber avant de devoir se baisser, ou sauter encore', () => {
    for (const level of moon.levels) {
      for (let seed = 1; seed <= 5; seed++) {
        const sim = new Simulation(content, 'moon', seed, GAME_CONFIG, { god: true, level });
        let step = 0;
        while (!sim.state.arrived) {
          sim.step(DT);
          if (step++ % 20 !== 0) continue;
          const { distance, speed, obstacles } = sim.state;
          const ahead = obstacles.filter((o) => !o.resolved && o.def.kind === 'hazard');
          // Un peu de marge : la vitesse monte entre le moment où l'on pose et celui où l'on croise.
          const player = { distance, speed, airtime: gravity.jumpSeconds * 0.9 };
          expect(formsWall(ahead, player, GAME_CONFIG.lanes), `${level.id}, graine ${seed}`).toBe(
            false,
          );
        }
      }
    }
  });

  it('personne ne marche sur un trou', () => {
    for (const level of [...moon.levels, undefined]) {
      for (let seed = 1; seed <= 5; seed++) {
        const sim = new Simulation(content, 'moon', seed, GAME_CONFIG, { god: true, level });
        for (let step = 0; step < 100 / DT && !sim.state.arrived; step++) {
          sim.step(DT);
          if (step % 10 !== 0) continue;
          const { obstacles, distance } = sim.state;
          const ahead = obstacles.filter((o) => o.z > distance && o.def.kind === 'hazard');
          const pits = ahead.filter(({ def }) => def.length > 0);
          const people = ahead.filter(({ def }) => def.response === 'dodge' && !floating(def));
          for (const o of people) {
            const left = o.lane + sightingOf(o, distance).side;
            const under = pits.find(
              (pit) =>
                left + o.def.width > pit.lane + 0.2 &&
                left < pit.lane + pit.def.width - 0.2 &&
                o.z > pit.z &&
                o.z < pit.z + pit.def.length,
            );
            expect(under, `${o.def.id}, ${level?.id ?? 'infini'}, graine ${seed}`).toBeUndefined();
          }
        }
      }
    }
  });

  it('aucun boost ne flotte au-dessus d’un trou', () => {
    for (let seed = 1; seed <= 12; seed++) {
      const options = { god: true, boosts: [...BOOSTS] };
      const sim = new Simulation(content, 'moon', seed, GAME_CONFIG, options);
      for (let step = 0; step < 200 / DT; step++) {
        sim.step(DT);
        if (step % 30 !== 0) continue;
        const { obstacles } = sim.state;
        const pits = obstacles.filter(({ def }) => def.kind === 'hazard' && def.length > 0);
        for (const { lane, z, def } of obstacles.filter((o) => o.def.effect?.boost)) {
          const under = pits.find(
            (pit) =>
              lane >= pit.lane &&
              lane < pit.lane + pit.def.width &&
              z >= pit.z &&
              z <= pit.z + pit.def.length,
          );
          expect(under, `${def.id}, graine ${seed}`).toBeUndefined();
        }
      }
    }
  });

  it('aucun pattern n’est trop serré : le directeur le refuserait à chaque fois', () => {
    const patterns = [...moon.patterns, ...moon.levels.flatMap((l) => l.finale?.patterns ?? [])];
    for (const { id, spawns } of patterns) {
      const street = spawns.map(({ obstacle, lane, dz }) => ({
        def: content.obstacles.get(obstacle)!,
        lane: lane === 'random' ? 0 : lane,
        z: 90 + dz,
      }));
      for (const speed of [14, 18, 22]) {
        const player = { distance: 0, speed, airtime: gravity.jumpSeconds };
        expect(formsWall(street, player, GAME_CONFIG.lanes), id).toBe(false);
      }
    }
  });
});
