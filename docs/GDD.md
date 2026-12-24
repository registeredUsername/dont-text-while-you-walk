# Game Design Document

Le GDD complet (vision, contrôles, notifications, obstacles, progression, direction artistique,
plateformes, architecture, roadmap et **questions ouvertes à trancher**) est tenu dans un
document partagé, plus pratique pour commenter à plusieurs :

**→ [Don't Text While You Walk : Game Design Document](https://claude.ai/artifact/RCfe2xxvvoAK3ACiScVuTQ)**
(demander l'accès à Christophe).

Quand une version est figée (fin d'un jalon), l'exporter en Markdown depuis le menu du document
et remplacer ce fichier, pour garder l'historique dans Git.

## Résumé des règles implémentées dans le prototype

Ces règles sont dans `src/core/` et couvertes par `tests/simulation.test.ts`,
`tests/notifications.test.ts`, `tests/tutorial.test.ts` et `tests/pause.test.ts`.

- **Deux états du téléphone**, baissé et levé, avec 150 ms de transition. Téléphone levé, la
  rue proche est cachée : seule une bande lointaine, assombrie, et des alertes (« Attention la vitre ! »)
  restent visibles.
- **Le même geste change de sens** : téléphone baissé, ← → change de couloir, ↓ fait se
  baisser et tap fait sauter. Téléphone levé, ← → / tap / appui long répondent à la
  notification du dessus.
- **3 couloirs**. Obstacles « dodge » (changer de couloir), « duck » (se baisser, toute la
  largeur, à hauteur de tête), « jump » (sauter, au ras du sol, ou contourner s'il reste un
  couloir libre), bonus « collect » (café = +1 vie, Wi-Fi = -5 stress). Se baisser fait
  descendre la caméra, sauter la fait monter : la vitre passe au-dessus, la laisse en dessous.
- **3 vies**, perdues par collision ou par jauge de stress pleine (10). 1,5 s d'invulnérabilité
  après un choc, qui fait aussi baisser le téléphone.
- **Notifications** : durée de vie, bonne réponse, stress si ignorée ou mauvaise réponse.
  5 en attente au maximum. Une vie regagnée toutes les 10 bonnes réponses d'affilée.
- **Réponses en plusieurs temps** : une photo se like en deux taps rapprochés (0,4 s), un tap seul ne
  compte pas. Un code se recopie chiffre par chiffre sur un pavé mélangé. Les chiffres justes restent
  quand on baisse le téléphone pour esquiver, un chiffre faux efface tout, casse le combo et stresse.
  Swiper un code revient à l'abandonner. « Batterie faible » : la bonne réponse est de ranger le
  téléphone.
- **Score** : distance + notifs × combo (x1, x2, x3, x5) + bonus de frôlement (esquive au
  dernier moment).
- **Difficulté** par ville (vitesse, densité, fréquence des notifs) sur une courbe de 2 à 3 min.
- **Tutoriel** à la première partie : esquiver, se baisser, sauter, lever, répondre, baisser,
  esquiver encore. Un geste à la fois, la rue s'arrête tant qu'il n'est pas fait. Rien n'y compte, et
  la courbe de difficulté ne démarre qu'après.
- **Pause** : tout se fige, les gestes sont ignorés, et la partie repart après « 3, 2, 1 ».
- **Jamais de mur infranchissable** : le directeur vérifie qu'il reste un couloir libre au
  moment où les obstacles arrivent, y compris ceux qui marchent vers le joueur.
