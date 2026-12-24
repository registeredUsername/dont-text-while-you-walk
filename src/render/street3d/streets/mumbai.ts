import type { Prop, StreetSet } from './street';

const mumbai = (name: string): string => `assets/models/mumbai/${name}.glb`;

/** Banians et candélabres, et des fanions tendus d'un immeuble à l'autre. */
const seafront = (variant: 0 | 1): Prop[] => [
  { model: mumbai('banyan'), x: 2.08, z: 3, variant },
  { model: mumbai('lamp'), x: 2.14, z: 8.6 },
  { model: mumbai('banyan'), x: 2.08, z: 14, variant: 1 - variant },
  { model: mumbai('lamp'), x: 2.14, z: 19.4 },
  { model: mumbai('banyan'), x: 10.3, z: 6.4, variant },
  { model: mumbai('banyan'), x: 10.3, z: 16.8, variant: 1 - variant },
  { model: mumbai('bunting'), x: 0, z: 11 },
];

const taxi = { model: mumbai('taxi'), length: 3.9 };
const truck = { model: mumbai('painted-truck'), length: 6.4 };
const bus = { model: mumbai('double-decker'), length: 8.6 };

/** Un front de mer art déco, ses taxis noir et jaune, et la mer au bout. On roule à gauche. */
export const MUMBAI: StreetSet = {
  ground: mumbai('ground'),
  facades: {
    deco: { model: mumbai('facade-deco'), width: 8.4 },
    library: { model: mumbai('facade-library'), width: 8.4 },
    cinema: { model: mumbai('facade-cinema'), width: 8.4 },
    irani: { model: mumbai('facade-irani'), width: 6.3 },
    sarees: { model: mumbai('facade-sarees'), width: 6.3 },
    mobile: { model: mumbai('facade-mobile'), width: 6.3 },
    balconies: { model: mumbai('facade-balconies'), width: 6.3 },
  },
  chunks: [
    {
      left: ['irani', 'deco', 'sarees'],
      right: ['balconies', 'library', 'mobile'],
      props: [
        ...seafront(0),
        { model: mumbai('mango-cart'), x: 2.12, z: 5.4 },
        { model: mumbai('stools'), x: -2.2, z: 14.6 },
        { model: mumbai('taxi'), x: 3.75, z: 10.4, variant: 1 },
      ],
    },
    {
      left: ['mobile', 'cinema', 'balconies'],
      right: ['sarees', 'deco', 'irani'],
      props: [
        ...seafront(1),
        { model: mumbai('moped'), x: 2.16, z: 5.2, variant: 0 },
        { model: mumbai('moped'), x: 2.16, z: 11.4, variant: 1 },
        { model: mumbai('painted-truck'), x: 3.95, z: 13.6, variant: 1 },
      ],
      crosswalk: true,
    },
    {
      left: ['sarees', 'library', 'irani'],
      right: ['mobile', 'cinema', 'balconies'],
      props: [
        ...seafront(0),
        { model: mumbai('stools'), x: -2.2, z: 3.4 },
        { model: mumbai('moped'), x: 2.16, z: 16.4, variant: 1 },
        { model: mumbai('taxi'), x: 3.75, z: 3.2, variant: 1 },
      ],
    },
  ],
  traffic: [
    { ...taxi, x: 5.95, heading: -1, speed: 9, start: 14, every: 150, variant: 0 },
    { ...truck, x: 5.95, heading: -1, speed: 9, start: 40, every: 150, variant: 0 },
    { ...taxi, x: 5.95, heading: -1, speed: 9, start: 84, every: 150, variant: 0 },
    { ...bus, x: 8.15, heading: 1, speed: 7, start: 44, every: 150 },
    { ...taxi, x: 8.15, heading: 1, speed: 7, start: 22, every: 150, variant: 0 },
    { ...taxi, x: 8.15, heading: 1, speed: 7, start: 78, every: 150, variant: 0 },
    { ...truck, x: 8.15, heading: 1, speed: 7, start: 112, every: 150, variant: 0 },
  ],
  backdrop: mumbai('backdrop'),
};
