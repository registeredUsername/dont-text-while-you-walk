import Phaser from 'phaser';
import type { GameContent } from '@/content/loadContent';
import { MENU_MOOD, type Mood } from '@/music/mood';
import { playMusic } from '@/music/player';
import { getProgress } from '@/platform/save';
import { StreetBackdrop } from '@/render/StreetBackdrop';
import { allStars, Ending } from '@/ui/ending';
import { mount } from '@/ui/layer';
import { REGISTRY, SCENES } from './keys';
import { cityAhead, travel } from './travel';

/** Tant qu'on regarde son téléphone, on entend à peine la rue. */
const ABSORBED: Mood = { ...MENU_MOOD, street: 0.45, muffle: 0.9 };
const LOOKING_UP: Mood = { ...MENU_MOOD, street: 1, muffle: 0 };

/** La fin du jeu, dans la rue du dernier niveau. Voir src/ui/ending.ts. */
export class EndingScene extends Phaser.Scene {
  private street!: StreetBackdrop;
  private cityId = '';
  private mood = ABSORBED;

  constructor() {
    super(SCENES.ending);
  }

  create(): void {
    const content = this.registry.get(REGISTRY.content) as GameContent;
    this.cityId = content.cityOrder.at(-1) ?? '';
    const city = content.cities.get(this.cityId);
    this.mood = ABSORBED;
    this.street = new StreetBackdrop(this, content, this.cityId, city?.levels.at(-1)?.light);
    const ending = new Ending(this.textures, {
      progress: getProgress(),
      stars: allStars(content.levels.size),
      photos: [...content.cities.values()].filter(({ passage }) => passage).length,
      onLookUp: () => {
        this.mood = LOOKING_UP;
        this.street.lookUp();
      },
      onEnd: () => void travel(this, { key: SCENES.menu, cityId: cityAhead(content) }),
    });
    mount(this, ending.element);
    void ending.play();
    this.events.once('shutdown', () => ending.stop());
  }

  override update(_time: number, delta: number): void {
    this.street.update(delta);
    playMusic(this.cityId, this.mood);
  }
}
