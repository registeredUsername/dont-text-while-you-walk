import { describe, expect, it } from 'vitest';
import { GAME_CONFIG } from '@/config/gameConfig';
import { Simulation } from '@/core/Simulation';
import { content, DT, QUIET, run } from './helpers';

const resumeSeconds = GAME_CONFIG.pause.beats * GAME_CONFIG.pause.beatSeconds;

describe('pause', () => {
  it("fige la partie et ignore les gestes jusqu'à la reprise", () => {
    const sim = new Simulation(content, 'geneva', 1, QUIET);
    sim.spawnObstacle('trash-bin', 1, 5);
    sim.spawnNotification('spam-prize');
    run(sim, 0.2);
    sim.pause();
    const before = structuredClone(sim.state);
    sim.handleGesture('swipeLeft');
    sim.handleGesture('swipeUp');
    expect(run(sim, 30)).toEqual([]);
    expect(sim.state).toEqual(before);
  });

  it('repart après le compte à rebours, pas avant', () => {
    const sim = new Simulation(content, 'geneva', 1, QUIET);
    run(sim, 1);
    sim.pause();
    sim.resume();
    const { distance } = sim.state;
    run(sim, resumeSeconds - 0.1);
    sim.handleGesture('swipeLeft');
    expect(sim.state.distance).toBe(distance);
    expect(sim.state.lane).toBe(1);
    run(sim, 0.2);
    sim.handleGesture('swipeLeft');
    expect(sim.state.distance).toBeGreaterThan(distance);
    expect(sim.state.lane).toBe(0);
  });

  it('une pause pendant le compte à rebours le remet à zéro', () => {
    const sim = new Simulation(content, 'geneva', 1, QUIET);
    sim.pause();
    sim.resume();
    run(sim, resumeSeconds - 0.1);
    sim.pause();
    run(sim, 5);
    expect(sim.state.paused).toBe(true);
    sim.resume();
    expect(sim.state.resumeIn).toBe(resumeSeconds);
  });

  it('ne change rien au déroulement de la partie', () => {
    const straight = new Simulation(content, 'new-york', 7, GAME_CONFIG, { god: true });
    const chopped = new Simulation(content, 'new-york', 7, GAME_CONFIG, { god: true });
    run(straight, 60);
    let played = 0;
    while (played < Math.round(60 / DT)) {
      if (played % 400 === 0) {
        chopped.pause();
        run(chopped, 1);
        chopped.resume();
        while (chopped.state.resumeIn > 0) chopped.step(DT);
      }
      chopped.step(DT);
      played += 1;
    }
    expect(chopped.state).toEqual(straight.state);
  });

  it('ne sert plus à rien une fois la partie finie', () => {
    const sim = new Simulation(content, 'geneva', 1, QUIET);
    sim.state.lives = 0;
    sim.step(DT);
    sim.pause();
    expect(sim.state.over).toBe(true);
    expect(sim.state.paused).toBe(false);
  });
});
