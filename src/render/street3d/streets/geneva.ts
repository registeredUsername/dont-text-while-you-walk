import type { Prop, StreetSet } from './street';

const geneva = (name: string): string => `assets/models/geneva/${name}.glb`;

/** Platanes et candélabres en alternance, entre le trottoir et la chaussée. */
const kerb = (firstVariant: 0 | 1): Prop[] => [
  { model: geneva('tree'), x: 2.08, z: 3, variant: firstVariant },
  { model: geneva('street-lamp'), x: 2.08, z: 8.2 },
  { model: geneva('tree'), x: 2.08, z: 13.5, variant: 1 - firstVariant },
  { model: geneva('street-lamp'), x: 2.08, z: 18.7 },
  { model: geneva('tree'), x: 10.1, z: 6, variant: firstVariant },
  { model: geneva('tree'), x: 10.1, z: 16.5, variant: firstVariant },
];

const tram = { model: geneva('tram'), length: 14.6 };

/** Des façades pastel, des platanes, et le tram. */
export const GENEVA: StreetSet = {
  ground: geneva('ground'),
  facades: {
    pink: { model: geneva('facade-pink'), width: 8.4 },
    cream: { model: geneva('facade-cream'), width: 8.4 },
    green: { model: geneva('facade-green'), width: 8.4 },
    yellow: { model: geneva('facade-yellow'), width: 6.3 },
    blue: { model: geneva('facade-blue'), width: 6.3 },
    salmon: { model: geneva('facade-salmon'), width: 6.3 },
  },
  chunks: [
    {
      left: ['yellow', 'pink', 'blue'],
      right: ['green', 'salmon', 'blue'],
      props: kerb(0),
    },
    {
      left: ['cream', 'salmon', 'yellow'],
      right: ['yellow', 'pink', 'salmon'],
      props: kerb(1),
      crosswalk: true,
    },
    {
      left: ['blue', 'green', 'salmon'],
      right: ['cream', 'yellow', 'blue'],
      props: kerb(0),
    },
  ],
  traffic: [
    { ...tram, x: 4.35, heading: 1, speed: 8, start: 80, every: 190 },
    { ...tram, x: 7.75, heading: -1, speed: 10, start: 26, every: 260 },
  ],
  backdrop: geneva('backdrop'),
};
