import { duckMusic, runningAudio } from './audio';
import { getSettings } from './settings';

/**
 * Sons placeholders générés (bips), en attendant de vrais fichiers audio.
 * Chaque catégorie de notification a son propre son : on doit pouvoir jouer « à l'oreille ».
 */
export type SfxName =
  | 'notif.family'
  | 'notif.work'
  | 'notif.spam'
  | 'notif.dating'
  | 'notif.social'
  | 'notif.system'
  | 'correct'
  | 'wrong'
  | 'expired'
  | 'collision'
  | 'fall'
  | 'nearMiss'
  | 'pickup'
  | 'phone'
  | 'lane'
  | 'jump'
  | 'duck'
  | 'key'
  | 'tick'
  | 'cheer'
  | 'arrived'
  | 'star'
  | 'alarm'
  | 'door'
  | 'boost'
  | 'boostEnd'
  | 'swept'
  | 'bounce'
  | 'warp'
  | 'coin'
  | 'finale'
  | 'powerOff'
  | 'honk'
  | 'splat'
  | 'wipe'
  | 'drum'
  | 'meow'
  | 'calm'
  | 'city';

/** `slideTo` : la note glisse jusqu'à cette fréquence (sifflet à coulisse, ressort). */
type Note = [frequency: number, duration: number, type?: OscillatorType, slideTo?: number];

const SOUNDS: Record<SfxName, Note[]> = {
  'notif.family': [
    [880, 0.08],
    [1175, 0.12],
  ],
  'notif.work': [
    [440, 0.1, 'square'],
    [440, 0.1, 'square'],
  ],
  'notif.spam': [[1500, 0.05, 'sawtooth']],
  'notif.dating': [
    [660, 0.07],
    [990, 0.07],
    [1320, 0.1],
  ],
  'notif.social': [
    [740, 0.06],
    [740, 0.06],
  ],
  'notif.system': [[520, 0.15, 'triangle']],
  correct: [
    [1046, 0.06],
    [1568, 0.08],
  ],
  wrong: [[180, 0.18, 'square']],
  expired: [
    [300, 0.12, 'triangle'],
    [220, 0.15, 'triangle'],
  ],
  collision: [
    [90, 0.12, 'sawtooth'],
    [180, 0.14, 'triangle', 620],
    [620, 0.16, 'triangle', 260],
  ],
  fall: [
    [1250, 0.68, 'sine', 170],
    [75, 0.2, 'sawtooth'],
  ],
  nearMiss: [
    [1200, 0.04],
    [1600, 0.05],
  ],
  pickup: [
    [784, 0.06],
    [1046, 0.06],
    [1318, 0.1],
  ],
  phone: [[600, 0.03, 'triangle']],
  lane: [[400, 0.02, 'triangle']],
  jump: [
    [300, 0.05],
    [520, 0.09],
  ],
  duck: [
    [360, 0.05, 'triangle'],
    [240, 0.08, 'triangle'],
  ],
  key: [[1318, 0.04, 'triangle']],
  tick: [[784, 0.09, 'triangle']],
  cheer: [
    [784, 0.07, 'triangle'],
    [988, 0.07, 'triangle'],
    [1318, 0.14, 'triangle'],
  ],
  arrived: [
    [523, 0.09, 'triangle'],
    [659, 0.09, 'triangle'],
    [784, 0.09, 'triangle'],
    [1046, 0.16, 'triangle'],
    [784, 0.09, 'triangle'],
    [1046, 0.34, 'triangle'],
  ],
  star: [
    [1046, 0.06, 'triangle'],
    [1568, 0.16, 'triangle'],
  ],
  alarm: [
    [1976, 0.06, 'square'],
    [1976, 0.06, 'square'],
    [1976, 0.06, 'square'],
  ],
  door: [
    [95, 0.09, 'triangle'],
    [210, 0.32, 'sawtooth', 330],
    [330, 0.14, 'triangle', 240],
  ],
  boost: [
    [523, 0.05, 'square'],
    [784, 0.05, 'square'],
    [1046, 0.05, 'square'],
    [1046, 0.24, 'triangle', 2093],
  ],
  boostEnd: [[1046, 0.22, 'triangle', 392]],
  swept: [
    [220, 0.05, 'triangle'],
    [440, 0.12, 'triangle', 1320],
  ],
  bounce: [
    [140, 0.08, 'triangle', 90],
    [180, 0.38, 'sine', 1500],
  ],
  warp: [
    [330, 0.28, 'sine', 1760],
    [1760, 0.3, 'sine', 660],
  ],
  coin: [
    [988, 0.05, 'square'],
    [1318, 0.13, 'triangle'],
  ],
  finale: [
    [392, 0.12, 'square'],
    [392, 0.06, 'square'],
    [523, 0.12, 'square'],
    [659, 0.12, 'square'],
    [784, 0.3, 'square'],
  ],
  powerOff: [
    [784, 0.14, 'triangle'],
    [523, 0.14, 'triangle'],
    [392, 0.5, 'triangle', 98],
  ],
  honk: [
    [415, 0.09, 'sawtooth'],
    [415, 0.05, 'sine'],
    [415, 0.24, 'sawtooth', 392],
  ],
  splat: [
    [260, 0.06, 'triangle', 110],
    [1100, 0.13, 'sine', 320],
  ],
  wipe: [[620, 0.15, 'sine', 1500]],
  drum: [
    [190, 0.07, 'triangle', 95],
    [280, 0.06, 'triangle', 170],
  ],
  meow: [
    [640, 0.1, 'triangle', 960],
    [960, 0.24, 'triangle', 540],
  ],
  calm: [[1760, 0.45, 'sine', 587]],
  // Une note de boîte à musique, pour chaque ville qui s'allume à la fin.
  city: [
    [262, 0.03, 'triangle'],
    [523, 0.9, 'sine'],
  ],
};

/** Ces sons doivent s'entendre : la musique s'efface un instant derrière eux. */
const FOREGROUND =
  /^(notif\.|collision|fall|wrong|expired|cheer|pickup|arrived|boost$|warp|finale|honk)/;

/** `pitch` : 2 = une octave au-dessus. */
export function playSfx(name: SfxName, { volume = 0.15, pitch = 1 } = {}): void {
  const audio = runningAudio();
  if (!audio || !getSettings().sound) return;
  const { ctx } = audio;
  let t = ctx.currentTime;
  for (const [frequency, duration, type = 'sine', slideTo = frequency] of SOUNDS[name]) {
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.type = type;
    osc.frequency.setValueAtTime(frequency * pitch, t);
    osc.frequency.exponentialRampToValueAtTime(slideTo * pitch, t + duration);
    gain.gain.setValueAtTime(volume, t);
    gain.gain.exponentialRampToValueAtTime(0.0001, t + duration);
    osc.connect(gain).connect(ctx.destination);
    osc.start(t);
    osc.stop(t + duration);
    t += duration * 0.9;
  }
  if (FOREGROUND.test(name)) duckMusic(t - ctx.currentTime);
}
