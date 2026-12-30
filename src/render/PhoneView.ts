import type Phaser from 'phaser';
import { GAME_CONFIG } from '@/config/gameConfig';
import type { GameState, Gesture, NotificationInstance } from '@/core/types';
import { CodePad } from './CodePad';
import { lerp, PHONE, VIEW } from './layout';
import { CARD, NotificationCard } from './NotificationCard';
import { PhoneHands } from './PhoneHands';
import { Smear } from './Smear';
import { UI_FONT } from './ui';

const SCREEN_INSET = 18;
const CARDS_TOP = 104;
const CARD_GAP = 14;
/** Temps qu'une carte met à parcourir les deux tiers du chemin vers sa place (ms). */
const CARD_SETTLE = 45;
/** Ce qu'il reste de batterie, d'habitude (%). */
const BATTERY = 87;
/** Le réseau selon le nombre de barres. */
const NETWORKS = ['0G ▯▯▯', 'E ▮▯▯', '4G ▮▮▯', '5G ▮▮▮'];

/**
 * Le téléphone tenu en main : un cadre, une barre d'état, la pile de notifications et le pavé pour
 * recopier un code. Sa position suit `state.phone.progress` (0 = baissé, 1 = levé).
 */
export class PhoneView {
  private readonly container: Phaser.GameObjects.Container;
  /** Le téléphone sans les mains : il leur échappe en fin de partie. */
  private readonly device: Phaser.GameObjects.Container;
  private readonly cardLayer: Phaser.GameObjects.Container;
  private readonly stressOverlay: Phaser.GameObjects.Rectangle;
  private readonly counter: Phaser.GameObjects.Text;
  private readonly clock: Phaser.GameObjects.Text;
  private readonly status: Phaser.GameObjects.Text;
  private readonly cards = new Map<number, NotificationCard>();
  /** Temps (ms) pendant lequel la carte traitée garde encore sa place. */
  private lingering = 0;
  private readonly pad: CodePad;
  private readonly smear: Smear;
  private readonly hands: PhoneHands;
  private leftHanded = false;
  /** « Moins de secousses » : le téléphone ne se balance pas au rythme des pas. */
  private calm = false;
  /** Décalage vertical lissé quand on se baisse ou qu'on saute. */
  private bodyOffset = 0;
  /** Temps écoulé depuis la fin de la partie (s). */
  private lostFor = 0;

  constructor(private readonly scene: Phaser.Scene) {
    const body = scene.add.graphics();
    body.fillStyle(0x111214).fillRoundedRect(0, 0, PHONE.width, PHONE.height, 56);
    body
      .fillStyle(0xf2f2f5)
      .fillRoundedRect(
        SCREEN_INSET,
        SCREEN_INSET,
        PHONE.width - SCREEN_INSET * 2,
        PHONE.height - SCREEN_INSET * 2,
        40,
      );
    body.fillStyle(0x111214).fillRoundedRect(PHONE.width / 2 - 70, SCREEN_INSET + 8, 140, 34, 17);

    this.clock = scene.add.text(52, 30, '9:41', {
      fontFamily: UI_FONT,
      fontSize: '26px',
      fontStyle: 'bold',
      color: '#111',
    });
    this.status = scene.add
      .text(PHONE.width - 52, 30, '', { fontFamily: UI_FONT, fontSize: '22px', color: '#111' })
      .setOrigin(1, 0);
    this.counter = scene.add
      .text(PHONE.width / 2, 74, '', { fontFamily: UI_FONT, fontSize: '20px', color: '#666' })
      .setOrigin(0.5, 0);
    this.stressOverlay = scene.add
      .rectangle(
        SCREEN_INSET,
        SCREEN_INSET,
        PHONE.width - SCREEN_INSET * 2,
        PHONE.height - SCREEN_INSET * 2,
        0xff0000,
        0,
      )
      .setOrigin(0);
    this.cardLayer = scene.add.container(0, 0);
    this.pad = new CodePad(scene);
    this.smear = new Smear(scene, {
      x: SCREEN_INSET,
      y: SCREEN_INSET,
      width: PHONE.width - SCREEN_INSET * 2,
      height: PHONE.height - SCREEN_INSET * 2,
    });
    this.device = scene.add.container(0, 0, [
      body,
      this.stressOverlay,
      this.clock,
      this.status,
      this.counter,
      this.cardLayer,
      this.pad.container,
      this.smear.container,
    ]);
    this.hands = new PhoneHands(scene);

    this.container = scene.add
      .container((VIEW.width - PHONE.width) / 2, PHONE.downTop, [
        this.hands.behind,
        this.device,
        this.hands.front,
      ])
      .setDepth(2000);
  }

