/**
 * Patpat Game Studio — Runtime Three.js Forge Engine barrel & zero-leak DisposableRegistry.
 */
export interface Disposable {
  dispose(): void;
}

export class DisposableRegistry {
  private readonly items: Disposable[] = [];

  track<T extends Disposable>(item: T): T {
    this.items.push(item);
    return item;
  }

  disposeAll(): void {
    while (this.items.length > 0) {
      this.items.pop()!.dispose();
    }
  }
}

export { createArticulatedHeroRig, updateArticulatedHeroRig, type ArticulatedHeroRig } from './character';
export { createProceduralPbrMaterial, createSoftShadowTexture, createStudioEnvironment, type PbrPreset } from './pbr';
export { buildStylizedArena, type ArenaPropsHandles } from './props';
