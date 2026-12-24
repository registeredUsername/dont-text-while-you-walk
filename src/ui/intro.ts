import type Phaser from 'phaser';
import { STRINGS } from '@/i18n/fr';
import { vibrate } from '@/platform/haptics';
import { getSettings } from '@/platform/settings';
import { playSfx } from '@/platform/sfx';
import { VIEW } from '@/render/layout';
import { drawing, h } from './dom';
import { pointingHand } from './hands';
import { Phone } from './phone';

const { intro: words } = STRINGS;

/** La porte de l'appartement : on voit la vraie rue à travers (px du jeu). */
const DOOR = { left: 196, width: 328, top: VIEW.height * 0.1, bottom: VIEW.height * 0.72 } as const;
/** Le point de la rue vers lequel on marche en sortant. */
const WAY_OUT = { x: VIEW.width / 2, y: VIEW.height * 0.4 } as const;
/** Où l'index appuie sur « Encore 5 minutes » (px dans le téléphone). */
const SNOOZE = { x: 372, y: 566 } as const;

/** Combien de temps le réveil sonne avant qu'on l'éteigne (ms). De moins en moins. */
const RINGS = [1250, 750, 600];
/** Les messages tombent de plus en plus vite (ms entre deux). */
const DROPS = [420, 360, 300, 250, 210, 180, 160, 140];

/**
 * L'intro, une dizaine de secondes : le réveil, les messages, la porte. La rue qu'on découvre en
 * ouvrant est celle du jeu, et la partie enchaîne sans coupure. `onDoor` : la porte s'ouvre.
 */
export class Intro {
  readonly element: HTMLElement;
  private readonly phone: Phone;
  private readonly finger: HTMLElement;
  private readonly room = h('div', { class: 'room' });
  private readonly leaf = h('div', { class: 'leaf' }, h('i', { class: 'knob' }));
  private readonly time = h('strong', { class: 'time' }, words.times[0]);
  private readonly alarm: HTMLElement;
  private readonly inbox = h('div', { class: 'inbox' });
  private readonly count = h('p', { class: 'count' });
  private over = false;

  constructor(
    textures: Phaser.Textures.TextureManager,
    private readonly onDoor: () => void,
    private readonly onEnd: () => void,
  ) {
    const { left, width, top, bottom } = DOOR;
    this.phone = new Phone(textures, { clock: words.times[0] });
    this.finger = pointingHand(textures);
    this.alarm = h(
      'div',
      { class: 'alarm' },
      h('p', {}, words.alarm),
      h('span', { class: 'snooze' }, words.snooze),
    );
    this.phone.show(
      h('div', { class: 'lock-screen' }, this.time, this.count, this.alarm, this.inbox),
    );
    this.phone.element.append(this.finger);
    this.leaf.style.cssText = `left:${left}px;top:${top}px;width:${width}px;height:${bottom - top}px`;
    this.room.style.transformOrigin = `${WAY_OUT.x}px ${WAY_OUT.y}px`;
    this.room.append(drawing(roomMarkup()), this.leaf);
    this.element = h(
      'div',
      { class: 'intro' },
      this.room,
      this.phone.element,
      h('button', { class: 'skip', onclick: () => this.finish() }, STRINGS.skipTutorial),
    );
  }

  async play(): Promise<void> {
    await this.wake();
    await this.receive();
    await this.leave();
    this.finish();
  }

  /** Le réveil, trois fois. À la troisième, c'est trop tard. */
  private async wake(): Promise<void> {
    await this.wait(300);
    this.element.classList.add('awake');
    for (const [i, ring] of RINGS.entries()) {
      this.setTime(words.times[i] ?? '');
      this.phone.element.classList.add('ringing');
      for (let t = 0; t < ring; t += 330) {
        this.sound('alarm');
        if (!this.over) vibrate('light');
        await this.wait(Math.min(330, ring - t));
      }
      this.phone.element.classList.remove('ringing');
      this.point(SNOOZE);
      await this.wait(110);
      this.alarm.classList.add('pressed');
      this.sound('key');
      await this.wait(130);
      this.alarm.classList.remove('pressed');
      this.point(undefined);
    }
    this.setTime(words.times[RINGS.length] ?? '');
    this.element.classList.add('late');
    this.alarm.replaceChildren(h('p', {}, words.late));
    this.sound('wrong');
    await this.wait(750);
  }

  /** Tout le monde écrit en même temps. */
  private async receive(): Promise<void> {
    this.alarm.remove();
    for (const [i, pause] of DROPS.entries()) {
      const message = words.messages[i % words.messages.length]!;
      this.inbox.prepend(
        h(
          'div',
          { class: 'message', style: `--sender:${message.color}` },
          h('i', {}, message.sender.charAt(0)),
          h('p', {}, h('strong', {}, message.sender), message.text),
        ),
      );
      this.count.textContent = words.unread(Math.round(47 * ((i + 1) / DROPS.length) ** 1.6));
      this.sound(message.sound);
      await this.wait(pause);
    }
    this.phone.element.classList.add('ringing');
    if (!this.over) vibrate('heavy');
    await this.wait(420);
    this.phone.element.classList.remove('ringing');
  }

