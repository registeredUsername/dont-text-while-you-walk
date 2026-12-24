import { GAME_CONFIG } from '@/config/gameConfig';
import { approachSpeed, isAlongside, sightingOf } from '@/core/motion';
import { Rng } from '@/core/rng';
import { Simulation } from '@/core/Simulation';
import type { GameEvent, ObstacleInstance } from '@/core/types';
import { content } from './helpers';

/** Ce qui distingue un bon joueur d'un débutant. */
export interface Skill {
  /** Temps entre deux gestes (s). */
  reaction: number;
  /** Temps pour lire et traiter un message (s). */
  reading: number;
  /** Part des messages auxquels il répond de travers. */
  slips: number;
  /** Il ne lève son téléphone que si la rue est libre pendant ce temps (s). */
  caution: number;
  /** Part de ceux qui traversent dont il devine le chemin. Pour les autres, il vise où ils sont. */
  foresight: number;
}

export const GOOD: Skill = {
  reaction: 0.2,
  reading: 0.6,
  slips: 0.02,
  caution: 1.6,
  foresight: 0.97,
};
export const AVERAGE: Skill = {
  reaction: 0.3,
  reading: 0.95,
  slips: 0.07,
  caution: 1.5,
  foresight: 0.8,
};

/** Jusqu'où il anticipe (s). */
const FORESIGHT = 2.4;
/** Un véhicule est à côté de lui : il attend qu'il soit passé (s). */
const ALONGSIDE = 0.35;

/** Un joueur automatique. Il ne voit que l'état de la partie, et ne joue que par gestes. */
export class Bot {
  private wait = 0;
  private readonly rng: Rng;

  constructor(
    private readonly sim: Simulation,
    private readonly skill: Skill,
    seed = 1,
  ) {
    this.rng = new Rng(seed);
  }

  /** Avance d'un pas, avec peut-être un geste. */
  step(): GameEvent[] {
    const dt = GAME_CONFIG.fixedDt;
    this.wait -= dt;
    if (this.wait <= 0) this.act();
    return this.sim.step(dt);
  }

  /** Joue jusqu'à la fin de la partie, ou pendant `seconds`. */
  play(seconds: number): GameEvent[] {
    const events: GameEvent[] = [];
    const { state } = this.sim;
    for (let i = 0; i < seconds / GAME_CONFIG.fixedDt; i++) {
      if (state.over || state.arrived) break;
      events.push(...this.step());
    }
    return events;
  }

  private act(): void {
    const { state } = this.sim;
    const { reaction, reading, caution } = this.skill;
    const threat = this.nextThreat();
    const delay = threat ? this.arrival(threat) : Infinity;

    if (state.phone.position === 'up') {
      if (delay < reaction + 0.85) return this.do('swipeDown', 0.16);
      if (state.notifications.length > 0) return this.reply(reading);
      return this.do('swipeDown', reaction);
    }
    if (state.phone.position !== 'down') return;
    const { response } = threat?.def ?? {};
    if (response === 'duck' && delay < 0.45) return this.do('swipeDown', reaction);
    if (response === 'jump' && delay < 0.4) return this.do('tap', reaction);
    const step = this.bestStep();
    if (step !== 0) return this.do(step < 0 ? 'swipeLeft' : 'swipeRight', reaction);
    if (state.notifications.length > 0 && delay > caution) this.do('swipeUp', 0.3);
  }

  private do(gesture: Parameters<Simulation['handleGesture']>[0], pause: number): void {
    this.sim.handleGesture(gesture);
    this.wait = pause;
  }

  private reply(reading: number): void {
    const top = this.sim.state.notifications[0];
    if (!top) return;
    const { expected } = top.def;
    this.wait = reading;
    if (this.sim.state.smear) {
      this.sim.handleGesture('swipeLeft');
      this.wait = reading / 2;
      return;
    }
    if (this.rng.next() < this.skill.slips) {
      this.sim.handleGesture(expected === 'swipeLeft' ? 'swipeRight' : 'swipeLeft');
    } else if (expected === 'code') {
      const digit = top.code?.digits[top.code.typed];
      if (digit !== undefined) this.sim.pressKey(digit);
      this.wait = reading / 2;
    } else if (expected === 'doubleTap') {
      this.sim.handleGesture('tap');
      this.wait = top.tappedAt > 0 ? reading : 0.15;
    } else {
      this.sim.handleGesture(expected);
    }
  }

