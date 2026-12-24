/**
 * Service worker : il garde le jeu entier sur l'appareil, pour jouer sans réseau. Ce fichier est un
 * modèle. Au build, `vite.config.ts` y écrit la version et la liste des fichiers.
 *
 * La page passe par le réseau quand il y en a : une nouvelle version se voit dès le lancement. Les
 * autres fichiers viennent d'ici, et seuls ceux qui ont changé sont téléchargés à nouveau.
 */
const VERSION = '__VERSION__';
/** Chemin de chaque fichier → empreinte de son contenu. */
const FILES = /* __FILES__ */ {};

const CACHE = 'dtwyw';
const PAGE_TIMEOUT_MS = 2500;
const scope = new URL(self.registration.scope);

/** Sous quel nom un fichier est rangé : son empreinte dit s'il faut le retélécharger. */
const slot = (path) => new URL(`${path}?empreinte=${FILES[path]}`, scope).href;

self.addEventListener('install', (event) => {
  event.waitUntil(download().then(() => self.skipWaiting()));
});

self.addEventListener('activate', (event) => {
  event.waitUntil(tidy().then(() => self.clients.claim()));
});

self.addEventListener('fetch', (event) => {
  const { request } = event;
  const url = new URL(request.url);
  if (request.method !== 'GET' || url.origin !== scope.origin) return;
  if (request.mode === 'navigate') event.respondWith(openPage(request));
  else {
    const path = decodeURIComponent(url.pathname.slice(scope.pathname.length));
    // Un modèle demandé par une autre version du jeu (?v=...) n'est pas le nôtre.
    const version = url.searchParams.get('v');
    if (FILES[path] && (version === null || version === VERSION)) {
      event.respondWith(caches.match(slot(path)).then((kept) => kept ?? fetch(request)));
    }
  }
});

async function download() {
  const cache = await caches.open(CACHE);
  await Promise.all(
    Object.keys(FILES).map(async (path) => {
      if (await cache.match(slot(path))) return;
      const response = await fetch(new URL(path, scope), { cache: 'no-cache' });
      if (!response.ok) throw new Error(`${response.status} ${path}`);
      await cache.put(slot(path), response);
    }),
  );
}

/** Jette les fichiers des versions précédentes. */
async function tidy() {
  const cache = await caches.open(CACHE);
  const wanted = new Set(Object.keys(FILES).map(slot));
  const requests = await cache.keys();
  await Promise.all(requests.filter(({ url }) => !wanted.has(url)).map((r) => cache.delete(r)));
}

async function openPage(request) {
  const kept = () => caches.match(slot('index.html'));
  const timeout = new Promise((resolve) => setTimeout(resolve, PAGE_TIMEOUT_MS));
  try {
    const response = await Promise.race([fetch(request), timeout]);
    if (response?.ok) return response;
    return (await kept()) ?? response ?? (await fetch(request));
  } catch (error) {
    const page = await kept();
    if (page) return page;
    throw error;
  }
}
