import type { TuneDef } from '../tunes';

/** Genève : une valse de boîte à musique, avec un accordéon des quais. */
const GENEVA_THEME = {
  chords: ['C', 'Am', 'Dm', 'G7', 'Em', 'Am'],
  melody: [
    'E4 .  G4 .  C5 . ',
    'B4 .  A4 .  E4 . ',
    'F4 .  A4 .  D5 . ',
    'C5 .  B4 .  G4 . ',
    'G4 .  B4 .  E5 . ',
    'D5 .  C5 .  A4 . ',
  ],
  bass: ['C3', 'A2', 'D3', 'G2', 'E3', 'A2'].map((root) => `${root} . . . . .`),
};

export const GENEVA: TuneDef = {
  steps: 6,
  swing: 0.5,
  tempo: { start: 144, max: 204 },
  voicings: {
    C: 'G3 C4 E4',
    Am: 'A3 C4 E4',
    Dm: 'A3 D4 F4',
    G: 'G3 B3 D4',
    G7: 'G3 B3 F4',
    Em: 'G3 B3 E4',
    F: 'A3 C4 F4',
    D7: 'A3 C4 F#4',
  },
  comping: ['. . x . x .'],
  drums: {
    base: { kick: 'x . . . . .', brush: '. . o . o .' },
    full: { hat: 'x o x o x o', brush: '. . x . x o' },
  },
  instruments: { melody: 'celesta', chords: 'accordion', bass: 'pizzicato' },
  sections: {
    A: {
      chords: [...GENEVA_THEME.chords, 'Dm', 'G7'],
      melody: [...GENEVA_THEME.melody, 'F4 A4 D5 .  A4 . ', 'B4 .  A4 .  G4 . '],
      bass: [...GENEVA_THEME.bass, 'D3 . . . F3 .', 'G2 . . . B2 .'],
    },
    A2: {
      chords: [...GENEVA_THEME.chords, 'G7', 'C'],
      melody: [...GENEVA_THEME.melody, 'D5 B4 G4 .  B4 . ', 'C5 .  .  .  G4 . '],
      bass: [...GENEVA_THEME.bass, 'G2 . . . B2 .', 'C3 . . . G2 .'],
    },
    B: {
      chords: ['F', 'F', 'C', 'C', 'D7', 'D7', 'G', 'G7'],
      melody: [
        'A4 .  .  .  C5 . ',
        'A4 .  G4 .  F4 . ',
        'G4 .  .  .  E4 . ',
        'G4 .  A4 .  G4 . ',
        'F#4 . .  .  A4 . ',
        'C5 .  B4 .  A4 . ',
        'B4 .  .  .  D5 . ',
        'D5 C5 B4 A4 G4 F4',
      ],
      bass: [
        'F2 . . . . .',
        'C3 . . . A2 .',
        'C3 . . . . .',
        'G2 . . . E3 .',
        'D3 . . . . .',
        'A2 . . . F#2 .',
        'G2 . . . . .',
        'D3 . . . B2 .',
      ],
    },
    A3: {
      chords: ['C', 'Am', 'Dm', 'G7', 'C', 'F', 'G7', 'C'],
      melody: [
        ...GENEVA_THEME.melody.slice(0, 4),
        'E5 .  C5 .  G4 . ',
        'A4 .  C5 .  F5 . ',
        'D5 .  C5 B4 A4 B4',
        'C5 .  .  .  .  . ',
      ],
      bass: [
        ...GENEVA_THEME.bass.slice(0, 4),
        'E3 . . . . .',
        'F2 . . . A2 .',
        'G2 . . . B2 .',
        'C3 . . G2 . .',
      ],
    },
  },
  form: ['A', 'A2', 'B', 'A3'],
};
