import type { TuneDef } from '../tunes';

/**
 * La Lune : une valse lente pour thérémine et boîte à musique. Sa deuxième partie, on l'a déjà
 * entendue quelque part. C'est l'air de Genève, une quinte plus haut et deux fois moins vite.
 */
const FLOATING = {
  chords: ['C', 'D', 'Bm', 'Em'],
  melody: ['E5 . . . G5 .', 'F#5 . . . D5 .', 'D5 . . . F#5 .', 'E5 . . . B4 .'],
  bass: ['C3 . . . G3 .', 'D3 . . . A2 .', 'B2 . . . F#3 .', 'E3 . . . B2 .'],
};

export const MOON: TuneDef = {
  steps: 6,
  swing: 0.5,
  tempo: { start: 98, max: 140 },
  voicings: {
    C: 'G3 C4 E4',
    D: 'A3 D4 F#4',
    G: 'G3 B3 D4',
    Am: 'A3 C4 E4',
    Bm: 'B3 D4 F#4',
    Em: 'G3 B3 E4',
  },
  comping: ['. . x . x .', '. . x . . x'],
  drums: {
    base: { ride: 'x . . . o .', brush: '. . o . o .' },
    full: { kick: 'x . . . . .', hat: '. . x . x o' },
  },
  instruments: { melody: 'theremin', chords: 'celesta', bass: 'upright' },
  sections: {
    A: {
      chords: [...FLOATING.chords, 'Am', 'D', 'G', 'G'],
      melody: [
        ...FLOATING.melody,
        'C5 . . . E5 .',
        'D5 . C5 . A4 .',
        'B4 . . . . .',
        '. . D5 . G5 .',
      ],
      bass: [...FLOATING.bass, 'A2 . . . E3 .', 'D3 . . . A2 .', 'G2 . . . D3 .', 'G2 . . . B2 .'],
    },
    A2: {
      chords: [...FLOATING.chords, 'Am', 'D', 'G', 'G'],
      melody: [
        ...FLOATING.melody,
        'C5 . E5 . A5 .',
        'F#5 . . . D5 .',
        'G5 . . . . .',
        '. . . . D5 .',
      ],
      bass: [...FLOATING.bass, 'A2 . . . E3 .', 'D3 . . . A2 .', 'G2 . . . D3 .', 'G2 . . . D3 .'],
    },
    B: {
      chords: ['G', 'Em', 'Am', 'D', 'Bm', 'Em', 'Am', 'D'],
      melody: [
        'B4 . D5 . G5 .',
        'F#5 . E5 . B4 .',
        'C5 . E5 . A5 .',
        'G5 . F#5 . D5 .',
        'D5 . F#5 . B5 .',
        'A5 . G5 . E5 .',
        'C5 E5 A5 . E5 .',
        'F#5 . E5 . D5 .',
      ],
      bass: [
        'G2 . . . . .',
        'E3 . . . . .',
        'A2 . . . . .',
        'D3 . . . . .',
        'B2 . . . . .',
        'E3 . . . . .',
        'A2 . . . C3 .',
        'D3 . . . A2 .',
      ],
    },
    A3: {
      chords: [...FLOATING.chords, 'C', 'D', 'G', 'G'],
      melody: [
        'E5 . . . G5 .',
        'F#5 . . . A5 .',
        'B5 . . . F#5 .',
        'G5 . . . E5 .',
        'C5 . E5 . G5 .',
        'F#5 . . . D5 .',
        'G5 . . . . .',
        '. . . . . .',
      ],
      bass: [...FLOATING.bass, 'C3 . . . E3 .', 'D3 . . . A2 .', 'G2 . . . D3 .', 'G2 . . D3 . .'],
    },
  },
  form: ['A', 'A2', 'B', 'A3'],
};
