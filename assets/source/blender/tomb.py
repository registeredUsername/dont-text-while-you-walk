"""Le passage secret du Caire : un chat qui sait où il va, et la pyramide où il habite.

Sur les murs, les hiéroglyphes sont des emojis. Ou l'inverse. Les momies du nœud `crowd` dansent en
regardant leur téléphone, voir Scenery.ts.
"""

import math
import random

from palette import *
from pixels import HEART, PHONE
from street import CHUNK, ridge, strip
from tokyo import PIXEL_CAT, circle
from toykit import Part, shade

SANDSTONE, SHADOWED, GOLD_LEAF = 0xD9AE6C, 0xB5854A, 0xF2B632
LAPIS, CARNELIAN, MALACHITE, KOHL = 0x2B5FA6, 0xC4492E, 0x2F8F6B, 0x33251C
PAINTS = (LAPIS, CARNELIAN, MALACHITE, KOHL)

LAUGH = ("001111100", "011111110", "110010011", "111111111", "110000011", "111000111", "011111110", "001111100")
THUMB = ("0000110", "0001110", "0011100", "1111111", "1111110", "1111111", "1111110", "0111100")
FLAME = ("0001000", "0011000", "0011100", "0111110", "1111110", "1110111", "1100011", "0110110", "0011100")
CUP = ("0010100", "0101000", "0000000", "1111110", "1111111", "1111101", "1111111", "0111100")
EYE = ("00111111100", "01100000110", "11001110011", "10011111001", "11001110011", "01111111110", "00010010000", "00100011100")
BIRD = ("0011000000", "0111100000", "1101100000", "0011000000", "0011100011", "0111111111", "0111111110", "0011111100", "0001001000", "0011011000")
WIFI = ("00111111100", "01000000010", "10011111001", "00100000100", "00001110000", "00010001000", "00000100000")
GLYPHS = (EYE, LAUGH, BIRD, HEART, PHONE, PIXEL_CAT, THUMB, WIFI, CUP, FLAME)


def temple_cat():
    """Le chat noir à collier d'or. Il fait semblant de ne pas t'avoir vu."""
    fur = 0x2E2A36
    p = Part("body")
    p.ball(0.135, (0, 0.24, 0.29), fur, scale=(0.82, 1.75, 0.86), sub=2)
    p.tube([(0, 0.06, 0.34), (0, -0.02, 0.45)], 0.07, fur, sides=7)
    p.ball(0.115, (0, -0.06, 0.52), fur, scale=(1.05, 1, 0.94), sub=2)
    p.ball(0.05, (0, -0.16, 0.49), fur, scale=(1, 0.8, 0.7))
    for side in (-1, 1):
        p.cyl(0.042, 0.11, (side * 0.062, -0.03, 0.59), fur, r2=0.004, sides=4)
        p.cyl(0.022, 0.07, (side * 0.062, -0.05, 0.595), 0xC98A8A, r2=0.003, sides=4)
        p.ball(0.024, (side * 0.045, -0.155, 0.54), 0x9CE85B, scale=(1, 0.5, 1.1))
        p.box(0.008, 0.012, 0.03, (side * 0.045, -0.172, 0.525), INK)
    p.box(0.02, 0.012, 0.014, (0, -0.205, 0.5), 0xC98A8A)
    p.cyl(0.082, 0.035, (0, 0.005, 0.4), GOLD_LEAF, sides=10, rot=(38, 0, 0))
    p.ball(0.026, (0, -0.06, 0.375), LAPIS)
    p.tube([(0, 0.44, 0.33), (0.02, 0.54, 0.44), (0.0, 0.55, 0.6), (-0.05, 0.5, 0.7)], 0.024, fur, sides=6)
    legs = []
    for x, y, name in ((-0.065, 0.06, "leg_l"), (0.065, 0.06, "leg_r"), (-0.065, 0.4, "arm_l"), (0.065, 0.4, "arm_r")):
        leg = Part(name, pivot=(x, y, 0.26))
        leg.cyl(0.03, 0.24, (x, y, 0.02), fur, r2=0.042, sides=6)
        leg.ball(0.036, (x, y - 0.015, 0.024), shade(fur, 1.25), scale=(1, 1.25, 0.7))
        legs.append(leg)
    return [[p, *legs]]


