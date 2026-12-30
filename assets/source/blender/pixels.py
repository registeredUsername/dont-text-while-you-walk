"""Le passage secret de Tokyo : un code à scanner, et l'intérieur d'une borne d'arcade.

Là-bas, le jeu dessine tout en gros pixels (voir `pixels` dans ambiences.ts) : ici, on n'empile que des
cubes, sans détail plus petit que dix centimètres.
"""

import random

from palette import *
from street import CHUNK, strip, write
from tokyo import PIXEL_CAT
from toykit import Part, shade

NIGHT, CYAN, MAGENTA, LIME = 0x1B1440, 0x35D6F0, 0xF0409A, 0x7CF25A

HEART = ("0110110", "1111111", "1111111", "0111110", "0011100", "0001000")
STAR = ("0001000", "0011100", "1111111", "0111110", "0111110", "1100011")
FACE = ("0111110", "1111111", "1011101", "1111111", "1100011", "0111110")
PHONE = ("111111", "100001", "101101", "100001", "101001", "100001", "111111")
CLOUD = ("00011100000", "01111110110", "11111111111", "11111111111")


def cubes(p, rows, x, y, z, k, color, depth=None):
    """Un dessin en cubes, vu de face. `x` : son milieu."""
    for r, row in enumerate(rows):
        run = 0
        for c, bit in enumerate(row + "0"):
            if bit == "1":
                run += 1
            elif run:
                at = (x + (c - run / 2 - len(row) / 2) * k, y, z + (len(rows) - 1 - r) * k)
                p.box(run * k, depth or k, k, at, color)
                run = 0


def qr_code():
    """Un code géant, peint sur le trottoir. Personne ne sait qui l'a mis là."""
    p = Part("body")
    rng = random.Random(7)
    n, size = 13, 0.94
    k = size / n
    y1 = 1.9  # étiré dans le sens de la marche : vu d'en haut du trottoir, il redevient carré
    s = y1 / n
    p.poly([(-size / 2, 0, 0.012), (size / 2, 0, 0.012), (size / 2, y1, 0.012), (-size / 2, y1, 0.012)], WHITE)
    corner = lambda i, j: (i < 5 and j < 5) or (i >= n - 5 and j >= n - 5) or (i < 5 and j >= n - 5)
    for i in range(1, n - 1):
        for j in range(1, n - 1):
            if corner(i, j) or rng.random() < 0.5:
                continue
            x, y = -size / 2 + i * k, j * s
            p.poly([(x, y, 0.018), (x + k, y, 0.018), (x + k, y + s, 0.018), (x, y + s, 0.018)], INK)
    for i, j in ((1, 1), (1, n - 4), (n - 4, n - 4)):
        for inset, color, z in ((0, INK, 0.018), (0.55, WHITE, 0.022), (1.05, INK, 0.026)):
            x0, y0 = -size / 2 + (i + inset) * k, (j + inset) * s
            w, d = (3 - 2 * inset) * k, (3 - 2 * inset) * s
            p.poly([(x0, y0, z), (x0 + w, y0, z), (x0 + w, y0 + d, z), (x0, y0 + d, z)], color)
    for j in range(3):  # des flèches : plus loin, c'est encore bon
        y = y1 + 0.2 + j * 0.36
        p.poly([(-0.2, y, 0.014), (0, y + 0.14, 0.014), (0.2, y, 0.014), (0.2, y + 0.12, 0.014), (0, y + 0.26, 0.014), (-0.2, y + 0.12, 0.014)], CYAN)
    parts = [p]
    for i in range(7):  # des pixels s'en échappent
        at = (-0.36 + 0.12 * i, 0.3 + 0.22 * ((i * 5) % 7), 0.08)
        bit = Part(f"puff-{i + 1}", pivot=at)
        bit.box(0.07, 0.07, 0.07, at, (CYAN, MAGENTA, LIME, YELLOW)[i % 4])
        parts.append(bit)
    return [parts]


def cherries():
    """Deux cerises. Dans toutes les bornes du monde, elles valent des points."""
    p, k = Part("body"), 0.075
    cubes(p, ("000011000", "000101000", "001000100", "001000100"), 0, 0, 1.05, k, 0x4FC25A, 0.09)
    cubes(p, ("011000110", "111101111", "111101111", "011000110"), 0, 0, 0.75, k, 0xF0405A, 0.12)
    cubes(p, ("010000100",), 0, -0.012, 0.9, k, 0xFFD3DA, 0.12)
    return p


def gem():
    """Une gemme en pixels."""
    p, k = Part("body"), 0.078
    cubes(p, ("0111110", "1111111", "1111111", "0111110", "0011100", "0001000"), 0, 0, 0.82, k, 0x35D6F0, 0.1)
    cubes(p, ("0110000", "0100000"), 0, -0.012, 0.82 + 3 * k, k, 0xE3FBFF, 0.12)
    cubes(p, ("0000010", "0000100"), 0, -0.012, 0.82 + 1 * k, k, 0x1C8FB8, 0.12)
    return p


def coin():
    """Une pièce en pixels. Elle tourne, comme il se doit."""
    p, k = Part("body"), 0.075
    disc = ("00111100", "01111110", "11111111", "11111111", "11111111", "11111111", "01111110", "00111100")
    shine = ("0110", "1000", "1000", "0000")
    cubes(p, disc, 0, 0, 0.75, k, 0xF2B632, 0.09)
    cubes(p, shine, -0.075, -0.012, 0.9, k, 0xFFF3C9, 0.12)
    p.box(k, 0.12, k * 4, (0.075, 0, 0.9), 0xC98A1E)
    return p


