import type Phaser from 'phaser';

export const UI_FONT = 'system-ui, -apple-system, Segoe UI, Roboto, sans-serif';
export const SWITCH = { width: 560, height: 76 } as const;

/** Bouton placeholder : un rectangle arrondi et un texte. */
export function makeButton(
  scene: Phaser.Scene,
  x: number,
  y: number,
  label: string,
  onClick: () => void,
  options: { width?: number; height?: number; color?: number; fontSize?: number } = {},
): Phaser.GameObjects.Container {
  const width = options.width ?? 420;
  const height = options.height ?? 96;
  const bg = scene.add
    .rectangle(0, 0, width, height, options.color ?? 0x0a84ff)
    .setRounded(20)
    .setStrokeStyle(3, 0xffffff, 0.2);
  const text = scene.add
    .text(0, 0, label, {
      fontFamily: UI_FONT,
      fontSize: `${options.fontSize ?? 36}px`,
      fontStyle: 'bold',
      color: '#ffffff',
      align: 'center',
    })
    .setOrigin(0.5);
  const button = scene.add.container(x, y, [bg, text]);
  bg.setInteractive({ useHandCursor: true });
  bg.on('pointerdown', () => button.setScale(0.96));
  bg.on('pointerout', () => button.setScale(1));
  bg.on('pointerup', () => {
    button.setScale(1);
    onClick();
  });
  return button;
}

/**
 * Appelle `callback` quand le doigt se pose puis se lève sur l'objet. Un swipe qui finit dessus par
 * hasard ne compte pas : indispensable pour un bouton posé sur la partie.
 */
export function onTap(target: Phaser.GameObjects.GameObject, callback: () => void): void {
  let pressed = false;
  target.on('pointerdown', () => (pressed = true));
  target.on('pointerout', () => (pressed = false));
  target.on('pointerup', () => {
    if (pressed) callback();
    pressed = false;
  });
}

/**
 * Une ligne de réglage : son nom, « oui » ou « non », et un interrupteur. L'état se lit au texte et
 * à la position du bouton, pas seulement à la couleur.
 */
export function makeSwitch(
  scene: Phaser.Scene,
  x: number,
  y: number,
  label: string,
  words: { on: string; off: string },
  value: () => boolean,
  onClick: () => void,
): Phaser.GameObjects.Container {
  const { width, height } = SWITCH;
  const right = width / 2;
  const row = scene.add.rectangle(0, 0, width, height, 0x2c2c2e).setRounded(16);
  const text = { fontFamily: UI_FONT, fontSize: '28px', color: '#ffffff' };
  const name = scene.add.text(28 - right, 0, label, text).setOrigin(0, 0.5);
  const state = scene.add.text(right - 124, 0, '', text).setOrigin(1, 0.5);
  const track = scene.add.rectangle(right - 66, 0, 76, 42).setRounded(21);
  const knob = scene.add.circle(0, 0, 17, 0xffffff);
  const refresh = (): void => {
    const on = value();
    state.setText(on ? words.on : words.off).setColor(on ? '#ffffff' : '#8e8e93');
    track.setFillStyle(on ? 0x34c759 : 0x636366);
    knob.setX(track.x + (on ? 17 : -17));
  };
  refresh();
  row.setInteractive({ useHandCursor: true }).on('pointerup', () => {
    onClick();
    refresh();
  });
  return scene.add.container(x, y, [row, name, state, track, knob]);
}

/** Bouton dont le texte change à chaque clic (réglages du menu). */
export function makeToggle(
  scene: Phaser.Scene,
  x: number,
  y: number,
  label: () => string,
  onClick: () => void,
): Phaser.GameObjects.Container {
  const button = makeButton(
    scene,
    x,
    y,
    label(),
    () => {
      onClick();
      (button.list[1] as Phaser.GameObjects.Text).setText(label());
    },
    { width: 520, height: 64, color: 0x3a3a3c, fontSize: 26 },
  );
  return button;
}
