import Phaser from 'phaser';
import { GAME_CONFIG } from '@/config/gameConfig';
import type { GameContent } from '@/content/loadContent';
import type { BoostId } from '@/content/schemas';
import { accessOf, fullAccess, starsOf } from '@/core/progress';
import { randomSeed } from '@/core/rng';
import { Simulation } from '@/core/Simulation';
import type { GameEvent, Gesture, ObstacleInstance } from '@/core/types';
import { DebugOverlay } from '@/debug/DebugOverlay';
import type { DebugParams } from '@/debug/params';
import { GestureRecognizer, KEYBOARD_GESTURES } from '@/input/GestureRecognizer';
import { STRINGS } from '@/i18n/fr';
import { behindDoor, moodOf } from '@/music/mood';
import { playMusic } from '@/music/player';
import { bonusTune } from '@/music/tunes';
import { vibrate } from '@/platform/haptics';
import { getProgress } from '@/platform/save';
import { getSettings, isTutorialDone, markIntroSeen, markTutorialDone } from '@/platform/settings';
import { playSfx, type SfxName } from '@/platform/sfx';
import { loadUnlockAll } from '@/platform/testSettings';
import { Hud } from '@/render/Hud';
import { PHONE, VIEW } from '@/render/layout';
import { PhoneView } from '@/render/PhoneView';
import { StreetView } from '@/render/StreetView';
import { TutorialView } from '@/render/TutorialView';
import { announce, BANNER_MS } from '@/ui/banner';
import { Intro } from '@/ui/intro';
import { mount } from '@/ui/layer';
import { placeOf } from '@/ui/pages/level';
import { REGISTRY, SCENES, type GameSceneData, type PauseData, type ResultData } from './keys';

/** Pas de rattrapage au-delà de ce délai (onglet en arrière-plan, gros ralentissement). */
const MAX_FRAME_MS = 100;
/** Le temps de tomber et de tendre la main vers le téléphone, avant l'écran de fin. */
const FALL_MS = 1700;
/** Le temps de passer la porte, avant le bilan du niveau. */
const ARRIVAL_MS = 1900;
/** L'appli passe en arrière-plan (HIDDEN), ou autre chose s'affiche par-dessus (BLUR). */
const { HIDDEN, BLUR } = Phaser.Core.Events;
const PAUSE_KEYS = ['Escape', 'KeyP'];
/** Couleur de chaque boost, celle de son objet. */
const BOOST_COLORS: Record<BoostId, number> = {
  airplane: 0xf58634,
  espresso: 0xc98f55,
  scooter: 0x2fa6a0,
};
/** Dans un niveau bonus, chaque objet sonne un peu plus haut : une gamme pentatonique (demi-tons). */
const COIN_SCALE = [0, 2, 4, 7, 9, 12];

/**
 * La scène de jeu fait le lien entre les trois mondes :
 * gestes (input) → simulation (core) → affichage (render).
 */
export class GameScene extends Phaser.Scene {
  private sim!: Simulation;
  private street!: StreetView;
  private phone!: PhoneView;
  private hud!: Hud;
  private tutorial!: TutorialView;
  private debug?: DebugOverlay;
  private recognizer!: GestureRecognizer;
  private params!: DebugParams;
  private accumulator = 0;
  private startDifficulty = 0;
  private god = false;
  private ending = false;
  /** Temps affiché du compte à rebours, 0 quand la partie tourne. */
  private beat = 0;
  /** L'intro joue par-dessus la rue : la partie attend. */
  private intro: 'indoors' | 'leaving' | undefined;

  constructor() {
    super(SCENES.game);
  }

