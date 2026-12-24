import { describe, expect, it } from 'vitest';
import { GAME_CONFIG } from '@/config/gameConfig';
import {
  accessOf,
  countStars,
  emptyProgress,
  fullAccess,
  levelAfter,
  newlyOpen,
  nextLevel,
  recordLevel,
  recordRun,
  starsFor,
  type Progress,
  type RunSummary,
  type Star,
} from '@/core/progress';
import { Simulation } from '@/core/Simulation';
import type { GameStats } from '@/core/types';
import { ARRIVALS } from '@/render/assetManifest';
import { AVERAGE, Bot, GOOD } from './bot';
import { content, DT, QUIET, run } from './helpers';

const FIRST = content.levels.get('geneva-1')!;
const [GENEVA, NEW_YORK] = content.cityOrder as [string, string];
const levelsOf = (cityId: string): string[] => content.cities.get(cityId)!.levels.map((l) => l.id);

const STATS: GameStats = {
  notificationsAnswered: 20,
  notificationsWrong: 0,
  notificationsMissed: 0,
  collisions: 0,
  collisionsByObstacle: {},
  nearMisses: 0,
  pickups: 0,
  screenTime: 10,
  passages: 0,
};
const RUN: RunSummary = {
  cityId: GENEVA,
  score: 500,
  distance: 900,
  time: 70,
  answered: 20,
  missed: 0,
  collisions: 0,
  grannies: 0,
  screenTime: 10,
  passage: false,
};

/** Une progression où ces niveaux sont terminés, avec ces étoiles. */
const finished = (ids: string[], stars: Star[] = ['arrival']): Progress =>
  ids.reduce((progress, id) => recordLevel(progress, id, RUN, stars), emptyProgress());

describe('un trajet', () => {
  it('se termine à l’arrivée, puis le joueur s’arrête et plus rien ne le touche', () => {
    const sim = new Simulation(content, GENEVA, 1, QUIET, { level: FIRST });
    sim.spawnNotification('boss-call');
    const events = run(sim, 200);
    const { state } = sim;
    expect(events.filter((e) => e.type === 'arrived')).toHaveLength(1);
    expect(state.arrived).toBe(true);
    expect(state.over).toBe(false);
    expect(state.trip?.progress).toBe(1);
    expect(state.speed).toBe(0);
    expect(state.distance - FIRST.length).toBeLessThan(20);
    const { lane } = state;
    sim.handleGesture('swipeLeft');
    sim.pause();
    expect(state.lane).toBe(lane);
    expect(state.paused).toBe(false);
  });

  it('laisse la voie libre avant l’arrivée', () => {
    for (let seed = 1; seed <= 6; seed++) {
      const level = content.levels.get('new-york-3')!;
      const sim = new Simulation(content, NEW_YORK, seed, GAME_CONFIG, { level, god: true });
      let farthest = 0;
      while (!sim.state.arrived) {
        sim.step(DT);
        for (const o of sim.state.obstacles) farthest = Math.max(farthest, o.z);
      }
      expect(farthest).toBeLessThanOrEqual(level.length - GAME_CONFIG.arrival.clearDistance);
    }
  });

  it('commence après le tutoriel, sans rien perdre de sa longueur', () => {
    const sim = new Simulation(content, GENEVA, 1, QUIET, { level: FIRST, tutorial: true });
    run(sim, 3);
    sim.skipTutorial();
    const { trip, runStart } = sim.state;
    expect(runStart.distance).toBeGreaterThan(0);
    expect(trip?.end).toBeCloseTo(runStart.distance + FIRST.length);
  });

  it('devient plus difficile avec le chemin, pas avec le temps', () => {
    const sim = new Simulation(content, GENEVA, 1, QUIET, { level: FIRST });
    const start = sim.state.difficulty;
    run(sim, 30);
    const { trip, difficulty } = sim.state;
    expect(difficulty).toBeGreaterThan(start);
    expect(trip!.progress).toBeCloseTo(sim.state.distance / FIRST.length, 5);
  });
});

