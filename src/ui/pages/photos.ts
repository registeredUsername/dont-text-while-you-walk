import type { GameContent } from '@/content/loadContent';
import type { CityDef, PassageDef } from '@/content/schemas';
import type { Access, Progress } from '@/core/progress';
import { STRINGS } from '@/i18n/fr';
import { h } from '../dom';
import { placePicture, souvenirPicture } from '../picture';

const { photos } = STRINGS;

interface PhotosOptions {
  content: Pick<GameContent, 'cities' | 'cityOrder' | 'obstacles'>;
  progress: Progress;
  access: Access;
}

/** L'appli Photos : un lieu et un souvenir par passage secret trouvé, un indice pour les autres. */
export function photosPage({ content, progress, access }: PhotosOptions): HTMLElement {
  const cities = content.cityOrder.flatMap((id) => content.cities.get(id) ?? []);
  return h(
    'div',
    { class: 'photos' },
    h('p', { class: 'tip' }, photos.tip),
    ...cities.flatMap((city) => {
      const { id, passage } = city;
      if (!passage) return [];
      if (!progress.passages.includes(id)) {
        return [missing(city, access.cities.has(id) ? passage.hint : photos.locked)];
      }
      const name = content.obstacles.get(passage.souvenir)?.label ?? '';
      return [found(city, passage, progress.souvenirs.includes(id) ? name : undefined)];
    }),
  );
}

const found = (city: CityDef, passage: PassageDef, souvenir: string | undefined): HTMLElement =>
  h(
    'section',
    { class: 'card photo' },
    placePicture(passage.world),
    h('p', { class: 'kicker' }, city.name),
    h('h2', {}, passage.name),
    h('p', { class: 'text' }, passage.text),
    souvenir
      ? h(
          'div',
          { class: 'souvenir' },
          souvenirPicture(passage.souvenir),
          h('p', {}, h('strong', {}, souvenir), passage.souvenirText),
        )
      : h(
          'div',
          { class: 'souvenir none' },
          h('i', { 'aria-hidden': 'true' }, '?'),
          h('p', {}, photos.noSouvenir),
        ),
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
