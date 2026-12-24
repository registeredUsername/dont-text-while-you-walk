import type { Prop, StreetSet } from './street';

const newYork = (name: string): string => `assets/models/newyork/${name}.glb`;

/** Lampadaires en crosse et arbres roux, en bordure d'avenue. */
const avenue = (variant: 0 | 1): Prop[] => [
  { model: newYork('street-lamp'), x: 2.2, z: 3.4 },
  { model: newYork('tree'), x: 2.08, z: 13.6, variant },
  { model: newYork('street-lamp'), x: 2.2, z: 19.4 },
  { model: newYork('tree'), x: 10.3, z: 4.5, variant: 1 - variant },
  { model: newYork('tree'), x: 10.3, z: 15, variant },
];

const taxi = { model: newYork('taxi'), length: 4.5 };
const car = { model: newYork('car'), length: 4.5 };
const bus = { model: newYork('bus'), length: 9.3 };

/** Des taxis, des taxis, et une avenue sans fin. */
export const NEW_YORK: StreetSet = {
  ground: newYork('ground'),
  facades: {
    tenement: { model: newYork('facade-tenement'), width: 8.4 },
    glass: { model: newYork('facade-glass'), width: 8.4 },
    deco: { model: newYork('facade-deco'), width: 8.4 },
    brownstone: { model: newYork('facade-brownstone'), width: 6.3 },
    loft: { model: newYork('facade-loft'), width: 6.3 },
    jazz: { model: newYork('facade-jazz'), width: 6.3 },
    corner: { model: newYork('facade-corner'), width: 6.3 },
  },
  chunks: [
    {
      left: ['brownstone', 'tenement', 'jazz'],
      right: ['loft', 'glass', 'corner'],
      props: [
        ...avenue(0),
        { model: newYork('hydrant'), x: 2.12, z: 6.2 },
        { model: newYork('trash-bags'), x: 2.2, z: 10.4 },
        { model: newYork('food-truck'), x: 3.95, z: 4.6 },
        { model: newYork('taxi'), x: 3.8, z: 14.6 },
      ],
    },
    {
      left: ['loft', 'deco', 'corner'],
      right: ['brownstone', 'tenement', 'jazz'],
      props: [
        ...avenue(1),
        { model: newYork('traffic-light'), x: 2.2, z: 7.4 },
        { model: newYork('news-boxes'), x: 2.2, z: 5 },
        { model: newYork('trash-bags'), x: 2.2, z: 17.2 },
        { model: newYork('car'), x: 3.8, z: 0.8, variant: 1 },
        { model: newYork('car'), x: 3.8, z: 14.2, variant: 2 },
      ],
      crosswalk: true,
    },
    {
      left: ['corner', 'glass', 'brownstone'],
      right: ['brownstone', 'deco', 'loft'],
      props: [
        ...avenue(0),
        { model: newYork('subway'), x: 2.08, z: 5.6 },
        { model: newYork('hydrant'), x: 2.12, z: 18.2 },
        { model: newYork('taxi'), x: 3.8, z: 2 },
        { model: newYork('car'), x: 3.8, z: 8.6, variant: 0 },
      ],
    },
  ],
  traffic: [
    { ...taxi, x: 5.95, heading: 1, speed: 9, start: 24, every: 130 },
    { ...car, x: 5.95, heading: 1, speed: 9, start: 46, every: 130, variant: 1 },
    { ...taxi, x: 5.95, heading: 1, speed: 9, start: 74, every: 130 },
    { ...bus, x: 5.95, heading: 1, speed: 9, start: 100, every: 130 },
    { ...taxi, x: 8.15, heading: -1, speed: 11, start: 12, every: 120 },
    { ...taxi, x: 8.15, heading: -1, speed: 11, start: 30, every: 120 },
    { ...car, x: 8.15, heading: -1, speed: 11, start: 62, every: 120, variant: 2 },
    { ...taxi, x: 8.15, heading: -1, speed: 11, start: 92, every: 120 },
  ],
  backdrop: newYork('backdrop'),
};
