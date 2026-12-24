import type Phaser from 'phaser';
import { GAME_CONFIG } from '@/config/gameConfig';
import type { GameState, Gesture } from '@/core/types';
import { STRINGS } from '@/i18n/fr';
import { clamp, VIEW } from './layout';
import { GAME_FONT, onTap } from './ui';

const BLUE = 0x0a84ff;
const DEPTH = 3150;
/** Hauteur des mots et du doigt (px), et couleur de sa traînée. */
interface Place {
  caption: number;
  finger: number;
  trail: number;
}
const STREET: Place = { caption: 180, finger: 830, trail: 0xffffff };
/** Téléphone levé, tout se passe sur son écran : on doit voir la bande de rue et ses alertes. */
const PHONE_SCREEN: Place = { caption: 630, finger: 890, trail: BLUE };
/** Longueur du trajet du doigt (px). */
const TRAVEL = 250;
/** Une démonstration : le doigt se pose, fait le geste, s'en va, attend (ms). */
const DEMO = { press: 180, move: 420, leave: 240, rest: 260 } as const;
const DEMO_MS = DEMO.press + DEMO.move + DEMO.leave + DEMO.rest;

const DIRECTIONS: Partial<Record<Gesture, { x: number; y: number }>> = {
  swipeLeft: { x: -1, y: 0 },
  swipeRight: { x: 1, y: 0 },
  swipeUp: { x: 0, y: -1 },
  swipeDown: { x: 0, y: 1 },
};

/**
 * Le tutoriel à l'écran : quelques mots, un doigt animé qui montre le geste, l'avancement et un
 * bouton pour passer. C'est la simulation qui dit quand montrer le geste (`state.tutorial.prompt`).
 */
export class TutorialView {
  private readonly caption: Phaser.GameObjects.Container;
  private readonly bubble: Phaser.GameObjects.Rectangle;
  private readonly words: Phaser.GameObjects.Text;
  private readonly finger: Phaser.GameObjects.Graphics;
  private readonly dots: Phaser.GameObjects.Graphics;
  private readonly skip: Phaser.GameObjects.Container;
  private readonly skipWidth: number;
  /** Temps écoulé depuis que le geste est montré (ms). */
  private clock = 0;

  constructor(scene: Phaser.Scene, onSkip: () => void) {
    const text = { fontFamily: GAME_FONT, fontStyle: 'bold', color: '#ffffff', align: 'center' };
    this.bubble = scene.add.rectangle(0, 0, 10, 10, BLUE).setRounded(26);
    this.words = scene.add
      .text(0, 0, '', { ...text, fontSize: '50px', wordWrap: { width: 600 } })
      .setOrigin(0.5);
    this.caption = scene.add
      .container(VIEW.width / 2, 0, [this.bubble, this.words])
      .setDepth(DEPTH);
    this.finger = scene.add.graphics().setDepth(DEPTH);
    this.dots = scene.add.graphics().setDepth(DEPTH);

    const label = scene.add
      .text(0, 0, STRINGS.skipTutorial, { ...text, fontSize: '30px' })
      .setOrigin(0.5);
    this.skipWidth = label.width + 44;
    const button = scene.add.rectangle(0, 0, this.skipWidth, 60, 0x000000, 0.4).setRounded(30);
    const zone = scene.add.zone(0, 0, this.skipWidth + 40, 112);
    onTap(zone.setInteractive({ useHandCursor: true }), onSkip);
    this.skip = scene.add.container(0, 50, [button, label, zone]).setDepth(DEPTH);
    this.setLeftHanded(false);
  }

  setLeftHanded(leftHanded: boolean): void {
    const x = 24 + this.skipWidth / 2;
    this.skip.setX(leftHanded ? VIEW.width - x : x);
  }

