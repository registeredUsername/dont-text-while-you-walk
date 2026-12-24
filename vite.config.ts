import { execSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { globSync, readFileSync, writeFileSync } from 'node:fs';
import { join, sep } from 'node:path';
import { fileURLToPath, URL } from 'node:url';
import { defineConfig, type Plugin } from 'vite';
import { qrcode } from 'vite-plugin-qrcode';

const pkg = JSON.parse(readFileSync(new URL('./package.json', import.meta.url), 'utf8')) as {
  version: string;
};

function commitHash(): string {
  if (process.env.GITHUB_SHA) return process.env.GITHUB_SHA.slice(0, 7);
  try {
    return execSync('git rev-parse --short HEAD', { stdio: ['ignore', 'pipe', 'ignore'] })
      .toString()
      .trim();
  } catch {
    return 'dev';
  }
}

const COMMIT = commitHash();

/**
 * Le jeu sans réseau : complète src/offline/sw.js avec la liste des fichiers du build, et l'empreinte
 * de chacun. Rien à tenir à jour à la main.
 */
function offline(): Plugin {
  return {
    name: 'offline',
    apply: 'build',
    writeBundle({ dir = 'dist' }) {
      const digest = (data: Buffer): string =>
        createHash('sha256').update(data).digest('hex').slice(0, 12);
      const files = globSync('**/*.*', { cwd: dir })
        .filter((path) => path !== 'sw.js')
        .sort()
        .map((path) => [path.split(sep).join('/'), digest(readFileSync(join(dir, path)))]);
      const template = readFileSync(new URL('./src/offline/sw.js', import.meta.url), 'utf8');
      const worker = template
        .replace('__VERSION__', COMMIT)
        .replace('/* __FILES__ */ {}', JSON.stringify(Object.fromEntries(files)));
      writeFileSync(join(dir, 'sw.js'), worker);
    },
  };
}

export default defineConfig({
  define: {
    __APP_VERSION__: JSON.stringify(pkg.version),
    __COMMIT__: JSON.stringify(COMMIT),
  },
  // Chemins relatifs : le build marche sur GitHub Pages (sous-dossier) et dans Capacitor.
  base: './',
  resolve: {
    alias: { '@': fileURLToPath(new URL('./src', import.meta.url)) },
  },
  server: {
    // Expose le serveur sur le réseau local pour tester sur un vrai téléphone.
    host: true,
    port: 5173,
  },
  preview: { host: true, port: 4173 },
  // Affiche un QR code dans le terminal : scanne-le avec ton téléphone.
  plugins: [qrcode(), offline()],
  build: {
    target: 'es2022',
    chunkSizeWarningLimit: 2500, // Phaser pèse ~1,5 Mo et three.js ~0,6 Mo, c'est normal.
  },
});
