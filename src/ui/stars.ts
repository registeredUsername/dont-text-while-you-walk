import { STARS, type Star } from '@/core/progress';
import { STRINGS } from '@/i18n/fr';
import { drawing, h } from './dom';
import { ICONS } from './icons';

/** Les trois étoiles d'un niveau, pleines ou vides, toujours dans le même ordre. */
export const starRow = (won: readonly Star[], className = ''): HTMLElement =>
  h(
    'span',
    {
      class: `stars ${className}`,
      role: 'img',
      'aria-label': STRINGS.starCount(won.length, STARS.length),
    },
    ...STARS.map((star) => drawing(ICONS.star, won.includes(star) ? 'won' : '')),
  );
