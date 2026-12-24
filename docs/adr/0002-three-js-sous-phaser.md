# 0002. Rue en 3D : three.js sous Phaser, plutôt que Godot

- Date : 2026-12-24
- Statut : acceptée (complète [0001](0001-tech-stack.md), dont elle lève la limite « pas de vraie 3D »)

## Contexte

La direction visuelle se précise : une rue low-poly façon jouet, en vraie 3D. Pour ce cas, l'ADR
0001 prévoyait de changer de moteur, avec Godot 4 comme candidat. Les besoins de départ n'ont pas
bougé : tester en ouvrant un lien sur son téléphone, travailler à plusieurs sur des fichiers
texte, sortir un jour sur iOS et Android, coût nul.

Ce que le jeu demande à la 3D reste modeste : une rue qui défile, une dizaine d'objets simples, une
caméra sur rails. Pas de physique, pas d'éclairage complexe, pas de squelettes.

| Option               | Pour                                                | Contre                                                                                                                                    |
| -------------------- | --------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------- |
| Godot 4              | vrai moteur 3D avec éditeur, meilleur en app native | `src/core`, validation du contenu et tests à réécrire en GDScript (un projet C# ne s'exporte pas vers le web), nouvel outil pour l'équipe |
| three.js seul        | un seul canvas                                      | téléphone, HUD, menus et gestes à refaire                                                                                                 |
| three.js sous Phaser | une seule vue à remplacer                           | deux canvas WebGL superposés                                                                                                              |

Sur Godot : [export web, documentation officielle](https://docs.godotengine.org/en/latest/tutorials/export/exporting_for_web.html)
(consultée le 24 décembre 2026).

## Décision

- La rue est une scène **three.js** affichée sous le canvas, devenu transparent, de Phaser. Phaser
  garde les menus, le téléphone, le HUD, les alertes et les gestes.
- `StreetView` garde son interface (`update`, `flash`). `src/core` ne change pas.
- La caméra 3D reproduit la perspective de `src/render/layout.ts` : ce qui a été réglé au ressenti
  reste valable.
- Les modèles sont générés par des **scripts Blender** (`bpy`) gardés dans le repo, et exportés en
  `.glb` sans texture ni matériau, avec une couleur par face.

## Conséquences

- Playtest par lien, CI, déploiement et Capacitor ne changent pas.
- Poids : environ 160 Ko de JavaScript en plus (compressé) et 1,5 Mo de modèles pour deux villes.
- Un modèle se relit en PR comme du code, et se régénère à l'identique. Un `.glb` dessiné à la main
  dans Blender marche aussi, s'il n'a que des couleurs de sommets.
- Budget d'une scène chargée : une trentaine d'appels de dessin, 130 000 triangles à Genève et à New
  York, 160 000 à Paris. Mesuré le 24 décembre 2026 sur un Fairphone 4 (milieu de gamme de 2021), avant
  Paris : jamais sous 59 images par seconde.
- À revoir si le jeu a besoin de personnages à squelette, de physique ou d'ombres dynamiques, ou si
  un téléphone de milieu de gamme ne tient pas 60 images par seconde une fois le décor allégé.
