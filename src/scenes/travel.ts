import type Phaser from 'phaser';
import type { GameContent } from '@/content/loadContent';
import { accessOf, fullAccess, nextLevel, type Access } from '@/core/progress';
import { getProgress } from '@/platform/save';
import { loadText, saveText } from '@/platform/storage';
import { loadUnlockAll } from '@/platform/testSettings';
import { forgetOtherCities, loadCity } from '@/render/cityModels';
import { mount } from '@/ui/layer';
import { travelCard } from '@/ui/pages/travel';
import { REGISTRY, SCENES } from './keys';

/** Mémorisé sur l'appareil : la dernière ville jouée. */
const LAST_CITY = 'lastCity';
/** Un chargement plus court que ça (ms) passe inaperçu. Au-delà, on dit au joueur où il va. */
const SHOW_AFTER = 220;

let travelling = false;

interface Destination {
  key: (typeof SCENES)[keyof typeof SCENES];
  /** La ville qu'on verra : ses modèles seront prêts. */
  cityId: string;
  data?: object;
}

/** Ce que le joueur a débloqué, ou tout, pour les testeurs. */
export const currentAccess = (content: GameContent): Access =>
  loadUnlockAll() ? fullAccess(content) : accessOf(content, getProgress());

/** Là où part le prochain trajet, sinon la dernière ville jouée. */
export function cityAhead(content: GameContent): string {
  const next = nextLevel(content, getProgress(), currentAccess(content));
  const city = next?.cityId ?? loadText(LAST_CITY) ?? '';
  return content.cities.has(city) ? city : (content.cityOrder[0] ?? '');
}

/**
 * Change de scène, en passant par le chargement de la ville s'il le faut. `farewell` : ce que l'écran
 * qu'on quitte fait en attendant. `before` : juste avant de partir.
 */
export async function travel(
  from: Phaser.Scene,
  { key, cityId, data }: Destination,
  { farewell, before }: { farewell?: () => Promise<void>; before?: () => void } = {},
): Promise<void> {
  if (travelling) return;
  travelling = true;
  const content = from.registry.get(REGISTRY.content) as GameContent;
  const card = travelCard(content.cities.get(cityId)!);
  const timer = setTimeout(() => mount(from, card.element), SHOW_AFTER);
  try {
    await Promise.all([farewell?.(), loadCity(content, cityId, card.progress)]);
  } finally {
    clearTimeout(timer);
    travelling = false;
  }
  if (key === SCENES.game) saveText(LAST_CITY, cityId);
  // La mémoire des autres villes se rend une fois leur rue fermée.
  from.events.once('shutdown', () => forgetOtherCities(content, cityId));
  before?.();
  from.scene.start(key, data);
}
