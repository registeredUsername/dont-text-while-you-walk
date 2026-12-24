import type { CityDef, PassageDef } from '@/content/schemas';
import type { Access, Progress } from '@/core/progress';
import { STRINGS } from '@/i18n/fr';
import { h } from '../dom';
import { placePicture } from '../picture';

const { photos } = STRINGS;

interface PhotosOptions {
  cities: readonly CityDef[];
  progress: Progress;
  access: Access;
}

/** L'appli Photos : un souvenir par passage secret trouvé, un indice pour les autres. */
export function photosPage({ cities, progress, access }: PhotosOptions): HTMLElement {
  const places = cities.flatMap((city) => (city.passage ? [{ city, passage: city.passage }] : []));
  return h(
    'div',
    { class: 'photos' },
    h('p', { class: 'tip' }, photos.tip),
    ...places.map(({ city, passage }) =>
      progress.passages.includes(city.id)
        ? found(city, passage)
        : missing(city, access.cities.has(city.id) ? passage.hint : photos.locked),
    ),
  );
}

const found = (city: CityDef, { name, text, world }: PassageDef): HTMLElement =>
  h(
    'section',
    { class: 'card photo' },
    placePicture(world),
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