  create(data: GameSceneData): void {
    const content = this.registry.get(REGISTRY.content) as GameContent;
    this.params = this.registry.get(REGISTRY.debug) as DebugParams;
    const seed = data.seed ?? this.params.seed ?? randomSeed(Math.random);
    this.startDifficulty = this.params.start ?? data.startDifficulty ?? 0;
    this.god = this.params.god || (data.god ?? false);
    const testing = this.god || this.startDifficulty > 0;
    const level = content.levels.get(data.levelId ?? '');
    this.sim = new Simulation(content, data.cityId, seed, GAME_CONFIG, {
      level,
      god: this.god,
      startDifficulty: this.startDifficulty,
      boosts: this.openBoosts(content),
      hasSouvenir: getProgress().souvenirs.includes(data.cityId),
      tutorial: data.tutorial ?? this.params.tutorial ?? (!testing && !isTutorialDone()),
    });
    this.accumulator = 0;
    this.ending = false;
    this.beat = 0;

    const { city } = this.sim;
    this.street = new StreetView(this, city, {
      light: level?.light,
      arrival: level?.arrival,
      world: city.passage?.world,
    });
    this.phone = new PhoneView(this);
    this.phone.setTint(this.street.ambience.hands);
    this.hud = new Hud(this, () => this.pauseGame());
    this.tutorial = new TutorialView(this, () => this.skipTutorial());
    this.debug = this.params.debug ? new DebugOverlay(this) : undefined;
    if (this.params.debug) console.info(`[debug] seed=${seed} city=${data.cityId}`);

    this.applySettings();
    this.setupInput();
    this.pauseInBackground();
    this.intro = undefined;
    if (data.intro) this.playIntro();
    else if (!this.sim.state.tutorial) this.introduce();
  }

  override update(_time: number, delta: number): void {
    if (this.intro) {
      this.street.update(this.sim.state, delta);
      this.phone.update(this.sim.state, delta);
      this.updateMusic();
      return;
    }
    const longPress = this.recognizer.update(performance.now());
    if (longPress) this.onGesture(longPress);

    const dt = GAME_CONFIG.fixedDt;
    this.accumulator += (Math.min(delta, MAX_FRAME_MS) / 1000) * this.params.timeScale;
    while (this.accumulator >= dt && !this.sim.state.over) {
      this.handleEvents(this.sim.step(dt));
      this.accumulator -= dt;
    }

    const { state } = this.sim;
    this.countDown(state.resumeIn);
    this.street.update(state, delta);
    this.phone.update(state, delta);
    this.hud.update(state, this.sim.multiplier, delta);
    this.hud.showTimer(this.timer());
    this.tutorial.update(state, delta);
    this.debug?.update(this.sim);
    this.updateMusic();

    if ((state.over || state.arrived) && !this.ending) this.endGame();
  }

  private openBoosts(content: GameContent): BoostId[] {
    const everything = loadUnlockAll() || this.params.unlock;
    return [...(everything ? fullAccess(content) : accessOf(content, getProgress())).boosts];
  }

  /** Une jauge en haut de l'écran : celle des cadeaux d'un niveau bonus, ou le temps d'un boost. */
  private timer(): { label: string; color: number; ratio: number } | undefined {
    const { boost, bonus, lull } = this.sim.state;
    if (bonus) {
      const { collected, goal, open, gift } = bonus;
      const filling = open ? STRINGS.bonus.choose : STRINGS.bonus.gauge(collected, goal);
      const label = gift?.label ?? filling;
      return { label, color: open ? 0x34c759 : 0xffc93c, ratio: collected / goal };
    }
    if (!boost) return lull > 0 ? { label: STRINGS.lull, color: 0x5ee6b0, ratio: lull } : undefined;
    const { name } = STRINGS.boosts[boost.id];
    return { label: name, color: BOOST_COLORS[boost.id], ratio: boost.remaining / boost.total };
  }

  private playIntro(): void {
    this.intro = 'indoors';
    const intro = new Intro(
      this.textures,
      () => (this.intro = 'leaving'),
      () => {
        this.intro = undefined;
        this.recognizer.cancel();
        markIntroSeen();
        if (!this.sim.state.tutorial) this.introduce();
      },
    );
    mount(this, intro.element);
    void intro.play();
  }

