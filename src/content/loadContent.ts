import { z } from 'zod';
import cairo from './data/cities/cairo.json';
import geneva from './data/cities/geneva.json';
import moon from './data/cities/moon.json';
import mumbai from './data/cities/mumbai.json';
import newYork from './data/cities/new-york.json';
import paris from './data/cities/paris.json';
import rio from './data/cities/rio.json';
import tokyo from './data/cities/tokyo.json';
import figures from './data/figures.json';
import notifications from './data/notifications.json';
import obstacles from './data/obstacles.json';
import tutorial from './data/tutorial.json';
import {
  citySchema,
  figureSchema,
  notificationSchema,
  obstacleSchema,
  tutorialStepSchema,
  type CityDef,
  type FigureDef,
  type Gesture,
  type LevelDef,
  type NotificationDef,
  type ObstacleDef,
  type PassageDef,
  type PatternDef,
  type TutorialStepDef,
  SIMULTANEOUS_DZ,
} from './schemas';

/** Contenu brut, tel que lu dans les JSON. */
export interface RawContent {
  obstacles: unknown;
  notifications: unknown;
  cities: unknown[];
  figures: unknown;
  tutorial: unknown;
}

/** Contenu validé, prêt pour le jeu. */
export interface GameContent {
  obstacles: ReadonlyMap<string, ObstacleDef>;
  notifications: ReadonlyMap<string, NotificationDef>;
  cities: ReadonlyMap<string, CityDef>;
  /** Ordre des villes : chacune débloque la suivante. */
  cityOrder: readonly string[];
  /** Tous les niveaux, dans l'ordre où on les joue. */
  levels: ReadonlyMap<string, LevelDef>;
  /** Ce dont se composent les niveaux bonus. */
  figures: readonly FigureDef[];
  /** Étapes du tutoriel, dans l'ordre. */
  tutorial: readonly TutorialStepDef[];
}

export class ContentError extends Error {
  constructor(public readonly problems: string[]) {
    super(`Contenu invalide :\n- ${problems.join('\n- ')}`);
    this.name = 'ContentError';
  }
}

function formatZodError(file: string, error: z.ZodError): string[] {
  return error.issues.map(
    (issue) => `${file} > ${issue.path.join('.') || '(racine)'} : ${issue.message}`,
  );
}

function indexById<T extends { id: string }>(
  file: string,
  items: T[],
  problems: string[],
): Map<string, T> {
  const map = new Map<string, T>();
  for (const item of items) {
    if (map.has(item.id)) problems.push(`${file} : identifiant en double « ${item.id} »`);
    map.set(item.id, item);
  }
  return map;
}

/**
 * Vérifie qu'un pattern laisse toujours une échappatoire : à une même profondeur,
 * les obstacles « dodge » ne doivent pas boucher les 3 couloirs.
 * Renvoie la liste des problèmes (vide si tout va bien).
 */
export function checkPatternSolvable(
  pattern: PatternDef,
  obstacleDefs: ReadonlyMap<string, ObstacleDef>,
  lanes = 3,
): string[] {
  const problems: string[] = [];
  const spawns = pattern.spawns
    .map((spawn) => ({ spawn, def: obstacleDefs.get(spawn.obstacle) }))
    .filter((s): s is { spawn: (typeof pattern.spawns)[number]; def: ObstacleDef } => !!s.def);

  for (const { spawn, def } of spawns) {
    if (spawn.lane !== 'random' && def.response === 'dodge' && spawn.lane + def.width > lanes) {
      problems.push(
        `pattern « ${pattern.id} » : ${def.id} (largeur ${def.width}) déborde du couloir ${spawn.lane}`,
      );
    }
  }

  for (const { spawn: anchor } of spawns) {
    const group = spawns.filter(
      (s) => s.def.response === 'dodge' && Math.abs(s.spawn.dz - anchor.dz) < SIMULTANEOUS_DZ,
    );
    const blocked = new Set<number>();
    let randomWidth = 0;
    for (const { spawn, def } of group) {
      if (spawn.lane === 'random') randomWidth += def.width;
      else for (let l = spawn.lane; l < spawn.lane + def.width; l++) blocked.add(l);
    }
    if (blocked.size + randomWidth >= lanes) {
      problems.push(
        `pattern « ${pattern.id} » : vers dz=${anchor.dz}, les 3 couloirs sont bouchés (aucune esquive possible)`,
      );
      break;
    }
  }

  // On ne peut pas se baisser et sauter en même temps.
  const ducks = spawns.filter((s) => s.def.response === 'duck');
  const jumps = spawns.filter((s) => s.def.response === 'jump' && s.def.width >= lanes);
  if (ducks.some((d) => jumps.some((j) => Math.abs(d.spawn.dz - j.spawn.dz) < SIMULTANEOUS_DZ))) {
    problems.push(
      `pattern « ${pattern.id} » : un obstacle « duck » et un « jump » arrivent en même temps`,
    );
  }
  return problems;
}

