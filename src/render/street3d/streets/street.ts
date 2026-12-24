/** De quoi se compose une rue, tronçon par tronçon. Voir streetSets.ts pour les positions. */
export interface Prop {
  model: string;
  x: number;
  z: number;
  variant?: number;
}

export interface StreetChunk {
  /** Façades de chaque côté, dans l'ordre où on les croise. Leurs largeurs totalisent 21 m. */
  left: string[];
  right: string[];
  props: Prop[];
  crosswalk?: boolean;
}

/** Un véhicule qui repasse en boucle : tram, taxi, bus. */
export interface Vehicle {
  model: string;
  variant?: number;
  length: number;
  x: number;
  /** 1 = vient vers le joueur, -1 = part devant lui. */
  heading: 1 | -1;
  /** Vitesse (m/s), distance de départ et distance entre deux passages (m). */
  speed: number;
  start: number;
  every: number;
}

export interface StreetSet {
  /** Deux variantes : sans et avec passage piéton. */
  ground: string;
  /** Modèle et largeur (m) de chaque façade. */
  facades: Record<string, { model: string; width: number }>;
  chunks: StreetChunk[];
  traffic: Vehicle[];
  backdrop: string;
}