def arcade_coin():
    return [[coin()], [cherries()], [gem()]]


def arcade(variant):
    """Un tronçon de jeu vidéo : une grille au sol, des piles de cubes, et des boutons géants."""
    rng = random.Random(61 + variant)
    walk, line, detail = Part("sidewalk"), Part("line"), Part("detail")
    for i in range(10):
        for j, (x0, x1) in enumerate(((-1.46, -0.52), (-0.48, 0.48), (0.52, 1.46))):
            strip(walk, x0, x1, i * 2.1 + 0.07, (i + 1) * 2.1, shade(0xFFFFFF, 1.0 if (i + j) % 2 else 0.72))
    for x in (-1.5, -0.5, 0.5, 1.5):
        strip(line, x - 0.05, x + 0.05, 0, CHUNK, 0xFFFFFF)
    for side in (-1, 1):
        a, b = sorted((side * 1.6, side * 14))
        strip(detail, a, b, 0, CHUNK, NIGHT, -0.1)
        for k in range(10):  # la grille, qui file vers l'horizon
            strip(detail, a, b, k * 2.1, k * 2.1 + 0.09, 0x5A3FC0, -0.08)
        for k in range(6):
            x = side * (1.7 + k * 2.1)
            strip(detail, x - 0.045, x + 0.045, 0, CHUNK, 0x5A3FC0, -0.08)
        for k in range(5):  # des murets de cubes, comme des niveaux qu'on empile
            y, x = 1.4 + k * 4.2, side * rng.uniform(2.6, 3.2)
            color = (CYAN, MAGENTA, LIME, 0xF2B632, 0xF58634)[(k + variant * 2) % 5]
            for row in range(rng.randint(1, 4)):
                for j in range(rng.randint(1, 3)):
                    detail.box(0.78, 0.78, 0.78, (x + side * j * 0.8, y, -0.1 + row * 0.8), shade(color, 1.0 if (row + j) % 2 else 0.8))
        for k, drawing in enumerate((HEART, STAR, PIXEL_CAT, FACE, PHONE)):  # ce qui flotte
            x, y, z = side * rng.uniform(4.2, 8.6), 2 + k * 4.2, rng.uniform(2.6, 6.4)
            color = (0xF0405A, WARM, LIME, 0xF2B632, CYAN)[k]
            if (k + variant + (side > 0)) % 2:
                cubes(detail, drawing, x, y, z, 0.3, color, 0.3)
        for k in range(3):  # des boutons d'arcade, grands comme des tables
            x, y = side * rng.uniform(5, 9), 3.5 + k * 7
            color = (0xE2483D, 0xF2B632, 0x3BB3E0)[(k + variant) % 3]
            detail.box(1.9, 1.9, 0.3, (x, y, -0.1), 0x3A2F7A)
            detail.box(1.4, 1.4, 0.5, (x, y, 0.2), color)
            detail.box(1.0, 1.0, 0.16, (x, y, 0.7), shade(color, 1.25))
        for k in range(2):
            cubes(detail, CLOUD, side * rng.uniform(5, 10), 5 + k * 10, rng.uniform(7, 9), 0.42, 0x8F7BE8, 0.5)
    if variant:  # un manche géant
        detail.box(1.8, 1.8, 0.4, (-6.4, 11, -0.1), INK)
        detail.box(0.36, 0.36, 2.2, (-6.4, 11, 0.3), STEEL)
        detail.box(1.0, 1.0, 1.0, (-6.4, 11, 2.4), 0xE2483D)
        detail.box(0.3, 0.1, 0.3, (-6.65, 10.46, 3.0), 0xFFC9C2)
    else:
        for k, text in enumerate(("INSERT", "COIN")):
            write(detail, text, 5.6, 5.4 - k * 1.3, 1.1, WARM, y=10)
    return [walk, line, detail]


def arcade_horizon():
    """Le bout de l'écran : le meilleur score, et le chat qui le détient."""
    p, far = Part("backdrop"), 300
    rng = random.Random(3)
    for k in range(34):  # une chaîne de montagnes en escalier
        x = -200 + k * 12
        h = 14 + 10 * abs((k * 7) % 11 - 5) / 2 + rng.randint(0, 2) * 4
        p.box(12, 4, h + 8, (x, far + 20, -8), 0x3B2C8A if k % 2 else 0x33257A)
        p.box(12, 4.2, 4, (x, far + 20, h - 4), 0x6B4FD8)
    cubes(p, PIXEL_CAT, 4, far, 52, 5.2, LIME, 2)
    write(p, "HI-SCORE", 4, 126, 13, CYAN, y=far)
    write(p, "999999", 4, 106, 14, WARM, y=far)
    for _ in range(70):
        x, z, s = rng.uniform(-190, 200), rng.uniform(34, 190), rng.choice((1.2, 1.2, 2))
        p.front(x, z, s, s, rng.choice((WHITE, CYAN, MAGENTA, WARM)), y=far + 40)
    return [[p]]


MODELS = {
    "passages/qr-code": qr_code,
    "passages/arcade-coin": arcade_coin,
    "worlds/arcade": lambda: [arcade(0), arcade(1)],
    "worlds/arcade-horizon": arcade_horizon,
}
