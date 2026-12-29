import type { GameConfig } from '@/config/gameConfig';
import type { GameContent } from '@/content/loadContent';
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
    const { clear } = this.config;
    const { enter } = this.def;
    return enter === 'dance' || enter === 'follow' ? clear[enter] : clear.usual;
  }

  /** La rue doit-elle rester libre à cet endroit ? */
  isClearedAt(z: number): boolean {
    const [before = 0, after = 0] = this.clear;
    return z > this.z - before && z < this.z + after;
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

/** Le niveau bonus : des files d'objets, de couloir en couloir. Rien d'autre. */
export class BonusRun {
  private nextRow: number;
  private lane = 1;
  private rows = 0;
  private readonly item: ObstacleDef;
  private readonly highItem: ObstacleDef;

  constructor(
    content: GameContent,
    { item, highItem }: PassageDef,
    private readonly config: GameConfig['bonus'],
    private readonly rng: Rng,
    /** D'où l'on part, et jusqu'où l'on ira (u). */
    from: number,
    private readonly end: number,
  ) {
    this.item = content.obstacles.get(item)!;
    this.highItem = content.obstacles.get(highItem)!;
    this.nextRow = from + 22;
  }

  /** Les objets à poser pour remplir le chemin jusqu'à `horizon`. */
  plan(horizon: number): Array<{ def: ObstacleDef; lane: number; z: number }> {
    const planned: Array<{ def: ObstacleDef; lane: number; z: number }> = [];
    const { row, gap, between, highEvery } = this.config;
    while (this.nextRow <= horizon) {
      this.rows += 1;
      const high = this.rows % highEvery === 0;
      // En l'air, juste ce qu'un saut permet d'attraper.
      const count = high ? 2 : row;
      for (let i = 0; i < count; i++) {
        const z = this.nextRow + i * gap;
        if (z < this.end)
          planned.push({ def: high ? this.highItem : this.item, lane: this.lane, z });
      }
      this.nextRow += (count - 1) * gap + between;
      this.lane = this.rng.pick([0, 1, 2].filter((l) => Math.abs(l - this.lane) === 1));
    }
    return planned;
  }
}
