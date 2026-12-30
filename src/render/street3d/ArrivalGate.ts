import { Group } from 'three';
import type { GameState } from '@/core/types';
import { ARRIVALS } from '../assetManifest';
import { clamp } from '../layout';
import { depthOf } from './camera';
import { getModel, LIT, meshesOf, partName, TOY } from './models';

/** Distance (u) à laquelle l'arrivée sort de la brume, et sur laquelle elle grandit. */
const VISIBLE_FROM = 170;
const APPEAR = 30;

/** L'arrivée d'un niveau : un portique qu'on voit de loin et qu'on franchit. */
export class ArrivalGate {
  readonly root = new Group();

  /**
   * `glow` : la nuit, l'arrivée est éclairée, c'est elle qu'on cherche des yeux. Pas le terrain autour
   * (nœud `land`).
   */
  constructor(arrival: string | undefined, glow: boolean) {
    const url = arrival && ARRIVALS[`arrival.${arrival}`];
    const model = url ? getModel(url)?.clone() : undefined;
    for (const mesh of model ? meshesOf(model) : []) {
      mesh.material = glow && partName(mesh) !== 'land' ? LIT : TOY;
    }
    if (model) this.root.add(model);
    this.root.visible = false;
  }

  update({ trip, distance }: GameState): void {
    const ahead = trip ? trip.end - distance : Infinity;
    this.root.visible = ahead < VISIBLE_FROM;
    this.root.position.z = -depthOf(ahead);
    this.root.scale.setScalar(clamp((VISIBLE_FROM - ahead) / APPEAR, 0.001, 1));
  }
}
