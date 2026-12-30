# Roadmap

Premier objectif, atteint : savoir si le dilemme écran/rue est amusant, avec des carrés gris. Depuis, le
jeu fait le tour du monde en sept villes, et se termine sur la Lune. La suite dépend de ce qu'en disent
ceux qui y jouent.

| Jalon                    | Contenu                                                                                                   | Critère de passage                                                   | État                                                    |
| ------------------------ | --------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------- | ------------------------------------------------------- |
| **M0 Fondations**        | repo, CI, lien de playtest, prototype gris (3 couloirs, lever/baisser, 12 obstacles, 10 notifs, 2 villes) | tout le monde lance le jeu en local et sur son téléphone             | fait                                                    |
| **M1 Test du fun**       | réglage des gestes, courbe de difficulté, sons placeholders, playtests                                    | 10 personnes jouent sans explication, la majorité relance une partie | en cours : premiers retours bons                        |
| **M2 Tranche verticale** | Genève aboutie, direction artistique choisie, sons, « juice », tutoriel                                   | on serait fiers d'une vidéo de 30 s                                  | fait                                                    |
| **M3 Contenu**           | 7 villes et la Lune, campagne + infini, progression, cosmétiques, FR + EN                                 | 1 h de jeu sans répétition gênante                                   | villes, campagne et progression faites, reste l'anglais |
| **M4 Bêta**              | apps natives, TestFlight, test fermé Google Play (12 testeurs, 14 jours)                                  | aucun crash bloquant, fiches store prêtes                            |                                                         |
| **M5 Sortie**            | publication, page web, bande-annonce                                                                      |                                                                      |                                                         |

## Fait dans la version 0.4

- La Lune, dernière étape : trois niveaux, la pesanteur, un final où tout le monde revient, un monde secret
  en fromage, une valse au thérémine
- Une vraie fin
- Niveaux secrets : un parcours différent à chaque visite, trois cadeaux au bout, un souvenir par ville dans
  l'album
- Genève : le fond de la rade remplace le Cloud, un ouvrier et des panneaux de restaurant remplacent les
  lampadaires au milieu du trottoir
- Le code à recopier arrive plus tôt, avec une rue vide, et remet le stress à zéro
- Les entrées secrètes restent là tant qu'on marche dessus
- Un tap donné juste avant de retomber compte pour le saut suivant
- Le plan s'ouvre sur la ville où l'on en est
- Le premier lancement est plus rapide, et une mise à jour se range tout de suite pour jouer sans réseau

## Fait dans la version 0.3

- Tokyo, Mumbai, Rio et Le Caire : douze niveaux, quatre grands finals, quatre passages secrets, une
  soixantaine de messages, un air chacune
- Une règle nouvelle par ville : foule qui traverse, écran à essuyer, ballons, véhicules de derrière
- Une ville chargée à la fois : le jeu démarre plus vite et prend moins de mémoire
- La netteté baisse un peu quand le téléphone ralentit, et remonte ensuite
- Une difficulté qui monte par petites marches, de ville en ville, vérifiée par un test

## Fait dans la version 0.2

- Installation depuis le menu, jeu sans réseau, scores et progression gardés sur l'appareil
- Neuf niveaux, étoiles, déblocage des villes, mode infini avec ses meilleurs scores
- Intro et fin
- 86 nouveaux messages, dont des conversations qui dépendent des réponses
- Trois boosts, trois passages secrets, trois grands finals
- Paris

## À vérifier sur de vrais téléphones

- [ ] Installer le jeu sur un Android et sur un iPhone, le relancer en mode avion
- [ ] Fluidité à Paris (un ralentissement passager vu une fois sur un Fairphone 4) et au Caire, les
      deux rues les plus chargées
- [ ] iPhone : son, vibrations, encoche
- [ ] La difficulté monte-t-elle au bon rythme ? Elle est réglée avec des joueurs automatiques
- [ ] Comprend-on tout seul la foule qui traverse, l'écran mouillé, les ballons, les klaxons, la pesanteur ?
- [ ] Six secondes de rue vide suffisent-elles pour recopier un code, sans que ce soit trop facile ?
- [ ] Quel cadeau prend-on au bout d'un niveau secret, une fois qu'on a le souvenir ?
- [ ] Quelqu'un trouve-t-il un passage secret sans qu'on lui en parle ?

## À faire relire

- [ ] Chaque nouvelle ville, par quelqu'un qui y a vécu : ce qui sonne faux, ce qui sent le cliché
- [ ] Les enseignes en japonais et en arabe, par quelqu'un qui les lit

## Backlog

- [ ] Régler les seuils de swipe sur 3 téléphones différents
- [ ] Tester la variante « esquive possible téléphone levé, à l'aveugle »
- [x] Tutoriel des 30 premières secondes (un geste à la fois)
- [ ] Indicateur de couloir
- [x] Mains tenant le téléphone
- [x] Chutes : obstacles percutés, faux pas, chute finale
- [x] Écran de pause (et pause auto quand l'app passe en arrière-plan)
- [x] Notification « code 2FA » (séquence de taps) et « photo à liker » (double tap)
- [x] Sauter (tap téléphone baissé) : laisse de chien, barrière basse, flaque
- [x] Mode test : niveau de départ (Normal, Avancé, Chaos) et invincible dans le menu
- [x] Obstacle rapide : le trottineur de Paris
- [ ] Obstacle : feu rouge (arrêt ?)
- [x] Réglages : son, musique, vibrations, mode gaucher, moins de secousses
- [x] Musique contextuelle : un air par ville, qui suit la partie
- [ ] Vérifier que la musique ne lasse pas au bout de 10 parties (son validé sur un Fairphone 4)
- [x] Mesurer la fluidité sur un vrai téléphone : jamais sous 59 images/s sur un Fairphone 4
- [ ] Partager le score de fin de partie
- [ ] Version anglaise
- [ ] Analytics de playtest minimalistes (durée de partie, cause de mort), sans données personnelles
