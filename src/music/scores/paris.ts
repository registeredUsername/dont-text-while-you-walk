import type { TuneDef } from '../tunes';

/** Paris : un accordéon sur la pompe d'une guitare manouche, en mineur parce que c'est plus chic. */
const PARIS_THEME = {
  chords: ['Am', 'Dm', 'G7', 'C', 'F', 'B° E7'],
  melody: [
    'A4 .  C5 E5 .  D5 C5 . ',
    'D5 .  .  F5 .  E5 D5 . ',
    'G4 .  B4 D5 .  C5 B4 . ',
    'C5 .  .  E5 .  .  G4 . ',
    'A4 .  C5 F5 .  E5 C5 . ',
    'D5 .  B4 .  G#4 . B4 . ',
  ],
  bass: [
    'A2 . . . E2 . . .',
    'D3 . . . A2 . . .',
    'G2 . . . D3 . . .',
    'C3 . . . G2 . . .',
    'F2 . . . C3 . . .',
    'B2 . . . E2 . . .',
  ],
};

export const PARIS: TuneDef = {
  steps: 8,
  swing: 0.6,
  tempo: { start: 134, max: 188 },
  voicings: {
    Am: 'A3 C4 E4',
    Dm: 'A3 D4 F4',
    G7: 'B3 D4 F4',
    C: 'G3 C4 E4',
    F: 'A3 C4 F4',
    'B°': 'B3 D4 F4',
    E7: 'G#3 B3 D4',
    A7: 'G3 C#4 E4',
  },
  comping: ['. . x . . . x .', '. . x . . . x x'],
  drums: {
    base: { brush: 'o . x . o . x .', kick: 'o . . . o . . .' },
    full: { hat: '. . x o . . x o', ride: 'x . . x . x . x' },
  },
  instruments: { melody: 'accordion', chords: 'pizzicato', bass: 'upright' },
  sections: {
    A: {
      chords: [...PARIS_THEME.chords, 'Am', 'E7'],
      melody: [...PARIS_THEME.melody, 'A4 .  .  C5 B4 .  A4 . ', 'E5 .  .  D5 B4 .  G#4 .'],
      bass: [...PARIS_THEME.bass, 'A2 . . . C3 . . .', 'E2 . . . G#2 . B2 .'],
    },
    A2: {
      chords: [...PARIS_THEME.chords, 'Am E7', 'Am'],
      melody: [...PARIS_THEME.melody, 'C5 .  A4 .  B4 .  G#4 .', 'A4 .  .  .  E4 .  A4 . '],
      bass: [...PARIS_THEME.bass, 'A2 . . . E2 . . .', 'A2 . E2 . A2 . . .'],
    },
    B: {
      chords: ['C', 'C', 'G7', 'G7', 'C', 'A7', 'Dm', 'E7'],
      melody: [
        'G5 .  E5 .  C5 .  E5 . ',
        'G5 .  .  A5 .  G5 E5 . ',
        'F5 .  D5 .  B4 .  D5 . ',
        'F5 .  .  G5 .  F5 D5 . ',
        'E5 .  C5 .  G4 .  C5 . ',
        'E5 .  .  G5 .  E5 C#5 .',
        'D5 .  F5 .  A5 .  F5 . ',
        'E5 .  D5 .  B4 .  G#4 .',
      ],
      bass: [
        'C3 . . . G2 . . .',
        'C3 . . . E3 . . .',
        'G2 . . . D3 . . .',
        'G2 . . . B2 . . .',
        'C3 . . . G2 . . .',
        'A2 . . . C#3 . . .',
        'D3 . . . F3 . . .',
        'E3 . . . B2 . G#2 .',
      ],
    },
  },
  form: ['A', 'A2', 'B', 'A2'],
};
