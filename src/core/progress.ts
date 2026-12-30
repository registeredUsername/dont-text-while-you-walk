import { GAME_CONFIG } from '@/config/gameConfig';
import type { GameContent } from '@/content/loadContent';
import { boostSchema, type BoostId, type LevelDef } from '@/content/schemas';
import type { GameStats } from './types';

/**
 * Ce que le joueur a accompli, d'une partie à l'autre, et ce que cela lui ouvre. Rien ici ne lit ni
 * n'écrit sur l'appareil : c'est le travail de src/platform/save.ts.
 */
export interface Progress {
  /** Meilleurs scores du mode infini, par ville, du plus grand au plus petit. */
  scores: Readonly<Record<string, readonly number[]>>;
  /** Niveaux terminés. */
  levels: Readonly<Record<string, LevelRecord>>;
  /** Villes dont le passage secret est trouvé, et villes dont on a rapporté le souvenir. */
  passages: readonly string[];
  souvenirs: readonly string[];
  totals: Totals;
}

export interface LevelRecord {
  /** Étoiles gagnées, parfois en plusieurs fois. */
  stars: readonly Star[];
  best: number;
}

/**
 * Les trois étoiles d'un niveau : arriver, s'occuper de son téléphone, et ne bousculer personne. Les
 * deux dernières tirent chacune de leur côté, comme le jeu.
 */
export const STARS = ['arrival', 'phone', 'street'] as const;
export type Star = (typeof STARS)[number];

/** Tout ce qui s'additionne depuis la première partie. */
export interface Totals {
  runs: number;
  /** Distance parcourue (u). */
  distance: number;
  answered: number;
  missed: number;
  collisions: number;
  grannies: number;
  /** Temps de jeu, et temps passé téléphone levé (s). */
  time: number;
  screenTime: number;
}

/** Une partie qui vient de se terminer. */
export interface RunSummary extends Omit<Totals, 'runs'> {
  cityId: string;
  score: number;
  /** Le passage secret de la ville a été emprunté, et son souvenir choisi parmi les cadeaux. */
  passage: boolean;
  souvenir: boolean;
}

/** Nombre de scores gardés par ville. */
export const TOP_SCORES = 5;

export const emptyTotals = (): Totals => ({
  runs: 0,
  distance: 0,
  answered: 0,
  missed: 0,
  collisions: 0,
  grannies: 0,
  time: 0,
  screenTime: 0,
});

export const emptyProgress = (): Progress => ({
  scores: {},
  levels: {},
  passages: [],
  souvenirs: [],
  totals: emptyTotals(),
});

/** Ce que toute partie laisse, réussie ou non : des totaux, et parfois un secret et son souvenir. */
function recordAny(progress: Progress, run: RunSummary): Progress {
  const { cityId } = run;
  const adding = (list: readonly string[], found: boolean): readonly string[] =>
    found && !list.includes(cityId) ? [...list, cityId] : list;
  return {
    ...progress,
    passages: adding(progress.passages, run.passage),
    souvenirs: adding(progress.souvenirs, run.souvenir),
    totals: addToTotals(progress.totals, run),
  };
}

// ------------------------------------------------------------------ mode infini

/** Meilleur score d'une ville, 0 si elle n'a jamais été jouée en mode infini. */
export const bestScore = (progress: Progress, cityId: string): number =>
  progress.scores[cityId]?.[0] ?? 0;

/** Range un score dans le classement. `rank` : sa place à partir de 1, ou null s'il n'y entre pas. */
export function rankScore(
  scores: readonly number[],
  score: number,
): { scores: number[]; rank: number | null } {
  if (score <= 0) return { scores: [...scores], rank: null };
  // À égalité, l'ancien garde sa place.
  const better = scores.filter((other) => other >= score).length;
  const next = [...scores.slice(0, better), score, ...scores.slice(better)].slice(0, TOP_SCORES);
  return { scores: next, rank: better < TOP_SCORES ? better + 1 : null };
}

/** Une partie infinie se termine. `rank` : sa place dans le classement de la ville. */
export function recordRun(
  progress: Progress,
  run: RunSummary,
): { progress: Progress; rank: number | null } {
  const { scores, rank } = rankScore(progress.scores[run.cityId] ?? [], run.score);
  return {
    progress: {
      ...recordAny(progress, run),
      scores: { ...progress.scores, [run.cityId]: scores },
    },
    rank,
  };
}

/** Ajoute une partie au total du joueur. */
export function addToTotals(totals: Totals, run: RunSummary): Totals {
  return {
    runs: totals.runs + 1,
    distance: totals.distance + run.distance,
    answered: totals.answered + run.answered,
    missed: totals.missed + run.missed,
    collisions: totals.collisions + run.collisions,
    grannies: totals.grannies + run.grannies,
    time: totals.time + run.time,
    screenTime: totals.screenTime + run.screenTime,
  };
}

// ------------------------------------------------------------------ niveaux

/** Les étoiles méritées par une partie. Tomber en route n'en donne aucune. */
export function starsFor(level: LevelDef, arrived: boolean, stats: GameStats): Star[] {
  if (!arrived) return [];
  const earned: Record<Star, boolean> = {
    arrival: true,
    phone: replyRate(stats) >= level.replies,
    street: stats.collisions === 0,
  };
  return STARS.filter((star) => earned[star]);
}

/** Part des messages bien traités, de 0 à 1. */
export function replyRate(stats: GameStats): number {
  const { notificationsAnswered: answered, notificationsMissed, notificationsWrong } = stats;
  const total = answered + notificationsMissed + notificationsWrong;
  return total > 0 ? answered / total : 1;
}

