import type Phaser from 'phaser';
import { STRINGS } from '@/i18n/fr';
import { canVibrate, vibrate } from '@/platform/haptics';
import { getSettings, setSetting, type SettingKey } from '@/platform/settings';
import { playSfx } from '@/platform/sfx';
import { makeSwitch, SWITCH } from '@/render/ui';

const ROW = SWITCH.height + 14;
const KEYS: SettingKey[] = ['sound', 'music', 'vibration', 'leftHanded', 'calm'];

/**
 * Les réglages du joueur, un interrupteur par ligne à partir de `y`. Partagés par l'écran de pause
 * et celui des réglages. Renvoie la position de la ligne suivante.
 */
export function addSettings(scene: Phaser.Scene, x: number, y: number): number {
  const keys = KEYS.filter((key) => key !== 'vibration' || canVibrate());
  keys.forEach((key, i) => {
    const words = { on: STRINGS.yes, off: STRINGS.no };
    const value = (): boolean => getSettings()[key];
    makeSwitch(scene, x, y + i * ROW, STRINGS.settings[key], words, value, () => {
      setSetting(key, !value());
      // On entend et on sent tout de suite ce qu'on vient d'allumer.
      if (key === 'vibration') vibrate('medium');
      else playSfx('lane');
    });
  });
  return y + keys.length * ROW;
}
