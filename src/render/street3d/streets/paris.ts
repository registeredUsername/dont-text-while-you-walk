import type { Prop, StreetSet } from './street';

const paris = (name: string): string => `assets/models/paris/${name}.glb`;

/** Platanes et candélabres, et sur l'autre trottoir la même chose en décalé. */
const boulevard = (variant: 0 | 1): Prop[] => [
  { model: paris('tree'), x: 2.08, z: 2.6, variant },
  { model: paris('street-lamp'), x: 2.12, z: 9.6 },
  { model: paris('tree'), x: 2.08, z: 14.6, variant: 1 - variant },
  { model: paris('tree'), x: 10.3, z: 5.4, variant },
  { model: paris('street-lamp'), x: 10.1, z: 11 },
  { model: paris('tree'), x: 10.3, z: 16.4, variant: 1 - variant },
];

const parisBus = { model: paris('bus'), length: 9.3 };
const roundCar = { model: paris('round-car'), length: 3.8 };
const parisCar = { model: paris('car'), length: 4.5 };

/** Des commerces de poche et des terrasses, sous les platanes. */
export const PARIS: StreetSet = {
  ground: paris('ground'),
  facades: {
    boulangerie: { model: paris('facade-boulangerie'), width: 8.4 },
    cafe: { model: paris('facade-cafe'), width: 8.4 },
    fromager: { model: paris('facade-fromager'), width: 6.3 },
    fleuriste: { model: paris('facade-fleuriste'), width: 6.3 },
    pharmacie: { model: paris('facade-pharmacie'), width: 6.3 },
    tabac: { model: paris('facade-tabac'), width: 6.3 },
  },
  chunks: [
    {
      left: ['fromager', 'boulangerie', 'tabac'],
      right: ['fleuriste', 'cafe', 'pharmacie'],
      props: [
        ...boulevard(0),
        { model: paris('morris'), x: 2.08, z: 5.4 },
        { model: paris('bench'), x: 2.1, z: 17 },
        { model: paris('round-car'), x: 3.75, z: 2.4, variant: 0 },
        { model: paris('car'), x: 3.8, z: 13.6, variant: 0 },
      ],
    },
    {
      left: ['fleuriste', 'cafe', 'pharmacie'],
      right: ['tabac', 'fromager', 'boulangerie'],
      props: [
        ...boulevard(1),
        { model: paris('fountain'), x: 2.12, z: 6.2 },
        { model: paris('kiosk'), x: 2.1, z: 17 },
        { model: paris('round-car'), x: 3.75, z: 3.6, variant: 1 },
        { model: paris('car'), x: 3.8, z: 14.4, variant: 1 },
      ],
      crosswalk: true,
    },
    {
      left: ['tabac', 'pharmacie', 'boulangerie'],
      right: ['cafe', 'tabac', 'fleuriste'],
      props: [
        ...boulevard(0),
        { model: paris('bench'), x: 2.1, z: 5.2 },
        { model: paris('morris'), x: 2.08, z: 18 },
        { model: paris('terrace'), x: -2.25, z: 8 },
        { model: paris('round-car'), x: 3.75, z: 9.4, variant: 2 },
      ],
    },
  ],
  traffic: [
    { ...parisBus, x: 5.95, heading: 1, speed: 8, start: 60, every: 170 },
    { ...roundCar, x: 5.95, heading: 1, speed: 8, start: 24, every: 170, variant: 0 },
    { ...parisCar, x: 5.95, heading: 1, speed: 8, start: 110, every: 170, variant: 1 },
    { ...roundCar, x: 8.15, heading: -1, speed: 10, start: 18, every: 140, variant: 1 },
    { ...parisCar, x: 8.15, heading: -1, speed: 10, start: 52, every: 140, variant: 0 },
    { ...roundCar, x: 8.15, heading: -1, speed: 10, start: 96, every: 140, variant: 2 },
  ],
  backdrop: paris('backdrop'),
};
