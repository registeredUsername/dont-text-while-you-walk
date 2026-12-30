import type { Prop, StreetSet } from './street';

const moon = (name: string): string => `assets/models/moon/${name}.glb`;

/** Des lampadaires en col de cygne, des arbres sous cloche, et une guirlande d'étoiles par tronçon. */
const avenue = (variant: 0 | 1): Prop[] => [
  { model: moon('tree'), x: 2.06, z: 2.8, variant },
  { model: moon('lamp'), x: 2.18, z: 8.6 },
  { model: moon('lamp'), x: 2.18, z: 19 },
  { model: moon('tree'), x: 10.4, z: 5.2, variant: 1 - variant },
  { model: moon('tree'), x: 10.4, z: 16.4, variant },
  { model: moon('lights'), x: 0, z: 20.6 },
];

const taxi = { model: moon('taxi'), length: 3.9 };
const buggy = { model: moon('buggy'), length: 3.3 };
const iceTruck = { model: moon('ice-truck'), length: 5.4 };

export const MOON: StreetSet = {
  ground: moon('ground'),
  facades: {
    hotel: { model: moon('facade-hotel'), width: 8.4 },
    greenhouse: { model: moon('facade-greenhouse'), width: 8.4 },
    observatory: { model: moon('facade-observatory'), width: 8.4 },
    lander: { model: moon('facade-lander'), width: 8.4 },
    bar: { model: moon('facade-bar'), width: 6.3 },
    rocks: { model: moon('facade-rocks'), width: 6.3 },
    garage: { model: moon('facade-garage'), width: 6.3 },
    rocket: { model: moon('facade-rocket'), width: 6.3 },
  },
  chunks: [
    {
      left: ['bar', 'hotel', 'rocket'],
      right: ['garage', 'greenhouse', 'rocks'],
      props: [
        ...avenue(0),
        { model: moon('oxygen'), x: 2.2, z: 11.6 },
        { model: moon('dish'), x: 2.1, z: 16 },
      ],
    },
    {
      left: ['rocks', 'lander', 'garage'],
      right: ['rocket', 'observatory', 'bar'],
      props: [...avenue(1), { model: moon('dish'), x: 2.1, z: 14.2 }],
      crosswalk: true,
    },
    {
      left: ['garage', 'greenhouse', 'bar'],
      right: ['rocks', 'hotel', 'rocket'],
      props: [
        ...avenue(0),
        { model: moon('oxygen'), x: 2.2, z: 13 },
        { model: moon('tree'), x: 2.06, z: 16.6, variant: 1 },
      ],
    },
  ],
  // On roule doucement : au premier dos-d'âne, on décolle.
  traffic: [
    { ...buggy, x: 5.95, heading: 1, speed: 6, start: 24, every: 150, variant: 0 },
    { ...iceTruck, x: 5.95, heading: 1, speed: 6, start: 70, every: 150 },
    { ...taxi, x: 5.95, heading: 1, speed: 6, start: 116, every: 150 },
    { ...taxi, x: 8.15, heading: -1, speed: 7, start: 18, every: 140 },
    { ...buggy, x: 8.15, heading: -1, speed: 7, start: 62, every: 140, variant: 1 },
    { ...iceTruck, x: 8.15, heading: -1, speed: 7, start: 104, every: 140 },
  ],
  backdrop: moon('backdrop'),
};
