import type Phaser from 'phaser';
import type { NotificationDef } from '@/content/schemas';
import type { NotificationInstance } from '@/core/types';
import { typeset } from '@/i18n/typography';
import { PHONE } from './layout';
import { PHOTO } from './photos';
import { UI_FONT } from './ui';

const CATEGORY_COLORS: Record<NotificationDef['category'], number> = {
  family: 0xe76f51,
  work: 0x264653,
  spam: 0x8d8d8d,
  dating: 0xe63977,
  social: 0x2a9d8f,
  system: 0x457b9d,
};

export const CARD = { x: 34, width: PHONE.width - 34 * 2, minHeight: 180 } as const;
const PADDING = 24;
const INNER_WIDTH = CARD.width - PADDING * 2;
const TIMER_HEIGHT = 6;
/** Place prise par la dernière ligne : temps restant et geste attendu. */
const FOOTER = 44;
const DIGIT = { size: 74, gap: 14, top: 18 } as const;
/** Une carte qui se retire sur place : elle rétrécit un peu en s'effaçant (ms). */
const LEAVING = { scale: 0.88, duration: 130 } as const;
/** Le temps de voir son cœur sur la photo, son code tout en vert, ou son erreur (ms). */
const LINGER = { photo: 260, answer: 150 } as const;
const GREEN = 0x34c759;
const RED = 0xe74c3c;

interface DigitBox {
  x: number;
  box: Phaser.GameObjects.Rectangle;
  label: Phaser.GameObjects.Text;
}

/** Une notification sur l'écran du téléphone, avec sa photo ou son code à recopier s'il y a lieu. */
export class NotificationCard {
  readonly container: Phaser.GameObjects.Container;
  readonly height: number;
  y: number;
  /** Où l'index appuie pour un tap (px dans la carte), sans cacher ce qui compte. */
  readonly tapAt: { x: number; y: number };
  private readonly frame: Phaser.GameObjects.Graphics;
  private readonly icon: Phaser.GameObjects.Arc;
  private readonly initial: Phaser.GameObjects.Text;
  private readonly sender: Phaser.GameObjects.Text;
  private readonly timer: Phaser.GameObjects.Rectangle;
  private readonly hint: Phaser.GameObjects.Text;
  private readonly photo?: Phaser.GameObjects.Image;
  private readonly digits: DigitBox[] = [];
  private readonly timerWidth: number;
  private readonly color: number;
  /** Ce qui est déjà dessiné, pour ne pas le refaire à chaque image. */
  private framed: boolean | undefined;
  private filled = -1;

  constructor(
    private readonly scene: Phaser.Scene,
    private readonly notification: NotificationInstance,
    y: number,
    leftHanded: boolean,
  ) {
    const { def, text, code } = notification;
    this.y = y;
    this.color = CATEGORY_COLORS[def.category];
    const write = (content: string, size: number, color: string, bold = false) =>
      scene.add.text(0, 0, content, {
        fontFamily: UI_FONT,
        fontSize: `${size}px`,
        fontStyle: bold ? 'bold' : 'normal',
        color,
      });

    this.frame = scene.add.graphics();
    this.icon = scene.add.circle(0, 44, 24, this.color);
    this.initial = write(def.sender.charAt(0).toUpperCase(), 26, '#fff', true).setOrigin(0.5);
    this.sender = write(def.sender, 26, '#111', true);
    const body = write(typeset(text), 25, '#222')
      .setPosition(PADDING, 76)
      .setWordWrapWidth(INNER_WIDTH);
    let bottom = body.y + body.height;

    if (def.image && scene.textures.exists(def.image)) {
      this.photo = scene.add.image(PADDING, bottom + 12, def.image).setOrigin(0);
      bottom = this.photo.y + PHOTO.height;
    }
    this.tapAt = { x: CARD.width - 96, y: this.photo ? bottom - 44 : 140 };
    if (code) {
      const row = code.digits.length * (DIGIT.size + DIGIT.gap) - DIGIT.gap;
      code.digits.forEach((digit, i) => {
        const x = (CARD.width - row) / 2 + i * (DIGIT.size + DIGIT.gap) + DIGIT.size / 2;
        const at = bottom + DIGIT.top + DIGIT.size / 2;
        const box = scene.add.rectangle(x, at, DIGIT.size, DIGIT.size).setRounded(16);
        const label = write(digit, 50, '#111', true).setOrigin(0.5).setPosition(x, at);
        this.digits.push({ x, box, label });
      });
      bottom += DIGIT.top + DIGIT.size;
    }

    this.height = Math.max(CARD.minHeight, bottom + FOOTER + 6);
    // Aide sur le geste attendu (prototype). À retirer ou rendre optionnelle plus tard.
    this.hint = write(def.hint ?? '', 22, '#0a84ff', true);
    this.timerWidth = INNER_WIDTH - (def.hint ? this.hint.width + 18 : 0);
    this.timer = scene.add.rectangle(0, 0, this.timerWidth, TIMER_HEIGHT, GREEN);

    this.container = scene.add.container(CARD.x, y, [
      this.frame,
      this.icon,
      this.initial,
      this.sender,
      body,
      ...(this.photo ? [this.photo] : []),
      ...this.digits.flatMap(({ box, label }) => [box, label]),
      this.timer,
      this.hint,
    ]);
    this.setLeftHanded(leftHanded);
  }

