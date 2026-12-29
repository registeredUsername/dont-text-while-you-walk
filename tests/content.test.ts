import { describe, expect, it } from 'vitest';
import { GAME_CONFIG } from '@/config/gameConfig';
import {
  checkPatternSolvable,
  ContentError,
  loadContent,
  parseContent,
  passageItems,
  RAW_CONTENT,
} from '@/content/loadContent';
import { blocksTraffic } from '@/core/Director';
import { existsSync } from 'node:fs';
import { ASSET_MANIFEST, PHOTO_MANIFEST } from '@/render/assetManifest';
import { cityModels, CORE_MODELS } from '@/render/cityModels';
import { photoFile } from '@/render/photos';
import { WORLDS } from '@/render/street3d/streetSets';
import { souvenirFile } from '@/ui/picture';

/** Un fichier livré avec le jeu existe-t-il ? */
const shipped = (file: string): boolean =>
  existsSync(new URL(`../public/${file}`, import.meta.url));

describe('contenu livré', () => {
  it('est valide', () => {
    expect(() => loadContent()).not.toThrow();
  });

  it('a un visuel (placeholder ou modèle 3D) pour chaque obstacle', () => {
    const content = loadContent();
    for (const def of content.obstacles.values()) {
      expect(ASSET_MANIFEST[def.assetKey], `assetKey manquante : ${def.assetKey}`).toBeDefined();
    }
  });

  it('a une photo pour chaque notification illustrée', () => {
    for (const { id, image } of loadContent().notifications.values()) {
      if (image) expect(PHOTO_MANIFEST[image], `${id} : photo manquante`).toBeDefined();
    }
    for (const key of Object.keys(PHOTO_MANIFEST)) {
      expect(shipped(photoFile(key)), `${photoFile(key)} : voir tools/pictures.html`).toBe(true);
    }
  });

  it('a une vue de chaque ville et de chaque monde secret pour les menus', () => {
    for (const id of [...loadContent().cityOrder, ...Object.keys(WORLDS)]) {
      const file = `assets/places/${id}.webp`;
      expect(shipped(file), `${file} : voir tools/pictures.html`).toBe(true);
    }
  });

  it('a une image de chaque souvenir pour l’album', () => {
    for (const { passage } of loadContent().cities.values()) {
      if (passage) expect(shipped(souvenirFile(passage.souvenir)), passage.souvenir).toBe(true);
    }
  });

  it('sait quels modèles charger pour chaque ville, et ils existent tous', () => {
    const content = loadContent();
    for (const city of content.cities.values()) {
      const models = cityModels(content, city.id);
      const { passage } = city;
      const met = [
        ...city.patterns,
        ...city.levels.flatMap(({ finale }) => finale?.patterns ?? []),
      ].flatMap(({ spawns }) => spawns.map(({ obstacle }) => obstacle));
      const { heart, points } = GAME_CONFIG.bonus.gifts;
      const items = passage ? [...passageItems(passage), heart, points] : [];
      for (const id of [...met, ...items]) {
        const entry = ASSET_MANIFEST[content.obstacles.get(id)?.assetKey ?? ''];
        if (entry?.type === 'model') expect(models, `${city.id} : ${id}`).toContain(entry.url);
      }
      for (const file of [...CORE_MODELS, ...models]) expect(shipped(file), file).toBe(true);
    }
  });

  it('ne contient aucun pattern impossible', () => {
    const content = loadContent();
    for (const city of content.cities.values()) {
      for (const pattern of city.patterns) {
        expect(checkPatternSolvable(pattern, content.obstacles)).toEqual([]);
      }
    }
  });

  // Sinon le directeur le refuserait à chaque fois, et personne ne le verrait jamais.
  it('ne met rien sur la route des véhicules qui doublent, dans un même pattern', () => {
    const { cities, obstacles } = loadContent();
    for (const { patterns, levels } of cities.values()) {
      for (const { id, spawns } of [
        ...patterns,
        ...levels.flatMap((l) => l.finale?.patterns ?? []),
      ]) {
        const street = spawns.map(({ obstacle, lane, dz }) => ({
          def: obstacles.get(obstacle)!,
          lane: lane === 'random' ? 0 : lane,
          z: 90 + dz,
        }));
        for (const speed of [14, 18, 22]) {
          expect(blocksTraffic(street, street, { distance: 0, speed }), id).toBe(false);
        }
      }
    }
  });
});

