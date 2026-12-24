import type { CityDef, LevelDef } from '@/content/schemas';
import { STARS, starsOf, type Progress, type Star } from '@/core/progress';
import { STRINGS } from '@/i18n/fr';
import { drawing, formatNumber, h } from '../dom';
import { ICONS } from '../icons';
import { button } from '../widgets';
import { picture } from './home';

/** Où l'on en est : « Genève · 1/3 ». */
export const placeOf = (city: CityDef, level: LevelDef): string =>
  STRINGS.levelOf(city.name, city.levels.indexOf(level) + 1, city.levels.length);

/** Ce qu'il faut faire pour chaque étoile. */
export function goalOf(star: Star, level: LevelDef): string {
  const { goals } = STRINGS;
  return star === 'phone' ? goals.phone(Math.round(level.replies * 100)) : goals[star];
}

/** La fiche d'un niveau : la situation, les trois étoiles à gagner, et le départ. */
export function levelPage(
  city: CityDef,
  level: LevelDef,
  progress: Progress,
  view: HTMLCanvasElement | undefined,
  start: () => void,
): HTMLElement {
  const won = starsOf(progress, level.id);
  const best = progress.levels[level.id]?.best ?? 0;
  return h(
    'section',
    { class: `card level light-${level.light}` },
    view && picture(view),
    h('p', { class: 'kicker' }, placeOf(city, level)),
    h('h1', {}, level.title),
    h('p', { class: 'brief' }, level.brief),
    h(
      'ul',
      { class: 'goals' },
      ...STARS.map((star) =>
        h(
          'li',
          { class: won.includes(star) ? 'won' : undefined },
          drawing(ICONS.star),
          goalOf(star, level),
        ),
      ),
    ),
    best > 0 && h('p', { class: 'detail' }, `${STRINGS.best} : ${formatNumber(best)}`),
    button(STRINGS.go, start, { look: 'main', icon: 'play' }),
  );
}