  /** En-tête et dernière ligne passent en miroir. Le texte, lui, se lit toujours de gauche à droite. */
  setLeftHanded(leftHanded: boolean): void {
    const side = leftHanded ? 1 : 0;
    const mirror = (x: number): number => (leftHanded ? CARD.width - x : x);
    const footer = this.height - FOOTER / 2;
    this.icon.setX(mirror(44));
    this.initial.setPosition(mirror(44), 44);
    this.sender.setPosition(mirror(82), 26).setOrigin(side, 0);
    this.timer.setPosition(mirror(PADDING), footer).setOrigin(side, 0.5);
    this.hint.setPosition(mirror(CARD.width - PADDING), footer).setOrigin(1 - side, 0.5);
  }

  /** `top` : la notification du dessus, la seule à laquelle on répond. */
  update(top: boolean): void {
    const { remaining, ttl, code } = this.notification;
    this.container.setY(this.y).setAlpha(top ? 1 : 0.75);
    this.hint.setVisible(top);
    const ratio = Math.max(0, remaining / ttl);
    this.timer.width = this.timerWidth * ratio;
    this.timer.setOrigin(this.timer.originX, 0.5).setFillStyle(ratio < 0.3 ? RED : GREEN);
    if (this.framed !== top) this.drawFrame(top);
    if (code && code.typed !== this.filled) this.fillDigits(code.typed);
  }

  /** Un pas vers la réponse : un cœur en suspens, ou les chiffres qui tremblent s'ils sont faux. */
  progress(correct: boolean): void {
    this.heart(0.6, 0.8, 220);
    if (correct) return;
    this.fillDigits(0);
    for (const { box, label, x } of this.digits) {
      box.setFillStyle(0xffd5d1);
      this.scene.tweens.add({
        targets: [box, label],
        x: { from: x - 9, to: x + 9 },
        duration: 45,
        yoyo: true,
        repeat: 2,
        ease: 'Sine.easeInOut',
        onComplete: () => {
          for (const part of [box, label]) part.setX(x);
          // À redessiner avec les chiffres tapés entre-temps.
          this.filled = -1;
        },
      });
    }
  }

  /**
   * La carte s'en va, du côté du geste. Sans côté, elle se retire sur place, sous la suivante qui la
   * recouvre : deux textes ne se mélangent jamais. Renvoie le temps (ms) qu'elle prend avant, pour
   * montrer ce qu'elle a à montrer.
   */
  dismiss(how: 'left' | 'right' | 'fade', verdict?: boolean): number {
    const { container, scene, photo, height } = this;
    if (verdict === false) {
      container.add(scene.add.rectangle(0, 0, CARD.width, height, 0xff0000, 0.35).setOrigin(0));
    }
    const liked = verdict === true && photo !== undefined;
    if (liked) this.heart(1.25, 1, 420);
    if (verdict === true) this.fillDigits(this.digits.length);
    const onComplete = (): void => container.destroy();
    if (how !== 'fade') {
      container.parentContainer?.bringToTop(container);
      const x = how === 'left' ? -PHONE.width : PHONE.width;
      const alpha = { value: 0, ease: 'Cubic.easeIn' };
      scene.tweens.add({ targets: container, x, alpha, duration: 180, onComplete });
      return 0;
    }
    const spelled = verdict === true && this.digits.length > 0;
    const delay = liked ? LINGER.photo : spelled || verdict === false ? LINGER.answer : 0;
    scene.tweens.add({
      targets: container,
      x: container.x + (CARD.width * (1 - LEAVING.scale)) / 2,
      y: container.y + (height * (1 - LEAVING.scale)) / 2,
      scale: LEAVING.scale,
      alpha: 0,
      delay,
      duration: LEAVING.duration,
      onStart: () => container.parentContainer?.sendToBack(container),
      onComplete,
    });
    return delay;
  }

  private heart(size: number, alpha: number, duration: number): void {
    if (!this.photo) return;
    const { x, y } = this.photo.getCenter();
    const heart = this.scene.add
      .text(x, y, '♥', { fontFamily: UI_FONT, fontSize: '120px', color: '#ffffff' })
      .setOrigin(0.5)
      .setShadow(0, 3, 'rgba(0,0,0,0.45)', 12)
      .setScale(size * 0.4)
      .setAlpha(alpha);
    this.container.add(heart);
    this.scene.tweens.add({ targets: heart, scale: size, duration, ease: 'Back.easeOut' });
    this.scene.tweens.add({
      targets: heart,
      alpha: 0,
      delay: duration,
      duration: 200,
      onComplete: () => heart.destroy(),
    });
  }

  /** Chiffres tapés en plein, le prochain encadré. */
  private fillDigits(typed: number): void {
    this.filled = typed;
    this.digits.forEach(({ box, label }, i) => {
      const done = i < typed;
      box.setFillStyle(done ? GREEN : 0xeef0f4);
      box.setStrokeStyle(i === typed ? 4 : 0, 0x0a84ff);
      label.setColor(done ? '#fff' : '#111');
    });
  }

  private drawFrame(top: boolean): void {
    this.framed = top;
    const { frame, height } = this;
    frame.clear();
    frame.fillStyle(0xffffff).fillRoundedRect(0, 0, CARD.width, height, 24);
    if (top) frame.lineStyle(4, this.color).strokeRoundedRect(0, 0, CARD.width, height, 24);
  }
}
