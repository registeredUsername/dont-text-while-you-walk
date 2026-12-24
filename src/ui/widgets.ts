import { STRINGS } from '@/i18n/fr';
import { playSfx } from '@/platform/sfx';
import { drawing, h } from './dom';
import { ICONS, type IconName } from './icons';

interface ButtonOptions {
  icon?: IconName;
  /** `main` = l'action attendue, `plain` = une autre possibilité, `danger` = on efface. */
  look?: 'main' | 'plain' | 'danger';
  small?: boolean;
}

/** Une grosse touche, comme celles du pavé : elle s'enfonce sous le doigt. */
export function button(
  label: string,
  onclick: () => void,
  { icon, look = 'plain', small = false }: ButtonOptions = {},
): HTMLButtonElement {
  return h(
    'button',
    {
      class: `key ${look}${small ? ' small' : ''}`,
      onclick: () => {
        playSfx('key');
        onclick();
      },
    },
    icon && drawing(ICONS[icon]),
    h('span', {}, label),
  );
}

/** Une ligne de réglage. L'état se lit au texte et à la position, pas seulement à la couleur. */
export function switchRow(
  label: string,
  value: () => boolean,
  onToggle: () => void,
): HTMLButtonElement {
  const state = h('span', { class: 'state' });
  const row = h(
    'button',
    {
      class: 'switch',
      role: 'switch',
      onclick: () => {
        onToggle();
        refresh();
      },
    },
    h('span', { class: 'label' }, label),
    state,
    h('i', { class: 'track' }),
  );
  const refresh = (): void => {
    row.setAttribute('aria-checked', String(value()));
    state.textContent = value() ? STRINGS.yes : STRINGS.no;
  };
  refresh();
  return row;
}

/** Une ligne « nom ... valeur ». */
export const statRow = (label: string, value: string): HTMLElement =>
  h('div', { class: 'stat' }, h('dt', {}, label), h('dd', {}, value));

export const statList = (rows: Array<[string, string]>): HTMLElement =>
  h('dl', { class: 'card stats' }, ...rows.map(([label, value]) => statRow(label, value)));
