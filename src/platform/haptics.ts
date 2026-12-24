import { Capacitor } from '@capacitor/core';
import { Haptics, ImpactStyle } from '@capacitor/haptics';
import { getSettings } from './settings';

export type HapticKind = 'light' | 'medium' | 'heavy';

/** Faux là où aucune vibration n'est possible : ordinateur, navigateur de l'iPhone. */
export function canVibrate(): boolean {
  return Capacitor.isNativePlatform() || 'vibrate' in navigator;
}

/** Vibration courte. Native (Capacitor) sur iOS/Android, API Vibration dans le navigateur. */
export function vibrate(kind: HapticKind): void {
  if (!getSettings().vibration) return;
  try {
    if (Capacitor.isNativePlatform()) {
      const style =
        kind === 'heavy'
          ? ImpactStyle.Heavy
          : kind === 'medium'
            ? ImpactStyle.Medium
            : ImpactStyle.Light;
      void Haptics.impact({ style });
    } else if ('vibrate' in navigator) {
      navigator.vibrate(kind === 'heavy' ? 80 : kind === 'medium' ? 35 : 12);
    }
  } catch {
    // Pas de vibration disponible : ce n'est pas grave.
  }
}