  /**
   * Le meilleur pas de côté maintenant (-1, 0 ou 1) : celui par lequel commence le chemin le plus sûr
   * sur les prochaines secondes, à raison d'un couloir par geste.
   */
  private bestStep(): number {
    const { lanes } = GAME_CONFIG;
    const { reaction } = this.skill;
    const steps = Math.ceil(FORESIGHT / reaction);
    let costs = Array.from({ length: lanes }, () => 0);
    let first = 0;
    // On remonte le temps : à chaque instant, le coût du meilleur chemin depuis chaque couloir.
    for (let k = steps; k >= 0; k--) {
      const next = costs;
      costs = next.map((_, lane) => {
        const options = [0, -1, 1]
          .filter((side) => lane + side >= 0 && lane + side < lanes)
          .map((side) => ({
            side,
            cost:
              this.danger(lane + side, k * reaction) + next[lane + side]! + Math.abs(side) * 0.1,
          }));
        const best = options.reduce((a, b) => (b.cost < a.cost ? b : a));
        if (k === 0 && lane === this.sim.state.lane) first = best.side;
        return best.cost;
      });
    }
    return first;
  }

  /** Ce qu'on risque à être dans ce couloir, d'ici `at` secondes et jusqu'au geste suivant. */
  private danger(lane: number, at: number): number {
    const until = at + this.skill.reaction;
    return this.sim.state.obstacles.reduce((risk, o) => {
      const passing = isAlongside(o, this.sim.state.distance);
      if ((o.resolved && !passing) || !this.sees(o) || o.def.response === 'duck') return risk;
      if (!this.covers(o, lane)) return risk;
      if (passing) return at < ALONGSIDE ? risk + 10 : risk;
      const arrival = this.arrival(o);
      if (arrival < at - 0.04 || arrival > until + 0.04) return risk;
      if (o.def.kind === 'pickup') return risk - 0.3;
      return risk + (o.def.response === 'jump' ? (o.def.width < GAME_CONFIG.lanes ? 1 : 0) : 10);
    }, 0);
  }

  private arrival(o: ObstacleInstance): number {
    const { distance, speed } = this.sim.state;
    return (o.z - distance) / (speed + approachSpeed(o.def));
  }

  private nextThreat(): ObstacleInstance | undefined {
    const { obstacles, lane } = this.sim.state;
    return obstacles
      .filter((o) => !o.resolved && o.def.kind === 'hazard' && this.sees(o) && this.covers(o, lane))
      .sort((a, b) => this.arrival(a) - this.arrival(b))[0];
  }

  /** Ce qui arrive de derrière n'existe pas pour lui avant le coup de klaxon. */
  private sees(o: ObstacleInstance): boolean {
    return o.def.moves !== 'behind' || !!o.honked;
  }

  private covers(o: ObstacleInstance, lane: number): boolean {
    if (o.def.response === 'duck') return true;
    let left = o.lane;
    if (o.def.moves === 'crosses' && this.arrival(o) > this.skill.reaction) {
      // Mal lu : il croit que l'autre restera où il est.
      const guessed = new Rng(o.uid).next() < this.skill.foresight;
      if (!guessed) left += Math.round(sightingOf(o, this.sim.state.distance).side);
    }
    return lane >= left && lane < left + o.def.width;
  }
}

/** Part des parties où ce joueur automatique arrive au bout du niveau. */
export function arrivals(id: string, skill: Skill, seeds: number): number {
  const level = content.levels.get(id)!;
  const city = [...content.cities.values()].find(({ levels }) => levels.includes(level))!;
  let arrived = 0;
  for (let seed = 1; seed <= seeds; seed++) {
    const sim = new Simulation(content, city.id, seed, GAME_CONFIG, { level });
    new Bot(sim, skill, seed).play(300);
    if (sim.state.arrived) arrived += 1;
  }
  return arrived / seeds;
}
