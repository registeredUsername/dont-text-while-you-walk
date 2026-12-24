import { describe, expect, it } from 'vitest';
import { GAME_CONFIG } from '@/config/gameConfig';
import type { GameContent } from '@/content/loadContent';
import type { ObstacleDef } from '@/content/schemas';
import { isCrossing, PULL_OVER_ROOM, sightingOf } from '@/core/motion';
import { Simulation } from '@/core/Simulation';
import type { GameEvent, ObstacleInstance } from '@/core/types';
import { content, DT, QUIET, raisePhone, run } from './helpers';

/** Un obstacle d'essai, qui ne dépend d'aucune ville. */
const probe = (change: Partial<ObstacleDef>): ObstacleDef => ({
  ...content.obstacles.get('pedestrian')!,
  id: 'probe',
  speed: 0,
  ...change,
});

function street(def: ObstacleDef): Simulation {
  const obstacles = new Map([...content.obstacles, [def.id, def]]);
  return new Simulation({ ...content, obstacles }, 'geneva', 5, QUIET);
}

const typesOf = (events: GameEvent[]): string[] => events.map(({ type }) => type);

/** Avance jusqu'à ce que l'obstacle soit à `ahead` unités ou moins. */
function walkTo(sim: Simulation, obstacle: ObstacleInstance, ahead: number): GameEvent[] {
  const events: GameEvent[] = [];
  while (obstacle.z - sim.state.distance > ahead) events.push(...sim.step(DT));
  return events;
}

describe('la foule qui traverse', () => {
  const walker = probe({ moves: 'crosses' });

  it('croise le joueur dans son couloir, d’où qu’elle vienne', () => {
    for (const lane of [0, 1, 2]) {
      for (const from of [-1, 1] as const) {
        const obstacle = { uid: 1, def: walker, lane, z: 100, resolved: false, from };
        expect(sightingOf(obstacle, 100).side).toBeCloseTo(0);
        // Elle vient d'un bord et repart vers l'autre.
        expect(Math.sign(sightingOf(obstacle, 88).side)).toBe(from);
        expect(Math.sign(sightingOf(obstacle, 112).side)).toBe(-from);
        // Et ne sort jamais du trottoir.
        for (let d = 20; d < 140; d += 5) {
          const x = lane + sightingOf(obstacle, d).side;
          expect(x).toBeGreaterThanOrEqual(-1.2);
          expect(x).toBeLessThanOrEqual(2.2);
        }
      }
    }
  });

  it('attend au bord avant de se lancer', () => {
    const sim = street(walker);
    const obstacle = sim.spawnObstacle('probe', 1, 69);
    expect(isCrossing(obstacle, sim.state.distance)).toBe(false);
    walkTo(sim, obstacle, 12);
    expect(isCrossing(obstacle, sim.state.distance)).toBe(true);
  });

  it('bouscule qui reste dans son couloir d’arrivée, et pas les autres', () => {
    for (const [lane, hits] of [
      [1, 1],
      [0, 0],
    ] as const) {
      const sim = street(walker);
      sim.spawnObstacle('probe', lane, 30);
      run(sim, 4);
      expect(sim.state.stats.collisions).toBe(hits);
    }
  });
});