  /** Où l'on va, et pourquoi. */
  private introduce(): void {
    const { city, state } = this.sim;
    const level = state.trip?.level;
    announce(
      this,
      level
        ? { kicker: placeOf(city, level), title: level.title, text: level.brief }
        : { kicker: city.name, title: STRINGS.endless, text: STRINGS.endlessGoal },
    );
    this.teach();
  }

  /** Ce que la ville a de nouveau : on le dit au premier niveau, tant qu'il n'est pas réussi. */
  private teach(): void {
    const { city, state } = this.sim;
    const first = city.levels[0]?.id;
    const { novelty } = city;
    if (!novelty || state.trip?.level.id !== first || starsOf(getProgress(), first ?? '').length)
      return;
    this.time.delayedCall(BANNER_MS, () =>
      announce(this, { kicker: STRINGS.novelty, title: novelty.title, text: novelty.text }),
    );
  }

  private setupInput(): void {
    this.recognizer = new GestureRecognizer(GAME_CONFIG.gestures);
    // Les gestes sont chronométrés à l'heure du toucher, pas à celle de l'image en cours : un tap
    // reste un tap sur un téléphone qui rame.
    type Pointer = Phaser.Input.Pointer;
    this.input.on('pointerdown', (p: Pointer, over: Phaser.GameObjects.GameObject[]) => {
      // Un doigt posé sur un bouton (pause, passer) n'est pas un geste de jeu.
      if (over.length === 0) this.recognizer.pointerDown(p.id, p.x, p.y, p.downTime);
    });
    this.input.on('pointermove', (p: Pointer) => {
      if (!p.isDown) return;
      const gesture = this.recognizer.pointerMove(p.id, p.x, p.y, p.moveTime);
      if (gesture) this.onGesture(gesture);
    });
    const release = (p: Pointer): void => {
      const gesture = this.recognizer.pointerUp(p.id, p.x, p.y, p.upTime);
      const key = gesture === 'tap' ? this.phone.keyAt(p.x, p.y) : undefined;
      if (key !== undefined) this.typeKey(key);
      else if (gesture) this.onGesture(gesture);
    };
    this.input.on('pointerup', release);
    this.input.on('pointerupoutside', release);

    this.input.keyboard?.on('keydown', (event: KeyboardEvent) => {
      if (event.repeat) return;
      const gesture = KEYBOARD_GESTURES[event.code];
      if (gesture) this.onGesture(gesture);
      else if (PAUSE_KEYS.includes(event.code)) this.pauseGame();
      else if (/^\d$/.test(event.key)) this.typeKey(event.key);
    });
  }

  private onGesture(gesture: Gesture): void {
    if (this.intro) return;
    this.sim.handleGesture(gesture);
    // Les gestes produisent des événements immédiats (réponse à une notif...).
    this.handleEvents(this.sim.step(0));
  }

  /** Une touche du pavé pour recopier un code (ou du clavier de l'ordinateur). */
  private typeKey(key: string): void {
    const { notifications, phone } = this.sim.state;
    if (this.intro || !notifications[0]?.code || phone.position !== 'up') return;
    this.sim.pressKey(key);
    const events = this.sim.step(0);
    const wrong = events.some((event) => event.type === 'answerProgress' && !event.correct);
    this.phone.pressKey(key, !wrong);
    this.handleEvents(events);
  }

  // ---------------------------------------------------------------- pause, réglages, tutoriel

  /** Bouton, clavier, ou appli qui passe en arrière-plan. */
  private pauseGame(): void {
    const { over, arrived, trip } = this.sim.state;
    if (over || arrived || this.intro || this.scene.isPaused()) return;
    this.sim.pause();
    this.updateMusic();
    this.recognizer.cancel();
    const { cityId } = this.sim.state;
    const { startDifficulty, god } = this;
    const data: PauseData = {
      onResume: () => this.resumeGame(),
      // Recommencer pendant le tutoriel le reprend au début.
      replay: {
        cityId,
        levelId: trip?.level.id,
        startDifficulty,
        god,
        tutorial: this.sim.state.tutorial !== null,
      },
    };
    this.scene.launch(SCENES.pause, data);
    this.scene.pause();
  }

