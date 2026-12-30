import { describe, expect, it } from 'vitest';
import { loadContent } from '@/content/loadContent';
import {
  bestScore,
  emptyProgress,
  granniesIn,
  rankScore,
  recordRun,
  TOP_SCORES,
  type RunSummary,
} from '@/core/progress';
import type { GameStats } from '@/core/types';
import { parseProgress } from '@/platform/save';

const RUN: RunSummary = {
  cityId: 'geneva',
  score: 100,
  distance: 500,
  time: 40,
  answered: 6,
  missed: 2,
  collisions: 3,
  grannies: 1,
  screenTime: 12,
  passage: false,
  souvenir: false,
};

describe('classement', () => {
  it('range un score à sa place et dit laquelle', () => {
    expect(rankScore([90, 50], 70)).toEqual({ scores: [90, 70, 50], rank: 2 });
    expect(rankScore([], 10)).toEqual({ scores: [10], rank: 1 });
  });

  it('à égalité, l’ancien garde sa place', () => {
    expect(rankScore([90, 50], 90).rank).toBe(2);
  });

  it('ne garde que les meilleurs, et ne classe pas les autres', () => {
    const full = [50, 40, 30, 20, 10];
    expect(rankScore(full, 60).scores).toEqual([60, 50, 40, 30, 20]);
    expect(rankScore(full, 5)).toEqual({ scores: full, rank: null });
    expect(rankScore(full, 60).scores).toHaveLength(TOP_SCORES);
  });

  it('ignore une partie sans un point', () => {
    expect(rankScore([], 0)).toEqual({ scores: [], rank: null });
  });
});

describe('progression', () => {
  it('additionne les parties, ville par ville pour les scores', () => {
    let { progress } = recordRun(emptyProgress(), RUN);
    progress = recordRun(progress, { ...RUN, cityId: 'new-york', score: 300 }).progress;
    expect(bestScore(progress, 'geneva')).toBe(100);
    expect(bestScore(progress, 'new-york')).toBe(300);
    expect(bestScore(progress, 'paris')).toBe(0);
    expect(progress.totals).toMatchObject({ runs: 2, distance: 1000, grannies: 2, screenTime: 24 });
  });

  it('compte toutes les grand-mères bousculées, avec ou sans casque', () => {
    const { obstacles } = loadContent();
    const collisionsByObstacle = { granny: 2, 'space-granny': 1, jackhammer: 4, inconnu: 1 };
    const stats = { collisionsByObstacle } as unknown as GameStats;
    expect(granniesIn(stats, obstacles)).toBe(3);
  });
});

describe('sauvegarde', () => {
  it('se relit telle quelle', () => {
    const { progress } = recordRun(emptyProgress(), RUN);
    expect(parseProgress(JSON.stringify(progress))).toEqual(progress);
  });

  it('un champ abîmé ou absent repart de zéro sans emporter le reste', () => {
    const { progress } = recordRun(emptyProgress(), RUN);
    const broken = { ...progress, totals: { ...progress.totals, runs: 'douze' } };
    expect(parseProgress(JSON.stringify(broken))).toEqual({
      ...progress,
      totals: { ...progress.totals, runs: 0 },
    });
    expect(parseProgress('{}')).toEqual(emptyProgress());
  });

  it('un texte illisible ne fait pas planter le jeu', () => {
    expect(parseProgress('{oups')).toBeNull();
    expect(parseProgress(null)).toBeNull();
  });
});