  /** Teinte des mains selon l'heure et le temps qu'il fait. */
  setTint(tint: number): void {
    this.hands.setTint(tint);
  }

  /** Réglages du joueur, appliqués au début de la partie et en sortant de la pause. */
  applySettings({ leftHanded, calm }: { leftHanded: boolean; calm: boolean }): void {
    this.leftHanded = leftHanded;
    this.calm = calm;
    this.hands.setLeftHanded(leftHanded);
    for (const card of this.cards.values()) card.setLeftHanded(leftHanded);
  }

  update(state: GameState, deltaMs: number): void {
    // Petit balancement de marche quand le téléphone est baissé.
    const stride = this.calm ? 0 : 1;
    const sway = stride * Math.sin(state.distance * 0.9) * 8 * (1 - state.phone.progress);
    // Accroupi : le téléphone descend. En saut : il traîne un peu derrière le mouvement.
    let target = 0;
    if (state.duckRemaining > 0) target = 110;
    if (state.jumpRemaining > 0) {
      const { seconds, height } = state.leap;
      target = Math.sin(Math.PI * (1 - state.jumpRemaining / seconds)) * 90 * height;
    }
    this.bodyOffset += (target - this.bodyOffset) * Math.min(1, deltaMs / 40);
    this.container.y =
      lerp(PHONE.downTop, PHONE.upTop, easeOut(state.phone.progress)) + sway + this.bodyOffset;
    this.container.x =
      (VIEW.width - PHONE.width) / 2 + stride * Math.cos(state.distance * 0.45) * 6;
    this.hands.update(easeOut(state.phone.progress));
    if (state.over) this.letGo(deltaMs / 1000);

    this.clock.setText(clockAt(state.trip?.level.clock ?? '9:41', state.time));
    this.showNetwork(state);
    const n = state.notifications.length;
    this.counter.setText(n === 0 ? 'Aucune notification' : `${n} notification${n > 1 ? 's' : ''}`);
    this.stressOverlay.setFillStyle(0xff0000, (state.stress / GAME_CONFIG.stress.max) * 0.3);
    this.stackCards(state.notifications, deltaMs);
    this.pad.update(state.phone.progress > 0.5 ? state.notifications[0]?.code : undefined, deltaMs);
    this.smear.update(state.smear, deltaMs, state.time);
  }

  /** L'écran vient d'être essuyé d'un glissement. */
  wiped(gesture: Gesture): void {
    this.hands.play(gesture);
    this.smear.wipe(gesture === 'swipeLeft' ? -1 : 1);
  }

  /** Un doigt sur l'écran couvert : rien ne se passe, sinon que ça s'étale. */
  smudged(): void {
    this.smear.nudge();
  }

  /**
   * Le réseau, en haut de l'écran. Quand il faiblit, un passage secret est tout près : le texte
   * grossit un peu et vire à l'orange, pour qu'on le remarque du coin de l'œil.
   */
  private showNetwork({ signal, boost, time, trip }: GameState): void {
    const plane = boost?.id === 'airplane';
    const weak = !plane && signal < 3;
    this.status
      .setText(`${plane ? '✈' : (NETWORKS[signal] ?? '')} ${batteryOf(trip)}%`)
      .setColor(plane ? '#f58634' : weak ? '#d9480f' : '#111')
      .setFontStyle(plane || weak ? 'bold' : 'normal')
      .setScale(weak ? 1.12 + 0.06 * Math.sin(time * 6) : 1);
  }

