import type Phaser from 'phaser';
import { PHONE, VIEW } from '@/render/layout';
import { h } from './dom';
import './ui.css';

/**
 * Les menus sont en HTML, dans un calque posé sur le jeu et à la même échelle : 1 px y vaut 1 px du
 * jeu, et le texte reste net sur tous les écrans. Voir docs/adr/0003-menus-en-html.md.
 */
let layer: HTMLElement | undefined;

function getLayer(scale: Phaser.Scale.ScaleManager): HTMLElement {
  if (layer) return layer;
  const created = h('div', { class: 'ui' });
  created.style.width = `${VIEW.width}px`;
  created.style.height = `${VIEW.height}px`;
  created.style.setProperty('--phone-top', `${PHONE.upTop}px`);
  scale.canvas.parentElement?.append(created);
  // Phaser écoute toute la page : sans ça, toucher un bouton du menu toucherait aussi ce qui se
  // trouve dessous dans le jeu (« Passer » l'intro passait aussi le tutoriel).
  for (const type of ['touchstart', 'mousedown']) {
    created.addEventListener(type, (event) => event.stopPropagation(), { passive: true });
  }
  const fit = (): void => {
    const canvas = scale.canvas.getBoundingClientRect();
    const parent = created.parentElement?.getBoundingClientRect();
    const left = canvas.left - (parent?.left ?? 0);
    const top = canvas.top - (parent?.top ?? 0);
    created.style.transform = `translate(${left}px, ${top}px) scale(${canvas.width / VIEW.width})`;
  };
  scale.on('resize', fit);
  fit();
  return (layer = created);
}

/** Affiche un élément tant que la scène est ouverte. */
export function mount(scene: Phaser.Scene, element: HTMLElement): void {
  getLayer(scene.scale).append(element);
  scene.events.once('shutdown', () => element.remove());
}
