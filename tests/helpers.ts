import { GAME_CONFIG, type GameConfig } from '@/config/gameConfig';
import { loadContent } from '@/content/loadContent';
import type { Simulation } from '@/core/Simulation';
import type { GameEvent } from '@/core/types';

export const content = loadContent();
export const DT = GAME_CONFIG.fixedDt;

/** Config sans apparitions automatiques : chaque test place ce dont il a besoin. */
export const QUIET: GameConfig = {
  ...GAME_CONFIG,
  firstObstacleAt: 1e9,
  firstNotificationAfter: 1e9,
};

export function run(sim: Simulation, seconds: number): GameEvent[] {
  const events: GameEvent[] = [];
  for (let i = 0; i < Math.round(seconds / DT); i++) events.push(...sim.step(DT));
  return events;
}

export function raisePhone(sim: Simulation): void {
  sim.handleGesture('swipeUp');
  run(sim, GAME_CONFIG.phone.transitionSeconds + 0.05);
}
