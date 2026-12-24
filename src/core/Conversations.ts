import type { NotificationDef } from '@/content/schemas';
import type { Rng } from './rng';

export type Outcome = NotificationDef['followUps'][number]['on'];

/** Part des messages possibles qui doivent passer avant que l'un d'eux revienne. */
const MEMORY = 0.6;
/** Délai avant un message déclenché par l'accumulation (s). */
const TRIGGER_DELAY = 5;

/**
 * La mémoire des messages : elle évite les répétitions, et donne une suite aux réponses du joueur.
 * Dire oui à tout le monde finit par se payer.
 */
export class Conversations {
  /** Derniers messages sortis au hasard, du plus ancien au plus récent. */
  private recent: string[] = [];
  /** Textes pas encore lus, par message. */
  private readonly unread = new Map<string, string[]>();
  /** Suites en route. */
  private pending: Array<{ def: NotificationDef; wait: number }> = [];
  private readonly counts = new Map<string, number>();

  constructor(
    private readonly defs: ReadonlyMap<string, NotificationDef>,
    private readonly rng: Rng,
  ) {}

  /** Choisit un message parmi ceux-là, en évitant les derniers vus. */
  pick(eligible: readonly NotificationDef[]): NotificationDef {
    const memory = Math.floor(eligible.length * MEMORY);
    const recent = new Set(memory > 0 ? this.recent.slice(-memory) : []);
    const fresh = eligible.filter(({ id }) => !recent.has(id));
    const def = this.rng.pick(fresh.length > 0 ? fresh : eligible);
    this.recent.push(def.id);
    return def;
  }

  /** Un texte du message. Ils sortent tous avant que l'un d'eux revienne. */
  textOf(def: NotificationDef): string {
    let left = this.unread.get(def.id) ?? [];
    if (left.length === 0) left = this.rng.shuffle(def.texts);
    const [text = '', ...rest] = left;
    this.unread.set(def.id, rest);
    return text;
  }

  /** Le joueur a réglé un message, ou l'a laissé passer : que se passe-t-il ensuite ? */
  settled(def: NotificationDef, outcome: Outcome): void {
    for (const { on, send, after } of def.followUps) {
      if (on === outcome) this.schedule(send, after);
    }
    const { tag } = def;
    if (outcome !== 'right' || tag === undefined) return;
    const count = (this.counts.get(tag) ?? 0) + 1;
    this.counts.set(tag, count);
    for (const { id, trigger } of this.defs.values()) {
      if (trigger?.tag !== tag || trigger.count !== count) continue;
      this.schedule(id, TRIGGER_DELAY);
      this.counts.set(tag, 0);
    }
  }

  /** Avance d'un pas de temps. Renvoie la suite qui arrive, s'il y a de la place pour elle. */
  tick(dt: number, room: boolean): NotificationDef | undefined {
    for (const item of this.pending) item.wait -= dt;
    const index = room ? this.pending.findIndex(({ wait }) => wait <= 0) : -1;
    return index < 0 ? undefined : this.pending.splice(index, 1)[0]?.def;
  }

  private schedule(id: string, wait: number): void {
    const def = this.defs.get(id);
    if (def) this.pending.push({ def, wait });
  }
}
