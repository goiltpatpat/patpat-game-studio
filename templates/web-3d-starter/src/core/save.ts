/**
 * Resilient Save System (Patpat Game Studio):
 * - SafeStorage: wraps localStorage getter & methods in try/catch (SecurityError / QuotaExceededError) with RAM fallback
 * - SaveEnvelope<T>: versioned schema + FNV-1a checksum
 * - Dual-slot rotation (primary + backup) for automatic corruption recovery
 * - Sequential migration chain (v1 -> v2 -> ... -> current) + validated Export/Import JSON
 */

export interface StorageLike {
  getItem(key: string): string | null;
  setItem(key: string, value: string): void;
  removeItem(key: string): void;
}

export interface SaveEnvelope<T> {
  schemaVersion: number;
  savedAt: number;
  checksum: string;
  data: T;
}

export type MigrationFn = (data: Record<string, unknown>) => Record<string, unknown>;

export function fnv1aHex(input: string): string {
  let hash = 2166136261;
  for (let i = 0; i < input.length; i++) {
    hash ^= input.charCodeAt(i);
    hash = Math.imul(hash, 16777619);
  }
  return (hash >>> 0).toString(16).padStart(8, '0');
}

export class SafeStorage implements StorageLike {
  private readonly memory = new Map<string, string>();
  private backing: StorageLike | undefined;
  public readonly persistent: boolean;

  constructor(backing?: StorageLike) {
    let ok = false;
    let resolved: StorageLike | undefined;
    try {
      const target =
        backing ??
        (typeof globalThis !== 'undefined' && 'localStorage' in globalThis
          ? globalThis.localStorage
          : undefined);
      if (target) {
        const probe = '__patpat_storage_probe__';
        target.setItem(probe, '1');
        target.removeItem(probe);
        resolved = target;
        ok = true;
      }
    } catch {
      ok = false;
      resolved = undefined;
    }
    this.persistent = ok;
    this.backing = resolved;
  }

  getItem(key: string): string | null {
    if (this.memory.has(key)) {
      return this.memory.get(key) ?? null;
    }
    if (this.backing) {
      try {
        const val = this.backing.getItem(key);
        if (val !== null) this.memory.set(key, val);
        return val;
      } catch {
        return null;
      }
    }
    return null;
  }

  setItem(key: string, value: string): void {
    this.memory.set(key, value);
    if (this.backing) {
      try {
        this.backing.setItem(key, value);
      } catch {
        // Degrade gracefully to RAM storage on QuotaExceededError / SecurityError
      }
    }
  }

  removeItem(key: string): void {
    this.memory.delete(key);
    if (this.backing) {
      try {
        this.backing.removeItem(key);
      } catch {
        // Ignore storage errors on cleanup
      }
    }
  }
}

export class SaveManager<T extends Record<string, unknown>> {
  private readonly primaryKey: string;
  private readonly backupKey: string;

  constructor(
    slotKey: string,
    private readonly currentVersion: number,
    private readonly migrations: Record<number, MigrationFn> = {},
    private readonly storage: StorageLike = new SafeStorage(),
  ) {
    this.primaryKey = `${slotKey}:primary`;
    this.backupKey = `${slotKey}:backup`;
  }

  save(data: T, nowMs: number = Date.now()): SaveEnvelope<T> {
    const existingPrimary = this.storage.getItem(this.primaryKey);
    if (existingPrimary && this.parseAndVerify(existingPrimary) !== null) {
      this.storage.setItem(this.backupKey, existingPrimary);
    }
    const envelope: SaveEnvelope<T> = {
      schemaVersion: this.currentVersion,
      savedAt: nowMs,
      checksum: fnv1aHex(JSON.stringify(data)),
      data,
    };
    this.storage.setItem(this.primaryKey, JSON.stringify(envelope));
    return envelope;
  }

  load(): { data: T; recoveredFromBackup: boolean } | null {
    const primary = this.tryLoadRaw(this.storage.getItem(this.primaryKey));
    if (primary !== null) {
      return { data: primary, recoveredFromBackup: false };
    }
    const backup = this.tryLoadRaw(this.storage.getItem(this.backupKey));
    if (backup !== null) {
      return { data: backup, recoveredFromBackup: true };
    }
    return null;
  }

  /** Exports the latest valid save envelope (falls back to backup if primary is corrupt). */
  exportJson(): string | null {
    const primary = this.storage.getItem(this.primaryKey);
    if (primary && this.parseAndVerify(primary) !== null) {
      return primary;
    }
    const backup = this.storage.getItem(this.backupKey);
    if (backup && this.parseAndVerify(backup) !== null) {
      return backup;
    }
    return null;
  }

  importJson(raw: string): T | null {
    const loaded = this.tryLoadRaw(raw);
    if (loaded === null) return null;
    this.save(loaded);
    return loaded;
  }

  private parseAndVerify(raw: string): SaveEnvelope<Record<string, unknown>> | null {
    try {
      const parsed = JSON.parse(raw) as SaveEnvelope<Record<string, unknown>>;
      if (
        !parsed ||
        typeof parsed !== 'object' ||
        typeof parsed.schemaVersion !== 'number' ||
        typeof parsed.checksum !== 'string' ||
        !parsed.data ||
        typeof parsed.data !== 'object'
      ) {
        return null;
      }
      if (fnv1aHex(JSON.stringify(parsed.data)) !== parsed.checksum) {
        return null;
      }
      return parsed;
    } catch {
      return null;
    }
  }

  private tryLoadRaw(raw: string | null): T | null {
    if (!raw) return null;
    const envelope = this.parseAndVerify(raw);
    if (!envelope || envelope.schemaVersion > this.currentVersion) return null;
    let ver = envelope.schemaVersion;
    let state: Record<string, unknown> = { ...envelope.data };
    while (ver < this.currentVersion) {
      const migrate = this.migrations[ver];
      if (!migrate) return null;
      state = migrate(state);
      ver += 1;
    }
    return state as T;
  }
}
