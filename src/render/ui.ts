import type Phaser from 'phaser';

/** Ce qui s'affiche sur le téléphone du jeu : la police du vrai téléphone. */
export const UI_FONT = 'system-ui, -apple-system, Segoe UI, Roboto, sans-serif';

/** La voix du jeu : titres, boutons, consignes, points. Déclarée dans src/ui/ui.css. */
export const GAME_FONT = `"Fredoka Variable", ${UI_FONT}`;

/** Phaser dessine ses textes une fois pour toutes : la police doit être prête avant. */
export async function loadGameFont(): Promise<void> {
  try {
    await document.fonts.load('600 40px "Fredoka Variable"');
  } catch {
    // Sans elle, la police du téléphone fera l'affaire.
  }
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
