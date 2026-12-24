import type Phaser from 'phaser';
import { STRINGS } from '@/i18n/fr';
import { getSettings } from '@/platform/settings';
import { PHONE, VIEW } from '@/render/layout';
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
}

/**
 * Le téléphone des menus, en HTML : même cadre, même place et même main que pendant la partie. Ses
 * pages sont les « applis » du jeu.
 */
export class Phone {
  readonly element: HTMLElement;
  private readonly page = h('main', { class: 'page', style: `--hidden:${HIDDEN}px` });
  private readonly clock = h('time', {}, currentTime());

  constructor(textures: Phaser.Textures.TextureManager, { cracked = false }: PhoneOptions = {}) {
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
        h('span', {}, '5G ▮▮▮ 87%'),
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
    this.clock.textContent = currentTime();
  }

  /** Le téléphone se baisse, comme au début d'une partie. */
  async lower(): Promise<void> {
    if (getSettings().calm) return;
    const distance = PHONE.downTop - PHONE.upTop;
    const { finished } = this.element.animate(
      { transform: ['none', `translateY(${distance}px)`] },
      { duration: 260, easing: 'cubic-bezier(.4, 0, .8, .4)', fill: 'forwards' },
    );
    await finished.catch(() => undefined);
  }
}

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
