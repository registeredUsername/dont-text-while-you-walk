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

const model = (name: string, size: AssetSize, folder = 'obstacles'): AssetEntry => ({
  type: 'model',
  url: `assets/models/${folder}/${name}.glb`,
  ...size,
});

/** Tous flottent à la même hauteur, et ont à peu près la même taille. */
const TREASURE: AssetSize = { width: 0.8, height: 0.8, elevation: 0.7 };
const gift = (name: string): AssetEntry => model(name, TREASURE, 'gifts');
const souvenir = (name: string): AssetEntry => model(name, TREASURE, 'souvenirs');

export const ASSET_MANIFEST: Readonly<Record<string, AssetEntry>> = {
  'obstacle.pedestrian': model('pedestrian', { width: 0.55, height: 1.75 }),
  'obstacle.granny': model('granny', { width: 0.6, height: 1.6 }),
  'obstacle.jackhammer': model('jackhammer', { width: 0.95, height: 1.77 }),
  'obstacle.menu-board': model('menu-board', { width: 0.68, height: 1.16 }),
  'obstacle.trash-bin': model('trash-bin', { width: 0.55, height: 1 }),
  'obstacle.double-stroller': model('double-stroller', { width: 1.7, height: 1.75 }),
  // À hauteur de tête : il faut se baisser.
  'obstacle.glass-pane': model('glass-pane', { width: 3, height: 0.74, elevation: 1.42 }),
  'obstacle.scaffolding': model('scaffolding', { width: 3, height: 2, elevation: 1.46 }),
  // Au ras du sol : il faut sauter.
  'obstacle.dog-leash': model('dog-leash', { width: 3, height: 0.1, elevation: 0.3 }),
  'obstacle.low-barrier': model('low-barrier', { width: 3, height: 0.55 }),
  'obstacle.puddle': model('puddle', { width: 1.8, height: 0.08 }),
  'obstacle.tourist-selfie': model('tourist-selfie', { width: 0.8, height: 2.1 }),
  'obstacle.steam-vent': model('steam-vent', { width: 0.8, height: 2 }),
  'obstacle.food-cart': model('food-cart', { width: 1.7, height: 2.5 }),
  // Paris et sa manif (assets/source/blender/parisians.py).
  'obstacle.kick-rider': model('kick-rider', { width: 0.6, height: 1.9 }),
  'obstacle.waiter': model('waiter', { width: 0.75, height: 1.75 }),
  'obstacle.baguette-man': model('baguette-man', { width: 1.95, height: 1.75 }),
  'obstacle.terrace': model('terrace', { width: 1.9, height: 2.3 }),
  'obstacle.dog-mess': model('dog-mess', { width: 0.7, height: 0.4 }),
  'obstacle.pigeons': model('pigeons', { width: 1.9, height: 0.4 }),
  'obstacle.protester': model('protester', { width: 0.75, height: 2.35 }),
  'obstacle.flare': model('flare', { width: 0.85, height: 2 }),
  'obstacle.protest-banner': model('protest-banner', { width: 3, height: 0.7, elevation: 1.42 }),
  'obstacle.pallets': model('pallets', { width: 2.9, height: 0.55 }),
  // Les grands finals (assets/source/blender/finals.py).
  'obstacle.escalade-guard': model('escalade-guard', { width: 0.6, height: 2.3 }),
  'obstacle.escalade-drummer': model('escalade-drummer', { width: 0.75, height: 2 }),
  'obstacle.marmite': model('marmite', { width: 1.9, height: 0.66 }),
  'obstacle.soup': model('soup', { width: 3, height: 1.1, elevation: 1.42 }),
  'obstacle.runner': model('runner', { width: 0.6, height: 1.75 }),
  'obstacle.marathon-banner': model('marathon-banner', { width: 3, height: 0.72, elevation: 1.4 }),
  'obstacle.water-cups': model('water-cups', { width: 2.8, height: 0.56 }),
  // Tokyo et son matsuri (assets/source/blender/tokyoites.py).
  'obstacle.commuter': model('commuter', { width: 0.75, height: 1.8 }),
  'obstacle.vending-machine': model('vending-machine', { width: 0.94, height: 2.1 }),
  'obstacle.frog-barrier': model('frog-barrier', { width: 2.9, height: 0.57 }),
  'obstacle.noren': model('noren', { width: 3, height: 0.8, elevation: 1.42 }),
  'obstacle.ramen-queue': model('ramen-queue', { width: 1.5, height: 1.75 }),
  'obstacle.delivery-robot': model('delivery-robot', { width: 0.73, height: 0.55 }),
  'obstacle.mamachari': model('mamachari', { width: 0.62, height: 1.85 }),
  'obstacle.mikoshi': model('mikoshi', { width: 1.8, height: 2.8 }),
  'obstacle.taiko': model('taiko', { width: 0.85, height: 1.75 }),
  'obstacle.lantern-string': model('lantern-string', { width: 3, height: 0.8, elevation: 1.44 }),
  'obstacle.goldfish-pool': model('goldfish-pool', { width: 1.76, height: 0.44 }),
  'obstacle.festival-goer': model('festival-goer', { width: 0.83, height: 1.85 }),
  // Mumbai et sa fête des couleurs (assets/source/blender/mumbaikars.py).
  'obstacle.dabbawala': model('dabbawala', { width: 0.94, height: 2.15 }),
  'obstacle.chai-stall': model('chai-stall', { width: 1.8, height: 2.35 }),
  'obstacle.cricketer': model('cricketer', { width: 0.7, height: 1.75 }),
  'obstacle.wicket': model('wicket', { width: 0.62, height: 0.55 }),
  'obstacle.flood': model('flood', { width: 3, height: 0.38 }),
  'obstacle.garland-seller': model('garland-seller', { width: 1.8, height: 2.1 }),
  'obstacle.umbrella-man': model('umbrella-man', { width: 0.9, height: 2.2 }),
  'obstacle.tarp': model('tarp', { width: 3, height: 1, elevation: 1.44 }),
  'obstacle.color-thrower': model('color-thrower', { width: 0.85, height: 1.8 }),
  'obstacle.color-tubs': model('color-tubs', { width: 2.9, height: 0.52 }),
  'obstacle.holi-garland': model('holi-garland', { width: 3, height: 0.95, elevation: 1.44 }),
  'obstacle.dhol-player': model('dhol-player', { width: 0.9, height: 1.75 }),
  // Rio et son carnaval (assets/source/blender/cariocas.py).
  'obstacle.football': model('football', { width: 0.45, height: 0.45 }),
  'obstacle.beach-vendor': model('beach-vendor', { width: 0.98, height: 1.83 }),
  'obstacle.longboard': model('longboard', { width: 3, height: 0.45, elevation: 1.45 }),
  'obstacle.coco-cart': model('coco-cart', { width: 1.75, height: 2.4 }),
  'obstacle.skater': model('skater', { width: 0.96, height: 1.88 }),
  'obstacle.sandcastle': model('sandcastle', { width: 1.9, height: 0.57 }),
  'obstacle.caramel-dog': model('caramel-dog', { width: 0.95, height: 0.33 }),
  'obstacle.jogger': model('jogger', { width: 0.73, height: 1.75 }),
  'obstacle.samba-dancer': model('samba-dancer', { width: 0.98, height: 2.2 }),
  'obstacle.surdo-player': model('surdo-player', { width: 0.87, height: 2.05 }),
  'obstacle.parade-float': model('parade-float', { width: 1.94, height: 2.3 }),
  'obstacle.carnival-banner': model('carnival-banner', { width: 3, height: 1, elevation: 1.44 }),
  'obstacle.confetti-heap': model('confetti-heap', { width: 2.85, height: 0.53 }),
  // Le Caire et sa noce (assets/source/blender/cairenes.py). Les trois premiers arrivent de derrière.
  'obstacle.tuktuk': model('tuktuk', { width: 0.95, height: 1.8 }),
  'obstacle.fridge-scooter': model('fridge-scooter', { width: 0.7, height: 2.1 }),
  'obstacle.wedding-car': model('wedding-car', { width: 1.9, height: 1.9 }),
  'obstacle.bread-rider': model('bread-rider', { width: 1.92, height: 2.35 }),
  'obstacle.tawla': model('tawla', { width: 1.95, height: 1.67 }),
  'obstacle.orange-crates': model('orange-crates', { width: 1.86, height: 0.48 }),
  'obstacle.carpet-line': model('carpet-line', { width: 3, height: 0.95, elevation: 1.4 }),
  'obstacle.juice-seller': model('juice-seller', { width: 0.89, height: 1.86 }),
  'obstacle.tea-waiter': model('tea-waiter', { width: 0.86, height: 1.75 }),
  'obstacle.street-kerb': model('street-kerb', { width: 3, height: 0.44 }),
  'obstacle.zaffa-drummer': model('zaffa-drummer', { width: 0.84, height: 1.83 }),
  'obstacle.horn-player': model('horn-player', { width: 0.6, height: 1.83 }),
  'obstacle.lights-garland': model('lights-garland', { width: 3, height: 1, elevation: 1.44 }),
  'obstacle.gift-pile': model('gift-pile', { width: 1.82, height: 0.54 }),
  // La Lune, et tous ceux qui reviennent pour le final (assets/source/blender/lunarians.py).
  'obstacle.crater': model('crater', { width: 1.95, height: 0.2 }),
  'obstacle.crevasse': model('crevasse', { width: 3, height: 0.12 }),
  'obstacle.moonwalker': model('moonwalker', { width: 0.79, height: 1.96 }),
  'obstacle.flag-planter': model('flag-planter', { width: 0.9, height: 2.5 }),
  'obstacle.rover': model('rover', { width: 1.94, height: 1.7 }),
  'obstacle.air-hose': model('air-hose', { width: 3, height: 0.4 }),
  'obstacle.moon-rocks': model('moon-rocks', { width: 1.87, height: 0.49 }),
  'obstacle.air-seller': model('air-seller', { width: 1.92, height: 2.44 }),
  'obstacle.satellite': model('satellite', { width: 3, height: 1.2, elevation: 1.44 }),
  'obstacle.space-laundry': model('space-laundry', { width: 3, height: 1, elevation: 1.3 }),
  'obstacle.martian': model('martian', { width: 0.8, height: 1.77 }),
  'obstacle.meteor': model('meteor', { width: 0.4, height: 0.4 }),
  'obstacle.honeymoon-buggy': model('honeymoon-buggy', { width: 1.98, height: 2.37 }),
  'obstacle.space-granny': model('space-granny', { width: 0.68, height: 1.7 }),
  'obstacle.space-selfie': model('space-selfie', { width: 0.83, height: 2.15 }),
  'obstacle.space-baguette': model('space-baguette', { width: 1.94, height: 1.87 }),
  'obstacle.space-yukata': model('space-yukata', { width: 0.86, height: 2 }),
  'obstacle.space-dabbawala': model('space-dabbawala', { width: 0.94, height: 2.15 }),
  'obstacle.space-samba': model('space-samba', { width: 0.98, height: 2.2 }),
  'obstacle.space-drummer': model('space-drummer', { width: 0.84, height: 1.93 }),
  'obstacle.space-pigeons': model('space-pigeons', { width: 1.95, height: 0.46 }),
  'obstacle.space-banner': model('space-banner', { width: 3, height: 0.72, elevation: 1.42 }),
  'pickup.coffee': model('coffee', { width: 0.45, height: 0.6, elevation: 0.8 }),
  'pickup.free-wifi': model('free-wifi', { width: 0.74, height: 0.6, elevation: 0.93 }),
  'pickup.airplane': model('airplane', { width: 0.8, height: 0.84, elevation: 0.78 }),
  'pickup.espresso': model('espresso', { width: 0.64, height: 0.95, elevation: 0.86 }),
  'pickup.scooter': model('scooter', { width: 0.6, height: 1.15, elevation: 0.15 }),
  // Les passages secrets et ce qu'on y ramasse (assets/source/blender/passages.py).
  'passage.bubbling-puddle': model('bubbling-puddle', { width: 0.95, height: 0.08 }, 'passages'),
  'passage.subway-door': model('subway-door', { width: 1, height: 2.3 }, 'passages'),
  'passage.manhole': model('manhole', { width: 0.95, height: 0.08 }, 'passages'),
  'passage.qr-code': model('qr-code', { width: 0.94, height: 0.05 }, 'passages'),
  'passage.dance-floor': model('dance-floor', { width: 3, height: 0.05 }, 'passages'),
  'passage.header-ball': model('header-ball', { width: 0.92, height: 2 }, 'passages'),
  'passage.temple-cat': model('temple-cat', { width: 0.3, height: 0.71 }, 'passages'),
  'passage.footprint': model('footprint', { width: 0.92, height: 0.05 }, 'passages'),
  'pickup.lake-watch': model(
    'lake-watch',
    { width: 0.64, height: 0.78, elevation: 0.66 },
    'passages',
  ),
  'pickup.old-phone': model(
    'old-phone',
    { width: 0.36, height: 0.68, elevation: 0.74 },
    'passages',
  ),
  'pickup.subway-token': model(
    'subway-token',
    { width: 0.54, height: 0.54, elevation: 0.78 },
    'passages',
  ),
  'pickup.arcade-coin': model(
    'arcade-coin',
    { width: 0.6, height: 0.6, elevation: 0.75 },
    'passages',
  ),
  'pickup.marigold': model('marigold', { width: 0.62, height: 0.65, elevation: 0.7 }, 'passages'),
  'pickup.golden-ball': model(
    'golden-ball',
    { width: 0.54, height: 0.54, elevation: 0.75 },
    'passages',
  ),
  'pickup.scarab': model('scarab', { width: 0.7, height: 0.61, elevation: 0.72 }, 'passages'),
  'pickup.fondue-bread': model(
    'fondue-bread',
    { width: 0.45, height: 1.2, elevation: 0.5 },
    'passages',
  ),
  // Les gros lots, les cadeaux du bout et les souvenirs (assets/source/blender/treasures.py).
  'pickup.lake-safe': gift('lake-safe'),
  'pickup.saxophone': gift('saxophone'),
  'pickup.dial-phone': gift('dial-phone'),
  'pickup.pixel-star': gift('pixel-star'),
  'pickup.clapperboard': gift('clapperboard'),
  'pickup.world-cup': gift('world-cup'),
  'pickup.cat-mask': gift('cat-mask'),
  'pickup.caquelon': gift('caquelon'),
  'gift.heart': gift('heart'),
  'gift.points': gift('points'),
  'souvenir.perch': souvenir('perch'),
  'souvenir.rat': souvenir('rat'),
  'souvenir.minitel': souvenir('minitel'),
  'souvenir.lucky-cat': souvenir('lucky-cat'),
  'souvenir.cow': souvenir('cow'),
  'souvenir.turf': souvenir('turf'),
  'souvenir.papyrus': souvenir('papyrus'),
  'souvenir.moon': souvenir('moon'),
};

