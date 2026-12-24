import { loadNumber, saveNumber } from './storage';

/**
 * Réglages de test, cachés dans l'appli Réglages : appuyer 7 fois sur le numéro de version. Le niveau
 * de départ place la partie directement plus loin sur la courbe de difficulté.
 */
export const START_LEVELS = [
  { label: 'Normal', value: 0 },
  { label: 'Avancé', value: 0.6 },
  { label: 'Chaos', value: 1 },
] as const;

export const isTester = (): boolean => loadNumber('tester') === 1;

/** Refermer les réglages de test les remet à zéro : on ne reste pas invincible sans le savoir. */
export function setTester(tester: boolean): void {
  saveNumber('tester', tester ? 1 : 0);
  if (tester) return;
  saveStartLevelIndex(0);
  saveGodMode(false);
  saveUnlockAll(false);
}

export function loadStartLevelIndex(): number {
  const i = isTester() ? loadNumber('settings:startLevel') : 0;
  return i >= 0 && i < START_LEVELS.length ? i : 0;
}

export function saveStartLevelIndex(index: number): void {
  saveNumber('settings:startLevel', index);
}

export const loadGodMode = (): boolean => isTester() && loadNumber('settings:god') === 1;

export function saveGodMode(value: boolean): void {
  saveNumber('settings:god', value ? 1 : 0);
}

/** Toutes les villes et tous les niveaux, sans les gagner. */
export const loadUnlockAll = (): boolean => isTester() && loadNumber('settings:unlockAll') === 1;

export function saveUnlockAll(value: boolean): void {
  saveNumber('settings:unlockAll', value ? 1 : 0);
}
