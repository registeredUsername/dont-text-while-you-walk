import type Phaser from 'phaser';
import type { CodeEntry } from '@/core/types';
import { clamp, lerp, PHONE } from './layout';
import { UI_FONT } from './ui';

const COLUMNS = 3;
const KEY = { width: 148, height: 112, gap: 12, radius: 18 } as const;
/** Place du pavé dans le téléphone (px) : entre les doigts qui le tiennent, à portée de pouce. */
const PAD = {
  x: (PHONE.width - COLUMNS * (KEY.width + KEY.gap) + KEY.gap) / 2,
  y: 590,
  margin: 18,
  slideMs: 140,
} as const;

interface Key {
  edge: Phaser.GameObjects.Rectangle;
  face: Phaser.GameObjects.Rectangle;
  label: Phaser.GameObjects.Text;
}

/**
 * Le pavé qui sort du bas du téléphone pour recopier un code. Les touches sont mélangées, comme
 * sur les vrais sites de banque. Il ne juge rien : la simulation dit si le chiffre est le bon.
 */
export class CodePad {
  readonly container: Phaser.GameObjects.Container;
  private readonly keys: Key[] = [];
  private code: CodeEntry | undefined;
  /** 0 = rangé, 1 = sorti. */
  private shown = 0;

  constructor(private readonly scene: Phaser.Scene) {
    const { margin } = PAD;
    const panel = scene.add
      .rectangle(margin, -margin, PHONE.width - margin * 2, PHONE.height, 0xd3d7e0)
      .setOrigin(0);
    this.container = scene.add.container(0, PHONE.height, panel).setVisible(false);
  }

  /** `code` : celui de la notification du dessus, si elle en a un. */
  update(code: CodeEntry | undefined, deltaMs: number): void {
    if (code && code !== this.code) this.lay(code);
    this.shown = clamp(this.shown + (code ? deltaMs : -deltaMs) / PAD.slideMs, 0, 1);
    const eased = 1 - (1 - this.shown) ** 2;
    this.container.setY(lerp(PHONE.height, PAD.y, eased)).setVisible(this.shown > 0);
    if (code || this.shown === 0) this.code = code;
  }

  /** La touche sous le doigt (px dans le téléphone). Entre deux touches, la plus proche. */
  keyAt(x: number, y: number): string | undefined {
    const column = Math.floor((x - PAD.x + KEY.gap / 2) / (KEY.width + KEY.gap));
    const row = Math.floor((y - PAD.y + KEY.gap / 2) / (KEY.height + KEY.gap));
    if (this.shown < 1 || column < 0 || column >= COLUMNS || row < 0) return undefined;
    return this.code?.keys[row * COLUMNS + column];
  }

  /** La touche s'enfonce. Renvoie son centre (px dans le téléphone), pour y poser le doigt. */
  press(digit: string, correct: boolean): { x: number; y: number } | undefined {
    const i = this.code?.keys.indexOf(digit) ?? -1;
    const key = this.keys[i];
    if (!key) return undefined;
    const { face, label } = key;
    face.setFillStyle(correct ? 0x34c759 : 0xff3b30);
    label.setColor('#fff');
    this.scene.tweens.add({
      targets: [face, label],
      scale: { from: 0.9, to: 1 },
      duration: 180,
      ease: 'Back.easeOut',
      onComplete: () => {
        face.setFillStyle(0xffffff);
        label.setColor('#111');
      },
    });
    return { x: face.x, y: PAD.y + face.y };
  }

  /** Étiquette les touches pour un nouveau code. */
  private lay(code: CodeEntry): void {
    while (this.keys.length < code.keys.length) this.keys.push(this.createKey(this.keys.length));
    this.keys.forEach(({ edge, face, label }, i) => {
      const digit = code.keys[i];
      for (const part of [edge, face, label]) part.setVisible(digit !== undefined);
      label.setText(digit ?? '');
    });
  }

  private createKey(i: number): Key {
    const { width, height, gap, radius } = KEY;
    const x = PAD.x + (i % COLUMNS) * (width + gap) + width / 2;
    const y = Math.floor(i / COLUMNS) * (height + gap) + height / 2;
    // Une tranche plus sombre dessous, comme un bouton de jouet.
    const edge = this.scene.add.rectangle(x, y + 6, width, height, 0xa3a9b8).setRounded(radius);
    const face = this.scene.add.rectangle(x, y, width, height, 0xffffff).setRounded(radius);
    const label = this.scene.add
      .text(x, y, '', { fontFamily: UI_FONT, fontSize: '58px', fontStyle: 'bold', color: '#111' })
      .setOrigin(0.5);
    this.container.add([edge, face, label]);
    return { edge, face, label };
  }
}
