import Phaser from 'phaser';
import { STRINGS } from '@/i18n/fr';
import { VIEW } from '@/render/layout';
import { makeButton, UI_FONT } from '@/render/ui';
import { SCENES } from './keys';
import { addSettings } from './settingsPanel';

/** Les réglages, depuis le menu. En pleine partie, ils sont sur l'écran de pause. */
export class SettingsScene extends Phaser.Scene {
  constructor() {
    super(SCENES.settings);
  }

  create(): void {
    const cx = VIEW.width / 2;
    this.cameras.main.setBackgroundColor('#1d1f24');
    this.add
      .text(cx, 170, STRINGS.settingsTitle, {
        fontFamily: UI_FONT,
        fontSize: '72px',
        fontStyle: 'bold',
        color: '#ffffff',
      })
      .setOrigin(0.5);
    const next = addSettings(this, cx, 330);
    const back = (): void => void this.scene.start(SCENES.menu);
    makeButton(this, cx, next + 60, STRINGS.back, back, { width: 560 });
    this.input.keyboard?.on('keydown-ESC', back);
  }
}