def ankh():
    """La croix de vie. Elle tient mieux la charge que toi."""
    p, z = Part("body"), 0.76
    p.box(0.13, 0.09, 0.3, (0, 0, z), GOLD_LEAF, top=(0.7, 1))
    for side in (-1, 1):
        p.box(0.24, 0.09, 0.12, (side * 0.13, 0, z + 0.25), GOLD_LEAF)
    loop = [(0.0, 0.0), (0.12, 0.14), (0.13, 0.24), (0.06, 0.32), (-0.06, 0.32), (-0.13, 0.24), (-0.12, 0.14), (0.0, 0.0)]
    p.tube([(x, 0, z + 0.33 + up * 0.92) for x, up in loop], 0.045, GOLD_LEAF, sides=6)
    p.ball(0.062, (0, -0.04, z + 0.31), LAPIS)
    p.box(0.05, 0.02, 0.13, (0, -0.045, z + 0.06), CARNELIAN)
    return p


def eye():
    """L'œil qui a vu ton message, et qui n'a pas répondu."""
    p, z, k = Part("body"), 1.05, 0.05
    p.cyl(0.32, 0.08, (0, 0.04, z), GOLD_LEAF, rot=(90, 0, 0), sides=16)
    p.cyl(0.275, 0.09, (0, 0.045, z), 0xFBF1D8, rot=(90, 0, 0), sides=16)
    for r, row in enumerate(EYE):
        for c, bit in enumerate(row):
            if bit == "1":
                p.front((c - 5) * k * 0.92, z + (3.2 - r) * k * 0.92, k * 0.92, k * 0.92, LAPIS if r < 6 else CARNELIAN, y=-0.047)
    return p


def beetle():
    """Un scarabée d'or et de lapis. Il porte bonheur, et trente points."""
    p, z = Part("body"), 1.02
    p.ball(0.23, (0, 0.02, z - 0.03), LAPIS, scale=(0.92, 0.42, 1.12), sub=2)
    p.box(0.02, 0.05, 0.4, (0, -0.09, z - 0.24), GOLD_LEAF)
    p.ball(0.12, (0, -0.0, z + 0.24), GOLD_LEAF, scale=(1.2, 0.6, 0.7))
    p.box(0.36, 0.06, 0.035, (0, -0.08, z + 0.13), GOLD_LEAF)
    for side in (-1, 1):
        for dz, reach in ((0.12, 0.3), (-0.04, 0.32), (-0.18, 0.27)):
            p.tube([(side * 0.17, 0, z + dz), (side * reach, -0.01, z + dz + 0.05), (side * (reach + 0.02), -0.01, z + dz - 0.09)], 0.02, GOLD_LEAF, sides=5)
    return p


def scarab():
    """Le trésor de la pyramide."""
    return [[beetle()], [ankh()], [eye()]]


def painted(p, rows, wall_x, y, z, k, color, side):
    """Un dessin en pixels sur un mur latéral, lisible depuis l'allée."""
    n = len(rows[0])
    for r, row in enumerate(rows):
        run = 0
        for c, bit in enumerate(row + "0"):
            if bit == "1":
                run += 1
            elif run:
                a, b = (c - run - n / 2) * k, (c - n / 2) * k
                ya, yb = (y - side * a, y - side * b) if side > 0 else (y + a, y + b)
                z0, z1 = z + (len(rows) - 1 - r) * k, z + (len(rows) - r) * k
                quad = [(wall_x, ya, z0), (wall_x, yb, z0), (wall_x, yb, z1), (wall_x, ya, z1)]
                p.poly(quad, color)
                run = 0


