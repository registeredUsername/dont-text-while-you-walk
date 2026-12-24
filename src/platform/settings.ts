import { loadNumber, saveNumber } from './storage';

/** Réglages du joueur, mémorisés sur l'appareil. */
export interface Settings {
  /** Bruitages, dont le son de chaque type de notification. */
  sound: boolean;
  music: boolean;
  vibration: boolean;
  /** L'interface du téléphone en miroir. Les gestes ne changent pas. */
  leftHanded: boolean;
  /** Moins de secousses : ni tremblement, ni caméra qui bascule. */
  calm: boolean;
}

export type SettingKey = keyof Settings;

let current: Settings | undefined;

/** Les réglages en cours. À relire à chaque usage : ils changent pendant la pause. */
export function getSettings(): Readonly<Settings> {
  current ??= {
    sound: load('sound', true),
    music: load('music', true),
    vibration: load('vibration', true),
    leftHanded: load('leftHanded', false),
    calm: load('calm', prefersReducedMotion()),
  };
  return current;
}

export function setSetting(key: SettingKey, value: boolean): void {
  current = { ...getSettings(), [key]: value };
  saveNumber(`settings:${key}`, value ? 1 : 0);
}

function load(key: SettingKey, fallback: boolean): boolean {
  return loadNumber(`settings:${key}`, fallback ? 1 : 0) === 1;
}

/** Le téléphone du joueur demande déjà de réduire les animations. */
function prefersReducedMotion(): boolean {
  return globalThis.matchMedia?.('(prefers-reduced-motion: reduce)').matches ?? false;
}

/** Le tutoriel ne s'impose qu'une fois. Il reste accessible depuis le menu. */
export const isTutorialDone = (): boolean => loadNumber('tutorialDone') === 1;
export const markTutorialDone = (): void => saveNumber('tutorialDone', 1);

/** L'intro non plus. On peut la revoir depuis les réglages. */
export const isIntroSeen = (): boolean => loadNumber('introSeen') === 1;
export const markIntroSeen = (): void => saveNumber('introSeen', 1);
