import Phaser from 'phaser';
import { ContentError, loadContent, type GameContent } from '@/content/loadContent';
import { readDebugParams, type DebugParams } from '@/debug/params';
import { setMuted } from '@/platform/audio';
import { STRINGS } from '@/i18n/fr';
import { loadCity } from '@/render/cityModels';
import { VIEW } from '@/render/layout';
import { photographHands } from '@/render/PhoneHands';
import { loadPhotos } from '@/render/photos';
import { PhotoStudio } from '@/render/PhotoStudio';
import { getStage } from '@/render/street3d/Stage';
import { GAME_FONT, loadGameFont, UI_FONT } from '@/render/ui';
import { REGISTRY, SCENES, type GameSceneData } from './keys';
import { cityAhead } from './travel';

/**
 * Démarrage : lit les paramètres de debug, valide le contenu, charge la ville du prochain trajet.
 * Si un JSON est invalide, l'erreur s'affiche à l'écran (pratique pour qui édite le contenu).
 * Les autres villes se chargent quand on y va, voir travel.ts.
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

    let content: GameContent;
    try {
      content = loadContent();
    } catch (error) {
      const lines = error instanceof ContentError ? error.problems : [String(error)];
      this.showError(error, STRINGS.contentError, lines);
      return;
    }
    this.registry.set(REGISTRY.content, content);
    const direct = directStart(content, params);

    try {
      getStage(this.scale);
    } catch (error) {
      this.showError(error, STRINGS.noWebgl, [String(error)]);
      return;
    }
    this.add
      .text(VIEW.width / 2, VIEW.height / 2, STRINGS.loading, {
        fontFamily: GAME_FONT,
        fontSize: '30px',
        color: '#aeaeb2',
      })
      .setOrigin(0.5);
    const cityId = direct?.cityId ?? cityAhead(content);
    void Promise.all([
      loadCity(content, cityId, this.progressBar()),
      loadPhotos(this.textures),
      loadGameFont(),
    ]).then(() => {
      this.photographHands();
      if (direct) this.scene.start(SCENES.game, direct);
      else this.scene.start(SCENES.menu);
    });
  }

  /** Une barre sous le texte de chargement. Renvoie de quoi la remplir, de 0 à 1. */
  private progressBar(): (part: number) => void {
    const { width, height } = { width: 320, height: 12 };
    const [x, y] = [VIEW.width / 2 - width / 2, VIEW.height / 2 + 44];
    this.add.rectangle(x, y, width, height, 0x3a3d45).setOrigin(0).setRounded(6);
    const fill = this.add.rectangle(x, y, height, height, 0xffc93c).setOrigin(0).setRounded(6);
    return (part) => void (fill.width = Math.max(height, width * part));
  }

  /** Les mains du joueur. Si c'est impossible, le jeu s'en passe. */
  private photographHands(): void {
    try {
      const studio = new PhotoStudio();
      photographHands(this.textures, studio);
      studio.close();
    } catch (error) {
      console.error('Les mains ne peuvent pas être dessinées sur cet appareil', error);
    }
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

/** Démarrage direct dans une ville ou un niveau, pour tester : sans tutoriel, sauf demande. */
function directStart(content: GameContent, params: DebugParams): GameSceneData | undefined {
  const { city, level, seed, tutorial } = params;
  const inLevel = content.cityOrder.find((id) =>
    content.cities.get(id)?.levels.some((one) => one.id === level),
  );
  const cityId = inLevel ?? (city && content.cities.has(city) ? city : undefined);
  if (!cityId) return undefined;
  const levelId = inLevel && level ? level : undefined;
  return { cityId, levelId, seed: seed ?? undefined, tutorial: tutorial ?? false };
}
