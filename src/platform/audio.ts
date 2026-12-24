/** Le contexte audio partagé par les bruitages et la musique. */
export interface Audio {
  ctx: AudioContext;
  /** Entrée de la musique. Elle s'efface un instant derrière les bruitages (voir `duckMusic`). */
  music: GainNode;
}

/** Niveau de la musique pendant un bruitage important, et temps pour s'effacer puis revenir (s). */
const DUCK = { level: 0.35, attack: 0.02, release: 0.22 } as const;

let audio: Audio | undefined;
let muted = false;

/** Coupe tout (?mute=1), quels que soient les réglages. */
export function setMuted(value: boolean): void {
  muted = value;
}

/**
 * À appeler une fois au démarrage. Les navigateurs n'autorisent le son qu'à partir d'un geste du
 * joueur, et celui de l'iPhone seulement quand le doigt se lève : on tente à chaque geste. Et plus
 * un son quand l'appli passe en arrière-plan.
 */
export function watchAudio(): void {
  for (const type of ['pointerdown', 'pointerup', 'touchend', 'keydown']) {
    window.addEventListener(type, unlock, { capture: true, passive: true });
  }
  document.addEventListener('visibilitychange', () => {
    if (document.hidden) void audio?.ctx.suspend();
    else void audio?.ctx.resume();
  });
}

/** undefined tant que le joueur n'a rien touché, en arrière-plan, ou si tout est coupé. */
export function runningAudio(): Audio | undefined {
  return !muted && audio?.ctx.state === 'running' ? audio : undefined;
}

/** La musique laisse la place à un bruitage : les notifications doivent se reconnaître à l'oreille. */
export function duckMusic(seconds: number): void {
  const running = runningAudio();
  if (!running) return;
  const { ctx, music } = running;
  const { level, attack, release } = DUCK;
  const now = ctx.currentTime;
  music.gain.cancelScheduledValues(now);
  music.gain.setTargetAtTime(level, now, attack);
  music.gain.setTargetAtTime(1, now + seconds, release);
}

function unlock(): void {
  try {
    audio ??= open();
    if (audio.ctx.state !== 'running' && !document.hidden) void audio.ctx.resume();
  } catch {
    // Pas de son sur cet appareil : on joue en silence.
  }
}

function open(): Audio {
  const ctx = new AudioContext();
  const music = ctx.createGain();
  music.connect(ctx.destination);
  return { ctx, music };
}
