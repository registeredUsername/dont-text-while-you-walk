import type Phaser from 'phaser';
import { PHOTO_MANIFEST } from './assetManifest';

/** Taille d'une photo sur sa notification (px). */
export const PHOTO = { width: 444, height: 196, radius: 18 } as const;

/** Le fichier d'une photo : `photo.dog` est dans public/assets/photos/dog.webp. */
export const photoFile = (key: string): string => `assets/photos/${key.replace('photo.', '')}.webp`;

/** Charge les photos des notifications. S'il en manque une, son message s'affiche sans image. */
export async function loadPhotos(textures: Phaser.Textures.TextureManager): Promise<void> {
  await Promise.all(
    Object.keys(PHOTO_MANIFEST).map(async (key) => {
      const image = new Image();
      image.src = `${import.meta.env.BASE_URL}${photoFile(key)}?v=${__COMMIT__}`;
      try {
        await image.decode();
        if (!textures.exists(key)) textures.addImage(key, image);
      } catch {
        console.warn(`Photo introuvable : ${key}`);
      }
    }),
  );
}
