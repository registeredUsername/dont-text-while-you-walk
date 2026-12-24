import type { CityDef, PassageDef } from '@/content/schemas';
import type { Access, Progress } from '@/core/progress';
import { STRINGS } from '@/i18n/fr';
import { h } from '../dom';
import { picture } from './home';

const { photos } = STRINGS;

interface PhotosOptions {
  cities: readonly CityDef[];
  progress: Progress;
  access: Access;
  pictureOf: (placeId: string) => HTMLCanvasElement | undefined;
}

/** L'appli Photos : un souvenir par passage secret trouvé, un indice pour les autres. */
export function photosPage({ cities, progress, access, pictureOf }: PhotosOptions): HTMLElement {
  const places = cities.flatMap((city) => (city.passage ? [{ city, passage: city.passage }] : []));
  return h(
    'div',
    { class: 'photos' },
    h('p', { class: 'tip' }, photos.tip),
    ...places.map(({ city, passage }) =>
      progress.passages.includes(city.id)
        ? found(city, passage, pictureOf(passage.world))
        : missing(city, access.cities.has(city.id) ? passage.hint : photos.locked),
    ),
  );
}

const found = (city: CityDef, { name, text }: PassageDef, view?: HTMLCanvasElement): HTMLElement =>
  h(
    'section',
    { class: 'card photo' },
    view && picture(view),
    h('p', { class: 'kicker' }, city.name),
    h('h2', {}, name),
    h('p', { class: 'text' }, text),
  );

const missing = (city: CityDef, hint: string): HTMLElement =>
  h(
    'section',
    { class: 'card photo missing' },
    h('div', { class: 'blank', 'aria-hidden': 'true' }, '?'),
    h('p', { class: 'kicker' }, city.name),
    h('h2', {}, photos.missing),
    h('p', { class: 'text' }, hint),
  );
