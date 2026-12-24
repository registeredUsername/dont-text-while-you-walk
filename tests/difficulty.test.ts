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
   * Les derniers niveaux, joués quarante fois par un joueur moyen. Les seuils sont larges : quarante
   * parties ne mesurent qu'à quelques points près. À régler avec `from` et `to`, dans les fiches.
   */
  it('de ville en ville, une petite marche, jamais un mur', () => {
    const rates = content.cityOrder.map((cityId) =>
      arrivals(content.cities.get(cityId)!.levels.at(-1)!.id, AVERAGE, 40),
    );
    rates.slice(1).forEach((rate, i) => {
      const step = `${content.cityOrder[i]} puis ${content.cityOrder[i + 1]} : ${rates.join(', ')}`;
      expect(rate, step).toBeLessThan(rates[i]! + 0.1);
      expect(rate, step).toBeGreaterThan(rates[i]! - 0.25);
    });
    expect(rates.at(-1)).toBeLessThan(rates[0]! - 0.15);
    expect(rates.at(-1)).toBeGreaterThan(0.5);
  }, 120_000);
});
