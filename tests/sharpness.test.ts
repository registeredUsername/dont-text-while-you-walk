import { describe, expect, it } from 'vitest';
import { Sharpness } from '@/render/street3d/sharpness';

/** Joue des images d'une durée donnée (ms), qui peut dépendre de la netteté. */
function play(sharpness: Sharpness, seconds: number, frame: (scale: number) => number): void {
  for (let t = 0; t < seconds * 1000;) {
    const ms = frame(sharpness.scale);
    sharpness.measure(ms);
    t += ms;
  }
}

const SMOOTH = (): number => 16.7;

describe('netteté de la rue', () => {
  it('ne touche à rien quand tout va bien', () => {
    const sharpness = new Sharpness();
    play(sharpness, 60, SMOOTH);
    expect(sharpness.scale).toBe(1);
    expect(sharpness.fps).toBeCloseTo(60, 0);
  });

  it('ignore un à-coup, et un chargement', () => {
    const sharpness = new Sharpness();
    play(sharpness, 1.2, () => 40);
    play(sharpness, 3, SMOOTH);
    sharpness.measure(2400);
    play(sharpness, 3, SMOOTH);
    expect(sharpness.scale).toBe(1);
  });

  it('baisse par crans tant que ça rame, juste assez', () => {
    const sharpness = new Sharpness();
    // Un téléphone trop lent de moitié : le temps d'une image suit le nombre de points.
    const hot = (scale: number): number => Math.max(16.7, 30 * scale * scale);
    play(sharpness, 12, hot);
    expect(sharpness.scale).toBeLessThan(0.85);
    expect(hot(sharpness.scale)).toBeLessThan(21);
  });

  it('remonte quand le téléphone respire', () => {
    const sharpness = new Sharpness();
    play(sharpness, 8, (scale) => 30 * scale * scale);
    expect(sharpness.scale).toBeLessThan(1);
    play(sharpness, 80, SMOOTH);
    expect(sharpness.scale).toBe(1);
  });

  it('attend plus longtemps si la remontée était de trop', () => {
    const sharpness = new Sharpness();
    const hot = (scale: number): number => Math.max(16.7, 24 * scale * scale);
    let changes = 0;
    for (let t = 0; t < 300_000;) {
      const ms = hot(sharpness.scale);
      if (sharpness.measure(ms)) changes += 1;
      t += ms;
    }
    // Un va-et-vient toutes les vingt secondes ferait une trentaine de changements.
    expect(changes).toBeLessThan(10);
  });

  it('si baisser ne sert à rien, il garde une image nette', () => {
    const sharpness = new Sharpness();
    // Économie d'énergie : le navigateur se limite à 30 images par seconde.
    play(sharpness, 40, () => 33.3);
    expect(sharpness.scale).toBe(1);
  });
});
