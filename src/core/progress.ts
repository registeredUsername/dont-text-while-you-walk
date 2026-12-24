/**
 * Ce que le joueur a accompli, d'une partie à l'autre. Rien ici ne lit ni n'écrit sur l'appareil :
 * c'est le travail de src/platform/save.ts.
 */
export interface Progress {
  /** Meilleurs scores du mode infini, par ville, du plus grand au plus petit. */
  scores: Readonly<Record<string, readonly number[]>>;
  totals: Totals;
}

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
export interface RunSummary {
  cityId: string;
  score: number;
  distance: number;
  time: number;
  answered: number;
  missed: number;
  collisions: number;
  grannies: number;
  screenTime: number;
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

export const emptyProgress = (): Progress => ({ scores: {}, totals: emptyTotals() });

/** Meilleur score d'une ville, 0 si elle n'a jamais été jouée. */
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

/** Une partie infinie se termine. `rank` : sa place dans le classement de la ville. */
export function recordRun(
  progress: Progress,
  run: RunSummary,
): { progress: Progress; rank: number | null } {
  const { scores, rank } = rankScore(progress.scores[run.cityId] ?? [], run.score);
  return {
    progress: {
      ...progress,
      scores: { ...progress.scores, [run.cityId]: scores },
      totals: addToTotals(progress.totals, run),
    },
    rank,
  };
}
