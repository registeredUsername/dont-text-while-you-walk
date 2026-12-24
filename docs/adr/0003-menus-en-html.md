# 0003. Menus en HTML, posés sur le jeu

- Date : 2026-12-24
- Statut : acceptée (complète [0001](0001-tech-stack.md) et [0002](0002-three-js-sous-phaser.md))

## Contexte

Le menu tenait en quelques boutons Phaser. Il devient le téléphone du joueur, avec ses applis : un
plan des villes, des records, un album, des réglages, un guide d'installation. Il faut des listes qui
défilent, du texte long et net, des boutons qu'un lecteur d'écran sait annoncer.

| Option          | Pour                                                    | Contre                                                                   |
| --------------- | ------------------------------------------------------- | ------------------------------------------------------------------------ |
| Phaser          | un seul outil                                           | défilement, retours à la ligne et accessibilité à écrire à la main       |
| React ou Preact | habituel pour des écrans                                | une dépendance et une façon de penser de plus, pour une dizaine de pages |
| HTML et CSS nus | tout ce qui manque à Phaser est déjà dans le navigateur | un second système d'affichage à côté de Phaser                           |

## Décision

- Les menus, l'intro, la fin et les annonces en pleine partie sont en **HTML et CSS**, dans `src/ui`.
- Ils vivent dans un calque posé sur le jeu et mis à la même échelle : 1 px y vaut 1 px du jeu. Une
  page HTML se cale donc au pixel près sur le téléphone dessiné par Phaser.
- Pas de framework : une fonction `h(balise, attributs, ...enfants)` suffit (`src/ui/dom.ts`).
- **Pendant la partie, Phaser garde tout** ce qui bouge à chaque image : téléphone, notifications,
  HUD, mains. Une page n'appelle jamais la simulation, c'est la scène qui fait le lien.

## Conséquences

- Texte net sur tous les écrans, défilement et boutons du navigateur, lecture d'écran possible.
- Deux façons de dessiner : le téléphone existe en Phaser (`PhoneView`) et en HTML (`Phone`). Leurs
  mesures viennent toutes de `src/render/layout.ts`.
- Phaser écoute les touchers de toute la page. Le calque les arrête (`src/ui/layer.ts`), sinon un
  bouton HTML activerait aussi le bouton du jeu qui se trouve dessous.
- `src/ui` n'est pas testé automatiquement. Ce qui se calcule reste dans `src/core`, avec ses tests.
- À revoir si les pages se mettent à dépendre les unes des autres : un petit framework deviendrait
  alors rentable.
