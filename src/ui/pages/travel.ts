import type { CityDef } from '@/content/schemas';
import { STRINGS } from '@/i18n/fr';
import { h } from '../dom';
import { placePicture } from '../picture';

/** Le temps d'arriver dans une autre ville : où l'on va, et une barre qui avance. */
export function travelCard(city: CityDef): {
  element: HTMLElement;
  progress: (part: number) => void;
} {
  const bar = h('i');
  const element = h(
    'section',
    { class: 'travel', role: 'status' },
    h(
      'div',
      { class: 'card' },
      placePicture(city.id),
      h('p', { class: 'kicker' }, STRINGS.travelTo),
      h('h1', {}, city.name),
      h('div', { class: 'bar' }, bar),
    ),
  );
  return { element, progress: (part) => (bar.style.width = `${Math.round(part * 100)}%`) };
}