  /** La touche du pavé sous ce point de l'écran, s'il y en a une. */
  keyAt(x: number, y: number): string | undefined {
    return this.pad.keyAt(x - this.container.x, y - this.container.y);
  }

  /** Une touche vient d'être tapée : elle s'enfonce sous le doigt. */
  pressKey(key: string, correct: boolean): void {
    this.hands.play('tap', this.pad.press(key, correct));
  }

  /** Un pas vers la réponse : premier tap sur une photo, chiffre d'un code. */
  progress(notification: NotificationInstance, correct: boolean): void {
    const card = this.cards.get(notification.uid);
    card?.progress(correct);
    if (card && !notification.code) this.hands.play('tap', this.tapPoint(card));
  }

  /** Animation quand le joueur répond à la notification du dessus. */
  answered(notification: NotificationInstance, gesture: Gesture, correct: boolean): void {
    const card = this.cards.get(notification.uid);
    if (!notification.code || gesture !== 'tap') {
      this.hands.play(gesture, gesture === 'tap' && card ? this.tapPoint(card) : undefined);
    }
    if (!card) return;
    this.cards.delete(notification.uid);
    const direction =
      gesture === 'swipeLeft' ? 'left' : gesture === 'swipeRight' ? 'right' : 'fade';
    this.lingering = card.dismiss(direction, correct);
  }

  expired(notification: NotificationInstance): void {
    this.cards.get(notification.uid)?.dismiss('fade');
    this.cards.delete(notification.uid);
  }

  /** Partie finie : le téléphone échappe au joueur (il réapparaît dans la rue, voir PlayerFall). */
  private letGo(dt: number): void {
    this.lostFor += dt;
    const drop = 1400 * (this.lostFor / 0.28) ** 2;
    this.device.setPosition(0, drop).setRotation(-0.9 * this.lostFor);
    this.hands.reachOut(this.lostFor, drop, this.container);
  }

  private stackCards(notifications: readonly NotificationInstance[], deltaMs: number): void {
    const alive = new Set(notifications.map(({ uid }) => uid));
    for (const [uid, card] of this.cards) {
      if (alive.has(uid)) continue;
      card.dismiss('fade');
      this.cards.delete(uid);
    }
    let top = CARDS_TOP;
    this.lingering = Math.max(0, this.lingering - deltaMs);
    const closer = this.lingering > 0 ? 0 : 1 - Math.exp(-deltaMs / CARD_SETTLE);
    notifications.forEach((notification, index) => {
      const card = this.cards.get(notification.uid) ?? this.createCard(notification, top + 60);
      card.y += (top - card.y) * closer;
      card.update(index === 0);
      top += card.height + CARD_GAP;
    });
  }

  private createCard(notification: NotificationInstance, y: number): NotificationCard {
    const card = new NotificationCard(this.scene, notification, y, this.leftHanded);
    this.cardLayer.add(card.container);
    this.cards.set(notification.uid, card);
    return card;
  }

  private tapPoint(card: NotificationCard): { x: number; y: number } {
    return { x: CARD.x + card.tapAt.x, y: card.y + card.tapAt.y };
  }
}

/** La batterie (%) : elle ne baisse que là où c'est l'histoire. */
function batteryOf(trip: GameState['trip']): number {
  const [from, to] = trip?.level.battery ?? [BATTERY, BATTERY];
  return Math.round(lerp(from, to, trip?.progress ?? 0));
}

/** L'heure affichée : celle du départ, plus le temps de jeu. */
function clockAt(start: string, seconds: number): string {
  const [hours = 0, minutes = 0] = start.split(':').map(Number);
  const total = hours * 60 + minutes + Math.floor(seconds / 60);
  return `${Math.floor(total / 60) % 24}:${String(total % 60).padStart(2, '0')}`;
}

function easeOut(t: number): number {
  return 1 - (1 - t) * (1 - t);
}