  private resumeGame(): void {
    this.sim.resume();
    this.applySettings();
    this.scene.resume();
  }

  private pauseInBackground(): void {
    const { events } = this.game;
    // Avec ?debug=1, on doit pouvoir cliquer dans la console sans arrêter la partie.
    const signals = this.params.debug ? [HIDDEN] : [HIDDEN, BLUR];
    for (const signal of signals) events.on(signal, this.pauseGame, this);
    this.events.once('shutdown', () => {
      for (const signal of signals) events.off(signal, this.pauseGame, this);
    });
  }

  private applySettings(): void {
    const settings = getSettings();
    this.street.setCalm(settings.calm);
    this.phone.applySettings(settings);
    this.hud.setLeftHanded(settings.leftHanded);
    this.tutorial.setLeftHanded(settings.leftHanded);
  }

  private countDown(resumeIn: number): void {
    const beat = Math.ceil(resumeIn / GAME_CONFIG.pause.beatSeconds);
    if (beat === this.beat) return;
    this.beat = beat;
    this.hud.countdown(beat);
    if (beat > 0) playSfx('tick');
  }

  /** L'air de la ville suit la partie : vitesse, téléphone, combo, stress, dernière vie. */
  private updateMusic(): void {
    const { state, multiplier } = this.sim;
    const mood = moodOf(state, multiplier);
    // Pendant l'intro, on entend déjà la rue à travers la porte.
    playMusic(
      state.bonus ? bonusTune(state.bonus.world) : state.cityId,
      this.intro === 'indoors' ? behindDoor(mood) : mood,
    );
  }

  private skipTutorial(): void {
    this.sim.skipTutorial();
    this.handleEvents(this.sim.step(0));
  }

  // ---------------------------------------------------------------- feedback