describe('validation', () => {
  it('signale un obstacle inconnu dans un pattern', () => {
    const cities = structuredClone(RAW_CONTENT.cities) as Array<{
      patterns: Array<{ spawns: Array<{ obstacle: string }> }>;
    }>;
    cities[0]!.patterns[0]!.spawns[0]!.obstacle = 'licorne';
    expect(() => parseContent({ ...RAW_CONTENT, cities })).toThrow(/obstacle inconnu « licorne »/);
  });

  it('signale un véhicule de derrière qui ne roule pas', () => {
    const obstacles = structuredClone(RAW_CONTENT.obstacles) as Array<Record<string, unknown>>;
    Object.assign(
      obstacles.find(({ moves }) => moves === 'behind')!,
      { speed: 0 },
    );
    expect(() => parseContent({ ...RAW_CONTENT, obstacles })).toThrow(/ne rattraperait jamais/);
  });

  it('signale un pattern qui bouche les 3 couloirs', () => {
    const cities = structuredClone(RAW_CONTENT.cities) as Array<{ patterns: unknown[] }>;
    cities[0]!.patterns.push({
      id: 'mur',
      spawns: [
        { obstacle: 'trash-bin', lane: 0 },
        { obstacle: 'trash-bin', lane: 1 },
        { obstacle: 'trash-bin', lane: 2 },
      ],
    });
    expect(() => parseContent({ ...RAW_CONTENT, cities })).toThrow(/les 3 couloirs sont bouchés/);
  });

  it('signale un JSON mal formé avec le chemin du champ', () => {
    const obstacles = structuredClone(RAW_CONTENT.obstacles) as Array<Record<string, unknown>>;
    obstacles[0]!.width = 7;
    try {
      parseContent({ ...RAW_CONTENT, obstacles });
      expect.fail('aurait dû lever une erreur');
    } catch (error) {
      expect(error).toBeInstanceOf(ContentError);
      expect((error as ContentError).problems.join('\n')).toMatch(/obstacles\.json > 0\.width/);
    }
  });
});

describe('validation saut / accroupi', () => {
  it('signale un pattern « vitre + laisse » simultanés', () => {
    const cities = structuredClone(RAW_CONTENT.cities) as Array<{ patterns: unknown[] }>;
    cities[0]!.patterns.push({
      id: 'impossible',
      spawns: [
        { obstacle: 'glass-pane', lane: 0 },
        { obstacle: 'dog-leash', lane: 0, dz: 1 },
      ],
    });
    expect(() => parseContent({ ...RAW_CONTENT, cities })).toThrow(/« duck » et un « jump »/);
  });
});

describe('validation du tutoriel', () => {
  type RawStep = { gestures: string[]; obstacle?: string };
  const withStep = (index: number, change: Partial<RawStep>) => {
    const tutorial = structuredClone(RAW_CONTENT.tutorial) as RawStep[];
    Object.assign(tutorial[index]!, change);
    return { ...RAW_CONTENT, tutorial };
  };

  it('signale une étape impossible à réussir avec ses gestes', () => {
    expect(() => parseContent(withStep(1, { gestures: ['tap'] }))).toThrow(
      /étape « duck » : impossible à réussir sans le geste swipeDown/,
    );
  });

  it('signale un obstacle inconnu', () => {
    expect(() => parseContent(withStep(0, { obstacle: 'licorne' }))).toThrow(
      /étape « dodge » : obstacle inconnu « licorne »/,
    );
  });
});
