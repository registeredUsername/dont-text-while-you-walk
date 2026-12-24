/**
 * En français, une espace précède « ? », « ! », « : » et « % ». Rendue insécable, elle empêche ces
 * signes de se retrouver tout seuls au début d'une ligne. Les textes s'écrivent donc avec des espaces
 * ordinaires, et passent par ici au moment d'être affichés.
 */
export const typeset = (text: string): string =>
  text.replace(/ (?=[?!:;%»])/g, '\u00a0').replace(/« /g, '«\u00a0');
