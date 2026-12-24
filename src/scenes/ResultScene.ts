import Phaser from 'phaser';
import type { GameContent } from '@/content/loadContent';
import { bestScore, recordRun, type RunSummary } from '@/core/progress';
import { endTitle, STRINGS } from '@/i18n/fr';
import { getProgress, setProgress } from '@/platform/save';
import { StreetBackdrop } from '@/render/StreetBackdrop';
import { formatNumber, h } from '@/ui/dom';
import { mount } from '@/ui/layer';
import { resultPage } from '@/ui/pages/result';
import { Phone } from '@/ui/phone';
import { REGISTRY, SCENES, type GameSceneData, type ResultData } from './keys';

/** Le bilan d'une partie, sur l'écran du téléphone ramassé par terre. */
export class ResultScene extends Phaser.Scene {
  private street!: StreetBackdrop;

  constructor() {
    super(SCENES.result);
  }

  create(data: ResultData): void {
    const { cityId, startDifficulty, god, score, distance, time, stats } = data;
    const content = this.registry.get(REGISTRY.content) as GameContent;
    this.street = new StreetBackdrop(this, content, cityId);

    const grannies = stats.collisionsByObstacle['granny'] ?? 0;
    // Ni record ni total en mode test (invincible ou départ avancé).
    const testing = god || startDifficulty > 0;
    const rank = testing ? null : this.save(summaryOf(data));

    const replay: GameSceneData = { cityId, startDifficulty, god, tutorial: false };
    const phone = new Phone(this.textures, { cracked: true });
    phone.show(
      resultPage({
        title: endTitle(time > 0 ? stats.screenTime / time : 0, stats.collisions, grannies),
        score,
        comment: testing ? STRINGS.testMode : this.comment(cityId, rank),
        scores: testing ? [] : (getProgress().scores[cityId] ?? []),
        rank,
        distance,
        time,
        stats,
        replay: () => this.scene.start(SCENES.game, replay),
        quit: () => this.scene.start(SCENES.menu),
      }),
    );
    mount(this, h('div', { class: 'menu' }, phone.element));
  }

  override update(_time: number, delta: number): void {
    this.street.update(delta);
  }

  private save(run: RunSummary): number | null {
    const { progress, rank } = recordRun(getProgress(), run);
    setProgress(progress);
    return rank;
  }

  private comment(cityId: string, rank: number | null): string {
    if (rank === 1) return STRINGS.newBest;
    if (rank !== null) return STRINGS.result.ranked(rank);
    return `${STRINGS.best} : ${formatNumber(bestScore(getProgress(), cityId))}`;
  }
}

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
