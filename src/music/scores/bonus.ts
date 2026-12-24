import type { TuneDef } from '../tunes';

/** Les niveaux bonus : une petite course en boucle, sans un souci. */
export const BONUS: TuneDef = {
  steps: 8,
  swing: 0.5,
  tempo: { start: 168, max: 188 },
  voicings: {
    F: 'A3 C4 F4',
    Bb: 'Bb3 D4 F4',
    C: 'G3 C4 E4',
    C7: 'Bb3 C4 E4',
    Dm: 'A3 D4 F4',
    Gm: 'Bb3 D4 G4',
  },
  comping: ['. . x . . . x .', '. . x . . x x .'],
  drums: {
    base: { kick: 'x . . . x . . .', hat: '. . x . . . x .' },
    full: { brush: 'o x o x o x o x' },
  },
  instruments: { melody: 'celesta', chords: 'accordion', bass: 'pizzicato' },
  sections: {
    A: {
      chords: ['F', 'Bb', 'F', 'C7', 'F', 'Bb', 'C7', 'F'],
      melody: [
        'F4 A4 C5 F5 .  C5 A4 C5',
        'D5 .  Bb4 .  F4 .  Bb4 . ',
        'A4 C5 F5 A5 .  F5 C5 A4',
        'G4 .  Bb4 .  E5 .  .  . ',
        'F4 A4 C5 F5 .  C5 A4 C5',
        'D5 F5 .  D5 Bb4 .  D5 . ',
        'E5 .  C5 .  G4 Bb4 E5 G5',
        'F5 .  .  .  C5 .  F5 . ',
      ],
      bass: [
        'F2 . C3 . A2 . C3 .',
        'Bb2 . F2 . D3 . F2 .',
        'F2 . A2 . C3 . A2 .',
        'C3 . G2 . E3 . G2 .',
        'F2 . C3 . A2 . C3 .',
        'Bb2 . D3 . F3 . D3 .',
        'C3 . E3 . G2 . Bb2 .',
        'F2 . C3 . F2 . . .',
      ],
    },
    B: {
      chords: ['Dm', 'Gm', 'C7', 'F', 'Dm', 'Gm', 'C', 'C7'],
      melody: [
        'A4 .  D5 .  F5 .  D5 A4',
        'Bb4 . D5 .  G5 .  .  . ',
        'E5 .  G5 .  E5 .  C5 Bb4',
        'A4 .  C5 .  F5 .  .  . ',
        'D5 A4 D5 F5 .  D5 A4 F4',
        'G4 Bb4 D5 G5 . D5 Bb4 G4',
        'C5 .  E5 .  G5 .  E5 . ',
        'G5 E5 C5 Bb4 G4 Bb4 C5 E5',
      ],
      bass: [
        'D3 . A2 . F2 . A2 .',
        'G2 . D3 . Bb2 . D3 .',
        'C3 . G2 . E3 . G2 .',
        'F2 . C3 . A2 . F2 .',
        'D3 . A2 . F2 . A2 .',
        'G2 . Bb2 . D3 . Bb2 .',
        'C3 . E3 . G3 . E3 .',
        'C3 . Bb2 . G2 . E2 .',
      ],
    },
  },
  form: ['A', 'B'],
};

/** Dans la borne d'arcade, la même course, jouée par la borne. */
export const ARCADE: TuneDef = {
  ...BONUS,
  tempo: { start: 176, max: 196 },
  instruments: { melody: 'chip', chords: 'chip', bass: 'chipBass' },
};
