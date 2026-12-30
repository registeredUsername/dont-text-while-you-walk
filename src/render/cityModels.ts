import { GAME_CONFIG } from '@/config/gameConfig';
import { passageItems, type GameContent } from '@/content/loadContent';
import type { ObstacleDef } from '@/content/schemas';
import { ARRIVALS, ASSET_MANIFEST, GIFT_BOX } from './assetManifest';
import { ENDING_MODELS } from './Lookout';
import { HANDS_MODEL } from './PhoneHands';
import { forgetModels, loadModels } from './street3d/models';
import { LOST_PHONE_MODEL } from './street3d/PlayerFall';
import { HANDLEBAR_MODEL } from './street3d/Ride';
import { forgetScenery } from './street3d/Scenery';
import { PLAIN_GROUND, sceneryModels } from './street3d/streetSets';

/** Ce qui sert partout, et ne se recharge jamais. */
export const CORE_MODELS: readonly string[] = [
  HANDS_MODEL,
  LOST_PHONE_MODEL,
  HANDLEBAR_MODEL,
  PLAIN_GROUND,
  GIFT_BOX,
];

/** Tout ce qu'on peut croiser dans une ville : ses rues, ses finals, son passage, les boosts. */
function obstaclesOf({ cities, obstacles, tutorial }: GameContent, cityId: string): ObstacleDef[] {
  const city = cities.get(cityId);
  if (!city) return [];
  const patterns = [
    ...city.patterns,
    ...city.levels.flatMap((level) => level.finale?.patterns ?? []),
  ];
  const { passage } = city;
  const ids = new Set([
    ...patterns.flatMap(({ spawns }) => spawns.map(({ obstacle }) => obstacle)),
    ...tutorial.flatMap(({ obstacle }) => obstacle ?? []),
    ...(passage ? [...passageItems(passage), ...Object.values(GAME_CONFIG.bonus.gifts)] : []),
  ]);
  return [...obstacles.values()].filter(({ id, effect }) => ids.has(id) || effect?.boost);
}

/** Les modèles qu'il faut pour jouer dans une ville, monde secret compris. Et la fin, dans la dernière. */
export function cityModels(content: GameContent, cityId: string): string[] {
  const city = content.cities.get(cityId);
  const world = city?.passage?.world;
  return [
    ...new Set([
      ...sceneryModels(cityId),
      ...(world ? sceneryModels(world) : []),
      ...(cityId === content.cityOrder.at(-1) ? ENDING_MODELS : []),
      ...(city?.levels ?? []).flatMap(({ arrival }) => ARRIVALS[`arrival.${arrival}`] ?? []),
      ...obstaclesOf(content, cityId).flatMap(({ assetKey }) => {
        const entry = ASSET_MANIFEST[assetKey];
        return entry?.type === 'model' ? [entry.url] : [];
      }),
    ]),
  ];
}

/** Charge ce qu'il faut pour une ville. Rien à faire si on y est déjà. */
export const loadCity = (
  content: GameContent,
  cityId: string,
  onProgress?: (part: number) => void,
): Promise<void> => loadModels([...CORE_MODELS, ...cityModels(content, cityId)], onProgress);

/**
 * Une ville à la fois : rend la mémoire des autres. Le téléphone ne garde que ce qui se voit, quel que
 * soit le nombre de villes du jeu.
 */
export function forgetOtherCities(content: GameContent, cityId: string): void {
  forgetScenery([cityId, content.cities.get(cityId)?.passage?.world ?? '']);
  forgetModels([...CORE_MODELS, ...cityModels(content, cityId)]);
}
