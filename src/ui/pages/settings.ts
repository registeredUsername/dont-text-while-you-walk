import { STRINGS } from '@/i18n/fr';
import { resetProgress } from '@/platform/save';
import { loadSlowdowns } from '@/platform/slowdowns';
import {
  isTester,
  loadGodMode,
  loadStartLevelIndex,
  loadUnlockAll,
  saveGodMode,
  saveStartLevelIndex,
  saveUnlockAll,
  setTester,
  START_LEVELS,
} from '@/platform/testSettings';
import { h } from '../dom';
import { settingsList } from '../settings';
import { button, switchRow } from '../widgets';

const { settingsPage: words } = STRINGS;
/** Appuyer autant de fois sur la version ouvre les réglages de test, comme sur un vrai téléphone. */
const TAPS_TO_TEST = 7;

interface SettingsOptions {
  onLeftHanded: () => void;
  onIntro: () => void;
  /** Absent tant que le joueur n'a pas vu la fin par lui-même. */
  onEnding?: () => void;
  /** La progression vient d'être effacée. */
  onReset: () => void;
}

/** L'appli Réglages. */
export function settingsPage(options: SettingsOptions): HTMLElement {
  const { onLeftHanded, onIntro, onEnding, onReset } = options;
  const page = h('div', { class: 'settings' });
  let taps = 0;
  const version = h(
    'button',
    {
      class: 'version',
      onclick: () => {
        taps += 1;
        if (taps < TAPS_TO_TEST) return;
        setTester(!isTester());
        draw();
      },
    },
    `Version ${__APP_VERSION__} · ${__COMMIT__}`,
  );
  const draw = (): void => {
    taps = 0;
    page.replaceChildren(
      settingsList((key) => key === 'leftHanded' && onLeftHanded()),
      ...(isTester()
        ? [h('h2', { class: 'section' }, words.testing), testSettings(), slowdowns()]
        : []),
      h(
        'div',
        { class: 'eraser' },
        button(words.intro, onIntro, { small: true }),
        onEnding && button(words.ending, onEnding, { small: true }),
      ),
      eraser(onReset),
      version,
    );
  };
  draw();
  return page;
}

/** Démarrer directement dans une situation chargée, être invincible. */
function testSettings(): HTMLElement {
  const start = h('button', {
    class: 'switch',
    onclick: () => {
      saveStartLevelIndex((loadStartLevelIndex() + 1) % START_LEVELS.length);
      label();
    },
  });
  const label = (): void => {
    start.replaceChildren(
      h('span', { class: 'label' }, words.startLevel),
      h('span', { class: 'state' }, START_LEVELS[loadStartLevelIndex()]?.label ?? ''),
    );
  };
  label();
  return h(
    'div',
    { class: 'card switches' },
    start,
    switchRow(words.invincible, loadGodMode, () => saveGodMode(!loadGodMode())),
    switchRow(words.unlockAll, loadUnlockAll, () => saveUnlockAll(!loadUnlockAll())),
  );
}

/** Ce que le jeu a noté de ses propres ralentissements, le plus récent d'abord. */
function slowdowns(): HTMLElement {
  const lines = loadSlowdowns().map(({ place, time, fps }) => words.slowdown(place, time, fps));
  return h(
    'div',
    { class: 'card notes' },
    h('h2', {}, words.slowdowns),
    ...(lines.length > 0 ? lines : [words.noSlowdown]).map((line) => h('p', {}, line)),
  );
}

/** Effacer sa progression demande deux appuis. */
function eraser(onReset: () => void): HTMLElement {
  const zone = h('div', { class: 'eraser' });
  const ask = (): void =>
    zone.replaceChildren(button(words.erase, confirm, { look: 'plain', small: true }));
  const confirm = (): void =>
    zone.replaceChildren(
      h('p', {}, words.eraseWarning),
      button(words.eraseConfirm, () => (resetProgress(), onReset()), {
        look: 'danger',
        small: true,
      }),
      button(words.keep, ask, { look: 'plain', small: true }),
    );
  ask();
  return zone;
}
