/**
 * Manifeste des visuels. Le code du jeu ne connaît que des clés (`obstacle.granny`), jamais
 * des fichiers. Un nouvel obstacle commence en placeholder (une boîte de couleur avec son nom),
 * puis reçoit un modèle 3D :
 *   1. écrire le modèle dans assets/source/blender/obstacles.py et lancer build.py
 *   2. remplacer l'entrée par { type: 'model', url: 'assets/models/...', ... }
 *   3. ajouter la source et la licence dans CREDITS.md si le modèle vient d'ailleurs
 *
 * Tailles en mètres (1 = un couloir). Pour un modèle, elles servent de repère et de boîte de
 * secours si le fichier ne se charge pas.
 */
interface AssetSize {
  width: number;
  height: number;
  /** Hauteur du bas de l'objet au-dessus du sol (0 = posé par terre). */
  elevation?: number;
}

export type AssetEntry = AssetSize &
  ({ type: 'placeholder'; color: number } | { type: 'model'; url: string });

/** Clé absente du manifeste : une boîte magenta, bien visible. */
export const FALLBACK_COLOR = 0xff00ff;
export const FALLBACK_ASSET: AssetEntry = {
  type: 'placeholder',
  color: FALLBACK_COLOR,
  width: 0.6,
  height: 1,
};

const model = (name: string, size: AssetSize): AssetEntry => ({
  type: 'model',
  url: `assets/models/obstacles/${name}.glb`,
  ...size,
});

export const ASSET_MANIFEST: Readonly<Record<string, AssetEntry>> = {
  'obstacle.pedestrian': model('pedestrian', { width: 0.55, height: 1.75 }),
  'obstacle.granny': model('granny', { width: 0.6, height: 1.6 }),
  'obstacle.lamppost': model('lamppost', { width: 0.4, height: 4 }),
  'obstacle.trash-bin': model('trash-bin', { width: 0.55, height: 1 }),
  'obstacle.double-stroller': model('double-stroller', { width: 1.7, height: 1.75 }),
  // À hauteur de tête : il faut se baisser.
  'obstacle.glass-pane': model('glass-pane', { width: 3, height: 0.74, elevation: 1.42 }),
  'obstacle.scaffolding': model('scaffolding', { width: 3, height: 2, elevation: 1.46 }),
  // Au ras du sol : il faut sauter.
  'obstacle.dog-leash': model('dog-leash', { width: 3, height: 0.1, elevation: 0.3 }),
  'obstacle.low-barrier': { type: 'placeholder', color: 0xff6b00, width: 3, height: 0.4 },
  'obstacle.puddle': model('puddle', { width: 1.8, height: 0.08 }),
  'obstacle.tourist-selfie': { type: 'placeholder', color: 0xf2c14e, width: 0.6, height: 1.7 },
  'obstacle.steam-vent': { type: 'placeholder', color: 0xdddddd, width: 0.7, height: 1.6 },
  'obstacle.food-cart': { type: 'placeholder', color: 0xc0392b, width: 1.7, height: 1.4 },
  'pickup.coffee': model('coffee', { width: 0.45, height: 0.6, elevation: 0.8 }),
  'pickup.free-wifi': model('free-wifi', { width: 0.74, height: 0.6, elevation: 0.93 }),
};

/** Les modèles d'obstacles et de bonus, à charger au démarrage. */
export const obstacleModels = (): string[] =>
  Object.values(ASSET_MANIFEST).flatMap((entry) => (entry.type === 'model' ? [entry.url] : []));
