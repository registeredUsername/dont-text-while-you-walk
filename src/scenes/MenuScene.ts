import Phaser from 'phaser';
import type { GameContent } from '@/content/loadContent';
import type { CityDef, LevelDef } from '@/content/schemas';
import { bestScore, countStars, nextLevel, starsOf, type Access } from '@/core/progress';
import { STRINGS } from '@/i18n/fr';
import { MENU_MOOD } from '@/music/mood';
import { playMusic } from '@/music/player';
import { installPath, onInstallChange } from '@/platform/install';
import { getProgress } from '@/platform/save';
import { getSettings, isIntroSeen } from '@/platform/settings';
import { loadNumber, saveNumber } from '@/platform/storage';
import { loadGodMode, loadStartLevelIndex, START_LEVELS } from '@/platform/testSettings';
import { StreetBackdrop } from '@/render/StreetBackdrop';
import { formatNumber, h } from '@/ui/dom';
import { mount } from '@/ui/layer';
import { logo } from '@/ui/logo';
import { boostsPage } from '@/ui/pages/boosts';
import { citiesPage } from '@/ui/pages/cities';
import { homePage, type AppIcon, type NextTrip } from '@/ui/pages/home';
import { installBanner, installPage } from '@/ui/pages/install';
import { levelPage, placeOf } from '@/ui/pages/level';
import { photosPage } from '@/ui/pages/photos';
import { recordsPage } from '@/ui/pages/records';
import { settingsPage } from '@/ui/pages/settings';
import { appHeader, Phone } from '@/ui/phone';
import { starRow } from '@/ui/stars';
import { REGISTRY, SCENES, type GameSceneData } from './keys';
import { cityAhead, currentAccess, travel } from './travel';

/** Mémorisé sur l'appareil : la proposition d'installer. */
const INSTALL_SEEN = 'installSeen';
const INSTALL_DISMISSED = 'installDismissed';
/** Ce que le joueur a déjà vu dans une appli : au-delà, une pastille l'invite à y retourner. */
const seenKey = (app: string): string => `seen:${app}`;

/** L'écran d'accueil du jeu : le téléphone du joueur, et ses applis. */
export class MenuScene extends Phaser.Scene {
  private content!: GameContent;
  private cityId = '';
  private street!: StreetBackdrop;
  private phone!: Phone;

  constructor() {
    super(SCENES.menu);
  }

  create(): void {
    this.content = this.registry.get(REGISTRY.content) as GameContent;
    this.cityId = cityAhead(this.content);
    this.street = new StreetBackdrop(this, this.content, this.cityId);
    playMusic(this.cityId, MENU_MOOD);

    this.phone = new Phone(this.textures);
    mount(this, h('div', { class: 'menu' }, logo(), this.phone.element));
    this.input.keyboard?.on('keydown-ESC', () => this.home());

    // La première fois, on propose d'installer avant tout : sur iPhone, les scores faits dans le
    // navigateur ne suivent pas dans le jeu installé.
    if (installPath() && loadNumber(INSTALL_SEEN) === 0) this.install();
    else this.home();
    this.events.once('shutdown', () => onInstallChange(undefined));
  }

  override update(_time: number, delta: number): void {
    this.street.update(delta);
  }

  // ---------------------------------------------------------------- pages

  private home(): void {
    onInstallChange(() => this.home());
    const { apps } = STRINGS;
    const { cities, boosts } = this.access();
    const { passages, souvenirs } = getProgress();
    const icons: AppIcon[] = [
      {
        icon: 'map',
        label: apps.map,
        color: '#2fa6a0',
        badge: unseen('map', cities.size - 1), // la première ville est là depuis toujours
        open: () => this.map(),
      },
      {
        icon: 'photos',
        label: apps.photos,
        color: '#e36f8e',
        badge: unseen('photos', passages.length + souvenirs.length),
        open: () => this.photos(),
      },
      {
        icon: 'bolt',
        label: apps.boosts,
        color: '#3b78c4',
        badge: unseen('boosts', boosts.size),
        open: () => this.boosts(),
      },
      { icon: 'trophy', label: apps.records, color: '#f58634', open: () => this.records() },
      { icon: 'gear', label: apps.settings, color: '#5b6b80', open: () => this.settings() },
      { icon: 'gesture', label: apps.tutorial, color: '#9a5fb5', open: () => this.learn() },
    ];
    const offer = installPath() !== null && loadNumber(INSTALL_DISMISSED) === 0;
    const dismiss = (): void => {
      saveNumber(INSTALL_DISMISSED, 1);
      this.home();
    };
    const banner = offer ? installBanner(() => this.install(), dismiss) : undefined;
    this.phone.show(homePage(this.nextTrip(), icons, banner));
  }

