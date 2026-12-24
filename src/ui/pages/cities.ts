import type { CityDef } from '@/content/schemas';
import { bestScore, type Progress } from '@/core/progress';
import { STRINGS } from '@/i18n/fr';
import { formatNumber, h } from '../dom';
import { button } from '../widgets';
import { picture } from './home';

/** L'appli Plan : où aller marcher. */
export function citiesPage(
  cities: readonly CityDef[],
  progress: Progress,
  pictureOf: (cityId: string) => HTMLCanvasElement | undefined,
  start: (cityId: string) => void,
): HTMLElement {
  return h(
    'div',
    { class: 'cities' },
    ...cities.map((city) => {
      const view = pictureOf(city.id);
      const best = bestScore(progress, city.id);
      return h(
        'section',
        { class: 'card city' },
        view && picture(view),
        h('h2', {}, city.name),
        h('p', {}, best > 0 ? `${STRINGS.best} : ${formatNumber(best)}` : city.description),
        button(STRINGS.endless, () => start(city.id), { look: 'main', small: true }),
      );
    }),
  );
}
