import { STRINGS } from '@/i18n/fr';
import { installPath, promptInstall } from '@/platform/install';
import { drawing, h } from '../dom';
import { ICONS, type IconName } from '../icons';
import { button } from '../widgets';

const { install } = STRINGS;
const ICON = `${import.meta.env.BASE_URL}icons/icon-192.png`;

/** La proposition d'installer, sur l'écran d'accueil du jeu. */
export function installBanner(onOpen: () => void, onDismiss: () => void): HTMLElement {
  return h(
    'section',
    { class: 'card install-banner' },
    h('img', { src: ICON, alt: '', width: 84, height: 84 }),
    h('p', {}, h('strong', {}, install.title), install.short),
    button(install.action, onOpen, { look: 'main', small: true }),
    h(
      'button',
      { class: 'dismiss', 'aria-label': install.later, onclick: onDismiss },
      drawing(ICONS.close),
    ),
  );
}

/**
 * La page d'installation. Sur Android, le bouton installe. Sur iPhone, seul le joueur peut le faire :
 * on lui montre où. `onDone` : il continue sans, ou c'est installé.
 */
export function installPage(onDone: () => void): HTMLElement {
  const content = h('div', { class: 'install' });
  const pitch = (): void => {
    const act = async (): Promise<void> => {
      if (installPath() !== 'prompt') return guide();
      if (await promptInstall()) celebrate();
    };
    content.replaceChildren(
      h('img', { class: 'app-icon', src: ICON, alt: '', width: 168, height: 168 }),
      h('h1', {}, install.title),
      h(
        'ul',
        { class: 'perks' },
        ...install.perks.map((perk) => h('li', {}, drawing(ICONS.check), perk)),
      ),
      button(install.action, () => void act(), { look: 'main', icon: 'install' }),
      h('button', { class: 'link', onclick: onDone }, install.later),
    );
  };
  const guide = (): void => {
    const steps = installPath() === 'ios' ? install.ios : install.android;
    content.replaceChildren(
      h('h1', {}, install.guideTitle),
      h(
        'ol',
        { class: 'steps' },
        ...steps.map(({ icon, text }) =>
          h('li', {}, drawing(ICONS[icon as IconName]), h('span', {}, text)),
        ),
      ),
      h('p', { class: 'note' }, installPath() === 'ios' ? install.iosNote : install.androidNote),
      h('button', { class: 'link', onclick: onDone }, install.later),
    );
  };
  const celebrate = (): void => {
    content.replaceChildren(
      h('img', { class: 'app-icon', src: ICON, alt: '', width: 168, height: 168 }),
      h('h1', {}, install.doneTitle),
      h('p', { class: 'note' }, install.done),
      button(install.continue, onDone, { look: 'main' }),
    );
  };
  pitch();
  return content;
}
