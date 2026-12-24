import type { TuneDef } from '../tunes';

/**
 * Le Caire : un oud et une darbouka, dans la gamme « hijaz ». Son grand écart entre la deuxième et la
 * troisième note (mi bémol, fa dièse) fait tout le voyage.
 */
const CAIRO_THEME = {
  chords: ['D', 'D', 'Eb', 'D', 'Gm', 'Cm'],
  melody: [
    'D4 . Eb4 F#4 . G4 A4 .',
    'A4 . Bb4 A4 G4 F#4 G4 .',
    'G4 . . Bb4 . A4 G4 .',
    'F#4 . G4 F#4 Eb4 . D4 .',
    'D5 . . C5 Bb4 . A4 G4',
    'C5 . Bb4 . G4 . Eb4 .',
  ],
  bass: [
    'D3 . . A2 D3 . . .',
    'D3 . . A2 D3 . F#3 .',
    'Eb3 . . Bb2 Eb3 . . .',
    'D3 . . A2 D3 . . .',
    'G2 . . D3 G2 . . .',
    'C3 . . G2 C3 . . .',
  ],
};

export const CAIRO: TuneDef = {
  steps: 8,
  swing: 0.5,
  tempo: { start: 112, max: 158 },
  voicings: {
    D: 'A3 D4 F#4',
    Eb: 'Bb3 Eb4 G4',
    Gm: 'Bb3 D4 G4',
    Cm: 'G3 C4 Eb4',
  },
  comping: ['. . x . . . x .', '. . x . . x . .'],
  drums: {
    // « Doum, tak-tak, doum, tak » : le maqsoum, le rythme de toutes les noces.
    base: { darbuka: 'x o . o x . o .' },
    full: { hat: 'x o x o x o x o', brush: '. . . o . . x .' },
  },
  instruments: { melody: 'oud', chords: 'koto', bass: 'upright' },
  sections: {
    A: {
      chords: [...CAIRO_THEME.chords, 'Eb', 'D'],
      melody: [...CAIRO_THEME.melody, 'G4 . Bb4 . A4 G4 F#4 Eb4', 'D4 . . . . . . .'],
      bass: [...CAIRO_THEME.bass, 'Eb3 . . Bb2 Eb3 . Eb3 .', 'D3 . . A2 D3 . A2 .'],
    },
    A2: {
      chords: [...CAIRO_THEME.chords, 'Eb', 'D'],
      melody: [...CAIRO_THEME.melody, 'Eb4 . G4 . Bb4 . A4 G4', 'A4 . . F#4 D4 . . .'],
      bass: [...CAIRO_THEME.bass, 'Eb3 . . Bb2 Eb3 . Eb3 .', 'D3 . . A2 D3 . F#2 .'],
    },
    B: {
      chords: ['Gm', 'Gm', 'D', 'D', 'Cm', 'Gm', 'Eb', 'D'],
      melody: [
        'G4 . Bb4 . D5 . . .',
        'C5 Bb4 A4 Bb4 G4 . . .',
        'A4 . C5 . D5 . Eb5 D5',
        'C5 . A4 . F#4 . . .',
        'Eb5 . D5 . C5 . Eb5 .',
        'D5 . Bb4 . G4 . . .',
        'Bb4 . A4 . G4 . Eb4 .',
        'F#4 . . Eb4 D4 . . .',
      ],
      bass: [
        'G2 . . D3 G2 . . .',
        'G2 . . D3 G2 . Bb2 .',
        'D3 . . A2 D3 . . .',
        'D3 . . A2 D3 . . .',
        'C3 . . G2 C3 . . .',
        'G2 . . D3 G2 . . .',
        'Eb3 . . Bb2 Eb3 . . .',
        'D3 . . A2 D3 . F#2 .',
      ],
    },
  },
  form: ['A', 'A2', 'B', 'A2'],
};
