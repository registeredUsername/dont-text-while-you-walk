import type { CityDef } from '@/content/schemas';
import { CAIRO } from './streets/cairo';
import { GENEVA } from './streets/geneva';
import { MOON } from './streets/moon';
import { MUMBAI } from './streets/mumbai';
import { NEW_YORK } from './streets/new-york';
import { PARIS } from './streets/paris';
import { RIO } from './streets/rio';
import type { StreetSet } from './streets/street';
import { TOKYO } from './streets/tokyo';

/**
 * Composition du décor, ville par ville. La rue est faite de tronçons de 21 m qui reviennent en
 * boucle. Une ville sans décor à elle reçoit des blocs gris à ses couleurs. Les mondes des passages
 * secrets se composent de la même façon.
 *
 * Positions en mètres : `x` depuis le milieu du trottoir, `z` depuis le début du tronçon.
 */
export const CHUNK_LENGTH = 21;

/** Où se posent les façades : à gauche au bord du trottoir, à droite de l'autre côté de la rue. */
export const FACADE_X = { left: -2.7, right: 11.6 } as const;

/** Le sol de Genève, prêté aux villes sans décor. */
export const PLAIN_GROUND = 'assets/models/geneva/ground.glb';

/** Un monde secret : tout son décor tient dans deux tronçons, qui alternent. */
const world = (name: string): StreetSet => ({
  ground: `assets/models/worlds/${name}.glb`,
  facades: {},
  chunks: [
    { left: [], right: [], props: [] },
    { left: [], right: [], props: [], crosswalk: true },
  ],
  traffic: [],
  backdrop: `assets/models/worlds/${name}-horizon.glb`,
});

/** Ce qu'il faut savoir d'un endroit pour en dresser le décor. */
export type Place = Pick<CityDef, 'id'> & {
  colors: Pick<CityDef['colors'], 'sidewalk' | 'road' | 'laneLine' | 'skyline'>;
};

/** Les couleurs du sol des mondes secrets. Leur lumière est dans ambiences.ts. */
export const WORLDS: Readonly<Record<string, Place>> = {
  rade: {
    id: 'rade',
    colors: { sidewalk: '#ecd9a2', road: '#1c6b84', laneLine: '#7fe0ea', skyline: '#1c6b84' },
  },
  subway: {
    id: 'subway',
    colors: { sidewalk: '#c9beab', road: '#4c5058', laneLine: '#f2c94c', skyline: '#3a3d46' },
  },
  catacombs: {
    id: 'catacombs',
    colors: { sidewalk: '#b7a284', road: '#6b5b46', laneLine: '#e9c988', skyline: '#3a2c1c' },
  },
  arcade: {
    id: 'arcade',
    colors: { sidewalk: '#7f74f2', road: '#1b1440', laneLine: '#35d6f0', skyline: '#3b2c8a' },
  },
  studio: {
    id: 'studio',
    colors: { sidewalk: '#c4244f', road: '#7a2c6e', laneLine: '#f2c94c', skyline: '#4b1f5e' },
  },
  stadium: {
    id: 'stadium',
    colors: { sidewalk: '#55b058', road: '#3f8f49', laneLine: '#ffffff', skyline: '#223257' },
  },
  pyramid: {
    id: 'pyramid',
    colors: { sidewalk: '#d8b277', road: '#8a5f34', laneLine: '#f2b632', skyline: '#5e4022' },
  },
  cheese: {
    id: 'cheese',
    colors: { sidewalk: '#ffffff', road: '#ffc52e', laneLine: '#ffffff', skyline: '#c98a25' },
  },
};

export const STREET_SETS: Readonly<Record<string, StreetSet>> = {
  geneva: GENEVA,
  'new-york': NEW_YORK,
  paris: PARIS,
  tokyo: TOKYO,
  mumbai: MUMBAI,
  rio: RIO,
  cairo: CAIRO,
  moon: MOON,
  rade: world('rade'),
  subway: world('subway'),
  catacombs: world('catacombs'),
  arcade: world('arcade'),
  studio: world('studio'),
  stadium: world('stadium'),
  pyramid: world('pyramid'),
  cheese: world('cheese'),
};

/** Les modèles du décor d'un endroit, ville ou monde secret. */
export function sceneryModels(placeId: string): string[] {
  const set = STREET_SETS[placeId];
  if (!set) return [];
  return [
    set.ground,
    ...Object.values(set.facades).map((f) => f.model),
    ...set.chunks.flatMap((chunk) => chunk.props.map((prop) => prop.model)),
    ...set.traffic.map((vehicle) => vehicle.model),
    set.backdrop,
  ];
}
