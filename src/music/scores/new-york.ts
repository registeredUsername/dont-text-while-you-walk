import type { TuneDef } from '../tunes';

/** New York : un swing de club, contrebasse qui marche et vibraphone. */
const NEW_YORK_RIFF = {
  chords: ['F D7', 'Gm C7', 'F D7', 'Gm C7', 'F7', 'Bb B°'],
  melody: [
    'F4 .  A4 C5 .  D5 .  C5',
    '.  .  Bb4 . G4 .  .  . ',
    'F4 .  A4 C5 .  D5 .  F5',
    '.  .  D5 .  C5 .  .  . ',
    'Eb5 . .  C5 .  A4 .  . ',
    'D5 .  .  Bb4 . Ab4 . . ',
  ],
  bass: [
    'F2 . A2 . D3 . A2 .',
    'G2 . Bb2 . C3 . E3 .',
    'F3 . C3 . D3 . F#2 .',
    'G2 . D3 . C3 . E2 .',
    'F2 . A2 . C3 . Eb3 .',
    'D3 . Bb2 . B2 . D3 .',
  ],
};

export const NEW_YORK: TuneDef = {
  steps: 8,
  swing: 0.64,
  tempo: { start: 126, max: 178 },
  voicings: {
    F: 'A3 C4 D4',
    F7: 'A3 Eb4 G4',
    D7: 'F#3 C4 E4',
    Gm: 'Bb3 D4 F4',
    C7: 'Bb3 D4 E4',
    Bb: 'Bb3 D4 G4',
    'B°': 'B3 D4 Ab4',
    A7: 'G3 C#4 E4',
    G7: 'F3 B3 E4',
  },
  comping: ['. . . x . . x .', '. . x . . x . .'],
  drums: {
    base: { ride: 'x . x o x . x o', kick: 'o . . . o . . .' },
    full: { hat: '. . x . . . x .', brush: '. o x o . o x o' },
  },
  instruments: { melody: 'vibraphone', chords: 'piano', bass: 'upright' },
  sections: {
    A: {
      chords: [...NEW_YORK_RIFF.chords, 'F D7', 'Gm C7'],
      melody: [...NEW_YORK_RIFF.melody, 'C5 .  A4 .  .  C5 .  A4', 'Bb4 . G4 .  E4 .  G4 . '],
      bass: [...NEW_YORK_RIFF.bass, 'C3 . A2 . D3 . F#2 .', 'G2 . Bb2 . C3 . E2 .'],
    },
    A2: {
      chords: [...NEW_YORK_RIFF.chords, 'F C7', 'F'],
      melody: [...NEW_YORK_RIFF.melody, 'C5 .  A4 .  G4 .  E4 . ', 'F4 .  .  C5 .  F4 .  . '],
      bass: [...NEW_YORK_RIFF.bass, 'C3 . A2 . C3 . E2 .', 'F2 . . C3 . F2 . .'],
    },
    B: {
      chords: ['A7', 'A7', 'D7', 'D7', 'G7', 'G7', 'C7', 'C7'],
      melody: [
        'E5 .  .  C#5 . .  A4 . ',
        '.  .  B4 .  C#5 . E5 . ',
        'D5 .  .  C5 .  .  A4 . ',
        '.  .  F#4 . A4 .  C5 . ',
        'D5 .  .  B4 .  .  G4 . ',
        '.  .  A4 .  B4 .  D5 . ',
        'C5 .  .  Bb4 . .  G4 . ',
        'E4 .  G4 .  Bb4 . C5 . ',
      ],
      bass: [
        'A2 . C#3 . E3 . C#3 .',
        'G3 . E3 . C#3 . A2 .',
        'D3 . F#3 . E3 . C3 .',
        'D3 . C3 . A2 . F#2 .',
        'G2 . B2 . D3 . F3 .',
        'E3 . D3 . B2 . G2 .',
        'C3 . E3 . G3 . E3 .',
        'C3 . Bb2 . G2 . E2 .',
      ],
    },
  },
  form: ['A', 'A2', 'B', 'A2'],
};
