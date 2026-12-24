import type { CityDef, LevelDef } from '@/content/schemas';
import { bestScore, STARS, starsOf, type Access, type Progress } from '@/core/progress';
import { STRINGS } from '@/i18n/fr';
import { drawing, formatNumber, h } from '../dom';
import { ICONS } from '../icons';
import { starRow } from '../stars';
import { picture } from './home';

interface CitiesOptions {
  cities: readonly CityDef[];
  progress: Progress;
  access: Access;
  pictureOf: (cityId: string) => HTMLCanvasElement | undefined;
  onLevel: (city: CityDef, level: LevelDef) => void;
  onEndless: (city: CityDef) => void;
}

/** L'appli Plan : les villes, leurs niveaux, et ce qu'il reste à ouvrir. */
export function citiesPage(options: CitiesOptions): HTMLElement {
  const { cities, access } = options;
  return h(
    'div',
    { class: 'cities' },
    ...cities.map((city, i) =>
      access.cities.has(city.id)
        ? openCity(city, options)
        : lockedCity(city, cities[i - 1], options.pictureOf(city.id)),
    ),
    h('p', { class: 'more' }, STRINGS.moreCities),
  );
}

function openCity(city: CityDef, options: CitiesOptions): HTMLElement {
  const { progress, access, pictureOf, onLevel, onEndless } = options;
  const view = pictureOf(city.id);
  const count = city.levels.reduce((sum, { id }) => sum + starsOf(progress, id).length, 0);
  const total = city.levels.length * STARS.length;
  const best = bestScore(progress, city.id);
  return h(
    'section',
    { class: 'card city' },
    view && picture(view),
    h(
      'header',
      {},
      h('h2', {}, city.name),
      h('span', { class: 'total' }, drawing(ICONS.star), `${count} / ${total}`),
    ),
    h(
      'ol',
      { class: 'levels' },
      ...city.levels.map((level, i) =>
        row({
          mark: String(i + 1),
          title: level.title,
          end: starRow(starsOf(progress, level.id)),
          open: access.levels.has(level.id),
          onOpen: () => onLevel(city, level),
        }),
      ),
      row({
        mark: '∞',
        title: STRINGS.endless,
        end: best > 0 ? formatNumber(best) : null,
        open: access.endless.has(city.id),
        onOpen: () => onEndless(city),
      }),
    ),
  );
}

interface Row {
  mark: string;
  title: string;
  end: HTMLElement | string | null;
  open: boolean;
  onOpen: () => void;
}

function row({ mark, title, end, open, onOpen }: Row): HTMLElement {
  const content = [
    h('span', { class: 'mark' }, mark),
    h('span', { class: 'title' }, title),
    open ? end : drawing(ICONS.lock, 'lock'),
  ];
  return h(
    'li',
    {},
    open
      ? h('button', { onclick: onOpen }, ...content)
      : h('div', { class: 'locked', 'aria-label': `${title}, ${STRINGS.locked}` }, ...content),
  );
}

function lockedCity(
  city: CityDef,
  previous: CityDef | undefined,
  view: HTMLCanvasElement | undefined,
): HTMLElement {
  return h(
    'section',
    { class: 'card city closed' },
    view && picture(view),
    h('header', {}, drawing(ICONS.lock), h('h2', {}, city.name)),
    h('p', {}, previous ? STRINGS.unlockCity(previous.name) : ''),
  );
}
