/**
 * Zero-Allocation Fixed-Capacity Object Pool (Patpat Game Studio):
 * - Eliminates per-frame GC stutter for projectiles, particles, hit-sparks, and transient entities
 * - O(1) acquire and O(1) swap-remove release safe during reverse iteration
 */

export interface Poolable {
  active: boolean;
}

export class ObjectPool<T extends Poolable> {
  private readonly items: T[];
  private activeCount = 0;

  constructor(capacity: number, factory: () => T) {
    if (!Number.isInteger(capacity) || capacity <= 0) {
      throw new RangeError('ObjectPool capacity must be a positive integer');
    }
    this.items = Array.from({ length: capacity }, () => {
      const obj = factory();
      obj.active = false;
      return obj;
    });
  }

  get capacity(): number {
    return this.items.length;
  }

  get active(): number {
    return this.activeCount;
  }

  /** Acquires an inactive slot in O(1), or returns null if the pool is at capacity. */
  acquire(): T | null {
    if (this.activeCount >= this.items.length) {
      return null;
    }
    const item = this.items[this.activeCount];
    item.active = true;
    this.activeCount += 1;
    return item;
  }

  /** Iterates over active items; returning false from fn releases the item in O(1) swap-remove. */
  updateActive(fn: (item: T) => boolean | void): void {
    for (let i = this.activeCount - 1; i >= 0; i--) {
      if (i >= this.activeCount) continue;
      const item = this.items[i];
      if (fn(item) === false || !item.active) {
        if (i < this.activeCount && this.items[i] === item) {
          this.releaseAt(i);
        }
      }
    }
  }

  /** Releases all active items back to the pool without allocating memory. */
  clear(): void {
    for (let i = 0; i < this.activeCount; i++) {
      this.items[i].active = false;
    }
    this.activeCount = 0;
  }

  private releaseAt(index: number): void {
    if (index < 0 || index >= this.activeCount) return;
    const lastIdx = this.activeCount - 1;
    const released = this.items[index];
    released.active = false;
    if (index !== lastIdx) {
      this.items[index] = this.items[lastIdx];
      this.items[lastIdx] = released;
    }
    this.activeCount = lastIdx;
  }
}