  /** Le téléphone se baisse, la porte s'ouvre, et on sort. */
  private async leave(): Promise<void> {
    if (this.over) return;
    this.element.classList.add('leaving');
    void this.phone.lower(420);
    this.sound('phone');
    await this.wait(620);
    if (this.over) return;
    this.sound('door');
    this.onDoor();
    this.element.classList.add('open');
    this.animate(
      this.leaf,
      [{ transform: 'perspective(1400px) rotateY(-104deg)' }],
      700,
      'ease-in',
    );
    await this.wait(560);
    const walk = getSettings().calm
      ? [{ opacity: 0 }]
      : [
          { transform: 'scale(1)', opacity: 1 },
          { opacity: 1, offset: 0.65 },
          { transform: 'scale(3.4)', opacity: 0 },
        ];
    this.animate(this.room, walk, 1250, 'cubic-bezier(.5, 0, .9, .6)');
    await this.wait(1250);
  }

  /** Fini, ou passé. */
  private finish(): void {
    if (this.over) return;
    this.over = true;
    this.element.remove();
    this.onDoor();
    this.onEnd();
  }

  private setTime(time: string): void {
    this.time.textContent = time;
    this.phone.setClock(time);
  }

  /** L'index vient appuyer à cet endroit, ou s'écarte. */
  private point(at: { x: number; y: number } | undefined): void {
    const { x, y } = at ?? { x: 560, y: 900 };
    this.finger.style.transform = `translate(${x}px, ${y}px)`;
  }

  private animate(
    element: HTMLElement,
    keyframes: Keyframe[],
    duration: number,
    easing: string,
  ): void {
    element.animate(keyframes, { duration, easing, fill: 'forwards' });
  }

  private sound(name: Parameters<typeof playSfx>[0]): void {
    if (!this.over) playSfx(name);
  }

  /** Une fois l'intro passée, plus rien n'attend. */
  private wait(ms: number): Promise<void> {
    return this.over ? Promise.resolve() : new Promise((done) => setTimeout(done, ms));
  }
}

/** L'entrée de l'appartement, dans la pénombre. Le trou de la porte laisse voir la rue. */
function roomMarkup(): string {
  const { width: w, height } = VIEW;
  const { left, width, top, bottom } = DOOR;
  const right = left + width;
  const frame = 22;
  return `
<svg viewBox="0 0 ${w} ${height}" xmlns="http://www.w3.org/2000/svg">
  <path fill="#3a4766" fill-rule="evenodd" d="M0 0H${w}V${height}H0Z M${left} ${top}H${right}V${bottom}H${left}Z"/>
  <path fill="#2f3a55" d="M0 0H${left - frame}V${top - frame}H0Z" opacity=".35"/>
  <path fill="#6b4c40" d="M0 ${bottom}H${w}V${height}H0Z"/>
  <path fill="#5b3f36" d="M${left - 60} ${bottom}L-80 ${height}H-20L${left - 34} ${bottom}Z M${left + 90} ${bottom}L120 ${height}H190L${left + 116} ${bottom}Z M${right - 116} ${bottom}L530 ${height}H600L${right - 90} ${bottom}Z M${right + 34} ${bottom}L740 ${height}H800L${right + 60} ${bottom}Z"/>
  <path fill="#26304a" d="M0 ${bottom - 26}H${left - frame}V${bottom}H0Z M${right + frame} ${bottom - 26}H${w}V${bottom}H${right + frame}Z"/>
  <path class="daylight" fill="#ffe9b8" d="M${left} ${bottom}H${right}L${right + 130} ${height}H${left - 130}Z"/>
  <path fill="#8d93a6" d="M${left - frame} ${top - frame}H${right + frame}V${bottom}H${right}V${top}H${left}V${bottom}H${left - frame}Z"/>
  <g transform="translate(58 ${top + 150})">
    <rect width="112" height="14" rx="7" fill="#8a5a3c"/>
    <path d="M20 10v26M56 10v26M92 10v26" stroke="#c98f55" stroke-width="8" stroke-linecap="round"/>
    <path fill="#a13a34" d="M14 40q20-16 40 0l22 40 8 170q-52 22-92 0l6-170z"/>
    <path fill="#8a302b" d="M34 34l4 226-12-1-2-150z"/>
    <path fill="#d8a63c" d="M84 40h18l6 78q-15 8-30 0z"/>
  </g>
  <g transform="translate(${right + 52} ${top + 130})">
    <rect width="104" height="128" rx="6" fill="#d9cdb8"/>
    <rect x="12" y="12" width="80" height="104" fill="#6b7ba3"/>
    <path fill="#8fb3a0" d="M12 92l24-32 20 20 14-14 22 26v24H12z"/><circle cx="72" cy="38" r="10" fill="#ffd97a"/>
  </g>
  <g transform="translate(${right + 40} ${top + 380})">
    <rect width="150" height="16" rx="4" fill="#8a5a3c"/><path d="M20 16v150M126 16v150" stroke="#6f4630" stroke-width="12"/>
    <path fill="#3f7f86" d="M40-30h52l-8 30H48z"/><circle cx="66" cy="-52" r="26" fill="#3f8a5a"/><circle cx="46" cy="-40" r="16" fill="#4d9b68"/>
  </g>
</svg>`;
}
