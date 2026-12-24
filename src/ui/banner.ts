import type Phaser from 'phaser';
import { h } from './dom';
import { mount } from './layer';

const ICON = `${import.meta.env.BASE_URL}icons/icon-192.png`;
/** Temps d'affichage : le bandeau suivant attend son tour. */
export const BANNER_MS = 3200;

let current: HTMLElement | undefined;

/** Une notification du jeu lui-même, en haut de l'écran : elle passe, et laisse jouer. */
export function announce(
  scene: Phaser.Scene,
  { kicker, title, text }: { kicker: string; title: string; text?: string },
): void {
  const card = h(
    'aside',
    { class: 'banner card' },
    h('img', { src: ICON, alt: '', width: 76, height: 76 }),
    h('p', {}, h('small', {}, kicker), h('strong', {}, title), text),
  );
  current?.remove(); // une seule à la fois
  current = card;
  mount(scene, card);
  scene.time.delayedCall(BANNER_MS, () => card.remove());
}