  /** Le prochain niveau à jouer ou à compléter, puis le mode infini quand il n'y en a plus. */
  private nextTrip(): NextTrip {
    const progress = getProgress();
    const next = nextLevel(this.content, progress, this.access());
    const cityId = next?.cityId ?? this.cityId;
    const city = this.content.cities.get(cityId)!;
    if (next) {
      const { level } = next;
      return {
        title: level.title,
        subtitle: placeOf(city, level),
        cityId,
        detail: starRow(starsOf(progress, level.id)),
        start: () => this.start({ cityId, levelId: level.id }),
      };
    }
    return {
      title: city.name,
      subtitle: STRINGS.endless,
      cityId,
      detail: `${STRINGS.best} : ${formatNumber(bestScore(progress, cityId))}`,
      start: () => this.start({ cityId }),
    };
  }

  private install(): void {
    onInstallChange(undefined); // la page suit elle-même ce qui se passe
    saveNumber(INSTALL_SEEN, 1);
    this.phone.show(installPage(() => this.home()));
  }

  /** Le plan, ouvert sur la ville où l'on en est, ou sur celle d'où l'on revient. */
  private map(cityId = this.nextTrip().cityId): void {
    const access = this.access();
    saveNumber(seenKey('map'), access.cities.size - 1);
    const cities = this.cities();
    const page = citiesPage({
      cities,
      progress: getProgress(),
      access,
      onLevel: (city, level) => this.level(city, level),
      onEndless: (city) => this.start({ cityId: city.id }),
    });
    this.open(STRINGS.apps.map, page);
    const card = page.children[cities.findIndex(({ id }) => id === cityId)];
    if (card instanceof HTMLElement) this.phone.reveal(card);
  }

  private level(city: CityDef, level: LevelDef): void {
    const start = (): void => this.start({ cityId: city.id, levelId: level.id });
    this.open(city.name, levelPage(city, level, getProgress(), start), () => this.map(city.id));
  }

  private photos(): void {
    const progress = getProgress();
    saveNumber(seenKey('photos'), progress.passages.length + progress.souvenirs.length);
    const page = photosPage({ content: this.content, progress, access: this.access() });
    this.open(STRINGS.apps.photos, page);
  }

  private boosts(): void {
    const access = this.access();
    saveNumber(seenKey('boosts'), access.boosts.size);
    this.open(STRINGS.apps.boosts, boostsPage(countStars(getProgress()), access));
  }

  /** Revoir les gestes, puis enchaîner sur le premier niveau. */
  private learn(): void {
    this.start({ ...this.firstLevel(), tutorial: true });
  }

  private firstLevel(): Pick<GameSceneData, 'cityId' | 'levelId'> {
    const cityId = this.content.cityOrder[0] ?? '';
    return { cityId, levelId: this.content.cities.get(cityId)?.levels[0]?.id };
  }

  private records(): void {
    this.open(STRINGS.apps.records, recordsPage(this.cities(), getProgress()));
  }

  private settings(): void {
    const last = [...this.content.levels.keys()].at(-1) ?? '';
    const finished = starsOf(getProgress(), last).length > 0;
    const page = settingsPage({
      onLeftHanded: () => this.phone.setLeftHanded(getSettings().leftHanded),
      onIntro: () => this.start({ ...this.firstLevel(), intro: true }),
      onEnding: finished ? () => this.watchEnding() : undefined,
      onReset: () => {
        for (const app of ['map', 'photos', 'boosts']) saveNumber(seenKey(app), 0);
        this.home();
      },
    });
    this.open(STRINGS.apps.settings, page);
  }

  private open(title: string, page: HTMLElement, back = (): void => this.home()): void {
    onInstallChange(undefined);
    this.phone.show(appHeader(title, back), page);
  }

  private access(): Access {
    return currentAccess(this.content);
  }

  private cities(): CityDef[] {
    return this.content.cityOrder.flatMap((id) => this.content.cities.get(id) ?? []);
  }

  // ---------------------------------------------------------------- partie

  private start(options: GameSceneData): void {
    const data: GameSceneData = {
      startDifficulty: START_LEVELS[loadStartLevelIndex()]?.value ?? 0,
      god: loadGodMode(),
      // Le tout premier trajet commence chez soi.
      intro: !isIntroSeen() && options.levelId === this.firstLevel().levelId,
      ...options,
    };
    const farewell = (): Promise<void> => this.phone.lower();
    void travel(this, { key: SCENES.game, cityId: data.cityId, data }, { farewell });
  }

  private watchEnding(): void {
    void travel(this, { key: SCENES.ending, cityId: this.content.cityOrder.at(-1) ?? '' });
  }
}

/** Nombre de nouveautés dans une appli depuis la dernière visite. */
const unseen = (app: string, count: number): number =>
  Math.max(0, count - loadNumber(seenKey(app)));
