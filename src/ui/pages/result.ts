import type { GameStats } from '@/core/types';
import { STRINGS } from '@/i18n/fr';
import { formatNumber, h } from '../dom';
import { button, statList } from '../widgets';
import { formatDistance, ranking } from './records';

const { result } = STRINGS;

export interface ResultView {
  /** Le verdict, drôle : « Zombie du scroll ». */
  title: string;
  score: number;
  /** Sous le score : un record, ou la meilleure marque. */
  comment: string;
  /** Ce que cette partie a ouvert. */
  news: readonly string[];
  /** Classement de la ville, et place de cette partie. */
  scores: readonly number[];
  rank: number | null;
  distance: number;
  time: number;
  stats: GameStats;
  replay: () => void;
  quit: () => void;
}

/** Le bilan d'une partie infinie, sur un téléphone qui a souffert. */
export function resultPage(view: ResultView): HTMLElement {
  const { stats, time } = view;
  const screenRatio = time > 0 ? stats.screenTime / time : 0;
  return h(
    'div',
    { class: 'result' },
    h('p', { class: 'kicker' }, STRINGS.gameOver),
    h('h1', {}, view.title),
    h('p', { class: `score${view.rank === 1 ? ' record' : ''}` }, formatNumber(view.score)),
    h('p', { class: 'comment' }, view.comment),
    ...view.news.map((news) => h('p', { class: 'news' }, news)),
    view.scores.length > 1 && ranking(view.scores, view.rank),
    statList([
      [result.distance, formatDistance(view.distance)],
      [result.answered, formatNumber(stats.notificationsAnswered)],
      [result.missed, formatNumber(stats.notificationsMissed + stats.notificationsWrong)],
      [result.collisions, formatNumber(stats.collisions)],
      [result.screenTime, `${Math.round(screenRatio * 100)} %`],
    ]),
    h(
      'div',
      { class: 'actions' },
      button(STRINGS.retry, view.replay, { look: 'main', icon: 'replay' }),
      button(STRINGS.menu, view.quit),
    ),
  );
}
