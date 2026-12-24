import type Phaser from 'phaser';
import type { SmearKind } from '@/content/schemas';
import { STRINGS } from '@/i18n/fr';
import { lerp } from './layout';
import { GAME_FONT } from './ui';

interface Area {
  x: number;
  y: number;
  width: number;
  height: number;
}

/** De la buée et des gouttes, ou les poudres d'une fête. */
const LOOKS: Record<SmearKind, { film: number; opacity: number; spots: number[]; size: number }> = {
  water: { film: 0xcfe6f3, opacity: 0.72, spots: [0x8fc6e6, 0xa9d6ef, 0x74b3d8], size: 30 },
  color: {
    film: 0xf6e7ef,
    opacity: 0.55,
    spots: [0xe83e8c, 0xffc93c, 0x34b56a, 0x2f8fe0, 0x8f4fd0, 0xf5802a],
    size: 74,
  },
};
const SPOTS = 26;
/** Places toujours les mêmes, mais qui ont l'air tirées au hasard. */
const scatter = (i: number, salt: number): number => {
  const x = Math.sin(i * 127.1 + salt * 311.7) * 43758.5453;
  return x - Math.floor(x);
};

/** Ce qui couvre l'écran du téléphone. Un doigt l'essuie, et tout part du même côté. */
export class Smear {
  readonly container: Phaser.GameObjects.Container;
  private readonly film: Phaser.GameObjects.Graphics;
  private readonly hint: Phaser.GameObjects.Container;
  private shown: SmearKind | null = null;
  /** Avancement du coup de doigt, de 0 à 1, et son côté. */
  private wiping: { t: number; side: number } | undefined;

  constructor(
    private readonly scene: Phaser.Scene,
    private readonly area: Area,
  ) {
    const { x, y, width } = area;
    this.film = scene.add.graphics();
    const label = scene.add
      .text(0, 0, STRINGS.wipe, {
        fontFamily: GAME_FONT,
        fontSize: '34px',
        fontStyle: 'bold',
        color: '#ffffff',
      })
      .setOrigin(0.5);
    const pill = scene.add.rectangle(0, 0, label.width + 60, 66, 0x1d1f24, 0.82).setRounded(33);
    this.hint = scene.add.container(x + width / 2, y + 330, [pill, label]);
    this.container = scene.add.container(0, 0, [this.film, this.hint]).setVisible(false);
  }

  update(kind: SmearKind | null, deltaMs: number, time: number): void {
    if (kind && kind !== this.shown) this.draw(kind);
    if (this.wiping) {
      this.wiping.t += deltaMs / 220;
      const { t, side } = this.wiping;
      this.film.setX(side * this.area.width * 0.5 * t).setAlpha(Math.max(0, 1 - t));
      if (t >= 1 && !kind) this.clear();
    } else if (!kind && this.shown) this.clear(); // un passage secret a tout nettoyé
    this.hint.setVisible(kind !== null).setScale(1 + 0.04 * Math.sin(time * 7));
  }

  /** Un doigt passe, vers la gauche (-1) ou la droite (1). */
  wipe(side: number): void {
    this.wiping = { t: 0, side };
  }

  /** Un doigt qui n'essuie pas : ça s'étale, et on le fait remarquer. */
  nudge(): void {
    this.scene.tweens.add({
      targets: this.film,
      x: { from: -9, to: 0 },
      duration: 220,
      ease: 'Bounce.easeOut',
    });
  }

  private clear(): void {
    this.wiping = undefined;
    this.shown = null;
    this.container.setVisible(false);
  }

  private draw(kind: SmearKind): void {
    this.wiping = undefined;
    this.shown = kind;
    const { x, y, width, height } = this.area;
    const { film, opacity, spots, size } = LOOKS[kind];
    const g = this.film.clear().setX(0).setAlpha(1);
    g.fillStyle(film, opacity).fillRoundedRect(x, y, width, height, 40);
    for (let i = 0; i < SPOTS; i++) {
      const r = size * lerp(0.45, 1, scatter(i, 1));
      const cx = lerp(x + r, x + width - r, scatter(i, 2));
      // Serré en haut, là où sont les messages.
      const cy = lerp(y + r + 40, y + height - r, scatter(i, 3) ** 1.6);
      const color = spots[i % spots.length] ?? film;
      if (kind === 'water') {
        g.fillStyle(color, 0.75).fillEllipse(cx, cy, r * 1.7, r * 2);
        g.fillStyle(0xffffff, 0.85).fillEllipse(cx - r * 0.3, cy - r * 0.45, r * 0.5, r * 0.4);
      } else {
        g.fillStyle(color, 0.82).fillCircle(cx, cy, r);
        for (let k = 0; k < 6; k++) {
          const angle = k + scatter(i, 4) * 6;
          const reach = r * lerp(0.9, 1.35, scatter(i, 5 + k));
          const px = Math.min(x + width - 12, Math.max(x + 12, cx + Math.cos(angle) * reach));
          g.fillCircle(px, cy + Math.sin(angle) * reach, r * 0.2);
        }
      }
    }
    this.container.setVisible(true);
  }
}