  /** Feedback visuel, sonore et haptique. Aucune règle de jeu ici. */
  private handleEvents(events: GameEvent[]): void {
    const cx = VIEW.width / 2;
    const phoneTextY = PHONE.upTop - 60;
    for (const event of events) {
      switch (event.type) {
        case 'phoneRaised':
        case 'phoneLowered':
          playSfx('phone');
          break;
        case 'laneChanged':
          playSfx('lane');
          break;
        case 'laneBlocked':
          this.shake(80, 0.004);
          break;
        case 'notificationArrived':
          playSfx(`notif.${event.notification.def.category}` as SfxName);
          vibrate('light');
          break;
        case 'notificationAnswered':
          this.phone.answered(event.notification, event.gesture, event.correct);
          playSfx(event.correct ? 'correct' : 'wrong');
          if (event.correct) this.hud.popup(`+${event.points}`, cx, phoneTextY, '#34c759');
          else vibrate('medium');
          break;
        case 'answerProgress':
          this.phone.progress(event.notification, event.correct);
          playSfx(event.correct ? 'key' : 'wrong');
          if (!event.correct) vibrate('medium');
          break;
        case 'calmed':
          this.hud.relieve(STRINGS.calmed);
          playSfx('calm');
          break;
        case 'notificationExpired':
          this.phone.expired(event.notification);
          playSfx('expired');
          break;
        case 'notificationOverflow':
          this.hud.popup(STRINGS.stackFull, cx, phoneTextY, '#ff9f0a');
          break;
        case 'stressOverflow':
          this.redFlash(250);
          vibrate('heavy');
          playSfx('collision');
          this.hud.popup(STRINGS.phoneSmashed, cx, VIEW.height / 2, '#ff3b30');
          break;
        case 'collision':
          this.street.flash(event.obstacle.uid);
          this.shake(250, 0.02);
          this.redFlash(150);
          vibrate('heavy');
          playSfx('collision');
          this.hud.popup(`${event.obstacle.def.label} !`, cx, VIEW.height * 0.45, '#ff3b30');
          break;
        case 'nearMiss':
          playSfx('nearMiss');
          this.hud.popup(`${STRINGS.nearMiss} +${event.points}`, cx, VIEW.height * 0.5, '#ffd60a');
          break;
        case 'pickup':
          this.pickUp(event.obstacle);
          break;
        case 'lifeGained':
          this.hud.popup('+1 ♥', 120, 140, '#ff5a5f');
          break;
        case 'ducked':
          playSfx('duck');
          break;
        case 'jumped':
          playSfx('jump');
          break;
        case 'tutorialStepDone':
          if (event.step.goal === 'avoid') {
            playSfx('cheer');
            this.hud.popup(Phaser.Math.RND.pick([...STRINGS.cheers]), cx, 430, '#34c759');
          }
          break;
        case 'tutorialEnded':
          markTutorialDone();
          playSfx('pickup');
          this.hud.popup(STRINGS.tutorialEnd, cx, VIEW.height * 0.5, '#ffd60a', 72);
          this.introduce();
          break;
        case 'boostStarted':
          this.cheerBoost(event.boost);
          break;
        case 'boostEnded':
          playSfx('boostEnd');
          break;
        case 'swept':
          this.street.sweep(event.obstacle.uid);
          playSfx('swept');
          vibrate('light');
          this.hud.popup(Phaser.Math.RND.pick([...STRINGS.swept]), cx, VIEW.height * 0.5);
          break;
        case 'bounced':
          this.hud.popup(STRINGS.bounce, cx, VIEW.height * 0.4, '#4fc3e8', 72);
          this.street.splash();
          playSfx('bounce');
          vibrate('medium');
          break;
        case 'honk':
          if (!event.obstacle.def.silent) playSfx('honk');
          vibrate('medium');
          break;
        case 'smeared':
          this.street.splash(event.kind);
          playSfx('splat');
          vibrate('light');
          break;
        case 'smearTouched':
          this.phone.smudged();
          playSfx('duck');
          break;
        case 'wiped':
          this.phone.wiped(event.gesture);
          playSfx('wipe');
          break;
        case 'danced': {
          const step = STRINGS.dance[event.steps - 1] ?? '';
          this.hud.popup(step, cx, VIEW.height * 0.42, '#ffd60a', 72);
          playSfx('drum', { pitch: 1 + 0.25 * event.steps });
          break;
        }
        case 'catTurned':
          playSfx(event.lost ? 'expired' : 'meow');
          if (event.followed > 0 && !event.lost)
            this.hud.popup('♥', cx, VIEW.height * 0.4, '#ff7a9c');
          break;
        case 'bonusStarted':
          this.travel(true);
          this.announcePassage();
          break;
        case 'giftsOpened':
          playSfx('cheer');
          vibrate('medium');
          this.hud.popup(STRINGS.bonus.opened, cx, VIEW.height * 0.36, '#ffd60a', 64);
          break;
        case 'giftTaken':
          this.takeGift(event.gift);
          break;
        case 'bonusEnded':
          this.travel(false);
          if (event.missing > 0) {
            const text = STRINGS.bonus.missing(event.missing);
            this.hud.popup(text, cx, VIEW.height * 0.42, '#ffffff', 48);
          }
          break;
        case 'finaleStarted':
          playSfx('finale');
          vibrate('medium');
          this.announceFinale();
          break;
        case 'arrived':
          playSfx('arrived');
          vibrate('medium');
          this.street.celebrate();
          this.hud.popup(STRINGS.arrived, cx, VIEW.height * 0.42, '#ffd60a', 96);
          break;
        case 'gameOver':
          playSfx('fall');
          break;
      }
    }
  }

