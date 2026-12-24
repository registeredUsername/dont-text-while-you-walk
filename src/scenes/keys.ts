import type { GameStats } from '@/core/types';

/** Noms des scènes et clés du registre partagé entre scènes. */
export const SCENES = {
  boot: 'Boot',
  menu: 'Menu',
  game: 'Game',
  pause: 'Pause',
  result: 'Result',
  ending: 'Ending',
} as const;

export const REGISTRY = {
  content: 'content',
  debug: 'debugParams',
} as const;

export interface GameSceneData {
  cityId: string;
  /** Le niveau à jouer. Sans lui : mode infini. */
  levelId?: string;
  seed?: number;
  /** Difficulté de départ (0 à 1), voir le réglage de test « Départ ». */
  startDifficulty?: number;
  /** Invincible (réglage de test). */
  god?: boolean;
  /** Commence par l'intro : le réveil, la porte, la rue. */
  intro?: boolean;
  /** Commence par le tutoriel. Par défaut : seulement si le joueur ne l'a jamais fini. */
  tutorial?: boolean;
}

export interface PauseData {
  onResume: () => void;
  /** Pour recommencer la partie avec les mêmes options. */
  replay: GameSceneData;
}

export interface ResultData {
  cityId: string;
  /** Le niveau joué, et s'il est réussi. */
  levelId?: string;
  arrived: boolean;
  /** Chemin parcouru, de 0 à 1. */
  progress: number;
  startDifficulty: number;
  god: boolean;
  seed: number;
  score: number;
  distance: number;
  time: number;
  stats: GameStats;
}
