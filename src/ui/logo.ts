import { STRINGS } from '@/i18n/fr';
import { drawing, h } from './dom';
import { LEGS } from './icons';

/** Le titre du jeu : une bulle de message qui marche sur le bord du téléphone. */
export const logo = (): HTMLElement =>
  h(
    'div',
    { class: 'logo', role: 'img', 'aria-label': STRINGS.title.replace('\n', ' ') },
    h('div', { class: 'bubble' }, ...STRINGS.title.split('\n').map((line) => h('span', {}, line))),
    drawing(LEGS, 'legs'),
  );
