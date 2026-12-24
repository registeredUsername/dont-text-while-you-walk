import type { Prop, StreetSet } from './street';

const tokyo = (name: string): string => `assets/models/tokyo/${name}.glb`;

/**
 * Cerisiers en fleurs, et un poteau par tronçon : ses câbles vont jusqu'aux suivants, il se pose donc
 * toujours au même endroit.
 */
const lane = (variant: 0 | 1): Prop[] => [
  { model: tokyo('sakura'), x: 2.08, z: 3.2, variant },
  { model: tokyo('pole'), x: 2.3, z: 9 },
  { model: tokyo('sakura'), x: 2.08, z: 13.8, variant: 1 - variant },
  { model: tokyo('sakura'), x: 10.3, z: 5.6, variant: 1 - variant },
  { model: tokyo('sakura'), x: 10.3, z: 16.2, variant },
];

const taxi = { model: tokyo('taxi'), length: 4.4 };
const truck = { model: tokyo('kei-truck'), length: 3.4 };
const bus = { model: tokyo('bus'), length: 9.3 };

/** Des immeubles étroits couverts d'enseignes. On roule à gauche. */
export const TOKYO: StreetSet = {
  ground: tokyo('ground'),
  facades: {
    konbini: { model: tokyo('facade-konbini'), width: 8.4 },
    arcade: { model: tokyo('facade-arcade'), width: 8.4 },
    camera: { model: tokyo('facade-camera'), width: 8.4 },
    ramen: { model: tokyo('facade-ramen'), width: 6.3 },
    karaoke: { model: tokyo('facade-karaoke'), width: 6.3 },
    sushi: { model: tokyo('facade-sushi'), width: 6.3 },
    books: { model: tokyo('facade-books'), width: 6.3 },
  },
  chunks: [
    {
      left: ['ramen', 'arcade', 'books'],
      right: ['sushi', 'konbini', 'karaoke'],
      props: [
        ...lane(0),
        { model: tokyo('lamp'), x: 2.24, z: 18.4 },
        { model: tokyo('rail'), x: 2.46, z: 4.4 },
        { model: tokyo('vending'), x: -2.3, z: 16.4 },
        { model: tokyo('kei-truck'), x: 3.8, z: 12.6, variant: 1 },
      ],
    },
    {
      left: ['karaoke', 'konbini', 'sushi'],
      right: ['books', 'camera', 'ramen'],
      props: [
        ...lane(1),
        { model: tokyo('post-box'), x: 2.2, z: 5.6 },
        { model: tokyo('lamp'), x: 2.24, z: 18.4 },
        { model: tokyo('rail'), x: 2.46, z: 12.4 },
        { model: tokyo('taxi'), x: 3.75, z: 14.4, variant: 3 },
      ],
      crosswalk: true,
    },
    {
      left: ['books', 'camera', 'ramen'],
      right: ['karaoke', 'arcade', 'sushi'],
      props: [
        ...lane(0),
        { model: tokyo('lamp'), x: 2.24, z: 18.4 },
        { model: tokyo('rail'), x: 2.46, z: 3.2 },
        { model: tokyo('rail'), x: 2.46, z: 14.6 },
        { model: tokyo('vending'), x: -2.3, z: 4.4 },
      ],
    },
  ],
  traffic: [
    { ...taxi, x: 5.95, heading: -1, speed: 10, start: 16, every: 140, variant: 0 },
    { ...truck, x: 5.95, heading: -1, speed: 10, start: 48, every: 140, variant: 0 },
    { ...taxi, x: 5.95, heading: -1, speed: 10, start: 92, every: 140, variant: 2 },
    { ...bus, x: 8.15, heading: 1, speed: 8, start: 52, every: 160 },
    { ...taxi, x: 8.15, heading: 1, speed: 8, start: 24, every: 160, variant: 2 },
    { ...truck, x: 8.15, heading: 1, speed: 8, start: 96, every: 160, variant: 0 },
    { ...taxi, x: 8.15, heading: 1, speed: 8, start: 124, every: 160, variant: 0 },
  ],
  backdrop: tokyo('backdrop'),
};
