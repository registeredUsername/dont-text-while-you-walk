import { CircleGeometry, Group, Mesh, MeshBasicMaterial, RingGeometry } from 'three';
import { GAME_CONFIG } from '@/config/gameConfig';
import type { GameState } from '@/core/types';
import { depthOf } from './camera';

/** Toujours visible, même derrière le bord d'un trou : c'est un repère, pas un objet. */
const flat = { transparent: true, depthWrite: false, depthTest: false, fog: false } as const;
const RIM = new Mesh(
  new RingGeometry(0.33, 0.42, 30).rotateX(-Math.PI / 2),
  new MeshBasicMaterial({ ...flat, color: 0xfff1b8, opacity: 0.95 }),
);
const DISC = new Mesh(
  new CircleGeometry(0.33, 30).rotateX(-Math.PI / 2),
  new MeshBasicMaterial({ ...flat, color: 0xfff1b8, opacity: 0.28 }),
);

/**
 * Là où l'on pèse trop peu, un saut emmène loin : un rond au sol montre d'avance où l'on va retomber.
 * Il se resserre à mesure qu'on descend.
 */
export class Landing {
  readonly root = new Group().add(RIM.clone(), DISC.clone());

  constructor() {
    this.root.visible = false;
  }

  update({ jumpRemaining, leap, speed, lane, over }: GameState): void {
    this.root.visible = jumpRemaining > 0 && !over;
    const left = jumpRemaining / leap.seconds;
    this.root.position.set(
      lane - (GAME_CONFIG.lanes - 1) / 2,
      0.05,
      -depthOf(jumpRemaining * speed),
    );
    this.root.scale.setScalar(1 + 0.6 * left);
  }
}
