import type Phaser from 'phaser';
import type { GameContent } from '@/content/loadContent';
import type { Light } from '@/content/schemas';
import { Simulation } from '@/core/Simulation';
import type { GameState } from '@/core/types';
import { StreetView } from './StreetView';

/** Où l'on s'est arrêté pour regarder son téléphone (u). */
const STANDING_AT = 8;

/** Le temps de lever les yeux (s). */
const LOOK_UP_SECONDS = 1.3;

/** La rue derrière les menus : personne ne marche, mais la circulation passe. */
export class StreetBackdrop {
  private readonly street: StreetView;
  /** Un état de partie qui n'appartient qu'à ce décor : aucune simulation ne le fait avancer. */
  private readonly state: GameState;
  private lookingUp = false;

  constructor(scene: Phaser.Scene, content: GameContent, cityId: string, light: Light = 'day') {
    const { city, state } = new Simulation(content, cityId, 1);
    this.street = new StreetView(scene, city, { light });
    this.street.dimming = 0.12;
    this.state = { ...state, distance: STANDING_AT, phone: { position: 'up', progress: 1 } };
  }

  /** Le regard quitte le téléphone, et la rue se dévoile. */
  lookUp(): void {
    this.lookingUp = true;
  }

  update(deltaMs: number): void {
    this.state.time += deltaMs / 1000;
    if (this.lookingUp) {
      const { phone } = this.state;
      phone.progress = Math.max(0, phone.progress - deltaMs / 1000 / LOOK_UP_SECONDS);
    }
    this.street.update(this.state, deltaMs);
  }
}