/** Le paquet d'où sort un cadeau, au bout d'un niveau bonus. */
export const GIFT_BOX = 'assets/models/gifts/box.glb';

const arrival = (name: string): string => `assets/models/arrivals/${name}.glb`;

/** Les arrivées des niveaux (champ `arrival` des villes), voir assets/source/blender/arrivals.py. */
export const ARRIVALS: Readonly<Record<string, string>> = {
  'arrival.office': arrival('office'),
  'arrival.mom': arrival('mom'),
  'arrival.airport': arrival('airport'),
  'arrival.hotel': arrival('hotel'),
  'arrival.tower': arrival('tower'),
  'arrival.jfk': arrival('jfk'),
  'arrival.bakery': arrival('bakery'),
  'arrival.cafe': arrival('cafe'),
  'arrival.metro': arrival('metro'),
  'arrival.capsule': arrival('capsule'),
  'arrival.station': arrival('station'),
  'arrival.karaoke': arrival('karaoke'),
  'arrival.tiffin': arrival('tiffin'),
  'arrival.terminus': arrival('terminus'),
  'arrival.rooftop': arrival('rooftop'),
  'arrival.beach': arrival('beach'),
  'arrival.goal': arrival('goal'),
  'arrival.parade': arrival('parade'),
  'arrival.tea': arrival('tea'),
  'arrival.felucca': arrival('felucca'),
  'arrival.wedding': arrival('wedding'),
  'arrival.honeymoon': arrival('honeymoon'),
  'arrival.antenna': arrival('antenna'),
  'arrival.bench': arrival('bench'),
};

