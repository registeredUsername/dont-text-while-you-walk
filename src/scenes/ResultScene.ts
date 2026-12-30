import Phaser from 'phaser';
import type { GameContent } from '@/content/loadContent';
import type { CityDef, LevelDef } from '@/content/schemas';
import {
  accessOf,
  bestScore,
  fullAccess,
  granniesIn,
  levelAfter,
  newlyOpen,
  recordLevel,
  recordRun,
  starsFor,
  starsOf,
  type Progress,
  type RunSummary,
} from '@/core/progress';
import { endTitle, STRINGS } from '@/i18n/fr';
import { getProgress, setProgress } from '@/platform/save';
import { playSfx } from '@/platform/sfx';
import { loadUnlockAll } from '@/platform/testSettings';
import { StreetBackdrop } from '@/render/StreetBackdrop';
import { formatNumber, h } from '@/ui/dom';
import { mount } from '@/ui/layer';
import { placeOf } from '@/ui/pages/level';
import { levelResultPage } from '@/ui/pages/levelResult';
import { resultPage } from '@/ui/pages/result';
import { Phone } from '@/ui/phone';
import { REGISTRY, SCENES, type GameSceneData, type ResultData } from './keys';
import { cityAhead, travel } from './travel';

/** Temps entre deux étoiles qui s'allument (ms), comme dans ui.css. */
const STAR_DELAY = 380;

/** Le bilan d'une partie, sur l'écran du téléphone. Fêlé, s'il a fini par terre. */
export class ResultScene extends Phaser.Scene {
  private content!: GameContent;
  private street!: StreetBackdrop;

  constructor() {
    super(SCENES.result);
  }

  create(data: ResultData): void {
    this.content = this.registry.get(REGISTRY.content) as GameContent;
    const city = this.content.cities.get(data.cityId)!;
    const level = this.content.levels.get(data.levelId ?? '');
    this.street = new StreetBackdrop(this, this.content, city.id, level?.light);
    const phone = new Phone(this.textures, { cracked: !data.arrived });
    phone.show(level ? this.levelPage(data, city, level) : this.endlessPage(data));
    mount(this, h('div', { class: 'menu' }, phone.element));
  }

  override update(_time: number, delta: number): void {
    this.street.update(delta);
  }

  // ---------------------------------------------------------------- niveau

  private levelPage(data: ResultData, city: CityDef, level: LevelDef): HTMLElement {
    const { arrived, stats, score, progress } = data;
    const earned = starsFor(level, arrived, stats);
    const saved = getProgress();
    const before = starsOf(saved, level.id);
    if (!isTest(data)) setProgress(recordLevel(saved, level.id, this.summaryOf(data), earned));
    const access = accessOf(this.content, getProgress());
    earned.forEach((_, i) => this.time.delayedCall(STAR_DELAY * (i + 1), () => playSfx('star')));

    const usable = loadUnlockAll() ? fullAccess(this.content) : access;
    const next = arrived ? levelAfter(this.content, level.id, usable) : undefined;
    return levelResultPage({
      place: placeOf(city, level),
      level,
      arrived,
      progress,
      score,
      stats,
      earned,
      before,
      news: isTest(data) ? [STRINGS.testMode] : this.newsSince(saved),
      next: next
        ? () => this.play({ ...data, cityId: next.cityId, levelId: next.level.id })
        : arrived && isLast(this.content, level)
          ? () => this.scene.start(SCENES.ending)
          : undefined,
      replay: () => this.play(data),
      quit: () => this.quit(),
    });
  }

  // ---------------------------------------------------------------- mode infini

  private endlessPage(data: ResultData): HTMLElement {
    const { cityId, score, distance, time, stats } = data;
    const saved = getProgress();
    // Ni record ni total en mode test (invincible ou départ avancé).
    const rank = isTest(data) ? null : this.saveScore(this.summaryOf(data));
    const grannies = granniesIn(stats, this.content.obstacles);
    return resultPage({
      title: endTitle(time > 0 ? stats.screenTime / time : 0, stats.collisions, grannies),
      score,
      comment: isTest(data) ? STRINGS.testMode : this.comment(cityId, rank),
      news: this.newsSince(saved),
      scores: isTest(data) ? [] : (getProgress().scores[cityId] ?? []),
      rank,
      distance,
      time,
      stats,
      replay: () => this.play(data),
      quit: () => this.quit(),
    });
  }

  private summaryOf({ cityId, score, distance, time, stats }: ResultData): RunSummary {
    return {
      cityId,
      score,
      distance,
      time,
      answered: stats.notificationsAnswered,
      missed: stats.notificationsMissed + stats.notificationsWrong,
      collisions: stats.collisions,
      grannies: granniesIn(stats, this.content.obstacles),
      screenTime: stats.screenTime,
      passage: stats.passages > 0,
      souvenir: stats.souvenirs > 0,
    };
  }

  private saveScore(run: RunSummary): number | null {
    const { progress, rank } = recordRun(getProgress(), run);
    setProgress(progress);
    return rank;
  }

  private comment(cityId: string, rank: number | null): string {
    if (rank === 1) return STRINGS.newBest;
    if (rank !== null) return STRINGS.result.ranked(rank);
    return `${STRINGS.best} : ${formatNumber(bestScore(getProgress(), cityId))}`;
  }

  /** Ce que cette partie a ouvert : une ville, un boost, une photo ou un souvenir dans l'album. */
  private newsSince(before: Progress): string[] {
    const { news, boosts } = STRINGS;
    const after = getProgress();
    const opened = newlyOpen(accessOf(this.content, before), accessOf(this.content, after));
    const cityOf = (id: string): CityDef => this.content.cities.get(id)!;
    const photos = after.passages.filter((id) => !before.passages.includes(id));
    const souvenirs = after.souvenirs.filter((id) => !before.souvenirs.includes(id));
    const nameOf = (id: string): string =>
      this.content.obstacles.get(cityOf(id).passage?.souvenir ?? '')?.label ?? '';
    return [
      ...photos.map((id) => news.photo(cityOf(id).passage?.name ?? '')),
      ...souvenirs.map((id) => news.souvenir(nameOf(id))),
      ...opened.cities.map((id) => news.city(cityOf(id).name)),
      ...opened.boosts.map((id) => news.boost(boosts[id].name)),
      ...opened.endless.map((id) => news.endless(cityOf(id).name)),
    ];
  }

  // ---------------------------------------------------------------- la suite

  private play({ cityId, levelId, startDifficulty, god }: GameSceneData): void {
    const data: GameSceneData = { cityId, levelId, startDifficulty, god, tutorial: false };
    void travel(this, { key: SCENES.game, cityId, data });
  }

  private quit(): void {
    void travel(this, { key: SCENES.menu, cityId: cityAhead(this.content) });
  }
}

/** Après ce niveau, il n'y a plus que la fin. */
const isLast = ({ levels }: GameContent, level: LevelDef): boolean =>
  [...levels.keys()].at(-1) === level.id;

/** Invincible ou départ avancé : rien n'est enregistré. */
const isTest = ({ god, startDifficulty }: ResultData): boolean => god || startDifficulty > 0;
