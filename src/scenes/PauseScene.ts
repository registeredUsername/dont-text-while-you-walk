import Phaser from 'phaser';
import { STRINGS } from '@/i18n/fr';
import { VIEW } from '@/render/layout';
import { makeButton, UI_FONT } from '@/render/ui';
import { SCENES, type PauseData } from './keys';
import { addSettings } from './settingsPanel';

/**
 * L'écran de pause, posé sur la partie figée. Il est opaque : on ne met pas en pause pour lire
 * tranquillement ses notifications.
 */
export class PauseScene extends Phaser.Scene {
  constructor() {
    super(SCENES.pause);
  }

  create({ onResume, replay }: PauseData): void {
    const cx = VIEW.width / 2;
    this.add.rectangle(0, 0, VIEW.width, VIEW.height, 0x1d1f24, 0.97).setOrigin(0);
    this.add
      .text(cx, 170, STRINGS.paused, {
        fontFamily: UI_FONT,
        fontSize: '72px',
        fontStyle: 'bold',
        color: '#ffffff',
      })
      .setOrigin(0.5);

    const resume = (): void => {
      this.scene.stop();
      onResume();
    };
    makeButton(this, cx, 320, STRINGS.resume, resume, { width: 560, height: 110 });
    const next = addSettings(this, cx, 460);

    const small = { width: 270, height: 84, color: 0x3a3a3c, fontSize: 28 };
    makeButton(
      this,
      cx - 145,
      next + 50,
      STRINGS.restart,
      () => this.scene.start(SCENES.game, replay),
      small,
    );
    makeButton(
      this,
      cx + 145,
      next + 50,
      STRINGS.quit,
      () => {
        this.scene.stop(SCENES.game);
        this.scene.start(SCENES.menu);
      },
      small,
    );

    this.input.keyboard?.on('keydown-ESC', resume);
    this.input.keyboard?.on('keydown-P', resume);
  }
}
