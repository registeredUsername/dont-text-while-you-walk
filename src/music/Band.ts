import type { Mood } from './mood';
import { frequencyOf, type Drum, type Instrument, type Step, type TuneDef } from './tunes';

/**
 * Un timbre : des partiels (multiple de la fréquence, volume, extinction en secondes) qui sonnent
 * ensemble. `held` : la note dure le temps écrit au lieu de s'éteindre toute seule.
 */
interface Timbre {
  level: number;
  attack: number;
  partials: ReadonlyArray<readonly [ratio: number, level: number, decay: number]>;
  wave?: OscillatorType | 'reed';
  held?: boolean;
}

const TIMBRES: Record<Instrument | 'clarinet' | 'sparkle' | 'ringtone', Timbre> = {
  celesta: {
    level: 0.075,
    attack: 0.003,
    partials: [
      [1, 1, 1],
      [4, 0.2, 0.3],
      [10, 0.05, 0.07],
    ],
  },
  vibraphone: {
    level: 0.07,
    attack: 0.004,
    partials: [
      [1, 1, 1.1],
      [4, 0.14, 0.4],
    ],
  },
  pizzicato: {
    level: 0.1,
    attack: 0.004,
    wave: 'triangle',
    partials: [
      [1, 1, 0.42],
      [2, 0.35, 0.2],
    ],
  },
  upright: {
    level: 0.11,
    attack: 0.008,
    wave: 'triangle',
    partials: [
      [1, 1, 0.45],
      [2, 0.45, 0.25],
    ],
  },
  piano: {
    level: 0.024,
    attack: 0.004,
    partials: [
      [1, 1, 0.4],
      [2, 0.5, 0.25],
      [3, 0.2, 0.12],
    ],
  },
  // Une corde pincée, qui claque un peu.
  koto: {
    level: 0.085,
    attack: 0.002,
    wave: 'triangle',
    partials: [
      [1, 1, 0.7],
      [2.01, 0.5, 0.35],
      [3.02, 0.3, 0.16],
      [5.03, 0.14, 0.07],
    ],
  },
  // Une flûte de bambou : presque rien d'autre que le souffle.
  flute: {
    level: 0.027,
    attack: 0.045,
    held: true,
    partials: [
      [1, 1, 0.12],
      [2, 0.2, 0.09],
      [3, 0.06, 0.06],
    ],
  },
  // Une clarinette de fanfare, plus en avant que celle du renfort.
  choro: {
    level: 0.036,
    attack: 0.018,
    wave: 'triangle',
    held: true,
    partials: [
      [1, 1, 0.07],
      [3, 0.26, 0.05],
      [5, 0.07, 0.04],
    ],
  },
  // Une toute petite guitare, grattée sec.
  cavaquinho: {
    level: 0.026,
    attack: 0.002,
    wave: 'triangle',
    partials: [
      [1, 1, 0.16],
      [2, 0.6, 0.1],
      [4, 0.25, 0.05],
    ],
  },
  // Un oud : des cordes doublées, pincées à la plume, et une caisse ronde.
  oud: {
    level: 0.064,
    attack: 0.003,
    wave: 'triangle',
    partials: [
      [0.997, 1, 0.6],
      [1.003, 0.8, 0.5],
      [2, 0.45, 0.28],
      [3.01, 0.22, 0.12],
    ],
  },
  // Un thérémine : deux voix presque à l'unisson, dont le battement fait trembler la note.
  theremin: {
    level: 0.024,
    attack: 0.075,
    held: true,
    partials: [
      [0.9955, 1, 0.24],
      [1.0045, 0.8, 0.24],
      [2, 0.14, 0.18],
      [3, 0.05, 0.12],
    ],
  },
  // Une puce de console, qui ne sait faire que « bip ».
  chip: { level: 0.021, attack: 0.002, wave: 'square', held: true, partials: [[1, 1, 0.03]] },
  chipBass: { level: 0.05, attack: 0.002, wave: 'triangle', held: true, partials: [[1, 1, 0.03]] },
  // Deux anches légèrement désaccordées : le son « musette ».
  accordion: {
    level: 0.017,
    attack: 0.018,
    wave: 'reed',
    held: true,
    partials: [
      [0.996, 1, 0.07],
      [1.004, 1, 0.07],
    ],
  },
  clarinet: {
    level: 0.02,
    attack: 0.03,
    wave: 'triangle',
    held: true,
    partials: [
      [1, 1, 0.08],
      [3, 0.12, 0.06],
    ],
  },
  sparkle: { level: 0.014, attack: 0.002, partials: [[1, 1, 0.22]] },
  ringtone: { level: 0.06, attack: 0.003, wave: 'square', held: true, partials: [[1, 1, 0.05]] },
};
/** Durée d'une note de sonnerie (s) : piquée, comme sur un vieux téléphone. */
const RING_SECONDS = 0.1;

