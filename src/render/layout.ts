/**
 * Géométrie de l'écran et de la perspective. Le jeu fait 720 de large, en portrait, et sa hauteur
 * suit la forme de l'écran : 1280 pour un écran 16/9, davantage sur un téléphone tout en longueur,
 * pour le remplir sans bandes noires. Le tout est ensuite mis à l'échelle (Phaser.Scale.FIT).
 */
export const VIEW = { width: 720, height: viewHeight() } as const;

/** Hauteur du jeu, décidée une fois au démarrage. */
function viewHeight(): number {
  const [min, max] = [1280, 1600];
  if (typeof document === 'undefined') return min; // tests
  const { width, height } = availableSpace();
  return width > 0 ? Math.round(Math.min(max, Math.max(min, (720 * height) / width))) : min;
}

/** La place laissée au jeu, hors encoche et barre d'accueil (marges de #game dans style.css). */
function availableSpace(): { width: number; height: number } {
  const box = document.getElementById('game');
  if (!box?.clientHeight) return { width: window.innerWidth, height: window.innerHeight };
  const style = getComputedStyle(box);
  const margin = (side: string): number =>
    parseFloat(style.getPropertyValue(`padding-${side}`)) || 0;
  return {
    width: box.clientWidth - margin('left') - margin('right'),
    height: box.clientHeight - margin('top') - margin('bottom'),
  };
}

export const PERSPECTIVE = {
  /** Plus c'est grand, plus les objets lointains restent gros. */
  depthScale: 8,
  /** Largeur d'un couloir au premier plan (px). */
  laneWidth: 250,
} as const;

export const PHONE = {
  width: 560,
  /** Assez long pour que son bas ne se voie jamais. */
  height: VIEW.height * 0.86,
  /** Haut du téléphone quand il est baissé : on n'en voit qu'un bout en bas. */
  downTop: VIEW.height * 0.82,
  /** Haut du téléphone quand il est levé : il reste une fine bande de rue en haut. */
  upTop: VIEW.height * 0.2,
} as const;

export const lerp = (a: number, b: number, t: number): number => a + (b - a) * t;
export const clamp = (v: number, min: number, max: number): number =>
  Math.min(max, Math.max(min, v));

/** Facteur d'échelle d'un objet à la distance `d` devant le joueur. */
export function depthFactor(d: number): number {
  return 1 / (1 + Math.max(d, -0.9 * PERSPECTIVE.depthScale) / PERSPECTIVE.depthScale);
}

/**
 * Hauteur des yeux, en largeurs de couloir (1 couloir ≈ 1 m).
 * Se baisser fait descendre la caméra, sauter la fait monter : les obstacles à hauteur
 * de tête passent alors au-dessus, ceux au ras du sol en dessous.
 */
export const EYE = {
  standing: 1.6,
  ducking: 0.75,
  /** Hauteur gagnée au sommet du saut. */
  jumpApex: 0.9,
} as const;

/**
 * Rue 3D : latéralement 1 couloir = 1 m, en profondeur 1 u = 0,35 m. Ce rapport ne change pas le
 * cadrage (voir street3d/camera.ts), seulement la profondeur apparente des objets : à 0,35, un
 * piéton (4 u/s) marche à 1,4 m/s et le joueur trottine à 3,5 m/s.
 */
export const METERS_PER_UNIT = 0.35;

/** Décalage (u) entre la position réelle d'un obstacle et l'endroit où il est dessiné. Réglable au ressenti. */
export const OBSTACLE_VISUAL_OFFSET = 4;

/**
 * Ligne d'horizon. Quand on lève le téléphone, on baisse la tête : l'horizon monte.
 * Téléphone levé, la bande de rue visible au-dessus du téléphone ne montre que le lointain
 * (au-delà de ~40 u), le reste est caché par le téléphone.
 */
export function horizonY(phoneProgress: number): number {
  return lerp(VIEW.height * 0.34, VIEW.height * 0.148, phoneProgress);
}

export interface Projection {
  horizon: number;
  /** Décalage de caméra en couloirs (suit le couloir du joueur avec un lissage). */
  cameraLane: number;
  /** Hauteur des yeux (largeurs de couloir). */
  eye: number;
}

/** Position verticale à l'écran d'un point à la distance `d` et à la hauteur `height` (couloirs). */
export function projectY(proj: Projection, d: number, height = 0): number {
  return proj.horizon + (proj.eye - height) * PERSPECTIVE.laneWidth * depthFactor(d);
}

/** `offset` = position latérale en couloirs depuis le centre du trottoir (-1, 0, 1 pour les couloirs). */
export function projectX(proj: Projection, offset: number, d: number): number {
  return VIEW.width / 2 + (offset - proj.cameraLane) * PERSPECTIVE.laneWidth * depthFactor(d);
}
