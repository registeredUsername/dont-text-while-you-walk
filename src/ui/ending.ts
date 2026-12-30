import type Phaser from 'phaser';
import { countStars, STARS, type Progress } from '@/core/progress';
import { STRINGS } from '@/i18n/fr';
import { vibrate } from '@/platform/haptics';
import { playSfx } from '@/platform/sfx';
import { formatNumber, h } from './dom';
import { formatDistance } from './pages/records';
import { Phone } from './phone';
import { button } from './widgets';

const { ending: words } = STRINGS;

interface EndingOptions {
  /** L'horloge de la scène : les phrases attendent la Terre, même sur un téléphone lent. */
  wait: (ms: number) => Promise<void>;
  progress: Progress;
  /** Ce qu'il y a à trouver dans tout le jeu : étoiles, et lieux secrets, chacun avec son souvenir. */
  stars: number;
  places: number;
  /** Le joueur lève les yeux. */
  onLookUp: () => void;
  /** Tout le monde est là. */
  onReunion: () => void;
  onEnd: () => void;
}

/** Quand arrive chaque phrase, une fois les yeux levés (ms). La Terre met une douzaine de secondes. */
const LINES_AT = [6200, 12600];
/** Le temps de lire le message de Maman, avant que la batterie lâche (ms). */
const READING = 3000;
/** Le temps de regarder, avant de conclure (ms). */
const REST = 4200;

/**
 * La fin, après le dernier niveau : plus de batterie, le téléphone s'éteint, et on lève les yeux. Tout
 * le monde était là, depuis le début.
 */
export class Ending {
  readonly element: HTMLElement;
  private readonly phone: Phone;
  private readonly inbox = h('div', { class: 'inbox' });
  private readonly lines = h('div', { class: 'lines' });

  constructor(
    textures: Phaser.Textures.TextureManager,
    private readonly options: EndingOptions,
  ) {
    this.phone = new Phone(textures, { clock: words.time, battery: 1 });
    this.phone.show(
      h(
        'div',
        { class: 'lock-screen' },
        h('strong', { class: 'time' }, words.time),
        h('p', { class: 'count' }, words.battery),
        this.inbox,
      ),
    );
    this.element = h('div', { class: 'ending' }, this.phone.element, this.lines);
  }

  async play(): Promise<void> {
    const { wait, onLookUp, onReunion } = this.options;
    await wait(1100);
    this.receive();
    await wait(READING);
    this.element.classList.add('dead');
    playSfx('powerOff');
    vibrate('medium');
    await wait(1500);
    onLookUp();
    void this.phone.leave(1300);
    let elapsed = 0;
    for (const [i, line] of words.lines.entries()) {
      const at = LINES_AT[i] ?? elapsed;
      await wait(at - elapsed);
      elapsed = at;
      this.lines.replaceChildren(h('p', {}, line));
    }
    onReunion();
    await wait(REST);
    this.lines.replaceChildren(this.summary());
    playSfx('arrived');
  }

  /** Le dernier message de la journée. */
  private receive(): void {
    const { sender, text, color } = words.message;
    this.inbox.append(
      h(
        'div',
        { class: 'message', style: `--sender:${color}` },
        h('i', {}, sender.charAt(0)),
        h('p', {}, h('strong', {}, sender), text),
      ),
    );
    playSfx('notif.family');
    vibrate('light');
  }

  /** Une vie de marcheur en une phrase, et ce qu'il reste à trouver. */
  private summary(): HTMLElement {
    const { progress, stars, places, onEnd } = this.options;
    const { distance, answered, grannies } = progress.totals;
    const missingStars = stars - countStars(progress);
    const missingPhotos = places - progress.passages.length;
    const missingSouvenirs = places - progress.souvenirs.length;
    return h(
      'section',
      { class: 'card' },
      h('h1', {}, words.title),
      h('p', {}, words.summary(formatDistance(distance), formatNumber(answered), grannies)),
      h('p', { class: 'left' }, words.left(missingStars, missingPhotos, missingSouvenirs)),
      button(words.go, onEnd, { look: 'main' }),
    );
  }
}

/** Nombre d'étoiles à gagner dans tout le jeu. */
export const allStars = (levels: number): number => levels * STARS.length;