/**
 * Photos des notifications (champ `image` de notifications.json) : un modèle de la rue, vu par un
 * ami qui le photographie. Positions en mètres dans le repère du modèle, qui regarde vers +z. Les
 * photos sont tirées d'avance dans public/assets/photos, avec tools/pictures.html.
 */
export interface PhotoEntry {
  model: string;
  /** D'où la photo est prise, et ce qu'elle vise. */
  from: [number, number, number];
  at: [number, number, number];
  /** Angle de vue vertical (degrés). */
  fov: number;
  /** Appareil penché (radians). */
  roll?: number;
  /** Prise de nuit : les lumières du modèle (nœud `beacon`) sont allumées. */
  night?: boolean;
  /** Ce qui dépasse dans le fond, et que personne ne reconnaît. */
  behind?: { model: string; at: [number, number, number]; scale: number; turn: number };
  /** Fond : couleur du haut, du bas, et hauteur de leur limite (0 = en haut de la photo). */
  wall: string;
  floor: string;
  horizon: number;
}

export const PHOTO_MANIFEST: Readonly<Record<string, PhotoEntry>> = {
  'photo.coffee': {
    model: 'assets/models/obstacles/coffee.glb',
    from: [0.42, 1.5, 1.05],
    at: [0.02, 1.2, 0],
    fov: 40,
    wall: '#ffd9a8',
    floor: '#e58f65',
    horizon: 0.66,
  },
  'photo.dog': {
    model: 'assets/models/obstacles/dog-leash.glb',
    from: [-2.75, 0.5, 1.1],
    at: [-2.05, 0.24, -0.15],
    fov: 34,
    wall: '#bfe6f5',
    floor: '#8ed08a',
    horizon: 0.58,
  },
  // Mamie débute : trop près, de travers, et le front à moitié coupé.
  'photo.granny': {
    model: 'assets/models/obstacles/granny.glb',
    from: [0.1, 1.05, 0.62],
    at: [0.27, 1.24, 0],
    fov: 40,
    roll: 0.34,
    wall: '#f7c6d9',
    floor: '#c98fb5',
    horizon: 0.86,
  },
  'photo.selfie': {
    model: 'assets/models/obstacles/tourist-selfie.glb',
    from: [0.25, 2.05, 1.25],
    at: [0.02, 1.55, 0],
    fov: 38,
    roll: -0.12,
    wall: '#a8dcd9',
    floor: '#f2c57c',
    horizon: 0.72,
  },
  'photo.boat': {
    model: 'assets/models/obstacles/puddle.glb',
    from: [0.15, 0.42, 1.0],
    at: [0.02, 0.12, -0.5],
    fov: 34,
    wall: '#cfe8f4',
    floor: '#d9cdb8',
    horizon: 0.3,
  },
  'photo.tower': {
    model: 'assets/models/paris/backdrop.glb',
    night: true,
    from: [10, 30, 0],
    at: [22, 82, -300],
    fov: 33,
    roll: 0.1,
    wall: '#24305c',
    floor: '#1a2140',
    horizon: 0.95,
  },
  'photo.bread': {
    model: 'assets/models/obstacles/baguette-man.glb',
    from: [0.1, 1.42, 1.35],
    at: [-0.02, 1.16, 0],
    fov: 42,
    roll: -0.08,
    wall: '#f4d9a6',
    floor: '#b98a5b',
    horizon: 0.8,
  },
  'photo.tram': {
    model: 'assets/models/geneva/tram.glb',
    from: [3.4, 1.9, 5.2],
    at: [0.2, 1.7, -2.5],
    fov: 40,
    roll: 0.16,
    wall: '#bfe0f2',
    floor: '#8d93a0',
    horizon: 0.72,
  },
  'photo.hotdog': {
    model: 'assets/models/obstacles/food-cart.glb',
    from: [0.7, 1.75, 2.5],
    at: [0, 1.35, 0],
    fov: 40,
    wall: '#ffd9a8',
    floor: '#c98f6b',
    horizon: 0.76,
  },
  'photo.ramen': {
    model: 'assets/models/tokyo/facade-ramen.glb',
    from: [1.0, 5.75, 3.3],
    at: [0.05, 4.0, 0.95],
    fov: 40,
    roll: -0.1,
    wall: '#7a4634',
    floor: '#5e3426',
    horizon: 0.9,
  },
  'photo.gateway': {
    model: 'assets/models/mumbai/backdrop.glb',
    from: [12, 22, 0],
    at: [15, 38, -300],
    fov: 24,
    roll: -0.05,
    wall: '#a5d8ea',
    floor: '#6fb3c4',
    horizon: 0.95,
  },
  'photo.chai': {
    model: 'assets/models/obstacles/chai-stall.glb',
    from: [0.5, 1.75, 1.7],
    at: [0.12, 1.16, -0.3],
    fov: 42,
    roll: 0.07,
    wall: '#f7b98a',
    floor: '#b86f52',
    horizon: 0.8,
  },
  'photo.sugarloaf': {
    model: 'assets/models/rio/backdrop.glb',
    from: [4, 26, 0],
    at: [2, 62, -300],
    fov: 27,
    roll: 0.05,
    wall: '#8fd0ee',
    floor: '#2fa3c4',
    horizon: 0.95,
  },
  'photo.caramel': {
    model: 'assets/models/obstacles/caramel-dog.glb',
    from: [-0.75, 0.72, 1.35],
    at: [-0.08, 0.16, -0.3],
    fov: 38,
    roll: 0.05,
    wall: '#e9e2d3',
    floor: '#d8cdb8',
    horizon: 0.2,
  },
  'photo.pyramids': {
    model: 'assets/models/cairo/backdrop.glb',
    from: [6, 34, 0],
    at: [4, 58, -300],
    fov: 27,
    roll: -0.06,
    wall: '#9fd0e8',
    floor: '#5e9fb3',
    horizon: 0.95,
  },
  'photo.cat': {
    model: 'assets/models/passages/temple-cat.glb',
    from: [0.42, 0.78, 1.05],
    at: [0, 0.4, 0],
    fov: 36,
    roll: 0.08,
    wall: '#f0c98a',
    floor: '#c98f5a',
    horizon: 0.7,
  },
  // Bien cadrée, à un détail près.
  'photo.moon': {
    model: 'assets/models/obstacles/flag-planter.glb',
    from: [0.5, 1.72, 1.75],
    at: [0.34, 1.72, 0],
    fov: 38,
    roll: 0.07,
    behind: {
      model: 'assets/models/ending/earth.glb',
      at: [2.42, 2.93, -1.6],
      scale: 0.72,
      turn: 2.9,
    },
    wall: '#0d1024',
    floor: '#a9a7bd',
    horizon: 0.86,
  },
  'photo.fuji': {
    model: 'assets/models/tokyo/backdrop.glb',
    from: [6, 30, 0],
    at: [17, 78, -300],
    fov: 22,
    roll: 0.06,
    wall: '#a9d8f5',
    floor: '#8fa3b8',
    horizon: 0.95,
  },
};

/** Tous les modèles d'obstacles et de bonus. */
export const obstacleModels = (): string[] =>
  Object.values(ASSET_MANIFEST).flatMap((entry) => (entry.type === 'model' ? [entry.url] : []));
