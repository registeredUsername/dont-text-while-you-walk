import { describe, expect, it } from 'vitest';
import { difficultyAlong } from '@/core/difficulty';
import { arrivals, AVERAGE } from './bot';
import { content } from './helpers';

/** D'une ville à l'autre. Que chaque niveau se termine est vérifié dans levels.test.ts. */
describe('la difficulté', () => {
  it('chaque ville commence plus doucement que la fin de la précédente, puis accélère', () => {
    const finish = (cityId: string, rank: number): number => {
      const city = content.cities.get(cityId)!;
      return difficultyAlong(city, city.levels.at(rank)!, 1).speed;
    };
    content.cityOrder.forEach((cityId, i) => {
      const previous = content.cityOrder[i - 1];
      if (previous) expect(finish(cityId, 0), cityId).toBeLessThan(finish(previous, -1));
      expect(finish(cityId, 0), cityId).toBeLessThan(finish(cityId, 1));
      expect(finish(cityId, 1), cityId).toBeLessThan(finish(cityId, 2));
    });
  });

  /**
   * Les derniers niveaux, joués quarante fois par un joueur moyen. Quarante parties ne mesurent qu'à une
   * dizaine de points près, d'où des seuils larges. À régler avec `from` et `to`, dans les fiches.
   */
  it('le tour du monde se corse, sans jamais devenir un mur', () => {
    const rates = content.cityOrder.map((cityId) =>
      arrivals(content.cities.get(cityId)!.levels.at(-1)!.id, AVERAGE, 40),
    );
    const list = rates.map((rate, i) => `${content.cityOrder[i]} ${rate}`).join(', ');
    const average = (part: number[]) => part.reduce((a, b) => a + b) / part.length;
    expect(average(rates.slice(-3)), list).toBeLessThan(average(rates.slice(0, 3)) - 0.03);
    rates.forEach((rate, i) => {
      expect(rate, list).toBeGreaterThan(0.55);
      const before = rates[i - 1];
      if (before === undefined) return;
      expect(rate, list).toBeGreaterThan(before - 0.25);
      expect(rate, list).toBeLessThan(before + 0.2);
    });
  }, 120_000);
});
