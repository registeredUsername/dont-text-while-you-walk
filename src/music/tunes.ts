/**
 * Les airs du jeu, écrits comme des partitions. Un pas = une croche.
 *
 * Dans une mesure, chaque case est un pas : une note (`C5`, `F#4`, `Bb3`), ou `.` quand rien de
 * nouveau ne commence. Les accords s'écrivent par leur nom, un par mesure, ou deux séparés par une
 * espace (un par moitié de mesure). `npm test` vérifie que toutes les mesures sont complètes et que
 * chaque note tenue va avec son accord.
 */
export interface Section {
  chords: string[];
  melody: string[];
  bass: string[];
}

export interface TuneDef {
  /** Pas par mesure : 6 pour une valse, 8 pour une mesure à quatre temps. */
  steps: number;
  /** Place du contretemps dans le temps : 0,5 = droit, 0,64 = swing. */
  swing: number;
  /** Tempo (noires par minute) à la vitesse de départ, et à la vitesse maximale. */
  tempo: { start: number; max: number };
  /** Notes de chaque accord, de la plus grave à la plus aiguë. */
  voicings: Record<string, string>;
  /** Sur quels pas l'accord est joué. Les mesures alternent entre ces rythmes. */
  comping: string[];
  /** Percussions : `x` = frappé, `o` = effleuré. `full` s'ajoute avec le combo. */
  drums: {
    base: Partial<Record<Drum, string>>;
    full: Partial<Record<Drum, string>>;
  };
  instruments: { melody: Instrument; chords: Instrument; bass: Instrument };
  sections: Record<string, Section>;
  /** Ordre des sections. L'air tourne ensuite en boucle. */
  form: string[];
}

export type Drum = 'kick' | 'brush' | 'hat' | 'ride';
export type Instrument = 'celesta' | 'accordion' | 'pizzicato' | 'vibraphone' | 'piano' | 'upright';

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

const GENEVA: TuneDef = {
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

const NEW_YORK: TuneDef = {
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

const PARIS: TuneDef = {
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

/** Les niveaux bonus : une petite course en boucle, sans un souci. */
const BONUS: TuneDef = {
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

/** L'air de chaque ville, et celui des niveaux bonus. Une ville sans air joue celui de Genève. */
export const TUNES: Readonly<Record<string, TuneDef>> = {
  geneva: GENEVA,
  'new-york': NEW_YORK,
  paris: PARIS,
  bonus: BONUS,
};

const FALLBACK_TUNE = GENEVA;

/** Ce qui se joue à un pas donné. Les notes sont en demi-tons (numéros MIDI, 60 = do central). */
export interface Step {
  /** Rang du pas dans sa mesure. */
  index: number;
  /** Notes de l'accord en cours, et s'il est frappé sur ce pas. */
  chord: readonly number[];
  comp: boolean;
  melody?: number;
  /** Nombre de pas jusqu'à la note suivante de la mélodie. */
  melodyLength: number;
  bass?: number;
}

export interface Tune {
  def: TuneDef;
  steps: readonly Step[];
}

const compiled = new Map<TuneDef, Tune>();

export function getTune(cityId: string): Tune {
  const def = TUNES[cityId] ?? FALLBACK_TUNE;
  const tune = compiled.get(def) ?? compileTune(def);
  compiled.set(def, tune);
  return tune;
}

/** Déroule la partition, section après section. */
export function compileTune(def: TuneDef): Tune {
  const steps: Step[] = [];
  const voicings = new Map(
    Object.entries(def.voicings).map(([name, notes]) => [name, readBar(notes).map(midiOf)]),
  );
  for (const name of def.form) {
    const section = def.sections[name];
    if (!section) throw new Error(`Section inconnue : ${name}`);
    section.chords.forEach((names, bar) => {
      const chords = names.split(' ');
      const melody = readBar(section.melody[bar] ?? '');
      const bass = readBar(section.bass[bar] ?? '');
      const comping = readBar(def.comping[bar % def.comping.length] ?? '');
      for (let index = 0; index < def.steps; index++) {
        const half = chords[Math.floor((index * chords.length) / def.steps)] ?? '';
        const chord = voicings.get(half);
        if (!chord) throw new Error(`Accord inconnu : ${half}`);
        steps.push({
          index,
          chord,
          comp: comping[index] === 'x',
          melody: noteAt(melody, index),
          melodyLength: 1,
          bass: noteAt(bass, index),
        });
      }
    });
  }
  steps.forEach((step, i) => {
    while (step.melodyLength < def.steps && !steps[(i + step.melodyLength) % steps.length]?.melody)
      step.melodyLength += 1;
  });
  return { def, steps };
}

/** Les cases d'une mesure. */
export const readBar = (bar: string): string[] => bar.trim().split(/\s+/);

function noteAt(bar: readonly string[], index: number): number | undefined {
  const cell = bar[index];
  return cell === undefined || cell === '.' ? undefined : midiOf(cell);
}

const SEMITONES: Record<string, number> = { C: 0, D: 2, E: 4, F: 5, G: 7, A: 9, B: 11 };

/** Numéro MIDI d'une note : `A4` → 69, `Bb3` → 58. */
export function midiOf(note: string): number {
  const [, letter = '', accidental = '', octave = ''] = /^([A-G])([#b]?)(\d)$/.exec(note) ?? [];
  const semitone = SEMITONES[letter];
  if (semitone === undefined) throw new Error(`Note illisible : « ${note} »`);
  const shift = accidental === '#' ? 1 : accidental === 'b' ? -1 : 0;
  return 12 * (Number(octave) + 1) + semitone + shift;
}

/** Fréquence (Hz) d'un numéro MIDI. */
export const frequencyOf = (midi: number): number => 440 * 2 ** ((midi - 69) / 12);
