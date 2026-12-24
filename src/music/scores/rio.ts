import type { TuneDef } from '../tunes';

/** Rio : une samba de trottoir. Les pas vont deux fois plus vite, la grosse caisse tombe sur le deux. */
const RIO_THEME = {
  chords: ['G', 'G', 'Am', 'D7', 'Bm', 'Em'],
  melody: [
    'B4 .  .  D5 .  .  B4 . ',
    '.  .  A4 .  B4 .  G4 . ',
    'C5 .  .  E5 .  .  C5 . ',
    '.  .  B4 .  A4 .  F#4 .',
    'D5 .  .  F#5 . .  D5 . ',
    '.  .  B4 .  E5 .  B4 . ',
  ],
  bass: [
    'G2 . . D3 D3 . . G2',
    'G2 . . D3 D3 . . B2',
    'A2 . . E3 E3 . . A2',
    'D3 . . A2 A2 . . D3',
    'B2 . . F#2 F#2 . . B2',
    'E3 . . B2 B2 . . E3',
  ],
};

export const RIO: TuneDef = {
  steps: 8,
  swing: 0.52,
  tempo: { start: 176, max: 230 },
  voicings: {
    G: 'B3 D4 E4',
    Am: 'C4 E4 G4',
    D7: 'C4 E4 F#4',
    Bm: 'A3 D4 F#4',
    Em: 'B3 D4 G4',
    C: 'B3 E4 G4',
    E7: 'G#3 D4 E4',
  },
  comping: ['x . x . x x . x', '. x . x . x x .'],
  drums: {
    base: { surdo: 'o . . . x . . .', hat: 'x o o x x o o x' },
    full: { brush: 'o . x . . x . x', ride: 'x . x . . x . .' },
  },
  instruments: { melody: 'choro', chords: 'cavaquinho', bass: 'pizzicato' },
  sections: {
    A: {
      chords: [...RIO_THEME.chords, 'Am', 'D7'],
      melody: [...RIO_THEME.melody, 'C5 .  .  A4 .  .  E4 . ', '.  .  F#4 . A4 .  .  . '],
      bass: [...RIO_THEME.bass, 'A2 . . E3 E3 . . A2', 'D3 . . A2 D3 . F#2 .'],
    },
    A2: {
      chords: [...RIO_THEME.chords, 'Am D7', 'G'],
      melody: [...RIO_THEME.melody, 'C5 .  .  A4 .  .  F#4 .', 'G4 .  .  .  .  .  .  . '],
      bass: [...RIO_THEME.bass, 'A2 . . E3 D3 . . A2', 'G2 . . D3 G2 . . .'],
    },
    B: {
      chords: ['C', 'C', 'G', 'E7', 'Am', 'D7', 'G', 'D7'],
      melody: [
        'E5 .  .  G5 .  .  E5 . ',
        '.  .  D5 .  C5 .  D5 E5',
        'D5 .  .  B4 .  .  G4 . ',
        '.  .  G#4 . B4 .  E5 . ',
        'C5 .  E5 .  .  A5 .  . ',
        '.  .  F#5 . E5 .  C5 . ',
        'B4 .  D5 .  .  G5 .  . ',
        '.  .  F#5 . E5 .  D5 . ',
      ],
      bass: [
        'C3 . . G2 G2 . . C3',
        'C3 . . G2 G2 . . E3',
        'G2 . . D3 D3 . . G2',
        'E3 . . B2 G#2 . . E3',
        'A2 . . E3 E3 . . A2',
        'D3 . . A2 A2 . . D3',
        'G2 . . D3 D3 . . G2',
        'D3 . . A2 D3 . F#2 .',
      ],
    },
  },
  form: ['A', 'A2', 'B', 'A2'],
};
