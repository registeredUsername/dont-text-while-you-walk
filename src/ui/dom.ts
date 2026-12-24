import { typeset } from '@/i18n/typography';

type Child = Node | string | number | false | null | undefined;

/** Attributs HTML, plus `onclick`. Une valeur false, null ou undefined n'est pas posée. */
interface Props {
  class?: string;
  style?: string;
  onclick?: () => void;
  [attribute: string]: unknown;
}

/** Crée un élément : `h('p', { class: 'note' }, 'Bonjour ', nom)`. */
export function h<K extends keyof HTMLElementTagNameMap>(
  tag: K,
  props: Props = {},
  ...children: Child[]
): HTMLElementTagNameMap[K] {
  const element = document.createElement(tag);
  const { onclick, ...attributes } = props;
  if (onclick) element.addEventListener('click', onclick);
  for (const [name, value] of Object.entries(attributes)) {
    if (value === false || value === null || value === undefined) continue;
    element.setAttribute(name, value === true ? '' : String(value));
  }
  for (const child of children) {
    if (child === false || child === null || child === undefined) continue;
    element.append(child instanceof Node ? child : typeset(String(child)));
  }
  return element;
}

/** Un dessin SVG de src/ui/icons.ts. Décoratif : le texte à côté dit la même chose. */
export function drawing(markup: string, className = ''): SVGElement {
  const template = document.createElement('template');
  template.innerHTML = markup.trim();
  const svg = template.content.firstElementChild as SVGElement;
  svg.setAttribute('aria-hidden', 'true');
  if (className) svg.setAttribute('class', className);
  return svg;
}

/** 12345 → « 12 345 ». */
export const formatNumber = (value: number): string =>
  Math.round(value)
    .toLocaleString('fr-CH')
    .replace(/[’'\u202f]/g, '\u00a0');
