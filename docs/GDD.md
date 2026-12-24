# Game Design Document

Le GDD complet (vision, contrôles, notifications, obstacles, progression, direction artistique,
plateformes, architecture, roadmap et **questions ouvertes à trancher**) est tenu dans un
document partagé, plus pratique pour commenter à plusieurs :

**→ [Don't Text While You Walk : Game Design Document](https://claude.ai/artifact/RCfe2xxvvoAK3ACiScVuTQ)**
(demander l'accès à Christophe).

Quand une version est figée (fin d'un jalon), l'exporter en Markdown depuis le menu du document
et remplacer ce fichier, pour garder l'historique dans Git.

## Résumé des règles implémentées

Ces règles sont dans `src/core/` et couvertes par les tests du dossier `tests/`.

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
- **Ce qui ne vient pas tout droit** : à Tokyo, la foule attend au bord puis traverse. À Rio, les ballons
  rebondissent, on saute ceux du bas et on passe sous ceux du haut. Au Caire, des véhicules doublent par
  le trottoir : un klaxon et des flèches au sol disent quel couloir quitter.
- **Écran sali** : à Mumbai, la mousson, les bâches et les poudres de Holi couvrent l'écran. Un glissement
  sur le côté l'essuie, et d'ici là on ne peut pas répondre.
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
- **Niveaux** : trois trajets par ville, chacun avec une arrivée et trois étoiles. Arriver, traiter une
  part des messages, ne bousculer personne. Les étoiles se gagnent en plusieurs fois. Finir un niveau
  ouvre le suivant, finir une ville ouvre la suivante et son mode infini.
- **Grand final** au bout de chaque ville : l'Escalade à Genève, le marathon à New York, la manif à
  Paris, un matsuri à Tokyo, Holi à Mumbai, le carnaval à Rio, une noce au Caire. La foule change sur les
  trente derniers pour cent du trajet.
- **Messages qui se répondent** : une réponse peut en amener une autre, et certains messages réagissent
  aux habitudes (trois soirées acceptées, cinq spams supprimés, quatre photos likées).
- **Boosts**, trouvés dans la rue une fois débloqués. Mode avion (2 étoiles, 8 s) : aucun message
  n'arrive, ceux qui attendent n'expirent plus, le stress baisse. Double expresso (5 étoiles, 6 s) : la
  rue avance deux fois moins vite, pas le joueur. Trottinette (8 étoiles, 6 s) : plus rapide, et tout ce
  qui gêne est balayé, sans perte ni points.
- **Passage secret**, un par trajet. Les barres de réseau baissent quand on approche. Genève : sauter sur
  la flaque qui bouillonne, puis sauter encore pendant le rebond. New York : pousser à gauche dans la
  bouche de métro. Paris : se baisser au-dessus de la plaque d'égout. Tokyo : passer sur le code à scanner
  avec le téléphone levé. Mumbai : danser sur la piste, de couloir en couloir. Rio : reprendre le ballon
  de la tête. Le Caire : suivre le chat dans ses virages. Il mène à vingt secondes sans messages ni danger,
  où l'on ramasse des points, +200 si l'on prend tout. Le détour ne compte ni dans le chemin ni dans la
  difficulté.
- **Tutoriel** à la première partie : esquiver, se baisser, sauter, lever, répondre, baisser,
  esquiver encore. Un geste à la fois, la rue s'arrête tant qu'il n'est pas fait. Rien n'y compte, et
  la courbe de difficulté ne démarre qu'après.
- **Pause** : tout se fige, les gestes sont ignorés, et la partie repart après « 3, 2, 1 ».
- **Jamais de mur infranchissable** : le directeur vérifie qu'il reste un couloir libre au
  moment où les obstacles arrivent, y compris ceux qui marchent vers le joueur, et que rien ne se trouve
  sur la route des véhicules qui doublent.
