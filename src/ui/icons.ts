/** Les pictogrammes des menus, dessinés sur une grille de 48. Ils prennent la couleur du texte. */
const icon = (body: string): string =>
  `<svg viewBox="0 0 48 48" fill="currentColor" xmlns="http://www.w3.org/2000/svg">${body}</svg>`;
const line = (body: string, width = 5): string =>
  icon(
    `<g fill="none" stroke="currentColor" stroke-width="${width}" stroke-linecap="round" stroke-linejoin="round">${body}</g>`,
  );

const TEETH = [0, 45, 90, 135, 180, 225, 270, 315]
  .map((a) => `<rect x="20" y="3" width="8" height="12" rx="2.5" transform="rotate(${a} 24 24)"/>`)
  .join('');

export const ICONS = {
  map: icon(
    '<path fill-rule="evenodd" d="M24 3a16 16 0 0 1 16 16c0 11.5-16 26-16 26S8 30.5 8 19A16 16 0 0 1 24 3zm0 9.5a6.5 6.5 0 1 0 0 13 6.5 6.5 0 0 0 0-13z"/>',
  ),
  photos: icon(
    '<path fill-rule="evenodd" d="M10 7h28a6 6 0 0 1 6 6v22a6 6 0 0 1-6 6H10a6 6 0 0 1-6-6V13a6 6 0 0 1 6-6zm0 27h28L29 20l-7 9.5-5-6zm6.5-20a4 4 0 1 0 0 8 4 4 0 0 0 0-8z"/>',
  ),
  trophy: icon(
    '<path d="M13 5h22v4h8v6a10 10 0 0 1-10 10c-1.5 2.8-3.7 4.8-6.5 5.6V37H33a3 3 0 0 1 3 3v3H12v-3a3 3 0 0 1 3-3h6.5v-6.4C18.7 29.8 16.5 27.8 15 25A10 10 0 0 1 5 15V9h8zm0 8H9v2a6 6 0 0 0 4.5 5.8A20 20 0 0 1 13 16zm22 0v3c0 1.7-.2 3.3-.5 4.8A6 6 0 0 0 39 15v-2z"/>',
  ),
  bolt: icon(
    '<path d="M28.5 2.5 9 27a1.5 1.5 0 0 0 1.2 2.5H20L16.5 45.5 37 20.5a1.5 1.5 0 0 0-1.2-2.5H26z"/>',
  ),
  plane: icon(
    '<path d="M21 5.5a3 3 0 0 1 6 0V18l16 9.5v5L27 28v9l5 4v3.5l-8-2-8 2V41l5-4v-9L5 32.5v-5L21 18z"/>',
  ),
  cup: icon(
    '<path fill-rule="evenodd" d="M7 17h29v3h2a7 7 0 0 1 0 14h-3.5A12 12 0 0 1 24 41h-5A12 12 0 0 1 7 29zm29 7.5v5h2a2.5 2.5 0 0 0 0-5zM14 4c4 4-3 5 1 10h-4c-4-5 3-6 0-10zm10 0c4 4-3 5 1 10h-4c-4-5 3-6 0-10z"/>',
  ),
  scooter: icon(
    '<path fill-rule="evenodd" d="M27 5h9a2.5 2.5 0 0 1 2.4 1.9l5 22.3A7.5 7.5 0 1 1 34 36H16.9a7.5 7.5 0 1 1 0-5h16.6a7.5 7.5 0 0 1 5-3.2L34.2 10H27a2.5 2.5 0 0 1 0-5zM9.5 31a2.5 2.5 0 1 0 0 5 2.5 2.5 0 0 0 0-5zm31 2a2.5 2.5 0 1 0 0 5 2.5 2.5 0 0 0 0-5z"/>',
  ),
  gear: icon(
    `${TEETH}<path fill-rule="evenodd" d="M24 9.5a14.5 14.5 0 1 0 0 29 14.5 14.5 0 0 0 0-29zm0 9a5.5 5.5 0 1 1 0 11 5.5 5.5 0 0 1 0-11z"/>`,
  ),
  gesture: icon(
    '<path d="M19 4.5a4.5 4.5 0 0 1 9 0V20l9.5 2.6a5 5 0 0 1 3.5 6L38.7 38A9 9 0 0 1 30 45h-6.2a9 9 0 0 1-7.2-3.6L7.2 28.8a4 4 0 0 1 6-5.2L19 29z"/>',
  ),
  install: line(
    '<path d="M24 6v22M14 19l10 10 10-10M7 34v3a5 5 0 0 0 5 5h24a5 5 0 0 0 5-5v-3"/>',
    6,
  ),
  share: line(
    '<path d="M24 30V5M16 12l8-8 8 8M15 19h-3a4 4 0 0 0-4 4v16a4 4 0 0 0 4 4h24a4 4 0 0 0 4-4V23a4 4 0 0 0-4-4h-3"/>',
    4,
  ),
  addHome: line(
    '<rect x="6" y="6" width="36" height="36" rx="9"/><path d="M24 16v16M16 24h16"/>',
    4,
  ),
  more: icon(
    '<circle cx="24" cy="9" r="4.5"/><circle cx="24" cy="24" r="4.5"/><circle cx="24" cy="39" r="4.5"/>',
  ),
  back: line('<path d="M30 9 15 24l15 15"/>', 6),
  close: line('<path d="M12 12l24 24M36 12 12 36"/>', 6),
  play: icon(
    '<path d="M13 7.5v33a3 3 0 0 0 4.6 2.5l25-16.5a3 3 0 0 0 0-5l-25-16.5A3 3 0 0 0 13 7.5z"/>',
  ),
  replay: line('<path d="M39 24a15 15 0 1 1-5-11.2M35 5v9h-9"/>', 5),
  lock: icon(
    '<path fill-rule="evenodd" d="M24 3a11 11 0 0 1 11 11v6h1a5 5 0 0 1 5 5v14a5 5 0 0 1-5 5H12a5 5 0 0 1-5-5V25a5 5 0 0 1 5-5h1v-6A11 11 0 0 1 24 3zm0 6a5 5 0 0 0-5 5v6h10v-6a5 5 0 0 0-5-5z"/>',
  ),
  star: icon(
    '<path d="M24 3.5 30.2 17l14.3 1.8-10.5 10L36.7 43 24 36 11.3 43 14 28.8 3.5 18.8 17.8 17z" stroke="currentColor" stroke-width="3" stroke-linejoin="round"/>',
  ),
  check: line('<path d="M9 25l10 10 20-22"/>', 7),
} as const;

