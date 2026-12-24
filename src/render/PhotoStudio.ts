import { Scene, WebGLRenderer, type Camera, type Fog, type Object3D } from 'three';
import type { Ambience } from './street3d/ambiences';
import { createLights } from './street3d/Stage';

/**
 * Photographie des modèles 3D sur fond transparent, avec la lumière de la rue, pour en faire des
 * images Phaser. Ouvert une fois au démarrage puis refermé tout de suite : un téléphone n'accepte
 * que quelques contextes WebGL.
 */
export class PhotoStudio {
  private readonly renderer = new WebGLRenderer({
    alpha: true,
    antialias: true,
    preserveDrawingBuffer: true,
  });

  shoot(
    object: Object3D,
    camera: Camera,
    width: number,
    height: number,
    { fog = null, ambience }: { fog?: Fog | null; ambience?: Ambience } = {},
  ): HTMLCanvasElement {
    const scene = new Scene().add(...createLights(ambience), object.clone());
    scene.fog = fog;
    this.renderer.setSize(Math.ceil(width), Math.ceil(height), false);
    this.renderer.render(scene, camera);
    const canvas = document.createElement('canvas');
    canvas.width = this.renderer.domElement.width;
    canvas.height = this.renderer.domElement.height;
    canvas.getContext('2d')?.drawImage(this.renderer.domElement, 0, 0);
    return canvas;
  }

  close(): void {
    this.renderer.dispose();
    this.renderer.forceContextLoss();
  }
}