/** Harmoniques d'une anche d'accordéon. */
const REED = [0, 1, 0.55, 0.45, 0.22, 0.2, 0.1, 0.08];

/**
 * Percussions à peau : la hauteur du coup et où elle tombe (Hz). Effleurées, elles sonnent `soft` fois
 * plus haut : le bord de la peau.
 */
const SKINS: Record<Skin, { from: number; to: number; soft: number } & Hit> = {
  kick: { from: 120, to: 46, soft: 1, level: 0.15, seconds: 0.13 },
  tabla: { from: 190, to: 128, soft: 2.3, level: 0.09, seconds: 0.2 },
  surdo: { from: 96, to: 62, soft: 1.25, level: 0.17, seconds: 0.26 },
  darbuka: { from: 165, to: 92, soft: 3.4, level: 0.115, seconds: 0.15 },
};
type Skin = Extract<Drum, 'kick' | 'tabla' | 'surdo' | 'darbuka'>;
const isSkin = (drum: Drum): drum is Skin => drum in SKINS;

/** Percussions soufflées : filtre du bruit blanc (Hz), volume et durée (s). */
const NOISES: Record<Exclude<Drum, Skin>, { type: BiquadFilterType; hz: number } & Hit> = {
  brush: { type: 'bandpass', hz: 2200, level: 0.05, seconds: 0.09 },
  hat: { type: 'highpass', hz: 7500, level: 0.022, seconds: 0.04 },
  ride: { type: 'highpass', hz: 5200, level: 0.017, seconds: 0.16 },
};
interface Hit {
  level: number;
  seconds: number;
}

/** La rue grande ouverte, puis entendue à travers une porte (Hz). */
const CUTOFF = { open: 14000, shut: 420 } as const;
/** Réglages des volumes : assez doux pour qu'on n'entende pas de cran (s). */
const GLIDE = 0.06;
/** Tangage de la mélodie au plus fort du stress (centièmes de demi-ton) et sa vitesse (Hz). */
const WOBBLE = { cents: 30, hz: 3.2 } as const;
/** Écho des façades : durée (s) et volume. C'est aussi lui qui donne sa largeur au son. */
const ECHO = { seconds: 0.8, level: 0.35 } as const;
const SILENCE = 0.0001;
const OCTAVE = 12;

/**
 * L'orchestre : fabrique les sons d'un pas de la partition. Tout est synthétisé, il n'y a aucun
 * fichier audio à charger. Reçoit un contexte audio quelconque, y compris hors ligne.
 */
export class Band {
  /** La rue passe par une « porte » (un filtre), le téléphone par son petit haut-parleur. */
  private readonly street: GainNode;
  private readonly door: BiquadFilterNode;
  private readonly phone: GainNode;
  /** Tic-tac et cœur : dans la tête du joueur, donc jamais étouffés. */
  private readonly head: GainNode;
  /** Désaccord commun à tout l'orchestre (centièmes) : disque freiné, plus tangage. */
  private readonly pitch: GainNode;
  private readonly bend: ConstantSourceNode;
  private readonly wobble: GainNode;
  private readonly noise: AudioBuffer;
  private readonly noiseFilters: Record<keyof typeof NOISES, BiquadFilterNode>;
  private readonly reed: PeriodicWave;
  /** Dernière consigne de `follow`, pour ne pas la répéter vingt fois par seconde. */
  private following = '';

  constructor(
    private readonly ctx: BaseAudioContext,
    out: AudioNode,
  ) {
    this.street = this.gain(1);
    this.door = this.filter('lowpass', CUTOFF.open, 0.5);
    this.street.connect(this.door).connect(out);
    const echo = ctx.createConvolver();
    echo.buffer = facades(ctx);
    this.door.connect(this.gain(ECHO.level)).connect(echo).connect(out);

    this.phone = this.gain(0);
    this.phone.connect(this.filter('bandpass', 1900, 0.7)).connect(out);

    this.head = this.gain(1);
    this.head.connect(out);

    this.pitch = this.gain(1);
    this.bend = ctx.createConstantSource();
    this.bend.offset.value = 0;
    this.bend.connect(this.pitch);
    this.bend.start();
    this.wobble = this.gain(0);
    const lfo = ctx.createOscillator();
    lfo.frequency.value = WOBBLE.hz;
    lfo.connect(this.wobble).connect(this.pitch);
    lfo.start();

    this.reed = ctx.createPeriodicWave(new Float32Array(REED.length), new Float32Array(REED));
    this.noise = ctx.createBuffer(1, ctx.sampleRate, ctx.sampleRate);
    const samples = this.noise.getChannelData(0);
    for (let i = 0; i < samples.length; i++) samples[i] = Math.random() * 2 - 1;
    const through = (drum: keyof typeof NOISES): BiquadFilterNode => {
      const node = this.filter(NOISES[drum].type, NOISES[drum].hz, 0.7);
      node.connect(this.street);
      return node;
    };
    this.noiseFilters = { brush: through('brush'), hat: through('hat'), ride: through('ride') };
  }