describe('les ballons', () => {
  const ball = probe({ moves: 'bounces', speed: 6 });

  /** Un ballon dans le couloir du joueur, haut ou bas, et le geste fait juste avant. */
  function kick(high: boolean, gesture?: 'tap' | 'swipeDown' | 'swipeLeft'): Simulation {
    const sim = street(ball);
    const obstacle = sim.spawnObstacle('probe', 1, 40);
    obstacle.high = high;
    walkTo(sim, obstacle, 6);
    if (gesture) sim.handleGesture(gesture);
    run(sim, 1);
    return sim;
  }

  it('touchent le sol, ou passent à hauteur de tête, quand ils arrivent', () => {
    const at = (high: boolean) =>
      sightingOf({ uid: 1, def: ball, lane: 1, z: 50, resolved: false, high }, 50).lift;
    expect(at(false)).toBeCloseTo(0);
    expect(at(true)).toBeCloseTo(1);
  });

  it('un ballon bas se saute, un ballon haut se laisse passer', () => {
    expect(kick(false, 'tap').state.stats.collisions).toBe(0);
    expect(kick(true, 'swipeDown').state.stats.collisions).toBe(0);
    expect(kick(false, 'swipeDown').state.stats.collisions).toBe(1);
    expect(kick(true, 'tap').state.stats.collisions).toBe(1);
    expect(kick(true).state.stats.collisions).toBe(1);
  });

  it('se contournent aussi, et la réception fait gagner des points', () => {
    expect(kick(true, 'swipeLeft').state.stats.collisions).toBe(0);
    expect(kick(false, 'tap').state.stats.nearMisses).toBe(1);
  });
});

describe('ce qui arrive de derrière', () => {
  const taxi = probe({ moves: 'behind', speed: 14 });

  it('klaxonne une fois, avant de rattraper le joueur', () => {
    const sim = street(taxi);
    const obstacle = sim.spawnObstacle('probe', 0, 60);
    const before = walkTo(sim, obstacle, GAME_CONFIG.honkDistance + 1);
    expect(typesOf(before)).not.toContain('honk');
    expect(sightingOf(obstacle, sim.state.distance).ahead).toBeLessThan(-10);
    const after = run(sim, 4);
    expect(typesOf(after).filter((type) => type === 'honk')).toHaveLength(1);
    expect(sim.state.stats.collisions).toBe(0);
  });

  it('laisse le temps de changer de couloir', () => {
    for (const { curve } of content.cities.values()) {
      expect(GAME_CONFIG.honkDistance / curve.speedMax).toBeGreaterThan(1.2);
    }
  });

  it('percute qui reste devant', () => {
    const sim = street(taxi);
    sim.spawnObstacle('probe', 1, 40);
    run(sim, 4);
    expect(sim.state.stats.collisions).toBe(1);
  });

  it('blesse aussi qui se jette dessus pendant qu’il passe, une seule fois', () => {
    const step = (ahead: number): Simulation => {
      const sim = street(taxi);
      const obstacle = sim.spawnObstacle('probe', 0, 30);
      walkTo(sim, obstacle, ahead);
      expect(sim.state.stats.collisions).toBe(0);
      sim.handleGesture('swipeLeft');
      run(sim, 3);
      return sim;
    };
    expect(step(-3).state.stats.collisions).toBe(1);
    expect(step(-14).state.stats.collisions).toBe(0); // il est loin devant
  });

  const vehicles = [...content.obstacles.values()].filter(({ moves }) => moves === 'behind');

  it.each(vehicles)('$id attend d’être devant, puis se rabat sur la chaussée', (def) => {
    for (let lane = 0; lane + def.width <= GAME_CONFIG.lanes; lane++) {
      const obstacle = { uid: 1, def, lane, z: 100, resolved: true };
      const at = (distance: number) => sightingOf(obstacle, distance);
      let distance = 100;
      while (at(distance).side === 0) distance += 0.5;
      // Il part de derrière la caméra : tant qu'elle peut le toucher, il file droit.
      expect(at(distance).ahead).toBeGreaterThanOrEqual(def.width * 7);
      while (lane + at(distance).side < GAME_CONFIG.lanes) distance += 0.5;
      expect(distance + at(distance).ahead - 100).toBeLessThan(PULL_OVER_ROOM);
    }
  });

  it('ne roule sur personne : le directeur laisse sa route libre', () => {
    const city = [...content.cities.values()].find(({ patterns }) =>
      patterns.some(({ spawns }) => spawns.some(({ obstacle }) => obstacle === vehicles[0]!.id)),
    )!;
    let overtaken = 0;
    for (const level of city.levels) {
      for (let seed = 1; seed <= 6; seed++) {
        const sim = new Simulation(content, city.id, seed, GAME_CONFIG, { level, god: true });
        while (!sim.state.arrived) {
          for (const event of sim.step(DT)) if (event.type === 'honk') overtaken += 1;
          const { obstacles, distance } = sim.state;
          for (const vehicle of obstacles) {
            if (vehicle.def.moves !== 'behind' || vehicle.z > distance) continue;
            const { side, ahead } = sightingOf(vehicle, distance);
            const left = vehicle.lane + side;
            for (const { def, lane, z } of obstacles) {
              if (def.moves === 'behind' || def.kind === 'pickup' || z < distance) continue;
              const under = Math.abs(z - distance - ahead) < 1;
              const beside = left >= lane + def.width || left + vehicle.def.width <= lane;
              expect(under && !beside, `${vehicle.def.id} sur ${def.id}`).toBe(false);
            }
          }
        }
      }
    }
    expect(overtaken).toBeGreaterThan(60);
  });
});

