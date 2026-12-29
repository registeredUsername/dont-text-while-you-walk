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
/** Longueur d'un véhicule (u) par couloir de large. Sa position est celle de son pare-chocs avant. */
const VEHICLE_LENGTH = 7.5;
/**
 * Une fois devant, avec toute sa longueur d'avance, il se rabat sur la chaussée : milieu de sa file (en
 * couloirs), et distance prise sur le joueur pour chaque couloir traversé (u).
 */
const PULL_OVER = { center: 5.25, perLane: 3.2 } as const;
/** Rue qu'il faut à un véhicule pour quitter le trottoir, au plus (u). */
export const PULL_OVER_ROOM = 45;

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
      const aside = PULL_OVER.center - def.width / 2 - lane;
      const t = (past - lengthOf(def)) / (aside * PULL_OVER.perLane);
      const turn = Math.min(1, Math.max(0, t));
      return { side: turn * turn * (3 - 2 * turn) * aside, lift: 0, ahead: past };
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

const lengthOf = ({ width }: ObstacleDef): number => width * VEHICLE_LENGTH;

/**
 * Est-on à côté d'un véhicule, ou au-dessus d'un trou ? Se jeter dessus, ou retomber dedans à ce
 * moment-là fait mal aussi.
 */
export function isAlongside(obstacle: ObstacleInstance, distance: number): boolean {
  const { def, z } = obstacle;
  if (def.moves !== 'behind') {
    return def.kind === 'hazard' && distance >= z && distance < z + def.length;
  }
  const { ahead } = sightingOf(obstacle, distance);
  return ahead >= 0 && ahead < lengthOf(def);
}

/** De quoi savoir par où passe un obstacle. */
type Placed = Pick<ObstacleInstance, 'def' | 'lane' | 'z'>;

/** Allure et position du joueur. */
export interface PlayerMotion {
  distance: number;
  speed: number;
  /**
   * Quand on pèse trop peu, un saut engage : durée (s) pendant laquelle on ne peut ni se baisser, ni
   * sauter encore. Absent là où un saut ne dure qu'un instant.
   */
  airtime?: number;
}

/**
 * Vrai si ce véhicule, une fois devant le joueur, roulerait sur `other` avant d'avoir quitté le
 * trottoir. Il ne freine pour personne : c'est au directeur de laisser sa route libre.
 */
export function runsOver(vehicle: Placed, other: Placed, player: PlayerMotion): boolean {
  if (vehicle.def.moves !== 'behind' || other.def.moves === 'behind') return false;
  const { width } = vehicle.def;
  const length = lengthOf(vehicle.def);
  for (let distance = vehicle.z - LOOK_BACK; ; distance += STRIDE) {
    const { side, ahead } = sightingOf({ ...vehicle, uid: 0, resolved: false }, distance);
    const left = vehicle.lane + side;
    if (left >= other.lane + other.def.width) return false; // il est passé à droite pour de bon
    const front = distance + ahead;
    const seconds = (distance - player.distance) / player.speed;
    const at = other.z - approachSpeed(other.def) * seconds;
    if (left + width > other.lane && at > front - length && at < front + BUFFER) return true;
  }
}
/** On le suit pas à pas (u), depuis qu'il entre dans l'image, avec un peu de vide devant lui. */
const LOOK_BACK = 4;
const STRIDE = 0.5;
const BUFFER = 2;
