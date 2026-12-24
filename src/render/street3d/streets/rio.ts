import type { Prop, StreetSet } from './street';

const rio = (name: string): string => `assets/models/rio/${name}.glb`;

/** Des cocotiers des deux côtés de l'avenue. */
const promenade = (variant: 0 | 1): Prop[] => [
  { model: rio('palm'), x: 2.08, z: 3.4, variant },
  { model: rio('lamp'), x: 2.16, z: 8.8 },
  { model: rio('palm'), x: 2.08, z: 14.2, variant: 1 - variant },
  { model: rio('palm'), x: 10.5, z: 1.8, variant: 1 - variant },
  { model: rio('palm'), x: 10.5, z: 8.6, variant },
  { model: rio('palm'), x: 10.5, z: 15.4, variant: 1 - variant },
];

const taxi = { model: rio('taxi'), length: 4.1 };
const van = { model: rio('surf-van'), length: 4.2 };
const bus = { model: rio('bus'), length: 9.3 };

/** Des immeubles à gauche. À droite, à la place des façades : la plage, puis la mer. */
export const RIO: StreetSet = {
  ground: rio('ground'),
  facades: {
    tower: { model: rio('facade-tower'), width: 8.4 },
    samba: { model: rio('facade-samba'), width: 8.4 },
    hotel: { model: rio('facade-hotel'), width: 8.4 },
    sucos: { model: rio('facade-sucos'), width: 6.3 },
    boteco: { model: rio('facade-boteco'), width: 6.3 },
    surf: { model: rio('facade-surf'), width: 6.3 },
    padaria: { model: rio('facade-padaria'), width: 6.3 },
    parasols: { model: rio('beach-parasols'), width: 10.5 },
    volley: { model: rio('beach-volley'), width: 10.5 },
    posto: { model: rio('beach-posto'), width: 10.5 },
  },
  chunks: [
    {
      left: ['boteco', 'tower', 'sucos'],
      right: ['parasols', 'volley'],
      props: [
        ...promenade(0),
        { model: rio('coconuts'), x: 2.14, z: 5.6 },
        { model: rio('surf-van'), x: 3.75, z: 11, variant: 0 },
      ],
    },
    {
      left: ['surf', 'samba', 'padaria'],
      right: ['posto', 'parasols'],
      props: [
        ...promenade(1),
        { model: rio('bike-rack'), x: 2.1, z: 16.6 },
        { model: rio('taxi'), x: 3.75, z: 14.2 },
      ],
      crosswalk: true,
    },
    {
      left: ['sucos', 'hotel', 'boteco'],
      right: ['volley', 'parasols'],
      props: [
        ...promenade(0),
        { model: rio('coconuts'), x: 2.14, z: 17.4 },
        { model: rio('surf-van'), x: 3.75, z: 3.6, variant: 1 },
      ],
    },
  ],
  traffic: [
    { ...taxi, x: 5.95, heading: 1, speed: 9, start: 22, every: 150 },
    { ...bus, x: 5.95, heading: 1, speed: 9, start: 62, every: 150 },
    { ...van, x: 5.95, heading: 1, speed: 9, start: 104, every: 150, variant: 1 },
    { ...taxi, x: 8.15, heading: -1, speed: 11, start: 16, every: 130 },
    { ...van, x: 8.15, heading: -1, speed: 11, start: 54, every: 130, variant: 0 },
    { ...taxi, x: 8.15, heading: -1, speed: 11, start: 96, every: 130 },
  ],
  backdrop: rio('backdrop'),
};
