import Phaser from 'phaser';
import { watchAudio } from '@/platform/audio';
import { VIEW } from '@/render/layout';
import { BootScene } from '@/scenes/BootScene';
import { GameOverScene } from '@/scenes/GameOverScene';
import { GameScene } from '@/scenes/GameScene';
import { MenuScene } from '@/scenes/MenuScene';
import { PauseScene } from '@/scenes/PauseScene';
import { SettingsScene } from '@/scenes/SettingsScene';
import './style.css';

watchAudio();

const game = new Phaser.Game({
  type: Phaser.AUTO,
  parent: 'game',
  // La rue est dessinée par three.js sous ce canvas (voir src/render/street3d/Stage.ts).
  transparent: true,
  scale: {
    mode: Phaser.Scale.FIT,
    autoCenter: Phaser.Scale.CENTER_BOTH,
    width: VIEW.width,
    height: VIEW.height,
  },
  input: { activePointers: 2 },
  // Bruitages et musique ont déjà leur contexte audio (src/platform/audio.ts) : un seul suffit.
  audio: { noAudio: true },
  // Dans cet ordre à l'écran : la pause se pose sur la partie.
  scene: [BootScene, MenuScene, SettingsScene, GameScene, PauseScene, GameOverScene],
});

// Accès depuis la console du navigateur pour débugger : window.__game
if (import.meta.env.DEV) (window as unknown as { __game: Phaser.Game }).__game = game;
