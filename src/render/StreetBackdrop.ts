import type Phaser from 'phaser';
import type { GameContent } from '@/content/loadContent';
import type { Light } from '@/content/schemas';
import { Simulation } from '@/core/Simulation';
import type { GameState } from '@/core/types';
import { StreetView } from './StreetView';

/** Où l'on s'est arrêté pour regarder son téléphone (u). */
const STANDING_AT = 8;

/** La rue derrière les menus : personne ne marche, mais la circulation passe. */
export class StreetBackdrop {
  private readonly street: StreetView;
  /** Un état de partie qui n'appartient qu'à ce décor : aucune simulation ne le fait avancer. */
  private readonly state: GameState;

  constructor(scene: Phaser.Scene, content: GameContent, cityId: string, light: Light = 'day') {
    const { city, state } = new Simulation(content, cityId, 1);
    this.street = new StreetView(scene, city, { light });
    this.street.dimming = 0.12;
    this.state = { ...state, distance: STANDING_AT, phone: { position: 'up', progress: 1 } };
  }

  update(deltaMs: number): void {
    this.state.time += deltaMs / 1000;
    this.street.update(this.state, deltaMs);
  }
}
