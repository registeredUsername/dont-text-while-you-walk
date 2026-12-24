"""Les mains du joueur, autour du téléphone. Elles sont photographiées de face par le jeu.

Ici 1 unité = 100 pixels du jeu (le téléphone fait 5,6 unités de large, voir PHONE dans layout.ts).
Origine de chaque pièce :
  arm, thumb  bord gauche du téléphone, à hauteur de prise
  fingers     bord droit du téléphone, à hauteur de prise
  pointer     bout de l'index droit
"""

from palette import *
from toykit import Part, shade

HAND = 0xEBB48A
NAIL = 0xFAD9C2
SLEEVE = 0x4C7FBF
CUFF = 0xF4EFE4


def finger(part, points, r, tip_r=None, color=HAND):
    """Un doigt : un tuyau arrondi aux articulations. `points` va de la paume au bout."""
    path = [(x, y, z) for x, z, y in points]
    part.tube(path, r, color, sides=12)
    for p in path[:-1]:
        part.ball(r * 0.985, p, color, sub=2)
    part.ball(tip_r or r, path[-1], color, sub=2)


def nail(part, x, y, z, r, turn=0):
    part.ball(r, (x, y, z), NAIL, scale=(0.74, 0.3, 1), sub=2, rot=(0, turn, 0))


def sleeve(part, a, b, r):
    """Poignet, revers et manche, de `a` vers `b` (x, z)."""
    (ax, az), (bx, bz) = a, b
    at = lambda t: (ax + (bx - ax) * t, 0.6, az + (bz - az) * t)
    part.tube([at(0), at(0.2)], r * 0.72, HAND, sides=12)
    part.tube([at(0.12), at(0.24)], r * 1.04, CUFF, sides=12)
    part.tube([at(0.22), at(1)], r, SLEEVE, sides=12)


def holding_hand():
    """Main gauche : la paume passe derrière le téléphone, le pouce et les doigts reviennent devant."""
    arm = Part("arm")
    arm.ball(1.15, (0.15, 0.6, -1.7), HAND, scale=(0.95, 0.6, 1.25), sub=2)
    sleeve(arm, (-0.1, -2.6), (-0.75, -9.5), 1.05)

    thumb = Part("thumb")
    finger(thumb, [(-0.72, -1.9, 0.3), (-0.42, -0.6, 0.1), (-0.1, 0.25, 0), (0.0, 0.85, 0)], 0.42)
    nail(thumb, 0.02, -0.36, 0.95, 0.27, turn=8)

    fingers = Part("fingers")
    for z, reach, r in (
        (1.18, -0.1, 0.37),
        (0.4, -0.22, 0.4),
        (-0.4, -0.18, 0.39),
        (-1.16, -0.02, 0.34),
    ):
        finger(fingers, [(1.5, z - 0.16, 0.7), (0.62, z - 0.04, 0.2), (reach, z, 0)], r)
    return [arm, thumb, fingers]


def pointing_hand():
    """Main droite vue de dos, index tendu : elle swipe et tape à la place du joueur."""
    p = Part("pointer")
    finger(p, [(0.98, -2.1, 0.4), (0.74, -1.3, 0.1), (0.36, -0.6, -0.05), (0.05, -0.16, 0)], 0.3)
    nail(p, 0.07, -0.28, -0.16, 0.19, turn=-24)
    p.box(1.72, 0.9, 1.6, (1.6, 0.5, -3.5), HAND, bevel=0.4, rot=(0, -14, 0), top=(0.96, 0.9))
    for x, z, y in (
        (1.45, -2.02, 0.32),
        (1.93, -2.12, 0.34),
        (2.32, -2.38, 0.38),
    ):  # doigts repliés
        p.ball(0.35, (x, y, z), shade(HAND, 0.96), scale=(0.84, 1, 1), sub=2)
    finger(p, [(1.02, -3.1, 0.2), (0.66, -2.5, 0), (0.72, -1.95, 0.05)], 0.27)  # pouce
    sleeve(p, (1.75, -3.2), (3.9, -8.6), 0.95)
    return [p]


def lost_phone():
    """Le téléphone qui échappe au joueur (en mètres, origine au centre), avec ses notifications."""
    p = Part("body")
    p.box(0.3, 0.05, 0.6, (0, 0, -0.3), 0x15171C, bevel=0.03)
    p.front(0, -0.275, 0.268, 0.55, 0xF2F2F5, y=-0.026)
    p.front(0, 0.225, 0.08, 0.022, 0x15171C, y=-0.028)
    for z, color in ((0.105, 0xE76F51), (-0.015, 0x3C7FD6), (-0.135, 0x2A9D8F)):
        p.front(0, z, 0.236, 0.1, 0xFFFFFF, y=-0.028)
        p.front(-0.085, z + 0.028, 0.044, 0.044, color, y=-0.03)
        p.front(0.03, z + 0.056, 0.13, 0.014, 0x3A3F4B, y=-0.03)
        p.front(0.02, z + 0.026, 0.11, 0.012, 0xB9BECB, y=-0.03)
    p.box(0.1, 0.012, 0.1, (-0.07, 0.03, 0.16), 0x2B2F3A, bevel=0.01)  # objectifs, au dos
    return [p]


MODELS = {
    "player/hands": lambda: [[*holding_hand(), *pointing_hand()]],
    "player/phone": lambda: [lost_phone()],
}
