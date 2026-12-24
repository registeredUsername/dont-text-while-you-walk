import type { TuneDef } from '../tunes';

/** Tokyo : la ville la nuit, vue d'un taxi. Une basse qui danse, et un koto qui se promène dessus. */
const TOKYO_THEME = {
  chords: ['F G', 'Em Am', 'F G', 'C', 'F G', 'Em Am'],
  melody: [
    'A4 .  C5 .  D5 .  C5 D5',
    'E5 .  .  D5 C5 .  A4 . ',
    'A4 .  C5 .  D5 .  E5 G5',
    'E5 .  .  .  .  .  G4 A4',
    'C5 .  C5 D5 .  D5 E5 G5',
    'A5 .  G5 E5 .  D5 C5 . ',
  ],
  bass: [
    'F2 . F3 F2 G2 . G3 G2',
    'E2 . E3 E2 A2 . A3 A2',
    'F2 . F3 F2 G2 . G3 G2',
    'C3 . G2 C3 . G2 A2 B2',
    'F2 . F3 F2 G2 . G3 G2',
    'E2 . E3 E2 A2 . A3 A2',
  ],
};

export const TOKYO: TuneDef = {
  steps: 8,
  swing: 0.5,
  tempo: { start: 116, max: 164 },
  voicings: {
    F: 'A3 C4 E4',
    G: 'B3 D4 F4',
    Em: 'B3 D4 G4',
    Am: 'G3 C4 E4',
    C: 'G3 B3 E4',
    Dm: 'A3 C4 F4',
  },
  comping: ['. x . . x . x .', '. x . x . . x .'],
  drums: {
    base: { kick: 'x . . . x . . .', brush: '. . x . . . x .' },
    full: { hat: 'o x o x o x o x', ride: '. . . x . . . x' },
  },
  instruments: { melody: 'koto', chords: 'piano', bass: 'upright' },
  sections: {
    A: {
      chords: [...TOKYO_THEME.chords, 'Dm G', 'C'],
      melody: [...TOKYO_THEME.melody, 'D5 .  E5 D5 .  C5 A4 . ', 'C5 .  .  .  .  .  .  . '],
      bass: [...TOKYO_THEME.bass, 'D3 . D2 D3 G2 . G3 G2', 'C3 . G2 C3 . . E2 .'],
    },
    A2: {
      chords: [...TOKYO_THEME.chords, 'Dm G', 'Am'],
      melody: [...TOKYO_THEME.melody, 'F5 .  E5 D5 .  C5 D5 . ', 'A4 .  .  E4 A4 .  .  . '],
      bass: [...TOKYO_THEME.bass, 'D3 . D2 D3 G2 . G3 G2', 'A2 . E2 A2 . . E2 .'],
    },
    B: {
      chords: ['Am', 'Em', 'F', 'C', 'Am', 'Em', 'F', 'G'],
      melody: [
        'E5 .  E5 D5 .  C5 A4 . ',
        'B4 .  .  D5 .  .  B4 G4',
        'A4 .  .  C5 .  .  F5 . ',
        'E5 .  .  .  D5 .  C5 . ',
        'E5 .  E5 D5 .  C5 E5 . ',
        'G5 .  E5 .  D5 .  B4 . ',
        'C5 .  A4 .  C5 .  F5 . ',
        'D5 .  .  .  G4 .  A4 B4',
      ],
      bass: [
        'A2 . A3 A2 . E2 G2 .',
        'E2 . E3 E2 . B2 D3 .',
        'F2 . F3 F2 . C3 A2 .',
        'C3 . G2 C3 . G2 E2 .',
        'A2 . A3 A2 . E2 G2 .',
        'E2 . E3 E2 . B2 D3 .',
        'F2 . F3 F2 . C3 A2 .',
        'G2 . G3 G2 . D3 B2 .',
      ],
    },
  },
  form: ['A', 'A2', 'B', 'A2'],
};