  /** Volumes et filtres : ils suivent la partie sans attendre la note suivante. */
  follow(mood: Mood, at: number): void {
    const { street, ringtone, muffle, nerves } = mood;
    const targets = [street, ringtone, muffle, nerves].map((x) => x.toFixed(2)).join(' ');
    if (targets === this.following) return;
    this.following = targets;
    this.street.gain.setTargetAtTime(mood.street, at, GLIDE);
    this.phone.gain.setTargetAtTime(mood.ringtone, at, GLIDE);
    const cutoff = CUTOFF.open * (CUTOFF.shut / CUTOFF.open) ** mood.muffle;
    this.door.frequency.setTargetAtTime(cutoff, at, GLIDE);
    this.wobble.gain.setTargetAtTime(WOBBLE.cents * mood.nerves, at, GLIDE);
  }

  /** L'orchestre ralentit comme un disque qu'on freine : le son plonge en `seconds`. */
  brake(at: number, seconds: number): void {
    const { offset } = this.bend;
    offset.cancelScheduledValues(at);
    offset.setValueAtTime(0, at);
    offset.linearRampToValueAtTime(-3000, at + seconds);
    this.street.gain.cancelScheduledValues(at);
    this.street.gain.setTargetAtTime(1, at, GLIDE);
    this.street.gain.setTargetAtTime(0, at + seconds * 0.55, seconds * 0.15);
    this.phone.gain.setTargetAtTime(0, at, GLIDE);
    this.door.frequency.setTargetAtTime(CUTOFF.open, at, GLIDE);
    this.following = '';
  }

  /** De nouveau d'aplomb, pour un nouveau départ. */
  straighten(at: number): void {
    this.bend.offset.cancelScheduledValues(at);
    this.bend.offset.setValueAtTime(0, at);
  }

  /** Joue un pas de la partition à l'instant `at`. `beat` : durée d'un temps (s). */
  play(step: Step, def: TuneDef, mood: Mood, at: number, beat: number): void {
    const { index, melody } = step;
    if (mood.street > 0) this.playStreet(step, def, mood, at, beat);
    if (melody && mood.ringtone > 0) {
      this.tone('ringtone', melody + OCTAVE, at, RING_SECONDS, this.phone);
    }

    if (mood.nerves > 0 && (index % 2 === 0 || mood.nerves > 0.6)) {
      const level = 0.05 * mood.nerves;
      this.knock(index % 4 < 2 ? 1900 : 1450, 1100, level, 0.03, at, 'triangle');
    }
    // « Boum-boum », deux fois par mesure. Le second coup est plus sourd.
    const thump = index % (def.steps / 2);
    if (mood.heartbeat > 0 && thump < 2) {
      const level = mood.heartbeat * (thump === 0 ? 0.16 : 0.1);
      this.knock(170, 55, level, 0.16, at, 'triangle');
    }
  }

  private playStreet(step: Step, def: TuneDef, mood: Mood, at: number, beat: number): void {
    const { index, melody, melodyLength, bass, chord, comp } = step;
    const { instruments, drums } = def;
    const written = (melodyLength * beat) / 2;
    if (melody) this.tone(instruments.melody, melody, at, written);
    if (bass) this.tone(instruments.bass, bass, at, beat);
    if (comp) for (const note of chord) this.tone(instruments.chords, note, at, 0.1);

    this.drum(drums.base, index, at);
    if (mood.guests >= 1) this.drum(drums.full, index, at);
    // Deuxième renfort : une clarinette harmonise la mélodie. Troisième : des étincelles.
    if (mood.guests >= 2 && melody) {
      this.tone('clarinet', harmonyBelow(melody, chord), at, written * 0.9);
    }
    if (mood.guests >= 3) {
      const note = chord[[0, 1, 2, 1][index % 4]! % chord.length]!;
      this.tone('sparkle', note + 2 * OCTAVE, at, 0);
    }
  }

