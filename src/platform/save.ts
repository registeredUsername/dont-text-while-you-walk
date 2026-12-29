import { z } from 'zod';
import { emptyProgress, emptyTotals, STARS, TOP_SCORES, type Progress } from '@/core/progress';
import { loadNumber, loadText, saveText } from './storage';

/**
 * La progression du joueur, gardée sur son appareil en un seul morceau de JSON. Chaque champ se
 * répare tout seul : un morceau abîmé, ou absent d'une ancienne version, repart de zéro sans
 * emporter le reste. Ajouter un champ ne demande donc rien de plus que de l'ajouter ici.
 */
const KEY = 'progress';

const count = z.number().nonnegative().catch(0);
const progressSchema = z.object({
  scores: z.record(z.string(), z.array(z.number().positive()).max(TOP_SCORES)).catch({}),
  levels: z.record(z.string(), z.object({ stars: z.array(z.enum(STARS)), best: count })).catch({}),
  passages: z.array(z.string()).catch([]),
  souvenirs: z.array(z.string()).catch([]),
  totals: z
    .object({
      runs: count,
      distance: count,
      answered: count,
      missed: count,
      collisions: count,
      grannies: count,
      time: count,
      screenTime: count,
    })
    .catch(emptyTotals()),
});

let current: Progress | undefined;

/** La progression en cours. À relire à chaque usage. */
export function getProgress(): Progress {
  current ??= parseProgress(loadText(KEY)) ?? importOldRecords();
  return current;
}

export function setProgress(progress: Progress): void {
  current = progress;
  saveText(KEY, JSON.stringify(progress));
}

/** Efface tout, records compris. Les réglages, eux, ne bougent pas. */
export function resetProgress(): void {
  setProgress(emptyProgress());
}

/** Relit une sauvegarde. null si elle n'existe pas ou n'est pas lisible. */
export function parseProgress(raw: string | null): Progress | null {
  if (raw === null) return null;
  try {
    const result = progressSchema.safeParse(JSON.parse(raw));
    return result.success ? result.data : null;
  } catch {
    return null;
  }
}

/** Avant la version 0.2, seul le record de chaque ville était gardé, dans une clé à lui. */
function importOldRecords(): Progress {
  const scores: Record<string, number[]> = {};
  for (const cityId of ['geneva', 'new-york']) {
    const best = loadNumber(`best:${cityId}`);
    if (best > 0) scores[cityId] = [best];
  }
  return { ...emptyProgress(), scores };
}

/** Demande au navigateur de ne pas faire le ménage dans nos données quand la place manque. */
export function keepStorage(): void {
  void navigator.storage?.persist?.().catch(() => false);
}
