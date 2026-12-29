import { describe, expect, it } from 'vitest';
import { GAME_CONFIG } from '@/config/gameConfig';
import type { BoostId } from '@/content/schemas';
import { accessOf, BOOSTS, emptyProgress, recordLevel, type Star } from '@/core/progress';
import { formsWall } from '@/core/Director';
import { Simulation } from '@/core/Simulation';
import type { SimulationOptions } from '@/core/types';
import { content, QUIET, raisePhone, run } from './helpers';

const start = (options: SimulationOptions = {}): Simulation =>
  new Simulation(content, 'geneva', 1, QUIET, options);

/** Ramasse ce boost tout de suite. */
function boosted(id: BoostId): Simulation {
  const sim = start();
  sim.spawnObstacle(id, 1, 0.1);
  const events = run(sim, 0.05);
  expect(events).toContainEqual({ type: 'boostStarted', boost: id });
  return sim;
}

describe('les boosts', () => {
  it('ont chacun un objet à ramasser', () => {
    for (const id of BOOSTS) expect(content.obstacles.get(id)?.effect?.boost).toBe(id);
  });

  it('s’arrêtent tout seuls', () => {
    for (const id of BOOSTS) {
      const sim = boosted(id);
      const { seconds } = GAME_CONFIG.boosts[id];
      run(sim, seconds - 0.3);
      expect(sim.state.boost?.id).toBe(id);
      const events = run(sim, 0.4);
      expect(sim.state.boost).toBeNull();
      expect(events).toContainEqual({ type: 'boostEnded', boost: id });
    }
  });

  it('se remplacent : un seul à la fois', () => {
    const sim = boosted('airplane');
    sim.spawnObstacle('scooter', 1, 0.1);
    const events = run(sim, 0.05);
    expect(events).toContainEqual({ type: 'boostEnded', boost: 'airplane' });
    expect(sim.state.boost?.id).toBe('scooter');
  });
});

describe('le mode avion', () => {
  it('coupe les messages, et ceux qui attendent n’expirent plus', () => {
    const sim = new Simulation(content, 'geneva', 1, GAME_CONFIG, { god: true });
    sim.spawnObstacle('airplane', 1, 0.1);
    run(sim, 0.05);
    sim.spawnNotification('spam-prize');
    const events = run(sim, GAME_CONFIG.boosts.airplane.seconds - 0.2);
    expect(events.some((e) => e.type === 'notificationArrived')).toBe(true); // celui du test
    expect(sim.state.notifications).toHaveLength(1);
    expect(events.filter((e) => e.type === 'notificationArrived')).toHaveLength(1);
    expect(events.some((e) => e.type === 'notificationExpired')).toBe(false);
  });

  it('laisse répondre, et fait baisser le stress', () => {
    const sim = boosted('airplane');
    sim.state.stress = 4;
    sim.spawnNotification('spam-prize');
    raisePhone(sim);
    sim.handleGesture('swipeLeft');
    run(sim, 2);
    expect(sim.state.stats.notificationsAnswered).toBe(1);
    expect(sim.state.stress).toBeLessThan(3.2);
  });
});

describe('le double expresso', () => {
  it('ralentit la rue, pas la main', () => {
    const slow = boosted('espresso');
    const normal = start();
    const from = [slow.state.distance, normal.state.distance] as const;
    run(slow, 2);
    run(normal, 2);
    const ratio = (slow.state.distance - from[0]) / (normal.state.distance - from[1]);
    expect(ratio).toBeCloseTo(GAME_CONFIG.boosts.espresso.pace, 1);
    slow.handleGesture('swipeUp');
    run(slow, GAME_CONFIG.phone.transitionSeconds + 0.02);
    expect(slow.state.phone.position).toBe('up');
  });

  it('laisse deux fois plus de temps pour répondre', () => {
    const sim = boosted('espresso');
    const message = sim.spawnNotification('spam-prize')!;
    run(sim, 2);
    expect(message.ttl - message.remaining).toBeCloseTo(2 * GAME_CONFIG.boosts.espresso.pace, 1);
  });
});

