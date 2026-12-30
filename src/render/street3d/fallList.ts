import type { Fall } from './falls';

const GROCERIES = [0xe8b25a, 0x5fae57, 0xe2483d, 0xf58634];
const HOLI = [0xe83e8c, 0x1fa39a, 0xf2c024, 0x7b4fb0, 0xf2662e, 0x3fa66b];
const CARNIVAL = [0xe83e8c, 0xf2c024, 0x1fa39a, 0x7b4fb0, 0xf2662e, 0x3bb3e0];
const PETALS = [0xf39bb0, 0xfbf8f1, 0xf9d3dc, 0xe83e8c];
const LITTER = [0xfbf8f1, 0xd9a066, 0xffc93c, 0xbfd8e8];
const MOONDUST = [0xc9c8d6, 0xa9a7be, 0xe9e8f1];

/** La chute de chaque obstacle, par clé d'asset. */
export const FALLS: Readonly<Record<string, Fall>> = {
  'obstacle.pedestrian': { all: 'thrown', debris: { colors: [0xffe08a], count: 6, size: 0.05 } },
  'obstacle.granny': {
    all: 'thrown',
    power: 1.8,
    parts: { walker: 'tossed' },
    debris: { colors: GROCERIES, count: 12, size: 0.075 },
  },
  'obstacle.jackhammer': {
    all: 'thrown',
    parts: { drill: 'tossed', cone: 'tossed', rubble: 'gone', puff: 'gone' },
    debris: { colors: [0x9a8f80, 0xc9bda9, 0x7d7366], count: 34, size: 0.08 },
  },
  'obstacle.menu-board': {
    all: 'flipped',
    debris: { colors: [0xfbf8f1, 0xffc93c, 0xe2483d], count: 16, size: 0.05 },
  },
  'obstacle.trash-bin': {
    all: 'tossed',
    parts: { trash: 'gone' },
    debris: { colors: LITTER, count: 20, size: 0.08 },
  },
  'obstacle.double-stroller': { all: 'spun' },
  'obstacle.glass-pane': {
    all: 'dropped',
    parts: { glass: 'gone', shine: 'gone', worker_l: 'hopped', worker_r: 'hopped' },
    debris: { colors: [0x9fe0f7, 0xd6f3fc, 0x7cc9ea], count: 48, size: 0.075 },
  },
  'obstacle.scaffolding': {
    all: 'shaken',
    parts: { bucket: 'tossed' },
    debris: { colors: [0xf39bb0, 0xc98f55], count: 22, size: 0.07 },
  },
  'obstacle.dog-leash': {
    all: 'hopped',
    parts: { leash: 'gone', dog: 'bolted' },
    debris: { colors: [0xe2483d], count: 14, size: 0.05 },
  },
  'obstacle.puddle': {
    all: 'still',
    parts: { boat: 'tossed' },
    debris: { colors: [0x6ec1ee, 0x3e97cf, 0xfbf8f1], count: 36, size: 0.06 },
  },
  'obstacle.tourist-selfie': {
    all: 'thrown',
    parts: { stick: 'tossed' },
    debris: { colors: [0xffc93c, 0xfbf8f1], count: 8, size: 0.05 },
  },
  'obstacle.steam-vent': {
    all: 'tossed',
    parts: { puff: 'gone' },
    debris: { colors: [0xfffbf2, 0xede6da], count: 44, size: 0.11 },
  },
  'obstacle.food-cart': {
    all: 'spun',
    parts: { umbrella: 'tossed' },
    debris: { colors: [0xe8a95b, 0xb9452f, 0xffc93c], count: 26, size: 0.075 },
  },
  'obstacle.low-barrier': { all: 'flipped' },
  'obstacle.kick-rider': {
    all: 'thrown',
    power: 1.5,
    parts: { kick: 'spun' },
    debris: { colors: [0x2b2f3a, 0xffe08a], count: 8, size: 0.05 },
  },
  'obstacle.waiter': {
    all: 'thrown',
    parts: { tray: 'tossed' },
    debris: { colors: [0xe2483d, 0xffc93c, 0xfbf8f1, 0x3fa66b], count: 26, size: 0.06 },
  },
  'obstacle.baguette-man': {
    all: 'thrown',
    parts: { bread: 'tossed' },
    debris: { colors: [0xe7b062, 0xc98a3e, 0xf7e6c4], count: 34, size: 0.075 },
  },
  'obstacle.terrace': {
    all: 'spun',
    parts: { umbrella: 'tossed' },
    debris: { colors: [0x3fa66b, 0xe2483d, 0xfbf8f1, 0x5a3422], count: 30, size: 0.07 },
  },
  'obstacle.dog-mess': {
    all: 'still',
    parts: { puff: 'gone' },
    debris: { colors: [0x7a4a2a, 0x5e3a22, 0x985d35], count: 30, size: 0.07 },
  },
  'obstacle.pigeons': {
    all: 'still',
    parts: { birds: 'gone' },
    debris: { colors: [0x8c97ab, 0x77839a, 0xfbf8f1, 0xa3adbe], count: 60, size: 0.06 },
  },
  'obstacle.protester': {
    all: 'thrown',
    parts: { sign: 'tossed' },
    debris: { colors: [0xffc93c, 0xfbf8f1], count: 8, size: 0.05 },
  },
  'obstacle.flare': {
    all: 'thrown',
    parts: { flame: 'gone', puff: 'gone' },
    debris: { colors: [0xf08a7e, 0xe96c63, 0xf5a79c], count: 44, size: 0.11 },
  },
  'obstacle.protest-banner': {
    all: 'hopped',
    parts: { banner: 'dropped' },
    debris: { colors: [0xfbf8f1, 0xe2483d], count: 16, size: 0.06 },
  },
  'obstacle.pallets': {
    all: 'flipped',
    parts: { cones: 'tossed' },
    debris: { colors: [0xc98f55, 0x9e7044], count: 26, size: 0.09 },
  },
  'obstacle.escalade-guard': {
    all: 'thrown',
    parts: { flame: 'gone' },
    debris: { colors: [0xf58634, 0xffe08a], count: 14, size: 0.06 },
  },
  'obstacle.escalade-drummer': {
    all: 'thrown',
    power: 1.4,
    debris: { colors: [0xe2483d, 0xe4b23a], count: 10, size: 0.07 },
  },
  'obstacle.marmite': {
    all: 'tossed',
    parts: { greens: 'gone' },
    debris: {
      colors: [0x6b3f28, 0x905535, 0xf58634, 0x3fa66b, 0xe2483d, 0x9a5fb5],
      count: 46,
      size: 0.085,
    },
  },
  'obstacle.soup': {
    all: 'shaken',
    parts: { puff: 'gone' },
    debris: { colors: [0xf0a23c, 0xf58634, 0x3fa66b], count: 44, size: 0.07 },
  },
  'obstacle.runner': { all: 'thrown', debris: { colors: [0x6ec1ee], count: 8, size: 0.04 } },
  'obstacle.marathon-banner': {
    all: 'shaken',
    parts: { banner: 'dropped' },
    debris: { colors: [0xffc93c, 0xe2483d], count: 12, size: 0.06 },
  },
  'obstacle.water-cups': {
    all: 'flipped',
    parts: { cups: 'gone' },
    debris: { colors: [0xfbf8f1, 0x6ec1ee, 0xffe3e0], count: 48, size: 0.075 },
  },
  'obstacle.commuter': {
    all: 'thrown',
    debris: { colors: [0x2b2f3a, 0x6ec1ee], count: 8, size: 0.05 },
  },
  'obstacle.vending-machine': {
    all: 'toppled',
    parts: { cat: 'bolted' },
    debris: { colors: [0xe2483d, 0xf2b632, 0x3fa66b, 0x3b78c4, 0x7a4a2a], count: 34, size: 0.085 },
  },
  'obstacle.frog-barrier': { all: 'flipped' },
  'obstacle.noren': {
    all: 'shaken',
    parts: { cloth: 'dropped' },
    debris: { colors: [0xf7d774, 0xfbf8f1, 0xc23b2e], count: 26, size: 0.06 },
  },
  'obstacle.ramen-queue': {
    all: 'thrown',
    parts: { sign: 'tossed' },
    debris: { colors: [0xf7d774, 0xe9a23b, 0xfbf8f1], count: 24, size: 0.06 },
  },
  'obstacle.delivery-robot': {
    all: 'tossed',
    debris: { colors: [0xfbf8f1, 0xf58b5b, 0x2c4a3a, 0x3bb3e0], count: 26, size: 0.075 },
  },
  'obstacle.mamachari': {
    all: 'thrown',
    power: 1.4,
    parts: { bike: 'spun' },
    debris: { colors: GROCERIES, count: 16, size: 0.075 },
  },
  'obstacle.mikoshi': {
    all: 'hopped',
    parts: { shrine: 'tossed' },
    debris: { colors: [0xf0b92e, 0xc23b2e, 0xfbf8f1], count: 40, size: 0.07 },
  },
  'obstacle.taiko': {
    all: 'thrown',
    parts: { drum: 'spun' },
    debris: { colors: [0xc23b2e, 0xf7e6c4], count: 12, size: 0.06 },
  },
  'obstacle.lantern-string': {
    all: 'shaken',
    parts: { lanterns: 'dropped' },
    debris: { colors: [0xe8442e, 0xfbf8f1, 0xf2b632], count: 24, size: 0.07 },
  },
  'obstacle.goldfish-pool': {
    all: 'still',
    parts: { fish: 'tossed' },
    debris: { colors: [0x7fd3ec, 0x3bb3e0, 0xf0582e], count: 44, size: 0.06 },
  },
  'obstacle.festival-goer': {
    all: 'thrown',
    parts: { fan: 'tossed' },
    debris: { colors: [0xf6aec4, 0xf9c3d3], count: 18, size: 0.05 },
  },
  'obstacle.dabbawala': {
    all: 'thrown',
    parts: { tray: 'tossed' },
    debris: { colors: [0xc9d3dc, 0xe9b33a, 0xfbf8f1, 0x6f9e3a, 0xe58a2a], count: 36, size: 0.075 },
  },
  'obstacle.chai-stall': {
    all: 'spun',
    parts: { awning: 'tossed', seller: 'hopped', puff: 'gone' },
    debris: { colors: [0xc47a3a, 0xb5713a, 0xe7b062, 0xfbf8f1], count: 34, size: 0.065 },
  },
  'obstacle.cricketer': {
    all: 'thrown',
    parts: { bat: 'tossed' },
    debris: { colors: [0xc5221f, 0xe3b676], count: 8, size: 0.06 },
  },
  'obstacle.wicket': {
    all: 'flipped',
    parts: { sticks: 'tossed' },
    debris: { colors: [0xe3b676, 0xc5221f], count: 14, size: 0.06 },
  },
  'obstacle.flood': {
    all: 'still',
    parts: { toys: 'tossed' },
    debris: { colors: [0x7fa9b5, 0xbfe0e8, 0x5e94ab], count: 56, size: 0.065 },
  },
  'obstacle.garland-seller': {
    all: 'spun',
    parts: { flowers: 'gone', seller: 'hopped' },
    debris: { colors: [0xf59a1c, 0xffc93c, 0xe83e8c, 0xfbf8f1], count: 64, size: 0.07 },
  },
  'obstacle.umbrella-man': {
    all: 'thrown',
    parts: { umbrella: 'tossed' },
    debris: { colors: [0xbfe0e8, 0x343b4c], count: 14, size: 0.05 },
  },
  'obstacle.tarp': {
    all: 'shaken',
    parts: { sheet: 'dropped', glass: 'gone' },
    debris: { colors: [0xbfe0e8, 0x7fa9b5, 0xe3f6fb], count: 60, size: 0.07 },
  },
  'obstacle.color-thrower': {
    all: 'thrown',
    parts: { puff: 'gone' },
    debris: { colors: HOLI, count: 48, size: 0.09 },
  },
  'obstacle.color-tubs': {
    all: 'flipped',
    parts: { heaps: 'gone' },
    debris: { colors: HOLI, count: 70, size: 0.095 },
  },
  'obstacle.holi-garland': {
    all: 'shaken',
    parts: { flowers: 'dropped' },
    debris: { colors: [0xf59a1c, 0xffc93c, 0xe83e8c], count: 34, size: 0.065 },
  },
  'obstacle.dhol-player': {
    all: 'thrown',
    power: 1.3,
    parts: { drum: 'tossed' },
    debris: { colors: HOLI, count: 20, size: 0.07 },
  },
  'obstacle.football': {
    all: 'tossed',
    debris: { colors: [0xfbf8f1, 0x2b2f3a], count: 6, size: 0.04 },
  },
  'obstacle.beach-vendor': {
    all: 'thrown',
    parts: { kit: 'tossed' },
    debris: { colors: [0xb5713a, 0xf7e6c4, 0x3fa66b, 0xe2483d], count: 36, size: 0.07 },
  },
  'obstacle.longboard': {
    all: 'hopped',
    parts: { board: 'dropped', towel: 'gone' },
    debris: { colors: [0xf2c024, 0x3bb3e0, 0xfbf8f1], count: 14, size: 0.06 },
  },
  'obstacle.coco-cart': {
    all: 'spun',
    parts: { nuts: 'gone', seller: 'hopped', parasol: 'tossed' },
    debris: { colors: [0x7fb347, 0x93c25a, 0xfbf8f1], count: 34, size: 0.11 },
  },
  'obstacle.skater': {
    all: 'thrown',
    power: 1.6,
    parts: { board: 'spun' },
    debris: { colors: [0xf2c024], count: 6, size: 0.05 },
  },
  'obstacle.sandcastle': {
    all: 'still',
    parts: { body: 'gone', flags: 'tossed' },
    debris: { colors: [0xf6e1ae, 0xe2cf9d, 0xddc28c], count: 80, size: 0.085 },
  },
  'obstacle.caramel-dog': {
    all: 'bolted',
    parts: { puff: 'gone' },
    debris: { colors: [0xd9984f, 0xfbf8f1], count: 10, size: 0.05 },
  },
  'obstacle.jogger': {
    all: 'thrown',
    debris: { colors: [0x6ec1ee, 0xfbf8f1], count: 8, size: 0.04 },
  },
  'obstacle.samba-dancer': {
    all: 'thrown',
    parts: { plumes: 'tossed' },
    debris: { colors: CARNIVAL, count: 40, size: 0.07 },
  },
  'obstacle.surdo-player': {
    all: 'thrown',
    power: 1.3,
    parts: { drum: 'spun' },
    debris: { colors: CARNIVAL, count: 18, size: 0.07 },
  },
  'obstacle.parade-float': {
    all: 'spun',
    parts: { bird: 'tossed' },
    debris: { colors: CARNIVAL, count: 60, size: 0.08 },
  },
  'obstacle.carnival-banner': {
    all: 'hopped',
    parts: { banner: 'dropped' },
    debris: { colors: [0x3fa66b, 0xe4b23a, 0xfbf8f1], count: 18, size: 0.06 },
  },
  'obstacle.confetti-heap': {
    all: 'still',
    parts: { bits: 'gone' },
    debris: { colors: CARNIVAL, count: 90, size: 0.06 },
  },
  'obstacle.tuktuk': {
    all: 'spun',
    debris: { colors: [0xf2b632, 0xe83e8c, 0x2b2f3a], count: 26, size: 0.07 },
  },
  'obstacle.fridge-scooter': {
    all: 'spun',
    parts: { fridge: 'tossed', rider: 'thrown' },
    debris: { colors: [0xdcebf0, 0x7fd3ec, ...GROCERIES], count: 40, size: 0.075 },
  },
  'obstacle.wedding-car': {
    all: 'spun',
    parts: { cans: 'gone' },
    debris: { colors: PETALS, count: 60, size: 0.07 },
  },
  'obstacle.bread-rider': {
    all: 'thrown',
    parts: { bike: 'spun', tray: 'tossed' },
    debris: { colors: [0xd9a564, 0xe8c27a, 0xc98a3e], count: 60, size: 0.1 },
  },
  'obstacle.tawla': {
    all: 'flipped',
    parts: { player_l: 'hopped', player_r: 'hopped', tea: 'gone' },
    debris: { colors: [0xfbf8f1, 0x2b2f3a, 0x9e3f1f, 0xe0b676], count: 40, size: 0.055 },
  },
  'obstacle.orange-crates': {
    all: 'flipped',
    parts: { fruit: 'gone' },
    debris: { colors: [0xf58634, 0xf79a45, 0xf2a21e], count: 44, size: 0.12 },
  },
  'obstacle.carpet-line': {
    all: 'shaken',
    parts: { rugs: 'dropped' },
    debris: { colors: [0xe9d9b6, 0xd9c29a, 0xf7f0de], count: 44, size: 0.08 },
  },
  'obstacle.juice-seller': {
    all: 'thrown',
    parts: { jug: 'tossed' },
    debris: { colors: [0x7a3a20, 0x9e4f28, 0xbfe3ea], count: 40, size: 0.065 },
  },
  'obstacle.tea-waiter': {
    all: 'thrown',
    parts: { tray: 'tossed' },
    debris: { colors: [0xb5432a, 0x5b2a1e, 0x7fa84f, 0xfbf8f1], count: 26, size: 0.055 },
  },
  'obstacle.street-kerb': {
    all: 'shaken',
    parts: { flower: 'tossed' },
    debris: { colors: [0xfbf8f1, 0x2b2f3a, 0xd9c9a8], count: 16, size: 0.07 },
  },
  'obstacle.zaffa-drummer': {
    all: 'thrown',
    power: 1.3,
    parts: { drum: 'spun' },
    debris: { colors: PETALS, count: 14, size: 0.06 },
  },
  'obstacle.horn-player': {
    all: 'thrown',
    parts: { horn: 'spun' },
    debris: { colors: [0xf2c94c, 0xfbf8f1], count: 14, size: 0.06 },
  },
  'obstacle.lights-garland': {
    all: 'shaken',
    parts: { lights: 'dropped' },
    debris: { colors: [0xffe08a, 0xf39bb0, 0x9ce8d4, 0xd9a53a], count: 36, size: 0.065 },
  },
  'obstacle.gift-pile': {
    all: 'tossed',
    parts: { bows: 'gone' },
    debris: { colors: [0xe83e8c, 0x2fa6a0, 0xf2b632, 0x7b4fb0, 0xfbf8f1], count: 40, size: 0.09 },
  },
  'obstacle.crater': { all: 'still', debris: { colors: MOONDUST, count: 48, size: 0.09 } },
  'obstacle.crevasse': { all: 'still', debris: { colors: MOONDUST, count: 48, size: 0.09 } },
  'obstacle.moonwalker': { all: 'thrown', debris: { colors: MOONDUST, count: 18, size: 0.06 } },
  'obstacle.flag-planter': {
    all: 'thrown',
    parts: { flag: 'tossed' },
    debris: { colors: MOONDUST, count: 18, size: 0.06 },
  },
  'obstacle.rover': {
    all: 'spun',
    parts: { arm: 'tossed' },
    debris: { colors: [0x2e5aa8, 0xe9b44c, 0xe9e8f1], count: 22, size: 0.07 },
  },
  'obstacle.air-hose': {
    all: 'hopped',
    parts: { hose: 'gone' },
    debris: { colors: [0xf0705a, 0xfbf8f1], count: 26, size: 0.07 },
  },
  'obstacle.moon-rocks': {
    all: 'flipped',
    parts: { tags: 'tossed' },
    debris: { colors: [0xcfcbe0, 0xa9a6be, 0xe3d7c2, 0xb9c6dc], count: 34, size: 0.12 },
  },
  'obstacle.air-seller': {
    all: 'spun',
    parts: { jars: 'gone', seller: 'thrown' },
    debris: { colors: [0xbde9f5, 0xdff6fb, 0xf0705a, 0x59c9b0], count: 40, size: 0.08 },
  },
  'obstacle.satellite': {
    all: 'shaken',
    parts: { panels: 'tossed' },
    debris: { colors: [0x2e5aa8, 0xc9d9f2, 0xe9b44c], count: 36, size: 0.08 },
  },
  'obstacle.space-laundry': {
    all: 'shaken',
    parts: { washing: 'dropped' },
    debris: { colors: [0xf4f3f8, 0xf58634, 0x59c9b0], count: 18, size: 0.08 },
  },
  'obstacle.martian': {
    all: 'thrown',
    power: 1.4,
    debris: { colors: [0x8fd16a, 0xffc93c, 0xfbf8f1], count: 16, size: 0.06 },
  },
  'obstacle.meteor': {
    all: 'tossed',
    parts: { flame: 'gone' },
    debris: { colors: [0xffb03a, 0xf0705a, 0x4a3f52], count: 40, size: 0.09 },
  },
  'obstacle.honeymoon-buggy': {
    all: 'spun',
    parts: { extras: 'gone' },
    debris: { colors: PETALS, count: 60, size: 0.07 },
  },
  'obstacle.space-granny': {
    all: 'thrown',
    power: 1.8,
    parts: { walker: 'tossed' },
    debris: { colors: GROCERIES, count: 12, size: 0.075 },
  },
  'obstacle.space-selfie': {
    all: 'thrown',
    parts: { stick: 'tossed' },
    debris: { colors: [0xffc93c, 0xfbf8f1], count: 8, size: 0.05 },
  },
  'obstacle.space-baguette': {
    all: 'thrown',
    parts: { bread: 'tossed' },
    debris: { colors: [0xd98f3e, 0xedb45f, 0xfbf8f1], count: 22, size: 0.06 },
  },
  'obstacle.space-yukata': {
    all: 'thrown',
    parts: { fan: 'tossed' },
    debris: { colors: PETALS, count: 14, size: 0.05 },
  },
  'obstacle.space-dabbawala': {
    all: 'thrown',
    parts: { tray: 'tossed' },
    debris: { colors: [0xc9d3dc, 0xe2483d, 0xffc93c, 0x2fa6a0], count: 30, size: 0.09 },
  },
  'obstacle.space-samba': {
    all: 'thrown',
    parts: { plumes: 'tossed' },
    debris: { colors: CARNIVAL, count: 34, size: 0.06 },
  },
  'obstacle.space-drummer': {
    all: 'thrown',
    power: 1.3,
    parts: { drum: 'spun' },
    debris: { colors: PETALS, count: 14, size: 0.06 },
  },
  'obstacle.space-pigeons': {
    all: 'still',
    parts: { birds: 'gone', bubble: 'gone' },
    debris: { colors: [0x8c97ab, 0x77839a, 0xfbf8f1, 0xbfe7f7], count: 60, size: 0.06 },
  },
  'obstacle.space-banner': {
    all: 'hopped',
    parts: { banner: 'dropped' },
    debris: { colors: [0x2b3a7a, 0xffe9a8, 0xfbf8f1], count: 22, size: 0.07 },
  },
};