  /** Un objet ramassé. Les boosts s'annoncent eux-mêmes, voir `cheerBoost`. */
  private pickUp({ uid, def }: ObstacleInstance): void {
    this.street.collect(uid);
    const { bonus } = this.sim.state;
    if (bonus) {
      const rank = bonus.collected - 1;
      const step = COIN_SCALE[rank % COIN_SCALE.length] ?? 0;
      playSfx('coin', { volume: 0.09, pitch: 2 ** (step / 12) });
      this.hud.popup(`+${def.effect?.score ?? 0}`, VIEW.width / 2, VIEW.height * 0.5, '#ffd60a');
    } else if (!def.effect?.boost) {
      playSfx('pickup');
      this.hud.popup(def.label, VIEW.width / 2, VIEW.height * 0.5, '#34c759');
    }
  }

  /** Le cadeau choisi au bout d'un niveau bonus. */
  private takeGift({ uid, def }: ObstacleInstance): void {
    this.street.collect(uid);
    this.street.celebrate();
    playSfx('boost');
    vibrate('medium');
    const text = def.effect?.souvenir ? STRINGS.bonus.souvenir(def.label) : `${def.label} !`;
    this.hud.popup(text, VIEW.width / 2, VIEW.height * 0.4, '#ffd60a', 64);
  }

  private cheerBoost(boost: BoostId): void {
    playSfx('boost');
    vibrate('medium');
    const { name, effect } = STRINGS.boosts[boost];
    const color = `#${BOOST_COLORS[boost].toString(16).padStart(6, '0')}`;
    this.hud.popup(`${name} !`, VIEW.width / 2, VIEW.height * 0.38, color, 72);
    this.hud.popup(effect, VIEW.width / 2, VIEW.height * 0.44, '#ffffff', 38);
  }

  /** Vers le monde secret, ou de retour en ville : un éclair, et tout a changé. */
  private travel(away: boolean): void {
    playSfx('warp');
    vibrate('medium');
    this.street.visit(away);
    this.phone.setTint(this.street.ambience.hands);
    const cam = this.cameras.main;
    cam.flashEffect.alpha = 1;
    // À travers l'eau vers le fond du lac, l'obscurité vers un souterrain, la lumière vers le grand jour.
    const { bubbles, glow } = this.street.ambience;
    if (bubbles) {
      cam.flash(450, 110, 210, 232);
      this.street.splash();
    } else if (glow) cam.flash(450, 12, 12, 16);
    else cam.flash(450, 255, 255, 255);
  }

  private announcePassage(): void {
    const { kicker, goal } = STRINGS.bonus;
    announce(this, { kicker, title: this.sim.city.passage?.name ?? '', text: goal });
  }

  private announceFinale(): void {
    const finale = this.sim.state.trip?.level.finale;
    if (finale) announce(this, { kicker: STRINGS.finale, title: finale.name, text: finale.text });
  }

  private shake(ms: number, intensity: number): void {
    if (!getSettings().calm) this.cameras.main.shake(ms, intensity);
  }

  private redFlash(ms: number): void {
    const cam = this.cameras.main;
    cam.flashEffect.alpha = getSettings().calm ? 0.35 : 1;
    cam.flash(ms, 255, 30, 30);
  }

  private endGame(): void {
    this.ending = true;
    const s = this.sim.state;
    const data: ResultData = {
      cityId: s.cityId,
      levelId: s.trip?.level.id,
      arrived: s.arrived,
      progress: s.trip?.progress ?? 0,
      startDifficulty: this.startDifficulty,
      god: this.god,
      seed: s.seed,
      score: Math.floor(s.score),
      distance: Math.floor(s.distance - s.runStart.distance),
      time: s.time - s.runStart.time,
      stats: s.stats,
    };
    const wait = s.arrived ? ARRIVAL_MS : FALL_MS;
    if (s.arrived) {
      this.time.delayedCall(wait - 450, () => this.cameras.main.fadeOut(400, 242, 242, 245));
    }
    this.time.delayedCall(wait, () => this.scene.start(SCENES.result, data));
  }
}
