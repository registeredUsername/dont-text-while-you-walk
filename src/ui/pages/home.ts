import { STRINGS } from '@/i18n/fr';
import { drawing, h } from '../dom';
import { ICONS, type IconName } from '../icons';
import { button } from '../widgets';

/** Une appli de l'écran d'accueil. */
export interface AppIcon {
  icon: IconName;
  label: string;
  color: string;
  /** Pastille rouge : quelque chose de nouveau à voir. */
  badge?: number;
  open: () => void;
}

export interface NextTrip {
  title: string;
  subtitle: string;
  picture?: HTMLCanvasElement;
  /** Ce qui s'affiche sous le titre : un record, des étoiles. */
  detail?: Node | string;
  start: () => void;
}

/** L'écran d'accueil du téléphone : le prochain trajet, et les applis du jeu. */
export function homePage(trip: NextTrip, apps: AppIcon[], banner?: HTMLElement): HTMLElement {
  return h(
    'div',
    { class: 'home' },
    banner,
    h(
      'section',
      { class: 'card trip' },
      trip.picture && picture(trip.picture),
      h('p', { class: 'kicker' }, trip.subtitle),
      h('h1', {}, trip.title),
      trip.detail ? h('p', { class: 'detail' }, trip.detail) : null,
      button(STRINGS.go, trip.start, { look: 'main', icon: 'play' }),
    ),
    h('nav', { class: 'apps' }, ...apps.map(appButton)),
  );
}

/** Une copie de l'image d'une ville : un même canvas ne peut être affiché qu'à un endroit. */
export function picture(source: HTMLCanvasElement): HTMLCanvasElement {
  const canvas = h('canvas', {
    class: 'picture',
    width: source.width,
    height: source.height,
    'aria-hidden': 'true',
  });
  canvas.getContext('2d')?.drawImage(source, 0, 0);
  return canvas;
}

function appButton({ icon, label, color, badge, open }: AppIcon): HTMLElement {
  return h(
    'button',
    { class: 'app', onclick: open },
    h('span', { class: 'tile', style: `--tile:${color}` }, drawing(ICONS[icon])),
    h('span', { class: 'name' }, label),
    badge ? h('span', { class: 'badge' }, badge) : null,
  );
}