/** Les grand-mères bousculées pendant une partie. Celles qui portent un casque comptent aussi. */
export function granniesIn(
  { collisionsByObstacle }: GameStats,
  obstacles: GameContent['obstacles'],
): number {
  return Object.entries(collisionsByObstacle)
    .filter(([id]) => obstacles.get(id)?.granny)
    .reduce((sum, [, count]) => sum + count, 0);
}

/** Un trajet se termine. Les étoiles déjà gagnées restent, d'une partie à l'autre. */
export function recordLevel(
  progress: Progress,
  levelId: string,
  run: RunSummary,
  earned: readonly Star[],
): Progress {
  const next = recordAny(progress, run);
  if (earned.length === 0) return next;
  const before = progress.levels[levelId];
  const record: LevelRecord = {
    stars: STARS.filter((star) => earned.includes(star) || before?.stars.includes(star)),
    best: Math.max(before?.best ?? 0, run.score),
  };
  return { ...next, levels: { ...progress.levels, [levelId]: record } };
}

export const starsOf = (progress: Progress, levelId: string): readonly Star[] =>
  progress.levels[levelId]?.stars ?? [];

export const countStars = (progress: Progress): number =>
  Object.values(progress.levels).reduce((sum, { stars }) => sum + stars.length, 0);

// ------------------------------------------------------------------ ce qui est ouvert

type World = Pick<GameContent, 'cities' | 'cityOrder'>;

/** Ce que le joueur peut jouer. */
export interface Access {
  /** Niveaux ouverts. */
  levels: ReadonlySet<string>;
  /** Villes ouvertes. */
  cities: ReadonlySet<string>;
  /** Villes dont le mode infini est ouvert. */
  endless: ReadonlySet<string>;
  /** Boosts qu'on trouve dans la rue. */
  boosts: ReadonlySet<BoostId>;
}

/** Tous les boosts, dans l'ordre où les étoiles les ouvrent. */
export const BOOSTS: readonly BoostId[] = [...boostSchema.options].sort(
  (a, b) => GAME_CONFIG.boosts[a].stars - GAME_CONFIG.boosts[b].stars,
);

/**
 * La première ville est ouverte, son dernier niveau ouvre la suivante. Un niveau s'ouvre quand on
 * arrive au bout du précédent, le mode infini quand on a fini les niveaux de la ville. Et on ne
 * referme jamais une ville à qui y a déjà un score, d'avant les niveaux. Les boosts, eux, s'ouvrent
 * au nombre d'étoiles.
 */
export function accessOf({ cities, cityOrder }: World, progress: Progress): Access {
  const stars = countStars(progress);
  const access = {
    levels: new Set<string>(),
    cities: new Set<string>(),
    endless: new Set<string>(),
    boosts: new Set(BOOSTS.filter((id) => stars >= GAME_CONFIG.boosts[id].stars)),
  };
  let reached = true;
  for (const cityId of cityOrder) {
    const played = bestScore(progress, cityId) > 0;
    let open: boolean = reached || played;
    if (open) access.cities.add(cityId);
    const levels = cities.get(cityId)?.levels ?? [];
    for (const { id } of levels) {
      if (open) access.levels.add(id);
      open &&= starsOf(progress, id).length > 0;
    }
    if (open || played) access.endless.add(cityId);
    reached = open;
  }
  return access;
}

/** Tout ouvrir, pour les testeurs. */
export const fullAccess = ({ cities, cityOrder }: World): Access => ({
  levels: new Set([...cities.values()].flatMap((city) => city.levels.map(({ id }) => id))),
  cities: new Set(cityOrder),
  endless: new Set(cityOrder),
  boosts: new Set(BOOSTS),
});

/** Ce qui vient de s'ouvrir entre deux moments. */
export interface Unlocked {
  cities: string[];
  endless: string[];
  boosts: BoostId[];
}

export function newlyOpen(before: Access, after: Access): Unlocked {
  const added = <T>(now: ReadonlySet<T>, old: ReadonlySet<T>): T[] =>
    [...now].filter((id) => !old.has(id));
  return {
    cities: added(after.cities, before.cities),
    endless: added(after.endless, before.endless),
    boosts: added(after.boosts, before.boosts),
  };
}

/**
 * Le trajet à proposer : le premier niveau ouvert jamais terminé, sinon le premier où il manque une
 * étoile. undefined quand il n'y a plus rien à gagner.
 */
export function nextLevel(
  { cities, cityOrder }: World,
  progress: Progress,
  access: Access,
): { cityId: string; level: LevelDef } | undefined {
  const all = cityOrder.flatMap((cityId) =>
    (cities.get(cityId)?.levels ?? [])
      .filter(({ id }) => access.levels.has(id))
      .map((level) => ({ cityId, level })),
  );
  const starsAt = ({ level }: { level: LevelDef }): number => starsOf(progress, level.id).length;
  return all.find((one) => starsAt(one) === 0) ?? all.find((one) => starsAt(one) < STARS.length);
}

/** Le niveau d'après, s'il est ouvert : la suite du même trajet, ou la première étape ailleurs. */
export function levelAfter(
  { cities, cityOrder }: World,
  levelId: string,
  access: Access,
): { cityId: string; level: LevelDef } | undefined {
  const all = cityOrder.flatMap((cityId) =>
    (cities.get(cityId)?.levels ?? []).map((level) => ({ cityId, level })),
  );
  const next = all[all.findIndex(({ level }) => level.id === levelId) + 1];
  return next && access.levels.has(next.level.id) ? next : undefined;
}