export type IconName = keyof typeof ICONS;

/** La mascotte : une bulle de message qui marche. Le texte (HTML) se pose dessus. */
export const LEGS = `
<svg viewBox="0 0 200 84" xmlns="http://www.w3.org/2000/svg">
  <g class="leg back"><path d="M82 -6 L74 32 L58 62" fill="none" stroke="#2b2f3a" stroke-width="15" stroke-linecap="round" stroke-linejoin="round"/>
    <path d="M50 56h17q7 0 11 4l13 4q9 3 9 11H50q-8 0-8-7v-5q0-7 8-7z" fill="#c23a30"/><path d="M46 76h52" stroke="#fbf8f1" stroke-width="6" stroke-linecap="round"/></g>
  <g class="leg front"><path d="M118 -6 L128 30 L120 62" fill="none" stroke="#2b2f3a" stroke-width="15" stroke-linecap="round" stroke-linejoin="round"/>
    <path d="M112 56h17q7 0 11 4l13 4q9 3 9 11h-50q-8 0-8-7v-5q0-7 8-7z" fill="#e2483d"/><path d="M108 76h52" stroke="#fbf8f1" stroke-width="6" stroke-linecap="round"/></g>
</svg>`;

/** L'écran fêlé du téléphone, quand il a fini sur le trottoir. */
export const CRACK = `
<svg viewBox="0 0 524 1000" preserveAspectRatio="xMinYMin slice" xmlns="http://www.w3.org/2000/svg">
  <g fill="none" stroke-linejoin="round">
    <g stroke="#a9b0bf"><path stroke-width="5" d="M524 96 452 128 398 118 330 176 268 168 214 236M452 128 440 200 474 262 446 338 468 420 430 520 452 610M398 118 380 62 402 0M330 176 338 236 306 292"/>
      <path stroke-width="3" d="M440 200 338 236 262 250 190 330M474 262 524 280M380 62 320 40 292 0M268 168 236 120 180 108 120 60M446 338 404 356 392 402 330 440M452 128 500 60 524 52M214 236 160 250 96 232 40 262 0 250M430 520 360 548 340 600"/></g>
    <path stroke="#fff" stroke-width="2.5" d="M524 101 453 133 399 123 331 181 269 173 215 241M456 130 444 201 478 263 450 339 472 421M341 238 309 294"/>
  </g>
</svg>`;
