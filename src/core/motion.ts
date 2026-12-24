import type { ObstacleDef } from '@/content/schemas';
import type { ObstacleInstance } from './types';

/**
 * Les obstacles qui ne viennent pas tout droit : la foule qui traverse, les ballons, les voitures qui
 * arrivent dans le dos. Pour les règles, rien ne change : un obstacle croise le joueur à `z`, dans son
 * couloir `lane`. Ce fichier dit seulement par où il passe avant et après.
 */
export interface Sighting {
  /** Écart avec son couloir (en couloirs, positif vers la chaussée). */
  side: number;
  /** Hauteur du rebond : 0 = au sol, 1 = au plus haut. */
  lift: number;
  /** Distance devant le joueur (u). Négative : il est derrière. */
  ahead: number;
}

/** Un piéton qui traverse : couloirs parcourus par unité, et où il attend, au mur ou au bord. */
const CROSSING = { slope: 0.07, wall: -1.1, kerb: 3.1 } as const;
/** Distance (u) entre deux rebonds d'un ballon. */
const HOP = 16;
/** Allure du joueur (u/s) à laquelle un véhicule le rattrape exactement à sa vitesse. */
const REFERENCE_SPEED = 18;
/** Une fois passé, il se rabat sur la chaussée : distance d'attente, puis durée du virage (u). */
const PULL_OVER = { after: 2, over: 9, lane: 3.7 } as const;

/** Vitesse à laquelle un obstacle vient à la rencontre du joueur (u/s). */
export const approachSpeed = ({ moves, speed }: ObstacleDef): number =>
  moves === 'behind' ? 0 : speed;

/** Où l'on voit cet obstacle quand le joueur en est à `distance`. */
export function sightingOf(obstacle: ObstacleInstance, distance: number): Sighting {
  const { def, lane, z } = obstacle;
  const ahead = z - distance;
  switch (def.moves) {
    case 'crosses': {
      const from = obstacle.from ?? 1;
      const x = lane + from * CROSSING.slope * ahead;
      const last = CROSSING.kerb - def.width;
      return { side: Math.min(last, Math.max(CROSSING.wall, x)) - lane, lift: 0, ahead };
    }
    case 'bounces': {
      const phase = ahead / HOP + (obstacle.high ? 0.5 : 0);
      return { side: 0, lift: Math.abs(Math.sin(Math.PI * phase)), ahead };
    }
    case 'behind': {
      const past = (-ahead * def.speed) / REFERENCE_SPEED;
      const turn = Math.min(1, Math.max(0, (past - PULL_OVER.after) / PULL_OVER.over));
      return { side: turn * (PULL_OVER.lane - lane), lift: 0, ahead: past };
    }
    default:
      return { side: 0, lift: 0, ahead };
  }
}

/** Traverse-t-il en ce moment, ou attend-il encore au bord ? */
export function isCrossing(obstacle: ObstacleInstance, distance: number): boolean {
  if (obstacle.def.moves !== 'crosses') return false;
  const near = sightingOf(obstacle, distance).side;
  return near !== sightingOf(obstacle, distance + 0.5).side;
}
