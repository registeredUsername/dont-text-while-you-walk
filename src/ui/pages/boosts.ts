import { GAME_CONFIG } from '@/config/gameConfig';
import type { BoostId } from '@/content/schemas';
import { BOOSTS, type Access } from '@/core/progress';
import { STRINGS } from '@/i18n/fr';
import { drawing, h } from '../dom';
import { ICONS, type IconName } from '../icons';

const LOOKS: Record<BoostId, { icon: IconName; color: string }> = {
  airplane: { icon: 'plane', color: '#f58634' },
  espresso: { icon: 'cup', color: '#a5673f' },
  scooter: { icon: 'scooter', color: '#2fa6a0' },
};

/** L'appli Boosts : ce que chacun fait, et combien d'étoiles il faut pour le trouver en chemin. */
export function boostsPage(stars: number, access: Access): HTMLElement {
  return h(
    'div',
    { class: 'boosts' },
    h('p', { class: 'tip' }, STRINGS.boostsPage.tip),
    ...BOOSTS.map((id) => {
      const { name, effect } = STRINGS.boosts[id];
      const { stars: needed, seconds } = GAME_CONFIG.boosts[id];
      const { icon, color } = LOOKS[id];
      const open = access.boosts.has(id);
      return h(
        'section',
        { class: `card boost${open ? '' : ' closed'}` },
        h('span', { class: 'tile', style: `--tile:${color}` }, drawing(ICONS[icon])),
        h('div', {}, h('h2', {}, name), h('p', {}, effect)),
        open
          ? h('b', { class: 'seconds' }, `${seconds} s`)
          : h(
              'b',
              { class: 'needed' },
              drawing(ICONS.star),
              `${Math.min(stars, needed)}/${needed}`,
            ),
      );
    }),
  );
}
