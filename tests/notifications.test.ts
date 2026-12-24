import { describe, expect, it } from 'vitest';
import { GAME_CONFIG } from '@/config/gameConfig';
import { Simulation } from '@/core/Simulation';
import type { NotificationInstance } from '@/core/types';
import { content, QUIET, raisePhone, run } from './helpers';

const { doubleTapSeconds, codeDigits, codeKeys } = GAME_CONFIG.answers;

/** Une partie calme, téléphone levé, avec cette notification sous les yeux. */
function reading(notificationId: string, seed = 1): [Simulation, NotificationInstance] {
  const sim = new Simulation(content, 'geneva', seed, QUIET);
  raisePhone(sim);
  const notification = sim.spawnNotification(notificationId);
  if (!notification) throw new Error('file pleine');
  return [sim, notification];
}

describe('photo à liker (double tap)', () => {
  it('deux taps rapprochés likent la photo', () => {
    const [sim] = reading('friend-photo');
    sim.handleGesture('tap');
    expect(sim.state.notifications).toHaveLength(1);
    run(sim, doubleTapSeconds / 2);
    sim.handleGesture('tap');
    expect(sim.state.notifications).toHaveLength(0);
    expect(sim.state.stats.notificationsAnswered).toBe(1);
  });

  it('un tap seul ne compte ni en bien ni en mal', () => {
    const [sim] = reading('friend-photo');
    sim.handleGesture('tap');
    run(sim, 1);
    expect(sim.state.notifications).toHaveLength(1);
    expect(sim.state.stress).toBe(0);
  });

  it('deux taps trop espacés ne likent pas, un troisième rattrape', () => {
    const [sim] = reading('friend-photo');
    sim.handleGesture('tap');
    run(sim, doubleTapSeconds + 0.1);
    sim.handleGesture('tap');
    expect(sim.state.notifications).toHaveLength(1);
    run(sim, doubleTapSeconds / 2);
    sim.handleGesture('tap');
    expect(sim.state.stats.notificationsAnswered).toBe(1);
  });

  it('sur deux notifications à un tap, deux taps rapides en règlent deux', () => {
    const [sim] = reading('boss-call');
    sim.spawnNotification('step-goal');
    sim.handleGesture('tap');
    sim.handleGesture('tap');
    expect(sim.state.stats.notificationsAnswered).toBe(2);
  });
});

describe('code à recopier', () => {
  it('propose un pavé qui contient les chiffres du code', () => {
    for (let seed = 1; seed <= 50; seed++) {
      const { code } = reading('login-code', seed)[1];
      expect(new Set(code!.keys).size).toBe(codeKeys);
      expect(new Set(code!.digits).size).toBe(codeDigits);
      expect(code!.keys).toEqual(expect.arrayContaining([...code!.digits]));
    }
  });

  it('se valide au dernier chiffre juste', () => {
    const [sim, { code, def }] = reading('login-code');
    const before = sim.state.score;
    code!.digits.forEach((digit, i) => {
      expect(sim.state.notifications).toHaveLength(1);
      expect(code!.typed).toBe(i);
      sim.pressKey(digit);
    });
    expect(sim.state.notifications).toHaveLength(0);
    expect(sim.state.score).toBeCloseTo(before + def.points);
  });

  it('un chiffre faux efface tout, stresse et casse le combo, mais le code reste', () => {
    const [sim, { code, def }] = reading('login-code');
    sim.state.combo = 7;
    sim.pressKey(code!.digits[0]!);
    sim.pressKey(code!.digits[0]!); // chaque chiffre n'apparaît qu'une fois
    expect(code!.typed).toBe(0);
    expect(sim.state.stress).toBe(def.stressOnWrong);
    expect(sim.state.combo).toBe(0);
    expect(sim.state.notifications).toHaveLength(1);
  });

  it('garde les chiffres tapés quand on baisse le téléphone pour esquiver', () => {
    const [sim, { code }] = reading('login-code');
    const [first, second, third, fourth] = code!.digits;
    sim.pressKey(first!);
    sim.pressKey(second!);
    sim.handleGesture('swipeDown');
    run(sim, 0.5);
    sim.pressKey(third!); // téléphone baissé : on ne tape rien
    expect(code!.typed).toBe(2);
    raisePhone(sim);
    sim.pressKey(third!);
    sim.pressKey(fourth!);
    expect(sim.state.stats.notificationsAnswered).toBe(1);
  });

  it('ignore un tap à côté des touches, mais un swipe abandonne le code', () => {
    const [sim] = reading('login-code');
    sim.handleGesture('tap');
    sim.handleGesture('longPress');
    expect(sim.state.stress).toBe(0);
    expect(sim.state.notifications).toHaveLength(1);
    sim.handleGesture('swipeLeft');
    expect(sim.state.notifications).toHaveLength(0);
    expect(sim.state.stats.notificationsWrong).toBe(1);
  });

  it('une touche ne fait rien sur une notification sans code', () => {
    const [sim] = reading('mom-dinner');
    sim.pressKey('4');
    expect(sim.state.notifications).toHaveLength(1);
    expect(sim.state.stress).toBe(0);
  });
});

describe('batterie faible', () => {
  it('ranger le téléphone est la bonne réponse', () => {
    const [sim] = reading('battery-low');
    sim.handleGesture('swipeDown');
    run(sim, 0.3);
    expect(sim.state.phone.position).toBe('down');
    expect(sim.state.stats.notificationsAnswered).toBe(1);
  });

  it("ne compte pas tant qu'une autre notification est au-dessus", () => {
    const [sim] = reading('mom-dinner');
    sim.spawnNotification('battery-low');
    sim.handleGesture('swipeDown');
    expect(sim.state.notifications).toHaveLength(2);
    expect(sim.state.stats.notificationsAnswered).toBe(0);
  });
});
