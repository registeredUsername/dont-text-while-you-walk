import type Phaser from 'phaser';
import { STRINGS } from '@/i18n/fr';
import { getSettings } from '@/platform/settings';
import { PHONE, VIEW } from '@/render/layout';
import { GRIP } from '@/render/PhoneHands';
import { drawing, h } from './dom';
import { holdingHand } from './hands';
import { CRACK, ICONS } from './icons';

/** Marges de l'écran dans le téléphone, les mêmes que celles de PhoneView. */
const INSET = 18;
/** Ce qui dépasse du bas de l'écran du jeu : une page s'arrête avant. */
const HIDDEN = PHONE.upTop + PHONE.height - INSET - VIEW.height;

export interface PhoneOptions {
  /** L'écran est fêlé : le téléphone a fini sur le trottoir. */
  cracked?: boolean;
  /** Heure affichée. Par défaut, celle du vrai téléphone. */
  clock?: string;
  /** Batterie (%). Elle ne bouge jamais, sauf à la toute fin. */
  battery?: number;
}

/**
 * Le téléphone des menus, en HTML : même cadre, même place et même main que pendant la partie. Ses
 * pages sont les « applis » du jeu.
 */
export class Phone {
  readonly element: HTMLElement;
  private readonly page = h('main', { class: 'page', style: `--hidden:${HIDDEN}px` });
  private readonly clock = h('time');
  private readonly fixedClock: string | undefined;

  constructor(
    textures: Phaser.Textures.TextureManager,
    { cracked = false, clock, battery = 87 }: PhoneOptions = {},
  ) {
    this.fixedClock = clock;
    const width = PHONE.width - INSET * 2;
    const height = PHONE.height - INSET * 2;
    const screen = h(
      'div',
      {
        class: 'screen',
        style: `inset:${INSET}px auto auto ${INSET}px;width:${width}px;height:${height}px`,
      },
      h(
        'div',
        { class: 'status' },
        this.clock,
        h('i', { class: 'pill' }),
        h('span', {}, `5G ▮▮▮ ${battery}%`),
      ),
      this.page,
      cracked && drawing(CRACK, 'crack'),
    );
    this.element = h(
      'div',
      {
        class: 'phone',
        style: `width:${PHONE.width}px;height:${PHONE.height}px;top:${PHONE.upTop}px`,
      },
      holdingHand(textures, 'behind'),
      h('div', { class: 'body' }, screen),
      holdingHand(textures, 'front'),
    );
    this.setLeftHanded(getSettings().leftHanded);
  }

  /** Mode gaucher : c'est la main droite qui tient. */
  setLeftHanded(leftHanded: boolean): void {
    this.element.classList.toggle('left-handed', leftHanded);
  }

  /** Affiche une page, à la place de la précédente. */
  show(...content: Node[]): void {
    this.page.replaceChildren(...content);
    this.page.scrollTop = 0;
    this.setClock(this.fixedClock ?? currentTime());
  }

  /** Fait défiler la page jusqu'à cet élément, juste sous l'en-tête. */
  reveal(element: HTMLElement): void {
    const header = this.page.querySelector<HTMLElement>('.app-header');
    this.page.scrollTop = element.offsetTop - (header?.offsetHeight ?? 0) - 8;
  }

  setClock(time: string): void {
    this.clock.textContent = time;
  }

  /** Le téléphone se baisse, et la main le reprend plus haut : la même pose qu'au début d'une partie. */
  async lower(duration = 260): Promise<void> {
    const hands = [...this.element.querySelectorAll('.hand')];
    await Promise.all([
      slide(this.element, PHONE.downTop - PHONE.upTop, duration),
      ...hands.map((hand) => slide(hand, GRIP.down - GRIP.up, duration)),
    ]).catch(() => undefined);
  }

  /** On le range : il quitte l'écran, avec la main. */
  async leave(duration: number): Promise<void> {
    await slide(this.element, VIEW.height, duration).catch(() => undefined);
  }
}

/** Fait glisser un élément vers le bas (px, ms). « Moins de secousses » : il y est tout de suite. */
const slide = (element: Element, distance: number, duration: number): Promise<Animation> =>
  element.animate(
    { transform: ['none', `translateY(${distance}px)`] },
    { duration: getSettings().calm ? 1 : duration, easing: 'ease-in-out', fill: 'forwards' },
  ).finished;

/** L'en-tête d'une appli : son nom, et le retour à l'accueil. */
export function appHeader(title: string, onBack: () => void): HTMLElement {
  return h(
    'header',
    { class: 'app-header' },
    h(
      'button',
      { class: 'back', 'aria-label': STRINGS.back, onclick: onBack },
      drawing(ICONS.back),
    ),
    h('h1', {}, title),
  );
}

/** L'heure du vrai téléphone, celui que tient le joueur. */
function currentTime(): string {
  const now = new Date();
  return `${now.getHours()}:${String(now.getMinutes()).padStart(2, '0')}`;
}