def column(p, x, y, seed):
    """Une colonne en bouquet de papyrus, peinte comme au premier jour, et sa torche."""
    p.cyl(0.62, 0.3, (x, y, -0.05), SHADOWED, sides=12)
    p.lathe([(0.46, 0.2), (0.42, 4.1), (0.44, 4.2), (0.78, 5.2), (0.82, 5.3)], (x, y, 0), [SANDSTONE, GOLD_LEAF, MALACHITE, GOLD_LEAF], sides=12)
    p.box(1.3, 1.3, 0.5, (x, y, 5.3), SANDSTONE)
    for k in range(4):
        p.cyl(0.475 - 0.008 * k, 0.16, (x, y, 0.7 + k * 0.95), PAINTS[(k + seed) % 4], sides=12)
    inner = x - math.copysign(0.5, x)
    p.box(0.12, 0.12, 0.5, (inner, y - 0.32, 1.9), KOHL, top=(1.5, 1.5))
    p.ball(0.17, (inner, y - 0.32, 2.56), WARM, scale=(0.8, 0.8, 1.35))
    p.ball(0.1, (inner, y - 0.32, 2.86), WARM, scale=(0.7, 0.7, 1.4))


def colossus(p, x, y, side):
    """Une statue assise, haute de quatre mètres. Elle regarde son téléphone depuis la XIXe dynastie."""
    s, stone = Part("statue"), 0xC99A5C
    s.box(1.9, 2.2, 0.6, (0, 0.2, 0), SHADOWED)
    s.box(1.6, 1.3, 1.5, (0, 0.6, 0.6), stone)
    for k in (-1, 1):
        s.box(0.56, 1.5, 0.5, (k * 0.42, -0.1, 1.7), stone, bevel=0.06)
        s.box(0.52, 0.5, 1.4, (k * 0.42, -0.62, 0.5), stone, bevel=0.06)
        s.box(0.5, 0.8, 0.24, (k * 0.42, -0.84, 0.5), stone)
        s.tube([(k * 0.72, 0.42, 3.1), (k * 0.8, 0.0, 2.4), (k * 0.2, -0.62, 2.62)], 0.19, stone, sides=7)
    s.box(1.3, 0.8, 1.5, (0, 0.45, 1.9), stone, bevel=0.12, top=(1.15, 1))
    s.ball(0.42, (0, 0.24, 3.86), stone, sub=2)
    cloth = [(-0.42, 0.36), (0.42, 0.36), (0.78, -0.62), (0.4, -0.7), (0.36, 0.0), (-0.36, 0.0), (-0.4, -0.7), (-0.78, -0.62)]
    s.prism(cloth, 0.5, (0, 0.16, 3.92), LAPIS, side=GOLD_LEAF)
    for k in range(4):
        s.box(0.9 + 0.1 * k, 0.56, 0.05, (0, 0.38, 4.2 - k * 0.2), GOLD_LEAF)
    for k in (-1, 1):
        s.box(0.13, 0.04, 0.05, (k * 0.16, -0.16, 3.84), KOHL)
    s.box(0.1, 0.1, 0.4, (0, -0.12, 3.24), LAPIS)
    s.box(0.52, 0.09, 0.86, (0, -0.72, 2.56), KOHL, bevel=0.03, rot=(-24, 0, 0))
    s.box(0.44, 0.03, 0.74, (0, -0.665, 2.6), WARM, rot=(-24, 0, 0))
    p.join(s.moved((x, y, -0.05), side * -72))


