import { describe, expect, it } from 'vitest';
import { GAME_CONFIG } from '@/config/gameConfig';
import { Rng } from '@/core/rng';
import { Simulation } from '@/core/Simulation';
import type { GameEvent, Gesture } from '@/core/types';
import { content, DT, run } from './helpers';

const { lanes, player, tutorial: timing } = GAME_CONFIG;
const GESTURES: Gesture[] = ['swipeLeft', 'swipeRight', 'swipeUp', 'swipeDown', 'tap', 'longPress'];

const start = (city = 'geneva', seed = 1): Simulation =>
  new Simulation(content, city, seed, GAME_CONFIG, { tutorial: true });

/** Un élève appliqué : il fait le geste montré, `reaction` secondes après l'avoir vu. */
function learn(sim: Simulation, reaction: number) {
  const events: GameEvent[] = [];
  const gestures: Gesture[] = [];
  let seconds = 0;
  let seen = 0;
  while (sim.state.tutorial && seconds < 90) {
    seconds += DT;
    events.push(...sim.step(DT));
    const { tutorial, lane } = sim.state;
    seen = tutorial?.prompt ? seen + DT : 0;
    if (!tutorial?.prompt || seen < reaction) continue;
    // Au bord du trottoir, on n'esquive que d'un côté.
    const edge = lane === 0 ? 'swipeLeft' : lane === lanes - 1 ? 'swipeRight' : null;
    const { goal, gestures: accepted } = tutorial.step;
    const gesture = accepted.find((g) => goal !== 'avoid' || g !== edge)!;
    gestures.push(gesture);
    sim.handleGesture(gesture);
    seen = 0;
  }
  return { events, gestures, seconds };
}

describe('tutoriel', () => {
  it.each(['geneva', 'new-york'])('apprend un geste à la fois, en 30 s environ (%s)', (city) => {
    const sim = start(city);
    const { events, gestures, seconds } = learn(sim, 0.8);
    const done = events.flatMap((e) => (e.type === 'tutorialStepDone' ? [e.step.id] : []));
    expect(done).toEqual(content.tutorial.map((step) => step.id));
    // Un seul geste par étape : fait quand il est montré, il suffit toujours.
    expect(gestures).toHaveLength(content.tutorial.length);
    expect(events.at(-1)).toEqual({ type: 'tutorialEnded', skipped: false });
    expect(sim.state.lives).toBe(player.lives);
    expect(seconds).toBeGreaterThan(20);
    expect(seconds).toBeLessThan(35);
  });

  it("attend le joueur aussi longtemps qu'il faut", () => {
    const sim = start();
    const events = run(sim, 120);
    expect(events.some((e) => e.type === 'collision')).toBe(false);
    expect(sim.state.tutorial).toMatchObject({ index: 0, prompt: true });
    expect(sim.state.obstacles[0]!.z).toBeGreaterThan(sim.state.distance);
  });

  it("ignore les gestes qui ne sont pas ceux de l'étape", () => {
    const sim = start();
    sim.handleGesture('swipeUp');
    sim.handleGesture('tap');
    run(sim, 0.5);
    expect(sim.state.phone.position).toBe('down');
    expect(sim.state.jumpRemaining).toBe(0);
    sim.handleGesture('swipeLeft');
    expect(sim.state.lane).toBe(0);
  });

  it.each([1, 2, 3, 4, 5, 6, 7, 8])(
    "n'abîme jamais le joueur, quoi qu'il fasse (graine %i)",
    (seed) => {
      const rng = new Rng(seed);
      const sim = start(seed % 2 === 0 ? 'geneva' : 'new-york', seed);
      for (let i = 0; i < 180 / DT && sim.state.tutorial; i++) {
        if (rng.next() < 0.06) sim.handleGesture(rng.pick(GESTURES));
        for (const event of sim.step(DT)) {
          expect(event.type).not.toBe('collision');
          expect(event.type).not.toBe('stressOverflow');
        }
      }
      expect(sim.state.tutorial).toBeNull();
      expect(sim.state.lives).toBe(player.lives);
    },
  );

  it('ne compte pas : ensuite, même graine = même partie que sans tutoriel', () => {
    const taught = start('geneva', 42);
    const { events } = learn(taught, 0.5);
    const arrival = events.find((e) => e.type === 'notificationArrived');
    expect(arrival).toMatchObject({ notification: { def: { id: 'tutorial-mom' } } });
    expect(taught.state).toMatchObject({ score: 0, combo: 0, stress: 0 });
    expect(taught.state.stats.notificationsAnswered).toBe(0);

    const direct = new Simulation(content, 'geneva', 42);
    taught.state.lane = direct.state.lane;
    const messages = (sim: Simulation): string[] =>
      run(sim, 25).flatMap((e) => (e.type === 'notificationArrived' ? [e.notification.text] : []));
    expect(messages(taught)).toEqual(messages(direct));
    expect(taught.state.score).toBeCloseTo(direct.state.score);
    expect(taught.state.stats).toEqual(direct.state.stats);
    expect(taught.state.difficulty).toBeCloseTo(direct.state.difficulty);
  });

  it('peut être passé à tout moment', () => {
    const sim = start();
    run(sim, 2);
    sim.skipTutorial();
    expect(sim.state.tutorial).toBeNull();
    expect(sim.state.obstacles).toHaveLength(0);
    expect(sim.step(0)).toContainEqual({ type: 'tutorialEnded', skipped: true });
    run(sim, 10);
    expect(sim.state.obstacles.length).toBeGreaterThan(0);
  });

  it('ne montre le geste que quand un seul suffit : saut et accroupissement durent assez', () => {
    const promptedAt = timing.holdSeconds + timing.slowSeconds * timing.promptPace;
    expect(promptedAt).toBeLessThan(Math.min(player.duckSeconds, player.jumpSeconds));
  });
});