  update(state: GameState, deltaMs: number): void {
    const { tutorial, lane, phone } = state;
    const prompt = tutorial?.prompt ?? false;
    this.finger.clear();
    this.dots.clear();
    this.skip.setVisible(tutorial !== null);
    this.caption.setVisible(prompt);
    this.clock = prompt ? this.clock + deltaMs : 0;
    if (!tutorial) return;
    this.drawProgress(tutorial.index, tutorial.count);
    if (!prompt) return;

    const place = phone.progress > 0.5 ? PHONE_SCREEN : STREET;
    this.caption.setY(place.caption);
    this.say(tutorial.step.caption);
    // Les mots arrivent avec un petit rebond.
    this.caption.setScale(1 + 0.15 * Math.max(0, 1 - this.clock / 160));
    // Au bord du trottoir, on ne montre que le côté possible.
    const edges: Partial<Record<number, Gesture>> = {
      0: 'swipeLeft',
      [GAME_CONFIG.lanes - 1]: 'swipeRight',
    };
    const blocked = phone.position === 'down' ? edges[lane] : undefined;
    const gestures = tutorial.step.gestures.filter((gesture) => gesture !== blocked);
    const gesture = gestures[Math.floor(this.clock / DEMO_MS) % gestures.length];
    if (gesture) this.drawFinger(gesture, this.clock % DEMO_MS, place);
  }

  private say(caption: string): void {
    if (this.words.text === caption) return;
    this.words.setText(caption);
    this.bubble
      .setSize(this.words.width + 64, this.words.height + 36)
      .setPosition(-this.bubble.width / 2, -this.bubble.height / 2)
      .setOrigin(0);
  }

  private drawProgress(index: number, count: number): void {
    for (let i = 0; i < count; i++) {
      const x = VIEW.width / 2 + (i - (count - 1) / 2) * 28;
      const current = i === index;
      this.dots.fillStyle(0x000000, 0.4).fillCircle(x, 50, current ? 13 : 10);
      this.dots.fillStyle(0xffffff, i <= index ? 1 : 0.35).fillCircle(x, 50, current ? 9 : 6);
    }
  }

  private drawFinger(gesture: Gesture, t: number, { finger, trail }: Place): void {
    const pressed = clamp(t / DEMO.press, 0, 1);
    const moved = clamp((t - DEMO.press) / DEMO.move, 0, 1);
    const left = clamp((t - DEMO.press - DEMO.move) / DEMO.leave, 0, 1);
    const alpha = Math.min(pressed, 1 - left);
    if (alpha <= 0) return;
    const g = this.finger;
    const eased = 1 - (1 - moved) ** 2;
    const direction = DIRECTIONS[gesture];
    const from = -TRAVEL / 2;
    const along = direction ? from + eased * TRAVEL : 0;
    const { x: dx, y: dy } = direction ?? { x: 0, y: 0 };
    const x = VIEW.width / 2 + along * dx;
    const y = finger + along * dy;

    if (direction) {
      // Une traînée, depuis l'endroit où le doigt s'est posé.
      for (let k = 0; k <= 16; k++) {
        const p = from + ((along - from) * k) / 16;
        g.fillStyle(trail, 0.1 * alpha);
        g.fillCircle(VIEW.width / 2 + p * dx, finger + p * dy, 12 + k * 1.6);
      }
    } else if (gesture === 'longPress') {
      // Un anneau qui se remplit tant que le doigt reste posé.
      g.lineStyle(12, trail, alpha).beginPath();
      g.arc(x, y, 74, -Math.PI / 2, -Math.PI / 2 + moved * 2 * Math.PI).strokePath();
    } else {
      // Un tap : une onde part du doigt.
      g.lineStyle(10 * (1 - moved) + 2, trail, 0.9 * (1 - moved));
      g.strokeCircle(x, y, 48 + 90 * eased);
    }
    const radius = 62 - 18 * pressed;
    g.fillStyle(0xffffff, 0.95 * alpha).fillCircle(x, y, radius);
    g.lineStyle(7, BLUE, alpha).strokeCircle(x, y, radius);
  }
}
