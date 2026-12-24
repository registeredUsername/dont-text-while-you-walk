import Phaser from 'phaser';
import type { GameContent } from '@/content/loadContent';
import type { CityDef, LevelDef } from '@/content/schemas';
import {
  accessOf,
  bestScore,
  fullAccess,
  levelAfter,
  newlyOpen,
  recordLevel,
  recordRun,
  starsFor,
  starsOf,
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
    const accessBefore = accessOf(this.content, saved);
    if (!isTest(data)) setProgress(recordLevel(saved, level.id, summaryOf(data), earned));
    const access = accessOf(this.content, getProgress());
    const opened = newlyOpen(accessBefore, access);
    const nameOf = (id: string): string => this.content.cities.get(id)?.name ?? id;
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
      news: [
        ...(isTest(data) ? [STRINGS.testMode] : []),
        ...opened.cities.map((id) => STRINGS.levelResult.newCity(nameOf(id))),
        ...opened.endless.map((id) => STRINGS.levelResult.newEndless(nameOf(id))),
      ],
      next: next && (() => this.play({ ...data, cityId: next.cityId, levelId: next.level.id })),
      replay: () => this.play(data),
      quit: () => this.quit(),
    });
  }

  // ---------------------------------------------------------------- mode infini

  private endlessPage(data: ResultData): HTMLElement {
    const { cityId, score, distance, time, stats } = data;
    // Ni record ni total en mode test (invincible ou départ avancé).
    const rank = isTest(data) ? null : this.saveScore(summaryOf(data));
    const grannies = stats.collisionsByObstacle['granny'] ?? 0;
    return resultPage({
      title: endTitle(time > 0 ? stats.screenTime / time : 0, stats.collisions, grannies),
      score,
      comment: isTest(data) ? STRINGS.testMode : this.comment(cityId, rank),
      scores: isTest(data) ? [] : (getProgress().scores[cityId] ?? []),
      rank,
      distance,
      time,
      stats,
      replay: () => this.play(data),
      quit: () => this.quit(),
    });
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

  // ---------------------------------------------------------------- la suite

  private play({ cityId, levelId, startDifficulty, god }: GameSceneData): void {
    const data: GameSceneData = { cityId, levelId, startDifficulty, god, tutorial: false };
    this.scene.start(SCENES.game, data);
  }

  private quit(): void {
    this.scene.start(SCENES.menu);
  }
}

/** Invincible ou départ avancé : rien n'est enregistré. */
const isTest = ({ god, startDifficulty }: ResultData): boolean => god || startDifficulty > 0;

function summaryOf({ cityId, score, distance, time, stats }: ResultData): RunSummary {
  return {
    cityId,
    score,
    distance,
    time,
    answered: stats.notificationsAnswered,
    missed: stats.notificationsMissed + stats.notificationsWrong,
    collisions: stats.collisions,
    grannies: stats.collisionsByObstacle['granny'] ?? 0,
    screenTime: stats.screenTime,
  };
}