describe('les étoiles', () => {
  it('récompensent l’arrivée, le téléphone et la rue, chacun de son côté', () => {
    expect(starsFor(FIRST, true, STATS)).toEqual(['arrival', 'phone', 'street']);
    expect(starsFor(FIRST, true, { ...STATS, collisions: 1 })).toEqual(['arrival', 'phone']);
    expect(starsFor(FIRST, true, { ...STATS, notificationsMissed: 20 })).toEqual([
      'arrival',
      'street',
    ]);
  });

  it('tomber en route n’en donne aucune', () => {
    expect(starsFor(FIRST, false, STATS)).toEqual([]);
  });

  it('se gagnent en plusieurs fois, et ne se perdent pas', () => {
    let progress = finished([FIRST.id], ['arrival', 'street']);
    progress = recordLevel(progress, FIRST.id, { ...RUN, score: 300 }, ['arrival', 'phone']);
    expect(progress.levels[FIRST.id]).toEqual({ stars: ['arrival', 'phone', 'street'], best: 500 });
    expect(countStars(progress)).toBe(3);
    expect(progress.totals.runs).toBe(2);
  });
});

describe('ce qui s’ouvre', () => {
  it('au début, seul le premier niveau de la première ville', () => {
    const access = accessOf(content, emptyProgress());
    expect([...access.levels]).toEqual([FIRST.id]);
    expect([...access.cities]).toEqual([GENEVA]);
    expect(access.endless.size).toBe(0);
  });

  it('finir une ville ouvre son mode infini et la ville suivante', () => {
    const almost = finished(levelsOf(GENEVA).slice(0, -1));
    const before = accessOf(content, almost);
    expect(before.cities.has(NEW_YORK)).toBe(false);
    const after = accessOf(
      content,
      recordLevel(almost, levelsOf(GENEVA).at(-1)!, RUN, ['arrival']),
    );
    expect(newlyOpen(before, after)).toMatchObject({ cities: [NEW_YORK], endless: [GENEVA] });
    expect(after.levels.has(levelsOf(NEW_YORK)[0]!)).toBe(true);
    expect(after.levels.has(levelsOf(NEW_YORK)[1]!)).toBe(false);
  });

  it('une ville déjà jouée avant les niveaux reste ouverte', () => {
    const { progress } = recordRun(emptyProgress(), { ...RUN, cityId: NEW_YORK });
    const access = accessOf(content, progress);
    expect(access.endless.has(NEW_YORK)).toBe(true);
    expect(access.levels.has(levelsOf(NEW_YORK)[0]!)).toBe(true);
    expect(access.endless.has(GENEVA)).toBe(false);
  });

  it('propose le premier niveau à finir, puis le premier à compléter, puis rien', () => {
    const next = (progress: Progress): string | undefined =>
      nextLevel(content, progress, accessOf(content, progress))?.level.id;
    const all = [...fullAccess(content).levels];
    expect(next(emptyProgress())).toBe(FIRST.id);
    expect(next(finished([FIRST.id]))).toBe(all[1]);
    expect(next(finished(all))).toBe(FIRST.id);
    expect(next(finished(all, ['arrival', 'phone', 'street']))).toBeUndefined();
  });

  it('enchaîne d’une ville à l’autre, seulement si la suite est ouverte', () => {
    const last = levelsOf(GENEVA).at(-1)!;
    expect(levelAfter(content, last, accessOf(content, emptyProgress()))).toBeUndefined();
    const open = accessOf(content, finished(levelsOf(GENEVA)));
    expect(levelAfter(content, last, open)?.level.id).toBe(levelsOf(NEW_YORK)[0]);
  });
});

describe('les niveaux livrés', () => {
  it.each([...content.levels.values()])('$id a une arrivée dessinée', (level) => {
    expect(ARRIVALS).toHaveProperty([`arrival.${level.arrival}`]);
  });

  /** Des joueurs automatiques : un niveau qui bloque la suite du jeu doit rester à leur portée. */
  it.each(content.cityOrder.flatMap((cityId) => levelsOf(cityId).map((id) => ({ cityId, id }))))(
    '$id se termine',
    ({ cityId, id }) => {
      const level = content.levels.get(id)!;
      const SEEDS = 10;
      const arrivals = [GOOD, AVERAGE].map((skill) => {
        let arrived = 0;
        for (let seed = 1; seed <= SEEDS; seed++) {
          const sim = new Simulation(content, cityId, seed, GAME_CONFIG, { level });
          new Bot(sim, skill, seed).play(300);
          if (sim.state.arrived) arrived += 1;
        }
        return arrived / SEEDS;
      });
      expect(arrivals[0], 'un bon joueur').toBeGreaterThanOrEqual(0.8);
      expect(arrivals[1], 'un joueur moyen').toBeGreaterThanOrEqual(0.4);
    },
    30_000,
  );
});
