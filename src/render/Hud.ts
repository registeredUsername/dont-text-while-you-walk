import type Phaser from 'phaser';
import { GAME_CONFIG } from '@/config/gameConfig';
import type { GameState } from '@/core/types';
import { VIEW } from './layout';
import { GAME_FONT, onTap } from './ui';

const STYLE = {
  fontFamily: GAME_FONT,
  fontSize: '34px',
  fontStyle: 'bold',
  color: '#ffffff',
  stroke: '#000000',
  strokeThickness: 6,
};
const MARGIN = 24;
const STRESS_WIDTH = 200;
/** Une jauge qui se vide d'un coup : sa couleur, et le temps que ça prend (s). */
const RELIEF = { color: 0x5ee6b0, seconds: 0.6 } as const;
/** Le trajet d'un niveau : entre les vies et le score. */
const TRIP = { x: 172, y: 40, width: 300, height: 14 } as const;
/** Un boost ou un niveau bonus en cours : son nom, et le temps qu'il reste. */
const TIMER = { y: 142, width: 300, height: 58 } as const;
/** Le fond des jauges. Un filet clair le détache des ciels noirs, et ne se voit pas sur les autres. */
const TRACK = { fill: 0x000000, alpha: 0.35, line: 0xffffff, lineAlpha: 0.3 } as const;
/** Le dessin du bouton est discret, la zone à toucher est large. */
const PAUSE = { size: 60, touch: 112 } as const;

/** Vies, score, combo, jauge de stress et bouton de pause, en haut de l'écran. */
export class Hud {
  private readonly lives: Phaser.GameObjects.Text;
  private readonly score: Phaser.GameObjects.Text;
  private readonly combo: Phaser.GameObjects.Text;
  private readonly stressBar: Phaser.GameObjects.Graphics;
  private readonly trip: Phaser.GameObjects.Graphics;
  private readonly timer: Phaser.GameObjects.Graphics;
  private readonly timerLabel: Phaser.GameObjects.Text;
  private readonly pauseButton: Phaser.GameObjects.Container;
  private readonly count: Phaser.GameObjects.Text;
  private stressX: number = MARGIN;
  /** Part de la jauge remplie, et ce qu'il reste à vider d'un coup. */
  private stress = 0;
  private relief = 0;
  private leftHanded = false;

  constructor(
    private readonly scene: Phaser.Scene,
    onPause: () => void,
  ) {
    this.lives = scene.add.text(0, 20, '', { ...STYLE, color: '#ff5a5f' }).setDepth(3000);
    this.score = scene.add.text(0, 20, '', STYLE).setDepth(3000);
    this.combo = scene.add
      .text(0, 62, '', { ...STYLE, fontSize: '28px', color: '#ffd60a' })
      .setDepth(3000);
    this.stressBar = scene.add.graphics().setDepth(3000);
    this.trip = scene.add.graphics().setDepth(3000);
    this.timer = scene.add.graphics().setDepth(3000);
    this.timerLabel = scene.add
      .text(VIEW.width / 2, TIMER.y - 7, '', { ...STYLE, fontSize: '27px', strokeThickness: 0 })
      .setOrigin(0.5)
      .setDepth(3001);
    this.pauseButton = this.createPauseButton(onPause);
    this.count = scene.add
      .text(VIEW.width / 2, VIEW.height * 0.42, '', {
        ...STYLE,
        fontSize: '220px',
        strokeThickness: 18,
      })
      .setOrigin(0.5)
      .setDepth(3200);
    this.setLeftHanded(false);
  }

  /** Le bouton de pause passe du côté du pouce, les vies de l'autre. */
  setLeftHanded(leftHanded: boolean): void {
    this.leftHanded = leftHanded;
    const mirror = (x: number): number => (leftHanded ? VIEW.width - x : x);
    const side = leftHanded ? 1 : 0;
    const scoreX = VIEW.width - MARGIN - PAUSE.size - 20;
    this.pauseButton.setX(mirror(VIEW.width - MARGIN - PAUSE.size / 2));
    this.score.setX(mirror(scoreX)).setOrigin(1 - side, 0);
    this.combo.setX(mirror(scoreX)).setOrigin(1 - side, 0);
    this.lives.setX(mirror(MARGIN)).setOrigin(side, 0);
    this.stressX = leftHanded ? VIEW.width - MARGIN - STRESS_WIDTH : MARGIN;
  }

  update(state: GameState, multiplier: number, deltaMs: number): void {
    // Pendant le tutoriel, rien à compter : on ne montre qu'une chose à la fois.
    const counting = state.tutorial === null;
    for (const part of [this.lives, this.score, this.combo, this.stressBar, this.trip]) {
      part.setVisible(counting);
    }
    this.pauseButton.setVisible(!state.over && !state.arrived);
    if (state.trip) this.drawTrip(state.trip.progress);
    const max = GAME_CONFIG.player.maxLives;
    this.lives.setText(
      '♥'.repeat(Math.max(0, state.lives)) + '♡'.repeat(Math.max(0, max - state.lives)),
    );
    this.lives.setAlpha(
      state.invulnerableRemaining > 0 && Math.floor(state.time * 10) % 2 === 0 ? 0.3 : 1,
    );
    this.score.setText(`${Math.floor(state.score)}`);
    this.combo.setText(multiplier > 1 ? `combo x${multiplier}` : '');
    this.relief = Math.max(0, this.relief - deltaMs / 1000 / RELIEF.seconds);
    this.drawStress(Math.min(1, state.stress / GAME_CONFIG.stress.max));
  }

