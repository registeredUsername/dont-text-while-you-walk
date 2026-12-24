import type { GameConfig } from '@/config/gameConfig';
import type { GameContent } from '@/content/loadContent';
import type { ObstacleDef, PassageDef } from '@/content/schemas';
import type { Rng } from './rng';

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

  /** La rue doit-elle rester libre à cet endroit ? */
  isClearedAt(z: number): boolean {
    const [before, after] = this.config.clear;
    return z > this.z - (before ?? 0) && z < this.z + (after ?? 0);
  }

  /** Le joueur est-il à hauteur d'une entrée du bord ? */
  isBeside(distance: number): boolean {
    const [before, after] = this.config.edge;
    return this.placed && distance > this.z - (before ?? 0) && distance < this.z + (after ?? 0);
  }

  /** Passé, ou emprunté : le suivant est plus loin, ou il n'y en a plus. */
  moveOn(distance: number): void {
    const [near = 0, far = 0] = this.config.every;
    this.z = this.length ? Infinity : distance + this.rng.range(near, far);
    this.placed = false;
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
