import Phaser from 'phaser';
import { STRINGS } from '@/i18n/fr';
import { h } from '@/ui/dom';
import { mount } from '@/ui/layer';
import { settingsList } from '@/ui/settings';
import { button } from '@/ui/widgets';
import { SCENES, type PauseData } from './keys';

/**
 * L'écran de pause, posé sur la partie figée. Il est opaque : on ne met pas en pause pour lire
 * tranquillement ses notifications.
 */
export class PauseScene extends Phaser.Scene {
  constructor() {
    super(SCENES.pause);
  }

  create({ onResume, replay }: PauseData): void {
    const resume = (): void => {
      this.scene.stop();
      onResume();
    };
    const restart = (): void => void this.scene.start(SCENES.game, replay);
    const quit = (): void => {
      this.scene.stop(SCENES.game);
      this.scene.start(SCENES.menu);
    };
    mount(
      this,
      h(
        'section',
        { class: 'pause' },
        h('h1', {}, STRINGS.paused),
        button(STRINGS.resume, resume, { look: 'main', icon: 'play' }),
        settingsList(),
        h('div', { class: 'pair' }, button(STRINGS.restart, restart), button(STRINGS.quit, quit)),
      ),
    );
    this.input.keyboard?.on('keydown-ESC', resume);
    this.input.keyboard?.on('keydown-P', resume);
  }
}
