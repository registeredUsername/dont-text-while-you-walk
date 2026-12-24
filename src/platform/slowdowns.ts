import { z } from 'zod';
import { loadText, saveText } from './storage';

/**
 * Le carnet des ralentissements. Un ralentissement arrive une fois, et on ne sait plus où : le jeu le
 * note tout seul, et les réglages de test le montrent.
 */
const slowdownSchema = z.object({
  /** Nom de la ville, et seconde du trajet. */
  place: z.string(),
  time: z.number(),
  /** Rythme mesuré (images/s). */
  fps: z.number(),
});
export type Slowdown = z.infer<typeof slowdownSchema>;

const KEY = 'slowdowns';
const KEPT = 6;

export function loadSlowdowns(): Slowdown[] {
  try {
    return z.array(slowdownSchema).parse(JSON.parse(loadText(KEY) ?? '[]'));
  } catch {
    return [];
  }
}

/** Ajoute une ligne en tête du carnet. */
export function noteSlowdown(slowdown: Slowdown): void {
  saveText(KEY, JSON.stringify([slowdown, ...loadSlowdowns()].slice(0, KEPT)));
}
