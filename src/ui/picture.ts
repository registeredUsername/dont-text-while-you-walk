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
