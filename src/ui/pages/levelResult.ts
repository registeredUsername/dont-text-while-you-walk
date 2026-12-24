import type { LevelDef } from '@/content/schemas';
import { replyRate, STARS, type Star } from '@/core/progress';
import type { GameStats } from '@/core/types';
import { STRINGS } from '@/i18n/fr';
import { drawing, formatNumber, h } from '../dom';
import { ICONS } from '../icons';
import { button } from '../widgets';
import { goalOf } from './level';

const { levelResult: words } = STRINGS;

export interface LevelResultView {
  /** Où : « Genève · 1/3 ». */
  place: string;
  level: LevelDef;
  arrived: boolean;
  /** Chemin parcouru, de 0 à 1. */
  progress: number;
  score: number;
  stats: GameStats;
  /** Étoiles méritées cette fois, et déjà gagnées avant. */
  earned: readonly Star[];
  before: readonly Star[];
  /** Ce qui vient de s'ouvrir : « New York débloquée ». */
  news: readonly string[];
  /** Le niveau suivant, s'il est ouvert. */
  next?: () => void;
  replay: () => void;
  quit: () => void;
}

/** Le bilan d'un niveau : arrivé ou pas, et chaque étoile expliquée. */
export function levelResultPage(view: LevelResultView): HTMLElement {
  const { arrived, level, next } = view;
  const percent = Math.floor(view.progress * 100);
  return h(
    'div',
    { class: `result level-result${arrived ? '' : ' failed'}` },
    h('p', { class: 'kicker' }, view.place),
    h('h1', {}, arrived ? words.arrived(level.title) : words.failed),
    arrived ? h('p', { class: 'comment' }, words.score(formatNumber(view.score))) : trail(percent),
    ...view.news.map((news) => h('p', { class: 'news' }, news)),
    h('ul', { class: 'card goals' }, ...STARS.map((star, i) => goal(star, i, view))),
    h(
      'div',
      { class: 'actions' },
      next
        ? button(words.next, next, { look: 'main', icon: 'play' })
        : button(STRINGS.retry, view.replay, { look: 'main', icon: 'replay' }),
      next ? button(STRINGS.retry, view.replay) : button(STRINGS.menu, view.quit),
    ),
    next && h('button', { class: 'link', onclick: view.quit }, STRINGS.menu),
  );
}

/** Une étoile, ce qu'elle demandait, et ce qu'on a fait. */
function goal(star: Star, index: number, view: LevelResultView): HTMLElement {
  const { level, stats, arrived } = view;
  const now = view.earned.includes(star);
  const facts: Record<Star, string> = {
    arrival: arrived ? words.yes : words.no,
    phone: `${Math.floor(replyRate(stats) * 100)} %`,
    street: words.hits(stats.collisions),
  };
  const state = now ? 'won new' : view.before.includes(star) ? 'won' : '';
  return h(
    'li',
    { class: state, style: `--order:${index}` },
    drawing(ICONS.star),
    h('span', {}, goalOf(star, level)),
    h('b', {}, facts[star]),
  );
}

/** Le chemin parcouru avant la chute. */
const trail = (percent: number): HTMLElement =>
  h(
    'div',
    { class: 'trail' },
    h('div', { class: 'way', style: `--done:${percent}%` }),
    h('p', { class: 'comment' }, words.walked(percent)),
  );
