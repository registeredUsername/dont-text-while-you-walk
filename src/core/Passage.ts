import type { GameConfig } from '@/config/gameConfig';
import type { ObstacleDef, PassageDef } from '@/content/schemas';
import type { Rng } from './rng';
import type { ObstacleInstance } from './types';

/** Couloir où se dessine un passage du bord : juste à gauche du trottoir. */
export const EDGE_LANE = -1;

/**
 * Le passage secret d'une ville : où il se cache, et comment on le devine. Le réseau du téléphone
 * faiblit quand on s'en approche. Un seul par trajet, de temps en temps en mode infini.
 */
export class Passage {
  /** Position du prochain passage (u), Infinity s'il n'y en a plus. */
  z: number;
  /** Couloir de l'entrée. */
  readonly lane: number;
  /** Il est déjà dans la rue. */
  placed = false;

  constructor(
    readonly def: PassageDef,
    /** L'entrée, telle qu'elle est posée dans la rue. */
    readonly door: ObstacleDef,
    private readonly config: GameConfig['passages'],
    private readonly rng: Rng,
    from: number,
    /** Longueur du trajet, ou undefined en mode infini. */
    private readonly length?: number,
  ) {
    const [near, far] = length
      ? config.along.map((part) => part * length)
      : [config.first[0], config.first[1]];
    this.z = from + rng.range(near ?? 0, far ?? 0);
    this.lane = def.enter === 'edge' ? EDGE_LANE : rng.int(0, 2);
  }

  /** Barres de réseau quand on est là, de 0 à 3. */
  signalAt(distance: number): number {
    const ahead = this.z - distance;
    return this.config.signal.filter((limit) => ahead > limit).length;
  }

  /** Où la rue reste libre : distances (u) avant et après l'entrée. */
  private get clear(): readonly number[] {
    const { usual, ...special }: Partial<Record<string, readonly number[]>> = this.config.clear;
    return special[this.def.enter] ?? usual ?? [];
  }

  /** La rue doit-elle rester libre à cet endroit ? */
  isClearedAt(z: number): boolean {
    const [before = 0, after = 0] = this.clear;
    return z > this.z - before && z < this.z + after;
  }

  /** Se trouve-t-il, avec la rue vide autour, entre ces deux endroits ? */
  isBetween(from: number, to: number): boolean {
    const [before = 0, after = 0] = this.clear;
    return to > this.z - before && from < this.z + after;
  }

  /** Le joueur l'a-t-il laissé derrière lui ? */
  isPast(distance: number): boolean {
    return distance > this.z + (this.clear[1] ?? 0);
  }

  /** Le joueur marche-t-il sur l'entrée, de son début à sa fin ? */
  isOn(distance: number): boolean {
    return this.placed && distance >= this.z - 1 && distance <= this.z + this.door.length;
  }

  /** Le joueur est-il à hauteur d'une entrée du bord, ou presque ? */
  isBeside(distance: number): boolean {
    const { z, door, config } = this;
    return this.placed && distance > z - config.edge && distance < z + door.length;
  }

  /** Passé, ou emprunté : le suivant est plus loin, ou il n'y en a plus. */
  moveOn(distance: number): void {
    const [near = 0, far = 0] = this.config.every;
    this.z = this.length ? Infinity : distance + this.rng.range(near, far);
    this.placed = false;
  }
}

/**
 * Un chat, assis sur le trottoir. Il part au petit trot devant le joueur, et tourne de couloir en
 * couloir. Qui prend chaque virage avec lui arrive quelque part.
 */
export class Chase {
  private nextTurn = Infinity;
  private followed = 0;
  private missed = 0;
  private gone = false;

  constructor(
    private readonly cat: ObstacleInstance,
    private readonly config: GameConfig['passages']['follow'],
    private readonly rng: Rng,
  ) {}

  /**
   * Le fait avancer. Renvoie undefined s'il va tout droit, sinon ce que vaut le virage : combien le
   * joueur en a pris, s'il l'a perdu, ou s'ils sont arrivés.
   */
  update(
    distance: number,
    lane: number,
  ): { followed: number; lost: boolean; found: boolean } | undefined {
    const { cat, config } = this;
    if (this.gone) return undefined;
    if (!cat.leading) {
      if (cat.z - distance > config.lead) return undefined;
      cat.leading = true;
      this.nextTurn = distance + config.stride;
    }
    cat.z = distance + config.lead;
    if (distance < this.nextTurn) return undefined;
    this.nextTurn = distance + config.stride;
    if (lane === cat.lane) this.followed += 1;
    else this.missed += 1;
    const found = this.followed === config.turns;
    const lost = this.missed > config.misses;
    if (lost) {
      this.gone = true; // il se rassied, et le joueur le dépasse
      cat.leading = false;
    } else cat.lane = this.rng.pick([0, 1, 2].filter((l) => Math.abs(l - cat.lane) === 1));
    return { followed: this.followed, lost, found };
  }
}
