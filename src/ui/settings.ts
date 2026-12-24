import { STRINGS } from '@/i18n/fr';
import { canVibrate, vibrate } from '@/platform/haptics';
import { getSettings, setSetting, type SettingKey } from '@/platform/settings';
import { playSfx } from '@/platform/sfx';
import { h } from './dom';
import { switchRow } from './widgets';

const KEYS: SettingKey[] = ['sound', 'music', 'vibration', 'leftHanded', 'calm'];

/** Les réglages du joueur, un interrupteur par ligne. Partagés par la pause et l'appli Réglages. */
export function settingsList(onChange?: (key: SettingKey) => void): HTMLElement {
  const keys = KEYS.filter((key) => key !== 'vibration' || canVibrate());
  const rows = keys.map((key) =>
    switchRow(
      STRINGS.settings[key],
      () => getSettings()[key],
      () => {
        setSetting(key, !getSettings()[key]);
        // On entend et on sent tout de suite ce qu'on vient d'allumer.
        if (key === 'vibration') vibrate('medium');
        else playSfx('lane');
        onChange?.(key);
      },
    ),
  );
  return h('div', { class: 'card switches' }, ...rows);
}
