import { runningAudio } from '@/platform/audio';
import { getSettings } from '@/platform/settings';
import { Band } from './Band';
import type { Mood } from './mood';
import { getTune, type Tune } from './tunes';

/** Les notes sont confiées au navigateur un peu en avance : une image qui traîne ne s'entend pas. */
const LOOKAHEAD = 0.2;
const TICK_MS = 50;
/** Durée du freinage quand le joueur tombe (s). */
const BRAKE_SECONDS = 1.1;
/** Volume général : une dizaine de décibels sous les bruitages, qui comptent davantage. */
const LEVEL = 1.6;

/** Ce qu'on nous demande de jouer. */
let wanted: { cityId: string; mood: Mood } | undefined;
let timer: ReturnType<typeof setInterval> | undefined;

/** L'orchestre, et son volume général qui ouvre et ferme la musique sans claquement. */
let stage: { band: Band; volume: GainNode } | undefined;
/** L'air en cours (aucun = silence), le pas suivant et son heure. */
let tune: Tune | undefined;
let position = 0;
let nextAt = 0;
/** Depuis quand le joueur est tombé, et l'ambiance juste avant. */
let fall: { at: number; mood: Mood } | undefined;
let lastMood: Mood | undefined;

/**
 * L'air à jouer, et l'ambiance du moment. À appeler aussi souvent qu'on veut : la musique suit. Elle
 * démarre toute seule dès que le son est permis, et se tait si le joueur l'a coupée.
 */
export function playMusic(cityId: string, mood: Mood): void {
  wanted = { cityId, mood };
  timer ??= setInterval(tick, TICK_MS);
}

function tick(): void {
  const audio = runningAudio();
  if (!audio || !wanted) return;
  const { ctx, music } = audio;
  const now = ctx.currentTime;
  if (!getSettings().music) {
    if (tune) stage?.volume.gain.setTargetAtTime(0, now, 0.05);
    tune = undefined;
    return;
  }

  const { cityId, mood } = wanted;
  const { band, volume } = (stage ??= open(ctx, music));
  const next = getTune(cityId);
  if (tune !== next || (fall && !mood.collapse)) {
    // Nouvel air ou nouvelle partie : on reprend au début, après un court silence.
    tune = next;
    position = 0;
    nextAt = now + 0.25;
    fall = undefined;
    band.straighten(now + 0.2);
    volume.gain.cancelScheduledValues(now);
    volume.gain.setTargetAtTime(0, now, 0.04);
    volume.gain.setTargetAtTime(LEVEL, now + 0.2, 0.02);
  }
  if (mood.collapse && !fall) {
    fall = { at: now, mood: { ...(lastMood ?? mood), street: 1, ringtone: 0 } };
    band.brake(now, BRAKE_SECONDS);
  }
  lastMood = mood;

  // Pendant la chute, l'orchestre joue encore, de plus en plus lentement.
  const braked = fall ? (now - fall.at) / BRAKE_SECONDS : 1;
  const falling = fall !== undefined && braked < 1;
  const heard = falling ? fall!.mood : mood;
  if (!falling) band.follow(heard, now);

  const { steps, def } = tune;
  const { start, max } = def.tempo;
  const beat = 60 / (start + (max - start) * heard.pace) / (falling ? 1 - 0.8 * braked : 1);
  if (nextAt < now) nextAt = now + 0.05;
  while (nextAt < now + LOOKAHEAD) {
    const step = steps[position]!;
    band.play(step, def, heard, nextAt, beat);
    nextAt += beat * (step.index % 2 === 0 ? def.swing : 1 - def.swing);
    position = (position + 1) % steps.length;
  }
}

function open(ctx: BaseAudioContext, out: AudioNode) {
  const volume = ctx.createGain();
  volume.gain.value = 0;
  volume.connect(out);
  return { band: new Band(ctx, volume), volume };
}
