import Phaser from 'phaser';
import { ContentError, loadContent } from '@/content/loadContent';
import { readDebugParams } from '@/debug/params';
import { setMuted } from '@/platform/sfx';
import { STRINGS } from '@/i18n/fr';
import { obstacleModels } from '@/render/assetManifest';
import { VIEW } from '@/render/layout';
import { HANDS_MODEL, photographHands } from '@/render/PhoneHands';
import { LOST_PHONE_MODEL } from '@/render/street3d/PlayerFall';
import { loadModels } from '@/render/street3d/models';
import { getStage } from '@/render/street3d/Stage';
import { sceneryModels } from '@/render/street3d/streetSets';
import { UI_FONT } from '@/render/ui';
import { REGISTRY, SCENES } from './keys';

/**
 * Démarrage : lit les paramètres de debug, valide le contenu, charge les modèles 3D.
 * Si un JSON est invalide, l'erreur s'affiche à l'écran (pratique pour qui édite le contenu).
 * C'est aussi ici qu'on chargera les vraies images et sons (this.load...).
 */
export class BootScene extends Phaser.Scene {
  constructor() {
    super(SCENES.boot);
  }

  create(): void {
    this.cameras.main.setBackgroundColor('#1d1f24');
    const params = readDebugParams(window.location.search);
    this.registry.set(REGISTRY.debug, params);
    setMuted(params.mute);

    let content;
    try {
      content = loadContent();
    } catch (error) {
      const lines = error instanceof ContentError ? error.problems : [String(error)];
      this.showError(error, STRINGS.contentError, lines);
      return;
    }
    this.registry.set(REGISTRY.content, content);
    const city = params.city && content.cities.has(params.city) ? params.city : null;

    try {
      getStage(this.scale);
    } catch (error) {
      this.showError(error, STRINGS.noWebgl, [String(error)]);
      return;
    }
    this.add
      .text(VIEW.width / 2, VIEW.height / 2, STRINGS.loading, {
        fontFamily: UI_FONT,
        fontSize: '30px',
        color: '#aeaeb2',
      })
      .setOrigin(0.5);
    const player = [HANDS_MODEL, LOST_PHONE_MODEL];
    void loadModels([...obstacleModels(), ...sceneryModels(), ...player]).then(() => {
      photographHands(this.textures);
      if (city) this.scene.start(SCENES.game, { cityId: city, seed: params.seed ?? undefined });
      else this.scene.start(SCENES.menu);
    });
  }

  private showError(error: unknown, title: string, lines: string[]): void {
    console.error(error);
    this.add.text(24, 24, `${title}\n\n${lines.map((l) => `• ${l}`).join('\n')}`, {
      fontFamily: UI_FONT,
      fontSize: '24px',
      color: '#ff6b6b',
      wordWrap: { width: VIEW.width - 48 },
    });
  }
}
