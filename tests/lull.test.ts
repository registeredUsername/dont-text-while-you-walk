import { describe, expect, it } from 'vitest';
import { GAME_CONFIG } from '@/config/gameConfig';
import type { LevelDef } from '@/content/schemas';
import { Simulation } from '@/core/Simulation';
import type { GameEvent } from '@/core/types';
import { content, DT, QUIET, raisePhone, run } from './helpers';

const { lull, passages, phone } = GAME_CONFIG;
const SEEDS = [1, 2, 3, 5, 8, 13];
/** La vitesse monte encore un peu pendant ce temps : on arrive au bout un rien plus tôt. */
const ENOUGH = lull.seconds * 0.9;

const trips = [...content.cities.values()].flatMap((city) =>
  city.levels.map((level): [string, string, LevelDef] => [level.id, city.id, level]),
);

/** Ce qu'il se passe dans la rue pendant qu'on recopie un code. */
interface Visit {
  at: number;
  /** Secondes sans croiser personne. */
  calm: number;
  /** Autres messages reçus en même temps. */
  messages: string[];
}

/** Un trajet entier, sans toucher à rien, et ce que chaque code y a trouvé. */
function trip(cityId: string, level: LevelDef, seed: number): { sim: Simulation; codes: Visit[] } {
  const sim = new Simulation(content, cityId, seed, GAME_CONFIG, { god: true, level });
  const codes: Visit[] = [];
  const met = new Set<number>();
  let current: Visit | undefined;
  while (!sim.state.arrived) {
    for (const event of sim.step(DT)) {
      if (event.type !== 'notificationArrived') continue;
      const { id, expected } = event.notification.def;
      if (expected === 'code') {
        current = { at: sim.state.distance, calm: 0, messages: [] };
        codes.push(current);
      } else if (current && current.calm < ENOUGH) current.messages.push(id);
    }
    const crossed = sim.state.obstacles.filter(({ uid, resolved }) => resolved && !met.has(uid));
    for (const { uid, def } of crossed) {
      met.add(uid);
      if (def.response !== 'collect') current = undefined;
    }
    if (current) current.calm += DT;
    if (current && current.calm > lull.seconds) current = undefined;
  }
  return { sim, codes };
}

describe('l’accalmie', () => {
  it.each(trips)('%s : il y a toujours un code, et le temps de le recopier', (_, city, level) => {
    for (const seed of SEEDS) {
      const { codes } = trip(city, level, seed);
      expect(codes.length).toBeGreaterThan(0);
      for (const { calm, messages } of codes) {
        expect(calm).toBeGreaterThan(ENOUGH);
        expect(messages).toEqual([]);
      }
    }
  });

  it('ne tombe ni sur le grand final, ni sur l’arrivée', () => {
    for (const [, city, level] of trips) {
      const end = level.finale ? level.finale.from * level.length : level.length;
      for (const { at } of trip(city, level, 21).codes) expect(at).toBeLessThan(end);
    }
  });

  it('ni sur un passage secret', () => {
    const [before] = passages.clear.usual;
    for (const seed of SEEDS) {
      const [, city, level] = trips[seed % trips.length]!;
      const sim = new Simulation(content, city, seed, GAME_CONFIG, { god: true, level });
      const doors = new Map<number, number>();
      const codes: number[] = [];
      while (!sim.state.arrived) {
        const events = sim.step(DT);
        for (const { uid, def, z } of sim.state.obstacles) {
          if (def.response === 'enter' && !doors.has(uid)) doors.set(uid, z);
        }
        if (events.some((e) => e.type === 'notificationArrived' && e.notification.code)) {
          codes.push(sim.state.distance);
        }
      }
      for (const door of doors.values()) {
        for (const at of codes) expect(at > door || at < door - (before ?? 0)).toBe(true);
      }
    }
  });

  it('en mode infini aussi, ils continuent d’arriver', () => {
    const sim = new Simulation(content, 'tokyo', 4, GAME_CONFIG, { god: true });
    const codes = run(sim, 300).filter(
      (e) => e.type === 'notificationArrived' && e.notification.code,
    );
    expect(codes.length).toBeGreaterThan(4);
  });
});

describe('un code', () => {
  const calmed = (events: GameEvent[]): boolean => events.some(({ type }) => type === 'calmed');

  it('bien recopié, remet la jauge de stress à zéro', () => {
    const sim = new Simulation(content, 'geneva', 1, QUIET);
    raisePhone(sim);
    const { code } = sim.spawnNotification('login-code')!;
    sim.state.stress = 7;
    for (const digit of code!.digits.slice(0, -1)) sim.pressKey(digit);
    expect(calmed(sim.step(DT))).toBe(false);
    expect(sim.state.stress).toBe(7);
    sim.pressKey(code!.digits.at(-1)!);
    expect(sim.state.stress).toBe(0);
    expect(calmed(sim.step(DT))).toBe(true);
  });

  it('refusé d’un geste, coûte autant que si on l’ignore', () => {
    const { stressOnWrong, stressOnExpire } = content.notifications.get('bank-code')!;
    expect(stressOnWrong).toBe(stressOnExpire);
  });

  it('garde son temps quand la ville accélère', () => {
    const sim = new Simulation(content, 'cairo', 3, GAME_CONFIG, { god: true, startDifficulty: 1 });
    const codes = run(sim, 120).flatMap((e) =>
      e.type === 'notificationArrived' && e.notification.code ? [e.notification] : [],
    );
    expect(codes.length).toBeGreaterThan(0);
    for (const { ttl, def } of codes) {
      expect(ttl).toBe(def.ttl);
      expect(ttl).toBeGreaterThan(lull.seconds);
    }
  });

  it('arrive même quand la pile est pleine : c’est là qu’on en a besoin', () => {
    const sim = new Simulation(content, 'geneva', 1, QUIET);
    for (let i = 0; i < phone.maxStack; i++) sim.spawnNotification('spam-prize');
    sim.state.stress = 6;
    const code = sim.spawnNotification('login-code');
    expect(code).not.toBeNull();
    expect(sim.state.stress).toBe(6);
    raisePhone(sim);
    for (const digit of code!.code!.digits) sim.pressKey(digit);
    expect(sim.state.stress).toBe(0);
  });

  it('passe devant les autres messages, sauf si on est en train d’y répondre', () => {
    const order = (reading: boolean): string[] => {
      const sim = new Simulation(content, 'geneva', 1, QUIET);
      if (reading) raisePhone(sim);
      sim.spawnNotification('mom-dinner');
      sim.spawnNotification('weather');
      sim.spawnNotification('login-code');
      return sim.state.notifications.map(({ def }) => def.id);
    };
    expect(order(false)).toEqual(['login-code', 'mom-dinner', 'weather']);
    expect(order(true)).toEqual(['mom-dinner', 'login-code', 'weather']);
    expect(phone.maxStack).toBeGreaterThan(2);
  });
});
