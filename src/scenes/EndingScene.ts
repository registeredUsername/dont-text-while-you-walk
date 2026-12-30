import Phaser from 'phaser';
import type { GameContent } from '@/content/loadContent';
import { MENU_MOOD, type Mood } from '@/music/mood';
import { playMusic } from '@/music/player';
import { getProgress } from '@/platform/save';
import { playSfx } from '@/platform/sfx';
import { Lookout } from '@/render/Lookout';
import { dressHands } from '@/render/PhoneHands';
import { allStars, Ending } from '@/ui/ending';
import { mount } from '@/ui/layer';
import { REGISTRY, SCENES } from './keys';
import { travel } from './travel';

/** Tant qu'on regarde son téléphone, on entend à peine le reste. */
const ABSORBED: Mood = { ...MENU_MOOD, street: 0.4, muffle: 0.95 };
const LOOKING_UP: Mood = { ...MENU_MOOD, street: 0.9, muffle: 0.1 };

/** Les sept villes qui s'allument jouent le début de l'air de Genève (demi-tons, 0 = do). */
const CITY_NOTES = [4, 7, 12, 11, 9, 16, 24];

/** La fin du jeu, au bout du dernier trottoir. Voir src/ui/ending.ts et src/render/Lookout.ts. */
export class EndingScene extends Phaser.Scene {
  private lookout!: Lookout;
  private tune = '';
  private mood = ABSORBED;

  constructor() {
    super(SCENES.ending);
  }

  create(): void {
    const content = this.registry.get(REGISTRY.content) as GameContent;
    const [home = ''] = content.cityOrder;
    this.tune = content.cityOrder.at(-1) ?? '';
    this.mood = ABSORBED;
    // On peut revoir la fin depuis n'importe quelle ville : il faut remettre les gants.
    dressHands(this.textures, content.cities.get(this.tune)?.gravity !== undefined);
    this.lookout = new Lookout(this, (rank) => {
      playSfx('city', { pitch: 2 ** ((CITY_NOTES[rank] ?? 0) / 12) });
    });
    const ending = new Ending(this.textures, {
      wait: (ms) => new Promise((done) => this.time.delayedCall(ms, done)),
      progress: getProgress(),
      stars: allStars(content.levels.size),
      places: [...content.cities.values()].filter(({ passage }) => passage).length,
      onLookUp: () => this.lookout.lookUp(),
      // L'air du premier matin, une fois que tout le monde est là.
      onReunion: () => {
        this.tune = home;
        this.mood = LOOKING_UP;
      },
      onEnd: () => void travel(this, { key: SCENES.menu, cityId: home }),
    });
    mount(this, ending.element);
    void ending.play();
  }

  override update(_time: number, delta: number): void {
    this.lookout.update(delta);
    playMusic(this.tune, this.mood);
  }
}