def mummy(p, x, y, turn, look):
    """Une momie. Trois mille ans de messages en retard."""
    m, cloth = Part("mummy"), (0xEFE4CB, 0xE2D4B4)[look % 2]
    m.lathe([(0.17, 0.0), (0.21, 0.42), (0.27, 0.98), (0.2, 1.28), (0.12, 1.36)], (0, 0, 0), [cloth, shade(cloth, 0.95), cloth, cloth], sides=9, scale=(1, 0.8, 1))
    m.ball(0.22, (0, -0.01, 1.54), cloth)
    for k in range(5):
        m.box(0.5 - 0.03 * k, 0.4, 0.03, (0, 0, 0.24 + k * 0.23), shade(cloth, 0.8), rot=(0, (-1) ** k * 9, 0))
    m.box(0.36, 0.05, 0.1, (0, -0.19, 1.53), KOHL)
    for side in (-1, 1):
        m.box(0.05, 0.03, 0.05, (side * 0.08, -0.222, 1.555), 0xFFE08A)
        m.tube([(side * 0.23, 0, 1.18), (side * 0.27, -0.24, 1.0), (side * 0.06, -0.4, 1.12)], 0.055, cloth, sides=5)
    m.box(0.17, 0.03, 0.3, (0, -0.43, 1.04), INK)
    m.box(0.13, 0.012, 0.24, (0, -0.408, 1.07), 0x9CE8FF)
    m.tube([(0.2, 0.1, 0.7), (0.36, 0.16, 0.5), (0.34, 0.1, 0.24)], 0.025, cloth, sides=4)  # une bandelette qui traîne
    p.join(m.moved((x, y, 0.0), turn))


def tomb(variant):
    """Un tronçon de la grande galerie."""
    rng = random.Random(91 + variant)
    walk, line, detail, crowd = Part("sidewalk"), Part("line"), Part("detail"), Part("crowd")
    for i in range(10):
        for x0, x1 in ((-1.46, -0.52), (-0.48, 0.48), (0.52, 1.46)):
            strip(walk, x0, x1, i * 2.1 + 0.05, (i + 1) * 2.1, shade(0xFFFFFF, rng.uniform(0.86, 1)))
    for x in (-1.5, -0.5, 0.5, 1.5):
        strip(line, x - 0.035, x + 0.035, 0, CHUNK, 0xFFFFFF)
    wall = 7.0
    for side in (-1, 1):
        a, b = sorted((side * 1.56, side * wall))
        for i in range(10):
            strip(detail, a, b, i * 2.1, (i + 1) * 2.1, shade(SHADOWED, rng.uniform(0.84, 0.94)), -0.05)
        x = side * wall
        quad = lambda z0, z1, color, lift=0.0: detail.poly([(x - side * lift, 0, z0), (x - side * lift, CHUNK, z0), (x - side * lift, CHUNK, z1), (x - side * lift, 0, z1)][:: -side], color)
        quad(-0.1, 7.4, SANDSTONE)
        for z0, z1, color in ((0.0, 0.7, SHADOWED), (0.9, 1.0, CARNELIAN), (5.6, 5.75, CARNELIAN), (5.95, 6.1, LAPIS), (6.3, 7.4, SHADOWED)):
            quad(z0, z1, color, 0.02)
        for k in range(26):  # la frise du haut
            y = 0.4 + k * 0.81
            tri = [(x - side * 0.04, y, 6.36), (x - side * 0.04, y + 0.56, 6.36), (x - side * 0.04, y + 0.28, 7.1)]
            detail.poly(tri[:: -side], (LAPIS, GOLD_LEAF, MALACHITE)[k % 3])
        for row in range(2):  # les messages
            for k in range(7):
                glyph = GLYPHS[(k * 3 + row * 5 + variant * 7 + (side > 0) * 4) % len(GLYPHS)]
                size = 1.5 / max(len(glyph), len(glyph[0]))
                painted(detail, glyph, x - side * 0.03, 1.5 + k * 3.0, 1.45 + row * 2.05, size, PAINTS[(k + row * 2 + variant) % 4], side)
        for k in range(3):
            column(detail, side * 4.3, 1.8 + k * 7.0, k + variant)
        colossus(detail, side * 5.1, (5.4 if side < 0 else 12.4) + variant * 1.0, side)
        for k in range(4):
            mummy(crowd, side * (2.45 + 0.5 * (k % 2)), 0.9 + k * 5.25 + (side > 0) * 2.4, side * -58, k + variant)
        for k in range(2):  # des coffres, et leur trésor
            y = 9.4 + k * 7.2 - (side > 0) * 3
            detail.box(1.0, 0.7, 0.5, (side * 3.0, y, -0.05), CARNELIAN)
            detail.box(1.06, 0.76, 0.1, (side * 3.0, y, 0.2), GOLD_LEAF)
            for j in range(6):
                detail.ball(0.14, (side * 3.0 - 0.36 + j * 0.145, y - 0.1 + 0.16 * (j % 2), 0.5), (GOLD_LEAF, WARM)[j % 2])
    return [walk, line, detail, crowd]


