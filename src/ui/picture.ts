import { h } from './dom';

/**
 * La vue d'une ville ou d'un monde secret. Des images toutes faites (public/assets/places) : le menu
 * montre toutes les villes sans charger leurs modèles. Pour les refaire : tools/pictures.html.
 */
export const placePicture = (placeId: string): HTMLImageElement =>
  h('img', {
    class: 'picture',
    src: `${import.meta.env.BASE_URL}assets/places/${placeId}.webp`,
    alt: '',
    width: 912,
    height: 400,
    decoding: 'async',
  });

/** Un souvenir rapporté d'un monde secret, tiré de son modèle avec la même page. */
export const souvenirPicture = (souvenirId: string): HTMLImageElement =>
  h('img', { src: souvenirFile(souvenirId), alt: '', width: 240, height: 240, decoding: 'async' });

export const souvenirFile = (souvenirId: string): string =>
  `${import.meta.env.BASE_URL}assets/souvenirs/${souvenirId.replace('souvenir-', '')}.webp`;
