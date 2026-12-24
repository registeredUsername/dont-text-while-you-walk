import type { TuneDef } from '../tunes';

/**
 * Mumbai : la chanson du film. Une flûte et un tabla, un bourdon à la basse, et un refrain que tout le
 * monde connaît déjà.
 */
const MUMBAI_THEME = {
  chords: ['Dm', 'Dm', 'C', 'Dm', 'Bb', 'C'],
  melody: [
    'A4 .  D5 .  E5 .  F5 E5',
    'D5 .  .  C5 A4 .  .  . ',
    'G4 .  C5 .  D5 .  E5 D5',
    'D5 .  C5 A4 .  F4 A4 . ',
    'D5 .  F5 .  F5 .  G5 F5',
    'E5 .  .  D5 C5 .  E5 . ',
  ],
  bass: [
    'D3 . . D3 . A2 D3 .',
    'D3 . . D3 . A2 D3 .',
    'C3 . . C3 . G2 C3 .',
    'D3 . . D3 . A2 D3 .',
    'Bb2 . . Bb2 . F2 Bb2 .',
    'C3 . . C3 . G2 E3 .',
  ],
};

export const MUMBAI: TuneDef = {
  steps: 8,
  swing: 0.54,
  tempo: { start: 112, max: 160 },
  voicings: {
    Dm: 'A3 D4 F4',
    C: 'G3 C4 E4',
    Bb: 'Bb3 D4 F4',
    F: 'A3 C4 F4',
    Gm: 'Bb3 D4 G4',
    A7: 'G3 C#4 E4',
    Am: 'A3 C4 E4',
  },
  comping: ['x . . x . . x .', '. . x . . x . x'],
  drums: {
    base: { tabla: 'x . o x . o x o', kick: 'x . . . . x . .' },
    full: { hat: '. x . x . x . x', brush: '. . . . x . . .' },
  },
  instruments: { melody: 'flute', chords: 'koto', bass: 'upright' },
  sections: {
    A: {
      chords: [...MUMBAI_THEME.chords, 'Am', 'Dm'],
      melody: [...MUMBAI_THEME.melody, 'C5 .  E5 .  C5 .  B4 C5', 'D5 .  .  .  .  .  .  . '],
      bass: [...MUMBAI_THEME.bass, 'A2 . . A2 . E2 A2 .', 'D3 . . D3 . A2 C3 .'],
    },
    A2: {
      chords: [...MUMBAI_THEME.chords, 'A7', 'Dm'],
      melody: [...MUMBAI_THEME.melody, 'C#5 . E5 .  G5 .  E5 C#5', 'D5 .  .  A4 D5 .  .  . '],
      bass: [...MUMBAI_THEME.bass, 'A2 . . A2 . E2 A2 .', 'D3 . . A2 D3 . . .'],
    },
    B: {
      chords: ['F', 'C', 'Gm', 'Dm', 'F', 'C', 'Bb', 'A7'],
      melody: [
        'A5 .  .  G5 F5 .  C5 . ',
        'E5 .  .  .  G5 .  E5 . ',
        'D5 .  G5 .  F5 .  D5 Bb4',
        'A4 .  D5 .  A4 .  .  . ',
        'F5 .  A5 .  G5 .  F5 . ',
        'E5 .  G5 .  E5 .  C5 . ',
        'D5 .  F5 .  D5 .  Bb4 . ',
        'C#5 . .  .  E5 .  A4 . ',
      ],
      bass: [
        'F2 . . F2 . C3 F2 .',
        'C3 . . C3 . G2 C3 .',
        'G2 . . G2 . D3 G2 .',
        'D3 . . D3 . A2 D3 .',
        'F2 . . F2 . C3 F2 .',
        'C3 . . C3 . G2 E3 .',
        'Bb2 . . Bb2 . F2 Bb2 .',
        'A2 . . A2 . E2 G2 .',
      ],
    },
  },
  form: ['A', 'A2', 'B', 'A2'],
};
