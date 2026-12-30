import type { GameConfig } from '@/config/gameConfig';
import type { GameContent } from '@/content/loadContent';
import type { FigureDef, ObstacleDef, PassageDef } from '@/content/schemas';
import type { Rng } from './rng';

type BonusConfig = GameConfig['bonus'];

/** Un objet du parcours. `gift` : un des cadeaux du bout. */
export interface CourseItem {
  def: ObstacleDef;
  lane: number;
  z: number;
  gift: boolean;
}

/** Vitesse (u/s) après `elapsed` secondes sur `total` : on y court de plus en plus vite. */
export const bonusSpeed = ({ speed }: BonusConfig, elapsed: number, total: number): number =>
  speed.start + (speed.end - speed.start) * Math.min(1, elapsed / total);

/** Chemin parcouru (u) après `elapsed` secondes sur `total`. */
const walkedAfter = (config: BonusConfig, elapsed: number, total: number): number =>
  ((config.speed.start + bonusSpeed(config, elapsed, total)) / 2) * elapsed;

/** Ce qu'un objet compte dans la jauge. */
export const worthOf = ({ effect }: ObstacleDef): number => effect?.worth ?? 1;

/**
 * Le niveau bonus : des objets à ramasser, dans un ordre qui change à chaque visite, et trois cadeaux
 * côte à côte au bout. On n'en prend qu'un, et seulement si la jauge est pleine.
 *
 * Tout est posé d'un coup à l'entrée : des figures dessinées dans figures.json, tirées sans remise et
 * parfois retournées. On sait donc ce que le meilleur des joueurs peut y ramasser, et combien en
 * demander pour ouvrir les cadeaux.
 */
export class BonusRun {
  /** Ce qu'il faut ramasser pour que les cadeaux s'ouvrent. */
  readonly goal: number;
  private readonly course: CourseItem[] = [];

  constructor(
    content: GameContent,
    private readonly passage: PassageDef,
    private readonly config: BonusConfig,
    private readonly rng: Rng,
    /** D'où l'on part (u). */
    from: number,
    /** Un cadeau par couloir, dans n'importe quel ordre. */
    gifts: readonly ObstacleDef[],
  ) {
    const { seconds } = passage;
    const giftsAt = from + walkedAfter(config, seconds - config.afterGifts, seconds);
    this.layFigures(content, from + config.start, giftsAt - config.beforeGifts);
    const best = bestPath(this.course, config.stride);
    this.goal = Math.ceil(best.reduce((sum, { def }) => sum + worthOf(def), 0) * config.goal);
    rng.shuffle(gifts).forEach((def, lane) => {
      this.course.push({ def, lane, z: giftsAt, gift: true });
    });
  }

  /** Les objets à poser pour remplir le chemin jusqu'à `horizon`. */
  plan(horizon: number): CourseItem[] {
    const next = this.course.findIndex(({ z }) => z > horizon);
    return this.course.splice(0, next < 0 ? this.course.length : next);
  }

  /** Des figures à la suite, tant qu'il y a la place. */
  private layFigures({ figures, obstacles }: GameContent, from: number, to: number): void {
    const { item, highItem, bigItem } = this.passage;
    const kinds = { o: item, '^': highItem, '*': bigItem };
    const { gap, between } = this.config;
    let z = from;
    for (const { rows } of this.rng.shuffle(figures)) {
      const length = (rows.length - 1) * gap;
      if (z + length > to) continue; // trop longue : peut-être la suivante
      for (const { row, lane, kind } of draw(rows, this.rng)) {
        const def = obstacles.get(kinds[kind]);
        if (def) this.course.push({ def, lane, z: z + row * gap, gift: false });
      }
      z += length + between;
    }
  }
}

type Kind = 'o' | '^' | '*';

/** Lit une figure, à l'endroit ou retournée. Sur une ligne de `?`, un seul objet, au hasard. */
function draw(rows: FigureDef['rows'], rng: Rng): Array<{ row: number; lane: number; kind: Kind }> {
  const flipped = rng.pick([true, false]);
  const lanes = rows[0]?.length ?? 0;
  let luck = rng.int(0, lanes - 1);
  return rows.flatMap((cells, row) => {
    if (cells.includes('?')) {
      // À un pas de côté du précédent, au plus : tout reste à portée.
      luck = rng.pick([luck - 1, luck, luck + 1].filter((lane) => cells[lane] === '?'));
      return [{ row, lane: luck, kind: 'o' as const }];
    }
    return [...cells].flatMap((cell, i) =>
      cell === '.' ? [] : [{ row, lane: flipped ? lanes - 1 - i : i, kind: cell as Kind }],
    );
  });
}

/**
 * Le chemin qui remplit le mieux la jauge à travers ces objets, à raison d'un couloir tous les `stride`
 * (u). Ils sont rangés du plus proche au plus lointain. `from` : où se trouve le joueur, s'il est déjà
 * en route.
 */
export function bestPath<Item extends Pick<CourseItem, 'def' | 'lane' | 'z'>>(
  items: readonly Item[],
  stride: number,
  from?: { lane: number; z: number },
): Item[] {
  const inReach = (a: { lane: number; z: number }, b: Item): boolean =>
    a.z < b.z && Math.abs(a.lane - b.lane) * stride <= b.z - a.z;
  /** Le meilleur chemin qui finit sur chaque objet : ce qu'il vaut, et l'objet d'avant. */
  const best: Array<{ item: Item; worth: number; before: number } | undefined> = [];
  let last = -1;
  items.forEach((item, i) => {
    if (from && !inReach(from, item)) return best.push(undefined);
    let before = -1;
    for (let j = 0; j < i; j++) {
      const other = best[j];
      if (!other || !inReach(other.item, item)) continue;
      if (before < 0 || other.worth > best[before]!.worth) before = j;
    }
    best.push({ item, worth: (best[before]?.worth ?? 0) + worthOf(item.def), before });
    if (best[i]!.worth > (best[last]?.worth ?? 0)) last = i;
    return undefined;
  });
  const path: Item[] = [];
  for (let step = best[last]; step; step = best[step.before]) path.unshift(step.item);
  return path;
}
