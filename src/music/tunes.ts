import { ARCADE, BONUS } from './scores/bonus';
import { CAIRO } from './scores/cairo';
import { GENEVA } from './scores/geneva';
import { MOON } from './scores/moon';
import { MUMBAI } from './scores/mumbai';
import { NEW_YORK } from './scores/new-york';
import { PARIS } from './scores/paris';
import { RIO } from './scores/rio';
import { TOKYO } from './scores/tokyo';

/**
 * Les airs du jeu, écrits comme des partitions, un fichier par air dans scores/. Un pas = une croche.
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

export type Drum = 'kick' | 'brush' | 'hat' | 'ride' | 'tabla' | 'surdo' | 'darbuka';
export type Instrument =
  | 'celesta'
  | 'accordion'
  | 'pizzicato'
  | 'vibraphone'
  | 'piano'
  | 'upright'
  | 'koto'
  | 'flute'
  | 'choro'
  | 'cavaquinho'
  | 'oud'
  | 'theremin'
  | 'chip'
  | 'chipBass';

/**
 * L'air de chaque ville, et celui des niveaux bonus, sauf si le monde a le sien. Une ville sans air
 * joue celui de Genève.
 */
export const TUNES: Readonly<Record<string, TuneDef>> = {
  geneva: GENEVA,
  'new-york': NEW_YORK,
  paris: PARIS,
  tokyo: TOKYO,
  mumbai: MUMBAI,
  rio: RIO,
  cairo: CAIRO,
  moon: MOON,
  bonus: BONUS,
  arcade: ARCADE,
};

const FALLBACK_TUNE = GENEVA;

/** Ce qu'on entend dans un monde secret. */
export const bonusTune = (world: string): string => (world in TUNES ? world : 'bonus');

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