describe('la trottinette', () => {
  it('balaie les obstacles sans rien perdre ni gagner', () => {
    const sim = boosted('scooter');
    sim.spawnObstacle('trash-bin', 1, 5);
    sim.spawnObstacle('glass-pane', 0, 30);
    const events = run(sim, 3);
    expect(events.filter((e) => e.type === 'swept')).toHaveLength(2);
    expect(events.some((e) => e.type === 'collision')).toBe(false);
    expect(sim.state.lives).toBe(GAME_CONFIG.player.lives);
    expect(sim.state.stats.collisions).toBe(0);
  });

  it('ne laisse pas derrière elle une rue infranchissable', () => {
    // Les obstacles sont prévus à l'allure de la marche : c'est à cette allure qu'on les croisera.
    for (let seed = 1; seed <= 12; seed++) {
      const sim = new Simulation(content, 'new-york', seed, GAME_CONFIG, {
        god: true,
        startDifficulty: 0.8,
      });
      for (let k = 0; k < 6; k++) {
        run(sim, 4);
        sim.spawnObstacle('scooter', sim.state.lane, 0.1);
        run(sim, GAME_CONFIG.boosts.scooter.seconds + 0.1);
        const { obstacles, distance, speed } = sim.state;
        const ahead = obstacles.filter((o) => !o.resolved);
        expect(formsWall(ahead, { distance, speed }, GAME_CONFIG.lanes), `graine ${seed}`).toBe(
          false,
        );
      }
    }
  });

  it('va plus vite, et laisse un instant de répit en descendant', () => {
    const sim = boosted('scooter');
    const { speed } = start().state;
    expect(sim.state.speed / speed).toBeCloseTo(GAME_CONFIG.boosts.scooter.speed, 1);
    run(sim, GAME_CONFIG.boosts.scooter.seconds);
    expect(sim.state.boost).toBeNull();
    sim.spawnObstacle('trash-bin', 1, 1);
    const events = run(sim, 0.3);
    expect(events.some((e) => e.type === 'collision')).toBe(false);
  });
});

describe('les boosts dans la rue', () => {
  const found = (boosts: BoostId[] | undefined, seed: number): string[] => {
    const sim = new Simulation(content, 'geneva', seed, GAME_CONFIG, { god: true, boosts });
    const seen = new Map<number, string>();
    for (let t = 0; t < 180; t++) {
      run(sim, 1);
      for (const o of sim.state.obstacles) if (o.def.effect?.boost) seen.set(o.uid, o.def.id);
    }
    return [...seen.values()];
  };

  it('n’apparaissent qu’une fois débloqués', () => {
    expect(found(undefined, 1)).toEqual([]);
    expect(new Set(found(['airplane'], 1))).toEqual(new Set(['airplane']));
  });

  it('reviennent régulièrement, sans se répéter', () => {
    for (const seed of [1, 2, 3]) {
      const ids = found([...BOOSTS], seed);
      expect(ids.length).toBeGreaterThanOrEqual(3);
      expect(ids.length).toBeLessThanOrEqual(8);
      ids.slice(1).forEach((id, i) => expect(id).not.toBe(ids[i]));
    }
  });

  it('se débloquent au nombre d’étoiles', () => {
    const all: Star[] = ['arrival', 'phone', 'street'];
    const run = { cityId: 'geneva', score: 1, distance: 1, time: 1, answered: 1, missed: 0 };
    const rest = { collisions: 0, grannies: 0, screenTime: 0, passage: false, souvenir: false };
    const summary = { ...run, ...rest };
    let progress = emptyProgress();
    const counts = [accessOf(content, progress).boosts.size];
    for (const id of ['geneva-1', 'geneva-2', 'geneva-3']) {
      progress = recordLevel(progress, id, summary, all);
      counts.push(accessOf(content, progress).boosts.size);
    }
    expect(counts).toEqual([0, 1, 2, 3]);
  });
});