def tomb_end():
    """Au fond : l'œil qui voit tout, quatre barres de réseau, et deux gardiens."""
    p, far, x = Part("backdrop"), 300, 0
    ridge(p, [(-240, -10), (240, -10), (240, 200), (-240, 200)], far + 30, 0x5E4022)
    for k in range(9):  # l'escalier de lumière
        w, z0 = 190 - k * 15, k * 6
        ridge(p, [(-w, z0 - 10), (w, z0 - 10), (w, z0 + 6), (-w, z0 + 6)], far + 28 - k, shade(0xB5854A, 0.7 + 0.04 * k))
    ridge(p, [(-64, 40), (64, 40), (52, 150), (-52, 150)], far + 12, SANDSTONE)
    ridge(p, [(-58, 150), (58, 150), (66, 164), (-66, 164)], far + 11, GOLD_LEAF)
    for k in range(9):
        cx = -48 + k * 12
        ridge(p, [(cx - 4, 151), (cx + 4, 151), (cx + 5, 163), (cx - 5, 163)], far + 10, (LAPIS, CARNELIAN, MALACHITE)[k % 3])
    ridge(p, [(-34, 40), (34, 40), (28, 104), (-28, 104)], far + 10, KOHL)
    ridge(p, [(-27, 40), (27, 40), (22, 98), (-22, 98)], far + 9, WARM)
    for r, row in enumerate(EYE):
        for c, bit in enumerate(row):
            if bit == "1":
                cx, cz = (c - 5.5) * 6.4, 143 - r * 4.6
                ridge(p, [(cx, cz - 4.7), (cx + 6.5, cz - 4.7), (cx + 6.5, cz), (cx, cz)], far + 8, LAPIS if r < 6 else CARNELIAN)
    for k in range(4):  # il capte, lui
        ridge(p, [(78 + k * 12, 118), (86 + k * 12, 118), (86 + k * 12, 128 + k * 9), (78 + k * 12, 128 + k * 9)], far + 9, GOLD_LEAF)
    for side in (-1, 1):  # les gardiens à tête de chat
        cx = side * 104
        shape = lambda pts, y, color: ridge(p, [(cx + a, z) for a, z in pts], y, color)
        shape([(-26, 30), (26, 30), (22, 62), (15, 90), (-15, 90), (-22, 62)], far + 6, 0xA87840)
        shape([(-15, 84), (15, 84), (17, 100), (12, 112), (-12, 112), (-17, 100)], far + 5, 0xC99A5C)
        for e in (-1, 1):
            shape([(e * 15, 108), (e * 4, 111), (e * 12, 127)], far + 5, 0xC99A5C)
            shape([(e * 3.4, 99), (e * 9.6, 101), (e * 9, 97.4), (e * 4, 96.6)], far + 4, 0x9CE85B)
        shape([(-16, 82), (16, 82), (13, 88), (-13, 88)], far + 4, GOLD_LEAF)
    beacon = Part("beacon")
    rng = random.Random(5)
    for _ in range(80):  # la poussière dorée
        cx, cz, s = rng.uniform(-200, 200), rng.uniform(4, 170), rng.uniform(0.5, 1.2)
        beacon.poly([(cx + s * a, far - 2, cz + s * b) for a, b in circle(4)], 0xFFE9A8)
    ridge(beacon, [(-27, 40), (27, 40), (90, -10), (-90, -10)], far - 3, 0x5A4316)
    return [[p, beacon]]


MODELS = {
    "passages/temple-cat": temple_cat,
    "passages/scarab": scarab,
    "worlds/pyramid": lambda: [tomb(0), tomb(1)],
    "worlds/pyramid-horizon": tomb_end,
}
