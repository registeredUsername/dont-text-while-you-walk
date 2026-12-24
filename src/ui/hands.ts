import type Phaser from 'phaser';
import { handPlaces, type HandPart } from '@/render/PhoneHands';
import { h } from './dom';

/** La main qui tient le téléphone des menus : les mêmes images qu'en jeu, à la même place. */
export function holdingHand(
  textures: Phaser.Textures.TextureManager,
  layer: 'behind' | 'front',
): HTMLElement {
  const parts: HandPart[] = layer === 'behind' ? ['arm'] : ['thumb', 'fingers'];
  const images = parts.flatMap((part) => {
    const place = handPlaces(textures, part);
    if (!place) return [];
    const { source, x, y } = place;
    const canvas = h('canvas', {
      width: source.width,
      height: source.height,
      style: `left:${x}px;top:${y}px`,
    });
    canvas.getContext('2d')?.drawImage(source, 0, 0);
    return [canvas];
  });
  return h('div', { class: `hand ${layer}`, 'aria-hidden': 'true' }, ...images);
}

/** L'index du joueur, dont le bout est à l'origine de l'élément : le déplacer suffit à viser. */
export function pointingHand(textures: Phaser.Textures.TextureManager): HTMLElement {
  const finger = h('div', { class: 'finger', 'aria-hidden': 'true' });
  const place = handPlaces(textures, 'pointer');
  if (place) {
    const { source, x, y } = place;
    const canvas = h('canvas', {
      width: source.width,
      height: source.height,
      style: `left:${x}px;top:${y}px`,
    });
    canvas.getContext('2d')?.drawImage(source, 0, 0);
    finger.append(canvas);
  }
  return finger;
}
