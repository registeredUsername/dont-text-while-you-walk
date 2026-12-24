import { GAME_CONFIG } from '@/config/gameConfig';
import type { GameState } from '@/core/types';

/**
 * L'ambiance : comment jouer l'air de la ville à cet instant. Tout va de 0 à 1, sauf mention
 * contraire. La musique lit la partie, elle n'y change rien.
 */
export interface Mood {
  /** Tempo : 0 = celui du départ, 1 = celui de la vitesse maximale. Négatif = plus lent. */
  pace: number;
  /** Volume de l'orchestre de la rue. */
  street: number;
  /** La rue s'étouffe, comme derrière une porte. */
  muffle: number;
  /** Volume de la sonnerie : la même mélodie, jouée par le téléphone. */
  ringtone: number;
  /** Musiciens qui rejoignent l'orchestre avec le combo, de 0 à 3. */
  guests: number;
  /** Stress : un tic-tac s'installe et la mélodie se met à tanguer. */
  nerves: number;
  /** Dernière vie : un cœur bat sous la musique. */
  heartbeat: number;
  /** Le joueur tombe : l'orchestre s'arrête comme un disque qu'on freine. */
  collapse: boolean;
}

/** Au menu : la mélodie et la basse, doucement. */
export const MENU_MOOD: Mood = {
  pace: -0.7,
  street: 0.8,
  muffle: 0.15,
  ringtone: 0,
  guests: 0,
  nerves: 0,
  heartbeat: 0,
  collapse: false,
};

/** La rue, quand on est encore chez soi. */
export const behindDoor = (mood: Mood): Mood => ({ ...mood, street: 0.45, muffle: 1 });

/** Ce que les boosts font au tempo. */
const BOOST_PACE = { none: 0, airplane: 0, espresso: -1.3, scooter: 0.45 } as const;

/** Le stress ne s'entend qu'à partir de ce niveau de la jauge. */
const CALM_STRESS = 0.3;

export function moodOf(state: GameState, multiplier: number): Mood {
  if (state.over) {
    // Plus que la sonnerie du téléphone, tombé hors de portée.
    return { ...MENU_MOOD, street: 0, ringtone: 0.8, collapse: true };
  }
  const phone = state.phone.progress;
  const mood: Mood = {
    pace: state.difficulty + BOOST_PACE[state.boost?.id ?? 'none'],
    street: 1 - 0.45 * phone,
    muffle: 0.85 * phone,
    ringtone: phone,
    guests: GAME_CONFIG.score.comboMultipliers.filter((m) => m > 1 && m <= multiplier).length,
    nerves: Math.max(0, state.stress / GAME_CONFIG.stress.max - CALM_STRESS) / (1 - CALM_STRESS),
    heartbeat: state.lives === 1 ? 1 : 0,
    collapse: false,
  };
  if (state.paused || state.resumeIn > 0) {
    return { ...mood, street: 0.5, muffle: 1, ringtone: 0, nerves: 0, heartbeat: 0 };
  }
  // Tutoriel : le temps retient son souffle, la musique aussi.
  if (state.tutorial?.prompt) return { ...mood, muffle: Math.max(mood.muffle, 0.7) };
  return mood;
}