describe('l’écran sali', () => {
  const tarp = probe({ response: 'duck', width: 3, splash: 'water' });

  /** Un message attend, et l'écran vient d'être mouillé. */
  function soaked(notification = 'mom-dinner'): Simulation {
    const sim = street(tarp);
    sim.spawnObstacle('probe', 0, 6);
    sim.handleGesture('swipeDown');
    expect(typesOf(run(sim, 1))).toContain('smeared');
    sim.spawnNotification(notification);
    raisePhone(sim);
    return sim;
  }

  it('ne répond plus tant qu’il n’est pas essuyé', () => {
    const sim = soaked();
    sim.handleGesture('tap');
    expect(typesOf(sim.step(0))).toEqual(['smearTouched']);
    expect(sim.state.smear).toBe('water');

    sim.handleGesture('swipeLeft');
    expect(sim.step(0)).toEqual([{ type: 'wiped', kind: 'water', gesture: 'swipeLeft' }]);
    expect(sim.state.smear).toBeNull();
    expect(sim.state.notifications).toHaveLength(1); // essuyer n'est pas répondre

    sim.handleGesture(sim.state.notifications[0]!.def.expected as 'tap');
    expect(sim.state.stats.notificationsAnswered).toBe(1);
  });

  it('bloque aussi le pavé, mais pas le retour à la rue', () => {
    const code = [...content.notifications.values()].find((n) => n.expected === 'code')!;
    const sim = soaked(code.id);
    const entry = sim.state.notifications[0]!.code!;
    sim.pressKey(entry.digits[0]!);
    expect(entry.typed).toBe(0);
    sim.handleGesture('swipeDown');
    run(sim, 0.3);
    expect(sim.state.phone.position).toBe('down');
    expect(sim.state.smear).toBe('water');
  });

  it('un pas de côté ne suffit pas à rester au sec, deux si', () => {
    const thrower = probe({ splash: 'color' });
    const pass = (gesture?: 'swipeRight') => {
      const sim = street(thrower);
      sim.spawnObstacle('probe', 0, 30);
      if (gesture) sim.handleGesture(gesture);
      run(sim, 3);
      return sim.state.smear;
    };
    expect(pass()).toBe('color');
    expect(pass('swipeRight')).toBeNull();
  });

  it('sous la mousson, la pluie s’en charge, et seulement quand il pleut', () => {
    const geneva = content.cities.get('geneva')!;
    const city = { ...geneva, monsoon: { every: [5, 8] as [number, number] } };
    const wet: GameContent = { ...content, cities: new Map([['geneva', city]]) };
    const gusts = (light: 'rain' | 'day'): number => {
      const level = { ...city.levels[0]!, length: 5000, light };
      const sim = new Simulation(wet, 'geneva', 3, QUIET, { level });
      return typesOf(run(sim, 60)).filter((type) => type === 'smeared').length;
    };
    expect(gusts('day')).toBe(0);
    expect(gusts('rain')).toBeGreaterThanOrEqual(7);
    expect(gusts('rain')).toBeLessThanOrEqual(12);
  });
});
