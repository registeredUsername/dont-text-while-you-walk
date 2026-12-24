import { describe, expect, it } from 'vitest';
import { GAME_CONFIG } from '@/config/gameConfig';
import { checkConversations } from '@/content/loadContent';
import type { NotificationDef } from '@/content/schemas';
import { Conversations } from '@/core/Conversations';
import { Rng } from '@/core/rng';
import { Simulation } from '@/core/Simulation';
import type { GameEvent } from '@/core/types';
import { content, DT, QUIET, raisePhone, run } from './helpers';

const def = (id: string): NotificationDef => content.notifications.get(id)!;
const arrivals = (events: GameEvent[]): string[] =>
  events.flatMap((e) => (e.type === 'notificationArrived' ? [e.notification.def.id] : []));

/** Un message, et la même chose avec des changements. */
const message = (id: string, changes: Partial<NotificationDef> = {}): NotificationDef => ({
  ...def('weather'),
  id,
  ...changes,
});
const index = (...defs: NotificationDef[]): Map<string, NotificationDef> =>
  new Map(defs.map((one) => [one.id, one]));

describe('les messages au hasard', () => {
  it('ne reviennent pas avant que les autres soient passés', () => {
    const eligible = Array.from({ length: 20 }, (_, i) => message(`m-${i}`));
    const conversations = new Conversations(index(...eligible), new Rng(3));
    const drawn = Array.from({ length: 300 }, () => conversations.pick(eligible).id);
    drawn.forEach((id, i) => expect(drawn.slice(i + 1, i + 13)).not.toContain(id));
    expect(new Set(drawn).size).toBe(20);
  });

  it('même s’il n’y en a qu’un, il sort', () => {
    const conversations = new Conversations(index(message('seul')), new Rng(1));
    expect(conversations.pick([message('seul')]).id).toBe('seul');
    expect(conversations.pick([message('seul')]).id).toBe('seul');
  });

  it('ne répètent un texte qu’après avoir dit tous les autres', () => {
    const one = message('m', { texts: ['a', 'b', 'c'] });
    const conversations = new Conversations(index(one), new Rng(5));
    const texts = Array.from({ length: 6 }, () => conversations.textOf(one));
    expect(new Set(texts.slice(0, 3)).size).toBe(3);
    expect(new Set(texts.slice(3)).size).toBe(3);
  });
});

describe('les suites', () => {
  it('dépendent de la réponse : bien, mal, ou rien', () => {
    const start = message('a', {
      followUps: [
        { on: 'right', send: 'bien', after: 2 },
        { on: 'wrong', send: 'mal', after: 2 },
        { on: 'missed', send: 'rien', after: 2 },
      ],
    });
    const defs = index(start, message('bien'), message('mal'), message('rien'));
    for (const [outcome, expected] of [
      ['right', 'bien'],
      ['wrong', 'mal'],
      ['missed', 'rien'],
    ] as const) {
      const conversations = new Conversations(defs, new Rng(1));
      conversations.settled(start, outcome);
      expect(conversations.tick(1.9, true)).toBeUndefined();
      expect(conversations.tick(0.2, true)?.id).toBe(expected);
      expect(conversations.tick(10, true)).toBeUndefined();
    }
  });

  it('attendent qu’il y ait de la place sur l’écran', () => {
    const start = message('a', { followUps: [{ on: 'right', send: 'b', after: 1 }] });
    const conversations = new Conversations(index(start, message('b')), new Rng(1));
    conversations.settled(start, 'right');
    expect(conversations.tick(5, false)).toBeUndefined();
    expect(conversations.tick(DT, true)?.id).toBe('b');
  });

  it('en jeu, répondre à Lou fait avancer la conversation', () => {
    const sim = new Simulation(content, 'geneva', 1, QUIET);
    sim.spawnNotification('friend-secret');
    raisePhone(sim);
    sim.handleGesture('swipeRight');
    expect(arrivals(run(sim, 5.2))).toEqual(['friend-secret-2']);
    sim.handleGesture('swipeRight');
    expect(arrivals(run(sim, 6.2))).toEqual(['friend-secret-3']);
    sim.handleGesture('tap');
    expect(sim.state.stats.notificationsAnswered).toBe(3);
  });

  it('dire oui à trois dîners le même soir se paie', () => {
    const sim = new Simulation(content, 'geneva', 1, QUIET);
    raisePhone(sim);
    const events: GameEvent[] = [];
    for (const id of ['neighbour-party', 'fondue-night', 'ge-marmite']) {
      sim.spawnNotification(id);
      sim.handleGesture('swipeRight');
      events.push(...run(sim, 1));
    }
    expect(arrivals([...events, ...run(sim, 5)])).toContain('agenda-conflict');
  });

  it('le tutoriel ne laisse aucune conversation derrière lui', () => {
    const sim = new Simulation(content, 'geneva', 1, QUIET, { tutorial: true });
    // Le message du tutoriel a été traité, puis le joueur passe la suite.
    sim.spawnNotification('friend-lost');
    run(sim, 1);
    sim.skipTutorial();
    expect(arrivals(run(sim, 20))).toEqual([]);
  });
});

describe('les conversations livrées', () => {
  it('sont complètes et finissent toutes', () => {
    expect(checkConversations(content.notifications, [...content.cities.values()])).toEqual([]);
  });

  it('les fautes d’écriture sont signalées', () => {
    const loop = index(
      message('a', { followUps: [{ on: 'right', send: 'b', after: 1 }] }),
      message('b', { followUps: [{ on: 'right', send: 'a', after: 1 }] }),
    );
    expect(checkConversations(loop, []).join()).toContain('tourne en rond');
    const lost = index(message('a', { followUps: [{ on: 'right', send: 'x', after: 1 }] }));
    expect(checkConversations(lost, []).join()).toContain('suite inconnue');
    const never = index(message('a', { trigger: { tag: 'rien', count: 3 } }));
    expect(checkConversations(never, []).join()).toContain('tag');
  });

  /** Le vrai manque de la version 0.1 : 45 textes pour 70 messages en 2 min 30. */
  it.each(content.cityOrder)('une longue partie à %s se répète peu', (cityId) => {
    const sim = new Simulation(content, cityId, 4, GAME_CONFIG, { god: true });
    const texts: string[] = [];
    for (let i = 0; i < 150 / DT; i++) {
      for (const e of sim.step(DT)) {
        if (e.type === 'notificationArrived') texts.push(e.notification.text);
      }
      // Tout est traité dès l'arrivée, sans jouer les gestes un par un.
      sim.state.notifications.length = 0;
    }
    expect(texts.length).toBeGreaterThan(50);
    expect(new Set(texts).size / texts.length).toBeGreaterThan(0.85);
  });
});