/**
 * Vérifie que chaque étape du tutoriel peut être réussie avec les gestes qu'elle accepte. Sinon la
 * rue s'arrêterait pour toujours. Renvoie la liste des problèmes (vide si tout va bien).
 */
export function checkTutorialPlayable(
  steps: readonly TutorialStepDef[],
  obstacleDefs: ReadonlyMap<string, ObstacleDef>,
  notificationDefs: ReadonlyMap<string, NotificationDef>,
): string[] {
  const problems: string[] = [];
  let obstacle: ObstacleDef | undefined;
  let notification: NotificationDef | undefined;
  for (const step of steps) {
    const where = `tutoriel, étape « ${step.id} »`;
    if (step.obstacle !== undefined) {
      obstacle = obstacleDefs.get(step.obstacle);
      if (!obstacle) problems.push(`${where} : obstacle inconnu « ${step.obstacle} »`);
    }
    if (step.notification !== undefined) {
      notification = notificationDefs.get(step.notification);
      if (!notification) problems.push(`${where} : notification inconnue « ${step.notification} »`);
    }
    const missing = gesturesFor(step.goal, obstacle, notification).filter(
      (gesture) => !step.gestures.includes(gesture),
    );
    if (missing.length > 0) {
      problems.push(`${where} : impossible à réussir sans le geste ${missing.join(', ')}`);
    }
    if (step.goal === 'avoid' && !obstacle) problems.push(`${where} : aucun obstacle à éviter`);
    if (step.goal === 'answer' && !notification) problems.push(`${where} : aucun message`);
  }
  return problems;
}

/**
 * Vérifie les suites et les déclencheurs des messages : ils existent, ils ne sortent pas au hasard, et
 * aucune conversation ne tourne en rond. Renvoie la liste des problèmes (vide si tout va bien).
 */
export function checkConversations(
  notificationDefs: ReadonlyMap<string, NotificationDef>,
  cities: readonly CityDef[],
): string[] {
  const problems: string[] = [];
  const defs = [...notificationDefs.values()];
  const tags = new Set(defs.flatMap(({ tag }) => tag ?? []));
  const inCities = new Set(cities.flatMap((city) => city.notifications));
  const replies = new Set(defs.flatMap((def) => def.followUps.map(({ send }) => send)));
  for (const def of defs) {
    const where = `notification « ${def.id} »`;
    for (const { send } of def.followUps) {
      if (!notificationDefs.has(send)) problems.push(`${where} : suite inconnue « ${send} »`);
    }
    if (def.trigger && !tags.has(def.trigger.tag)) {
      problems.push(`${where} : aucun message n'a le tag « ${def.trigger.tag} »`);
    }
    if (inCities.has(def.id) && (replies.has(def.id) || def.trigger)) {
      problems.push(`${where} : c'est une suite, à retirer de la liste des villes`);
    }
    const seen = new Set<string>();
    const visit = (id: string): boolean => {
      if (seen.has(id)) return id === def.id;
      seen.add(id);
      return (notificationDefs.get(id)?.followUps ?? []).some(({ send }) => visit(send));
    };
    if (visit(def.id)) problems.push(`${where} : la conversation tourne en rond`);
  }
  return problems;
}

/** Tout ce qu'un passage secret met dans la rue : son entrée, ses objets, son souvenir. */
export const passageItems = (passage: PassageDef): string[] => [
  passage.door,
  passage.item,
  passage.highItem,
  passage.bigItem,
  passage.souvenir,
];

/** Vérifie que tout ce que nomme un passage secret existe, et joue bien son rôle. */
function checkPassage(
  passage: PassageDef,
  obstacleDefs: ReadonlyMap<string, ObstacleDef>,
): string[] {
  const problems: string[] = [];
  for (const id of passageItems(passage)) {
    const kind = id === passage.door ? 'passage' : 'pickup';
    if (obstacleDefs.get(id)?.kind !== kind) problems.push(`« ${id} » doit être un ${kind}`);
  }
  if (!obstacleDefs.get(passage.highItem)?.high) {
    problems.push(`« ${passage.highItem} » doit être en l'air (high)`);
  }
  if (!obstacleDefs.get(passage.souvenir)?.effect?.souvenir) {
    problems.push(`« ${passage.souvenir} » n'est pas un souvenir (effect.souvenir)`);
  }
  // On les traverse : sans longueur, le geste ne serait jamais possible.
  const crossed = ['edge', 'scan', 'dance', 'land'].includes(passage.enter);
  if (crossed && !obstacleDefs.get(passage.door)?.length) {
    problems.push(`« ${passage.door} » doit avoir une longueur (length)`);
  }
  return problems;
}

