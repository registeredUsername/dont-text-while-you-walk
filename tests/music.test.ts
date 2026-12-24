import { describe, expect, it } from 'vitest';
import { GAME_CONFIG } from '@/config/gameConfig';
import { Simulation } from '@/core/Simulation';
import type { GameState } from '@/core/types';
import { harmonyBelow } from '@/music/Band';
import { MENU_MOOD, moodOf } from '@/music/mood';
import { getTune, midiOf, readBar, TUNES } from '@/music/tunes';
import { content, QUIET } from './helpers';

const tunes = Object.entries(TUNES);

describe('partitions', () => {
  it.each(tunes)('%s : toutes les mesures sont complètes', (_, def) => {
    for (const [name, { chords, melody, bass }] of Object.entries(def.sections)) {
      expect(melody, `section ${name}`).toHaveLength(chords.length);
      expect(bass, `section ${name}`).toHaveLength(chords.length);
      for (const bar of [...melody, ...bass]) expect(readBar(bar), bar).toHaveLength(def.steps);
    }
    const rhythms = [
      ...def.comping,
      ...Object.values(def.drums.base),
      ...Object.values(def.drums.full),
    ];
    for (const bar of rhythms) expect(readBar(bar), bar).toHaveLength(def.steps);
  });

  it.each(tunes)('%s : une note tenue appartient à son accord', (cityId, def) => {
    const { steps } = getTune(cityId);
    const bars = def.form.flatMap((name) => def.sections[name]!.chords);
    steps.forEach(({ index, chord, melody, melodyLength }, i) => {
      if (!melody || melodyLength < def.steps / 2) return;
      const names = bars[Math.floor(i / def.steps)]!.split(' ');
      const name = names[Math.floor((index * names.length) / def.steps)]!;
      const root = midiOf(`${/^[A-G][#b]?/.exec(name)![0]}4`);
      // L'accompagnement laisse parfois la fondamentale et la quinte à la basse.
      const tones = [...chord, root, root + 7].map((note) => note % 12);
      expect(tones, `mesure ${Math.floor(i / def.steps) + 1}, accord ${name}`).toContain(
        melody % 12,
      );
    });
  });

  it('chaque ville a son air, une ville sans air emprunte celui de Genève', () => {
    for (const cityId of content.cityOrder) expect(TUNES[cityId], cityId).toBeDefined();
    expect(getTune('atlantide')).toBe(getTune('geneva'));
  });

  it('lit les notes, et refuse une faute de frappe', () => {
    expect(['A4', 'C4', 'Bb3', 'F#4'].map(midiOf)).toEqual([69, 60, 58, 66]);
    expect(() => midiOf('H4')).toThrow(/Note illisible/);
  });

  it("harmonise la mélodie avec une note de l'accord, plus bas", () => {
    const chord = ['G3', 'C4', 'E4'].map(midiOf);
    expect(harmonyBelow(midiOf('C5'), chord)).toBe(midiOf('G4'));
    expect(harmonyBelow(midiOf('B4'), chord)).toBe(midiOf('G4'));
  });
});

describe('ambiance', () => {
  const state = (change: Partial<GameState> = {}): GameState =>
    Object.assign(new Simulation(content, 'geneva', 1, QUIET).state, change);

  it("en début de partie, on entend la rue et rien d'autre", () => {
    expect(moodOf(state(), 1)).toMatchObject({
      pace: 0,
      street: 1,
      muffle: 0,
      ringtone: 0,
      guests: 0,
      nerves: 0,
      heartbeat: 0,
      collapse: false,
    });
  });

  it('accélère avec le joueur', () => {
    expect(moodOf(state({ difficulty: 0.5 }), 1).pace).toBe(0.5);
    expect(moodOf(state({ difficulty: 1 }), 1).pace).toBe(1);
  });

  it("l'expresso ralentit aussi l'orchestre, la trottinette le presse", () => {
    const boost = (id: 'espresso' | 'scooter') => ({ id, remaining: 3, total: 6 });
    const at = (change: Partial<GameState>): number =>
      moodOf(state({ difficulty: 0.5, ...change }), 1).pace;
    expect(at({ boost: boost('espresso') })).toBeLessThan(0);
    expect(at({ boost: boost('scooter') })).toBeGreaterThan(at({}));
  });

  it("téléphone levé, la rue s'étouffe et la mélodie passe au téléphone", () => {
    const mood = moodOf(state({ phone: { position: 'up', progress: 1 } }), 1);
    expect(mood.muffle).toBeGreaterThan(0.5);
    expect(mood.street).toBeLessThan(1);
    expect(mood.ringtone).toBe(1);
  });

  it('un musicien de plus à chaque palier de combo', () => {
    const { comboMultipliers } = GAME_CONFIG.score;
    expect(comboMultipliers.map((m) => moodOf(state(), m).guests)).toEqual([0, 1, 2, 3]);
  });

  it("le stress ne s'entend qu'à partir d'un certain niveau", () => {
    const { max } = GAME_CONFIG.stress;
    expect(moodOf(state({ stress: max * 0.2 }), 1).nerves).toBe(0);
    expect(moodOf(state({ stress: max * 0.6 }), 1).nerves).toBeGreaterThan(0);
    expect(moodOf(state({ stress: max }), 1).nerves).toBeCloseTo(1);
  });

  it("un cœur bat quand il ne reste qu'une vie", () => {
    expect(moodOf(state({ lives: 2 }), 1).heartbeat).toBe(0);
    expect(moodOf(state({ lives: 1 }), 1).heartbeat).toBe(1);
  });

  it('en pause et pendant le compte à rebours, tout est étouffé', () => {
    const tense = { lives: 1, stress: 9 };
    for (const mood of [
      moodOf(state({ ...tense, paused: true }), 5),
      moodOf(state({ ...tense, resumeIn: 1 }), 5),
    ]) {
      expect(mood).toMatchObject({ muffle: 1, ringtone: 0, nerves: 0, heartbeat: 0 });
    }
  });

  it('à la chute, il ne reste que la sonnerie du téléphone', () => {
    const mood = moodOf(state({ over: true, lives: 0 }), 1);
    expect(mood).toMatchObject({ collapse: true, street: 0, heartbeat: 0 });
    expect(mood.ringtone).toBeGreaterThan(0);
  });

  it("au menu, l'air est plus lent que dans la rue", () => {
    expect(MENU_MOOD.pace).toBeLessThan(0);
  });
});