  /** Tout le stress retombe : la jauge se vide sous les yeux du joueur. */
  relieve(text: string): void {
    this.relief = this.stress;
    this.popup(text, this.stressX + STRESS_WIDTH / 2, 190, '#5ee6b0', 30);
  }

  /** Ce qui ne dure pas : `ratio` = part du temps qu'il reste. Sans argument, rien à montrer. */
  showTimer(timer?: { label: string; color: number; ratio: number }): void {
    const g = this.timer.clear();
    this.timerLabel.setText(timer?.label ?? '');
    if (!timer) return;
    const { width, height, y } = TIMER;
    const x = (VIEW.width - width) / 2;
    g.fillStyle(0x15171c, 0.72).fillRoundedRect(x, y - height / 2, width, height, 20);
    const track = width - 36;
    const left = x + 18;
    const top = y + height / 2 - 17;
    g.fillStyle(0xffffff, 0.22).fillRoundedRect(left, top, track, 8, 4);
    const rest = Math.max(8, track * Math.min(1, Math.max(0, timer.ratio)));
    g.fillStyle(timer.color).fillRoundedRect(left, top, rest, 8, 4);
  }

  /** « 3, 2, 1 » en grand avant de repartir. 0 : c'est reparti. */
  countdown(beat: number): void {
    this.count.setText(beat > 0 ? `${beat}` : '');
    this.scene.tweens.add({
      targets: this.count,
      scale: { from: 1.25, to: 0.85 },
      duration: GAME_CONFIG.pause.beatSeconds * 1000,
      ease: 'Cubic.easeOut',
    });
  }

  /** Texte qui monte et disparaît (points, « Ouf ! »...). Il s'arrête sous un minuteur affiché. */
  popup(text: string, x: number, y: number, color = '#ffffff', size = 40): void {
    const ceiling = this.timerLabel.text ? TIMER.y + (TIMER.height + size) / 2 + 6 : 0;
    const label = this.scene.add
      .text(x, y, text, { ...STYLE, fontSize: `${size}px`, color })
      .setOrigin(0.5)
      .setDepth(3100);
    this.scene.tweens.add({
      targets: label,
      y: Math.min(y, Math.max(y - 120, ceiling)),
      alpha: 0,
      duration: 900,
      ease: 'Cubic.easeOut',
      onComplete: () => label.destroy(),
    });
  }

  private drawStress(ratio: number): void {
    this.stress = ratio;
    const g = this.stressBar.clear();
    const bar = (part: number): number => Math.max(16, STRESS_WIDTH * part);
    drawTrack(g, this.stressX, 72, STRESS_WIDTH, 16);
    if (this.relief > ratio) {
      g.fillStyle(RELIEF.color).fillRoundedRect(this.stressX, 72, bar(this.relief), 16, 8);
    }
    if (ratio > 0) {
      const color = ratio > 0.7 ? 0xff3b30 : ratio > 0.4 ? 0xff9f0a : 0xffd60a;
      g.fillStyle(color).fillRoundedRect(this.stressX, 72, bar(ratio), 16, 8);
    }
  }

  /** Le chemin, le marcheur et le drapeau de l'arrivée. */
  private drawTrip(progress: number): void {
    const { y, width, height } = TRIP;
    const x = this.leftHanded ? VIEW.width - TRIP.x - width : TRIP.x;
    const g = this.trip.clear();
    drawTrack(g, x, y - height / 2, width, height);
    const done = Math.max(height, width * progress);
    g.fillStyle(0xffc93c).fillRoundedRect(x, y - height / 2, done, height, height / 2);
    const flag = x + width;
    g.fillStyle(0xffffff).fillRect(flag - 3, y - 30, 5, 38);
    g.fillStyle(0xe2483d).fillTriangle(flag + 2, y - 30, flag + 30, y - 20, flag + 2, y - 9);
    const walker = x + Math.max(height / 2, done - height / 2);
    g.fillStyle(0xffffff).fillCircle(walker, y, 15);
    g.fillStyle(0x3b78c4).fillCircle(walker, y, 11);
  }

  private createPauseButton(onPause: () => void): Phaser.GameObjects.Container {
    const { size, touch } = PAUSE;
    const zone = this.scene.add.zone(0, 0, touch, touch);
    onTap(zone.setInteractive({ useHandCursor: true }), onPause);
    const disc = this.scene.add
      .circle(0, 0, size / 2, TRACK.fill, 0.4)
      .setStrokeStyle(2, TRACK.line, TRACK.lineAlpha);
    const bars = [-9, 9].map((x) => this.scene.add.rectangle(x, 0, 8, 26, 0xffffff));
    return this.scene.add.container(0, 50, [disc, ...bars, zone]).setDepth(3000);
  }
}

function drawTrack(
  g: Phaser.GameObjects.Graphics,
  x: number,
  y: number,
  width: number,
  height: number,
): void {
  const radius = height / 2;
  g.fillStyle(TRACK.fill, TRACK.alpha).fillRoundedRect(x, y, width, height, radius);
  g.lineStyle(2, TRACK.line, TRACK.lineAlpha).strokeRoundedRect(x, y, width, height, radius);
}
