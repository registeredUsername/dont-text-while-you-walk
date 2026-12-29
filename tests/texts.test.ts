import { describe, expect, it } from 'vitest';
import { STRINGS } from '@/i18n/fr';
import { typeset } from '@/i18n/typography';
import { content } from './helpers';

const NBSP = '\u00a0';

describe('typographie', () => {
  it('colle la ponctuation double au mot qui précède', () => {
    expect(typeset('On garde tout ?')).toBe(`On garde tout${NBSP}?`);
    expect(typeset('« Salut :) » 85 % !')).toBe(
      `«${NBSP}Salut${NBSP}:)${NBSP}» 85${NBSP}%${NBSP}!`,
    );
  });

  it('ne touche à rien d’autre', () => {
    expect(typeset('5G ▮▮▮ 87%')).toBe('5G ▮▮▮ 87%');
    expect(typeset('9:41')).toBe('9:41');
  });
});

describe('textes du bilan', () => {
  it('accorde ce qu’il reste à trouver', () => {
    const { left } = STRINGS.ending;
    expect(left(1, 0, 0)).toBe('Il te manque 1 étoile.');
    expect(left(4, 2, 0)).toBe('Il te manque 4 étoiles et 2 photos.');
    expect(left(4, 1, 3)).toBe('Il te manque 4 étoiles, 1 photo et 3 souvenirs.');
    expect(left(0, 0, 0)).toMatch(/tout trouvé/);
  });

  it('compte les grands-mères comme il faut', () => {
    const { summary } = STRINGS.ending;
    expect(summary('2 km', '10', 0)).toMatch(/pas une seule/);
    expect(summary('2 km', '10', 1)).toMatch(/1 grand-mère bousculée/);
    expect(summary('2 km', '10', 3)).toMatch(/3 grand-mères bousculées/);
  });

  it('les annonces tiennent sur la carte', () => {
    for (const city of content.cities.values()) {
      for (const { title, brief, finale } of city.levels) {
        expect(title.length, title).toBeLessThanOrEqual(18);
        expect(brief.length, brief).toBeLessThanOrEqual(60);
        expect(finale?.text.length ?? 0, finale?.text).toBeLessThanOrEqual(50);
      }
    }
  });
});
