import { Capacitor } from '@capacitor/core';

/**
 * Installer le jeu sur le téléphone, depuis le navigateur.
 *
 * - `prompt` : le navigateur sait le faire sur demande (Chrome sur Android).
 * - `ios` : seul le joueur peut le faire, depuis le menu Partager. On lui montre comment.
 * - `menu` : Android, tant que le navigateur ne propose rien. C'est dans son menu ⋮.
 * - null : déjà installé, sur ordinateur, dans l'app native, ou dans une page qui en contient une autre.
 */
export type InstallPath = 'prompt' | 'ios' | 'menu' | null;

/** Événement propre à Chrome, absent des types du DOM. */
interface InstallPromptEvent extends Event {
  prompt(): Promise<void>;
  readonly userChoice: Promise<{ outcome: 'accepted' | 'dismissed' }>;
}

let offer: InstallPromptEvent | undefined;
let installed = false;
let onChange: (() => void) | undefined;

/** À appeler dès le chargement de la page : le navigateur ne propose qu'une fois. */
export function watchInstall(): void {
  window.addEventListener('beforeinstallprompt', (event) => {
    event.preventDefault(); // pas de bannière du navigateur : le jeu a son propre bouton
    offer = event as InstallPromptEvent;
    onChange?.();
  });
  window.addEventListener('appinstalled', () => {
    installed = true;
    offer = undefined;
    onChange?.();
  });
}

/** Prévient quand l'installation devient possible, ou vient de se faire. */
export function onInstallChange(callback: (() => void) | undefined): void {
  onChange = callback;
}

export function installPath(): InstallPath {
  if (installed || isStandalone() || Capacitor.isNativePlatform()) return null;
  if (window.top !== window.self || !matchMedia('(pointer: coarse)').matches) return null;
  if (offer) return 'prompt';
  const { userAgent, maxTouchPoints } = navigator;
  // Un iPad se présente comme un Mac, mais un Mac n'a pas d'écran tactile.
  if (/iPhone|iPad|iPod/.test(userAgent) || (/Mac/.test(userAgent) && maxTouchPoints > 1)) {
    return 'ios';
  }
  return /Android/.test(userAgent) ? 'menu' : null;
}

/** Ouvre la fenêtre d'installation du navigateur. Vrai si le joueur accepte. */
export async function promptInstall(): Promise<boolean> {
  if (!offer) return false;
  const { prompt, userChoice } = { prompt: offer.prompt.bind(offer), userChoice: offer.userChoice };
  offer = undefined; // le navigateur n'accepte qu'un appel par proposition
  await prompt();
  const { outcome } = await userChoice;
  installed = outcome === 'accepted';
  onChange?.();
  return installed;
}

/**
 * Garde le jeu sur l'appareil, pour jouer sans réseau, et range la nouvelle version s'il y en a une. Voir
 * src/offline/sw.js. À appeler quand la première ville est chargée : elle passe avant le reste.
 */
export function playOffline(): void {
  const web = import.meta.env.PROD && !Capacitor.isNativePlatform();
  if (!web || window.top !== window.self || !('serviceWorker' in navigator)) return;
  navigator.serviceWorker.register('./sw.js').then(
    // Seul, le navigateur ne regarde qu'une fois le jeu fermé. Sans réseau, on garde ce qu'on a.
    (registration) => registration.update().catch(() => undefined),
    (error: unknown) => console.warn('Le jeu ne pourra pas se lancer sans réseau', error),
  );
}

function isStandalone(): boolean {
  const modes = ['standalone', 'fullscreen', 'minimal-ui'];
  return (
    modes.some((mode) => matchMedia(`(display-mode: ${mode})`).matches) ||
    (navigator as { standalone?: boolean }).standalone === true
  );
}
