import type { CityDef } from '@/content/schemas';
import type { Progress } from '@/core/progress';
import { STRINGS } from '@/i18n/fr';
import { METERS_PER_UNIT } from '@/render/layout';
import { formatNumber, h } from '../dom';
import { statList } from '../widgets';

const { records } = STRINGS;

/** L'appli Records : les meilleurs scores de chaque ville, et le total d'une vie de marcheur. */
export function recordsPage(cities: readonly CityDef[], progress: Progress): HTMLElement {
  const { totals } = progress;
  const played = cities.filter((city) => (progress.scores[city.id]?.length ?? 0) > 0);
  const share = totals.time > 0 ? Math.round((totals.screenTime / totals.time) * 100) : 0;
  return h(
    'div',
    { class: 'records' },
    ...played.map((city) =>
      h(
        'section',
        { class: 'card' },
        h('h2', {}, city.name),
        ranking(progress.scores[city.id] ?? []),
      ),
    ),
    played.length === 0 && h('p', { class: 'card empty' }, records.empty),
    h('h2', { class: 'section' }, records.lifetime),
    statList([
      [records.runs, formatNumber(totals.runs)],
      [records.distance, formatDistance(totals.distance)],
      [records.answered, formatNumber(totals.answered)],
      [records.missed, formatNumber(totals.missed)],
      [records.collisions, formatNumber(totals.collisions)],
      [records.grannies, formatNumber(totals.grannies)],
      [records.screen, `${share} %`],
    ]),
  );
}

/** Les meilleurs scores. `fresh` : la place de celui qu'on vient de faire. */
export const ranking = (scores: readonly number[], fresh?: number | null): HTMLElement =>
  h(
    'ol',
    { class: 'ranking' },
    ...scores.map((score, i) =>
      h('li', { class: fresh === i + 1 ? 'fresh' : undefined }, h('span', {}, formatNumber(score))),
    ),
  );

/** Des unités de jeu aux mètres, puis aux kilomètres. */
export function formatDistance(units: number): string {
  const meters = units * METERS_PER_UNIT;
  return meters < 10_000
    ? `${formatNumber(meters)} m`
    : `${(meters / 1000).toFixed(1).replace('.', ',')} km`;
}