  private drum(parts: TuneDef['drums']['base'], index: number, at: number): void {
    for (const [drum, bar] of Object.entries(parts) as Array<[Drum, string]>) {
      const cell = bar.replaceAll(' ', '')[index];
      const force = cell === 'x' ? 1 : cell === 'o' ? 0.45 : 0;
      if (force === 0) continue;
      if (isSkin(drum)) {
        const { from, to, soft, level, seconds } = SKINS[drum];
        const edge = force < 1 ? soft : 1;
        this.knock(from * edge, to * edge, level * force, seconds, at, 'sine', this.street);
      } else this.hiss(drum, force, at);
    }
  }

  /** Une note. `seconds` ne compte que pour les instruments à son tenu. */
  private tone(
    name: keyof typeof TIMBRES,
    midi: number,
    at: number,
    seconds: number,
    out: AudioNode = this.street,
  ): void {
    const { level, attack, partials, wave = 'sine', held = false }: Timbre = TIMBRES[name];
    for (const [ratio, share, decay] of partials) {
      const osc = this.ctx.createOscillator();
      if (wave === 'reed') osc.setPeriodicWave(this.reed);
      else osc.type = wave;
      osc.frequency.value = frequencyOf(midi) * ratio;
      if (out === this.street) {
        // Un calcul par bloc suffit pour tanguer, et coûte moins cher au téléphone.
        osc.detune.automationRate = 'k-rate';
        this.pitch.connect(osc.detune);
        // Sans cela, chaque note jouée resterait en mémoire jusqu'à la fin de la partie.
        osc.onended = () => this.pitch.disconnect(osc.detune);
      }
      const gain = this.gain(0);
      const release = at + attack + (held ? seconds : 0);
      const end = release + decay;
      gain.gain.setValueAtTime(SILENCE, at);
      gain.gain.exponentialRampToValueAtTime(level * share, at + attack);
      if (held) gain.gain.setValueAtTime(level * share, release);
      gain.gain.exponentialRampToValueAtTime(SILENCE, end);
      osc.connect(gain).connect(out);
      osc.start(at);
      osc.stop(end);
    }
  }

  /** Un coup dont la hauteur tombe : grosse caisse, cœur, horloge. */
  private knock(
    from: number,
    to: number,
    level: number,
    seconds: number,
    at: number,
    wave: OscillatorType,
    out: AudioNode = this.head,
  ): void {
    const osc = this.ctx.createOscillator();
    osc.type = wave;
    osc.frequency.setValueAtTime(from, at);
    osc.frequency.exponentialRampToValueAtTime(to, at + seconds * 0.7);
    const gain = this.gain(0);
    gain.gain.setValueAtTime(level, at);
    gain.gain.exponentialRampToValueAtTime(SILENCE, at + seconds);
    osc.connect(gain).connect(out);
    osc.start(at);
    osc.stop(at + seconds);
  }

  private hiss(drum: keyof typeof NOISES, force: number, at: number): void {
    const { level, seconds } = NOISES[drum];
    const source = this.ctx.createBufferSource();
    source.buffer = this.noise;
    const gain = this.gain(0);
    gain.gain.setValueAtTime(level * force, at);
    gain.gain.exponentialRampToValueAtTime(SILENCE, at + seconds);
    source.connect(gain).connect(this.noiseFilters[drum]);
    source.start(at, Math.random() * 0.8, seconds);
  }

  private gain(value: number): GainNode {
    const node = this.ctx.createGain();
    node.gain.value = value;
    return node;
  }

  private filter(type: BiquadFilterType, hz: number, q: number): BiquadFilterNode {
    const node = this.ctx.createBiquadFilter();
    node.type = type;
    node.frequency.value = hz;
    node.Q.value = q;
    return node;
  }
}

/** Réponse d'une rue bordée de façades : un souffle qui s'éteint, plus sourd que l'original. */
function facades(ctx: BaseAudioContext): AudioBuffer {
  const length = Math.floor(ctx.sampleRate * ECHO.seconds);
  const buffer = ctx.createBuffer(2, length, ctx.sampleRate);
  for (let channel = 0; channel < 2; channel++) {
    const samples = buffer.getChannelData(channel);
    let smooth = 0;
    for (let i = 0; i < length; i++) {
      smooth += 0.35 * (Math.random() * 2 - 1 - smooth);
      samples[i] = smooth * (1 - i / length) ** 3;
    }
  }
  return buffer;
}

/** La note de l'accord juste en dessous de la mélodie, à une tierce au moins. */
export function harmonyBelow(melody: number, chord: readonly number[]): number {
  for (let note = melody - 3; note > melody - 3 - OCTAVE; note--) {
    if (chord.some((tone) => (tone - note) % OCTAVE === 0)) return note;
  }
  return melody - OCTAVE;
}
