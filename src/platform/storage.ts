/** Sauvegarde locale minimale. Passera par @capacitor/preferences si besoin en natif. */
const PREFIX = 'dtwyw:';

export function loadText(key: string): string | null {
  try {
    return localStorage.getItem(PREFIX + key);
  } catch {
    return null;
  }
}

export function saveText(key: string, value: string): void {
  try {
    localStorage.setItem(PREFIX + key, value);
  } catch {
    // Navigation privée ou stockage plein : on ignore.
  }
}

export function loadNumber(key: string, fallback = 0): number {
  const raw = loadText(key);
  const value = raw === null ? NaN : Number(raw);
  return Number.isFinite(value) ? value : fallback;
}

export const saveNumber = (key: string, value: number): void => saveText(key, String(value));