/** Les gestes sans lesquels on ne peut pas atteindre l'objectif. */
function gesturesFor(
  goal: TutorialStepDef['goal'],
  obstacle: ObstacleDef | undefined,
  notification: NotificationDef | undefined,
): Gesture[] {
  switch (goal) {
    case 'raise':
      return ['swipeUp'];
    case 'lower':
      return ['swipeDown'];
    case 'avoid':
      if (obstacle?.response === 'duck') return ['swipeDown'];
      if (obstacle?.response === 'jump') return ['tap'];
      // Depuis un couloir du bord, un seul des deux côtés est possible.
      return obstacle ? ['swipeLeft', 'swipeRight'] : [];
    case 'answer': {
      if (!notification) return [];
      const { expected } = notification;
      return expected === 'doubleTap' || expected === 'code' ? ['tap'] : [expected];
    }
  }
}

/** Valide et assemble le contenu. Lève ContentError avec la liste de tous les problèmes. */
export function parseContent(raw: RawContent): GameContent {
  const problems: string[] = [];

  const obstaclesResult = z.array(obstacleSchema).safeParse(raw.obstacles);
  if (!obstaclesResult.success)
    problems.push(...formatZodError('obstacles.json', obstaclesResult.error));
  const notificationsResult = z.array(notificationSchema).safeParse(raw.notifications);
  if (!notificationsResult.success)
    problems.push(...formatZodError('notifications.json', notificationsResult.error));

  const tutorialResult = z.array(tutorialStepSchema).safeParse(raw.tutorial);
  if (!tutorialResult.success)
    problems.push(...formatZodError('tutorial.json', tutorialResult.error));

  const figuresResult = z.array(figureSchema).min(1).safeParse(raw.figures);
  if (!figuresResult.success) problems.push(...formatZodError('figures.json', figuresResult.error));

  const cityList: CityDef[] = [];
  raw.cities.forEach((rawCity, i) => {
    const result = citySchema.safeParse(rawCity);
    if (result.success) cityList.push(result.data);
    else problems.push(...formatZodError(`cities[${i}]`, result.error));
  });

  if (problems.length > 0) throw new ContentError(problems);

  const obstacleMap = indexById('obstacles.json', obstaclesResult.data ?? [], problems);
  const notificationMap = indexById('notifications.json', notificationsResult.data ?? [], problems);
  const cityMap = indexById('cities', cityList, problems);
  const levelMap = indexById(
    'niveaux',
    cityList.flatMap((city) => city.levels),
    problems,
  );
  const figureList = figuresResult.data ?? [];
  indexById('figures.json', figureList, problems);
  const tutorialSteps = tutorialResult.data ?? [];
  problems.push(...checkTutorialPlayable(tutorialSteps, obstacleMap, notificationMap));
  problems.push(...checkConversations(notificationMap, cityList));

  for (const city of cityList) {
    for (const notifId of city.notifications) {
      if (!notificationMap.has(notifId))
        problems.push(`ville « ${city.id} » : notification inconnue « ${notifId} »`);
    }
    if (!city.notifications.some((nid) => notificationMap.get(nid)?.difficulty === 1)) {
      problems.push(`ville « ${city.id} » : il faut au moins une notification de difficulté 1`);
    }
    if (!city.patterns.some((p) => p.minDifficulty === 0)) {
      problems.push(`ville « ${city.id} » : il faut au moins un pattern avec minDifficulty 0`);
    }
    if (city.curve.speedMax < city.curve.speedStart) {
      problems.push(`ville « ${city.id} » : speedMax doit être ≥ speedStart`);
    }
    const { passage } = city;
    const mistakes = passage ? checkPassage(passage, obstacleMap) : [];
    problems.push(...mistakes.map((mistake) => `ville « ${city.id} », passage : ${mistake}`));
    const finales = city.levels.flatMap((level) => level.finale?.patterns ?? []);
    for (const pattern of [...city.patterns, ...finales]) {
      for (const spawn of pattern.spawns) {
        if (!obstacleMap.has(spawn.obstacle)) {
          problems.push(
            `ville « ${city.id} », pattern « ${pattern.id} » : obstacle inconnu « ${spawn.obstacle} »`,
          );
        }
      }
      problems.push(
        ...checkPatternSolvable(pattern, obstacleMap).map((p) => `ville « ${city.id} », ${p}`),
      );
    }
  }

  if (problems.length > 0) throw new ContentError(problems);

  return {
    obstacles: obstacleMap,
    notifications: notificationMap,
    cities: cityMap,
    cityOrder: cityList.map((c) => c.id),
    levels: levelMap,
    figures: figureList,
    tutorial: tutorialSteps,
  };
}

/** Contenu livré avec le jeu. Ajouter une ville : importer son JSON et l'ajouter ici. */
export const RAW_CONTENT: RawContent = {
  obstacles,
  notifications,
  cities: [geneva, newYork, paris, tokyo, mumbai, rio, cairo, moon],
  figures,
  tutorial,
};

let cached: GameContent | undefined;

export function loadContent(): GameContent {
  cached ??= parseContent(RAW_CONTENT);
  return cached;
}
