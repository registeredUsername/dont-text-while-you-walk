import type { Prop, StreetSet } from './street';

const cairo = (name: string): string => `assets/models/cairo/${name}.glb`;

/** Des palmiers dattiers des deux côtés, et des lanternes de cuivre entre eux. */
const avenue = (variant: 0 | 1): Prop[] => [
  { model: cairo('palm'), x: 2.08, z: 3.2, variant },
  { model: cairo('lamp'), x: 2.16, z: 9 },
  { model: cairo('palm'), x: 10.5, z: 1.6, variant: 1 - variant },
  { model: cairo('palm'), x: 10.5, z: 15.6, variant },
  { model: cairo('lights'), x: 0, z: 20.4 },
];

const taxi = { model: cairo('taxi'), length: 4.1 };
const microbus = { model: cairo('microbus'), length: 4.6 };
const car = { model: cairo('car'), length: 4.4 };
const bus = { model: cairo('bus'), length: 9.3 };

export const CAIRO: StreetSet = {
  ground: cairo('ground'),
  facades: {
    downtown: { model: cairo('facade-downtown'), width: 8.4 },
    oldHouse: { model: cairo('facade-old-house'), width: 8.4 },
    flats: { model: cairo('facade-flats'), width: 8.4 },
    ahwa: { model: cairo('facade-ahwa'), width: 6.3 },
    lanterns: { model: cairo('facade-lanterns'), width: 6.3 },
    koshary: { model: cairo('facade-koshary'), width: 6.3 },
    books: { model: cairo('facade-books'), width: 6.3 },
  },
  chunks: [
    {
      left: ['ahwa', 'oldHouse', 'lanterns'],
      right: ['koshary', 'flats', 'books'],
      props: [
        ...avenue(0),
        { model: cairo('jars'), x: 2.14, z: 6.2 },
        { model: cairo('palm'), x: 2.08, z: 14.4, variant: 1 },
      ],
    },
    {
      left: ['books', 'downtown', 'koshary'],
      right: ['lanterns', 'oldHouse', 'ahwa'],
      props: [
        ...avenue(1),
        { model: cairo('newsstand'), x: 2.2, z: 14.6 },
        { model: cairo('cats'), x: 2.14, z: 18.6 },
      ],
      crosswalk: true,
    },
    {
      left: ['lanterns', 'flats', 'ahwa'],
      right: ['books', 'downtown', 'koshary'],
      props: [
        ...avenue(0),
        { model: cairo('cats'), x: 2.14, z: 5.8 },
        { model: cairo('palm'), x: 2.08, z: 15.2, variant: 1 },
      ],
    },
  ],
  // Personne n'est garé : la file de droite sert à doubler, y compris par le trottoir.
  traffic: [
    { ...taxi, x: 5.95, heading: 1, speed: 9, start: 20, every: 150 },
    { ...microbus, x: 5.95, heading: 1, speed: 9, start: 48, every: 150 },
    { ...bus, x: 5.95, heading: 1, speed: 9, start: 84, every: 150 },
    { ...car, x: 5.95, heading: 1, speed: 9, start: 122, every: 150, variant: 1 },
    { ...microbus, x: 8.15, heading: -1, speed: 11, start: 14, every: 130 },
    { ...taxi, x: 8.15, heading: -1, speed: 11, start: 42, every: 130 },
    { ...car, x: 8.15, heading: -1, speed: 11, start: 72, every: 130, variant: 0 },
    { ...taxi, x: 8.15, heading: -1, speed: 11, start: 104, every: 130 },
  ],
  backdrop: cairo('backdrop'),
};
