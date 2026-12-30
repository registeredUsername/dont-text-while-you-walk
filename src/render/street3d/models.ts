import { Mesh, MeshBasicMaterial, MeshLambertMaterial, type Object3D } from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

/**
 * Les modèles .glb n'ont ni texture ni matériau, seulement une couleur par face. Toute la rue
 * partage donc ces quelques matériaux, ce qui limite le nombre d'appels de dessin.
 */
const toyMaterial = { vertexColors: true, flatShading: true };
export const TOY = new MeshLambertMaterial(toyMaterial);
/** Ce qui éclaire au lieu d'être éclairé : fenêtres, vitrines et enseignes le soir. */
export const LIT = new MeshBasicMaterial({ vertexColors: true });
export const TOY_HIT = new MeshLambertMaterial({ ...toyMaterial, emissive: 0xd01808 });
export const GLASS = new MeshLambertMaterial({
  ...toyMaterial,
  transparent: true,
  opacity: 0.45,
  depthWrite: false,
});
/** Un casque en verre : on doit reconnaître la tête qui est dedans. */
export const BUBBLE = new MeshLambertMaterial({
  ...toyMaterial,
  transparent: true,
  opacity: 0.26,
  depthWrite: false,
});

/** URL → variantes du modèle (les nœuds racines du .glb). */
const loaded = new Map<string, Object3D[]>();

/**
 * Charge les modèles manquants. Un échec est signalé, puis remplacé par un placeholder. `onProgress`
 * reçoit la part déjà prête, de 0 à 1.
 */
export async function loadModels(
  urls: Iterable<string>,
  onProgress?: (part: number) => void,
): Promise<void> {
  const loader = new GLTFLoader();
  const missing = [...new Set(urls)].filter((url) => !loaded.has(url));
  let ready = 0;
  await Promise.all(
    missing.map(async (url) => {
      try {
        const { scene } = await loader.loadAsync(
          `${import.meta.env.BASE_URL}${url}?v=${__COMMIT__}`,
        );
        scene.updateMatrixWorld(true);
        loaded.set(url, scene.children);
      } catch (error) {
        console.error(`Modèle 3D introuvable ou illisible : ${url}`, error);
      }
      onProgress?.(++ready / missing.length);
    }),
  );
}

/** Oublie les modèles qui ne sont pas dans la liste, et rend leur mémoire. */
export function forgetModels(keep: Iterable<string>): void {
  const kept = new Set(keep);
  for (const [url, variants] of loaded) {
    if (kept.has(url)) continue;
    loaded.delete(url);
    for (const { geometry } of variants.flatMap(meshesOf)) geometry.dispose();
  }
}

/** Une variante du modèle, choisie par `pick` (uid de l'obstacle...), ou undefined s'il manque. */
export function getModel(url: string, pick = 0): Object3D | undefined {
  const variants = loaded.get(url);
  return variants?.[pick % variants.length];
}

/** Nom d'une pièce sans le numéro de variante : `leg_l-2` → `leg_l`. */
export const partName = (node: Object3D): string => node.name.split('-')[0] ?? '';

/** Les maillages d'un objet, dans l'ordre du fichier. */
export function meshesOf(object: Object3D): Mesh[] {
  const meshes: Mesh[] = [];
  object.traverse((node) => {
    if (node instanceof Mesh) meshes.push(node);
  });
  return meshes;
}
