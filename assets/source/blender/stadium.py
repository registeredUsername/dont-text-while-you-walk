"""Le passage secret de Rio : un ballon en l'air, et le stade où l'on atterrit si on le reprend de la tête.

Dans les tribunes, tout le monde filme. Le nœud `crowd` se lève en vague, voir Scenery.ts.
"""

import math
import random

from cariocas import ball
from palette import *
from street import CHUNK, ridge, ring, strip, write
from tokyo import circle
from toykit import Part, shade

GRASS = (0x4FA653, 0x5BB55E)
NIGHT = 0x17233F
SHIRTS = (0xF2C024, 0xF2C024, 0x3FA66B, 0x3B78C4, 0xFBF8F1, 0xE2483D)


def header_ball():
    """Un rond à la craie, et au-dessus un ballon qui n'attend que toi."""
    p = Part("body")
    for r0, r1, color in ((0.4, 0.46, WHITE), (0.22, 0.27, WHITE)):
        a, b = circle(20, r0), circle(20, r1)
        for k in range(20):
            j = (k + 1) % 20
            quad = [(b[k][0], 0.5 + b[k][1] * 1.5, 0.014), (b[j][0], 0.5 + b[j][1] * 1.5, 0.014), (a[j][0], 0.5 + a[j][1] * 1.5, 0.014), (a[k][0], 0.5 + a[k][1] * 1.5, 0.014)]
            p.poly(quad, color)
    for k in range(3):  # des flèches vers le haut
        y = -0.42 - 0.34 * k
        p.poly([(-0.16, y, 0.014), (0, y + 0.12, 0.014), (0.16, y, 0.014), (0.16, y + 0.1, 0.014), (0, y + 0.22, 0.014), (-0.16, y + 0.1, 0.014)], YELLOW)
    at = (0, 0.4, 1.55)
    up = Part("hop", pivot=at)
    ball(up, at, 0.23)
    for k in range(6):  # il brille
        a = math.tau * k / 6
        up.box(0.03, 0.02, 0.12, (0.36 * math.sin(a), 0.4, 1.55 + 0.3 * math.cos(a)), WARM, rot=(0, math.degrees(a), 0))
    return [[p, up]]


def whistle():
    """Le sifflet de l'arbitre. On l'entend encore."""
    p, z, gold = Part("body"), 1.02, 0xF2B632
    p.cyl(0.17, 0.17, (-0.07, 0.085, z), gold, rot=(90, 0, 0), sides=14)
    p.cyl(0.075, 0.175, (-0.07, 0.0875, z), 0xA86A12, rot=(90, 0, 0), sides=12)
    p.box(0.36, 0.17, 0.12, (0.14, 0, z + 0.05), gold)
    p.box(0.09, 0.12, 0.06, (0.05, 0, z + 0.13), INK)
    ring(p, (-0.27, 0, z + 0.06), 0.06, 0.016, STEEL, rot=(90, 0, 0), sides=10)
    p.tube([(-0.33, 0, z + 0.06), (-0.38, 0.02, z + 0.24), (-0.24, 0.03, z + 0.34)], 0.018, 0xE2483D, sides=5)
    return p


def golden_boot():
    """Une chaussure à crampons, en or. Pointure 42."""
    p, z, gold = Part("body"), 0.88, 0xF2B632
    shoe = [(-0.3, 0.0), (0.3, 0.0), (0.35, 0.07), (0.27, 0.15), (0.1, 0.2), (0.0, 0.36), (-0.24, 0.36), (-0.31, 0.12)]
    p.prism(shoe, 0.19, (0, -0.095, z), gold, side=0xD9982A)
    p.box(0.64, 0.2, 0.045, (0.01, 0, z - 0.03), WHITE)
    for x in (-0.25, -0.13, 0.08, 0.2, 0.3):
        p.cyl(0.03, 0.06, (x, -0.05, z - 0.085), INK, sides=6)
    for k in range(3):
        p.box(0.09, 0.2, 0.024, (0.075 - 0.035 * k, 0, z + 0.2 + 0.055 * k), WHITE, rot=(0, 55, 0))
    p.prism([(-0.2, 0.08), (-0.14, 0.08), (0.0, 0.2), (-0.06, 0.2)], 0.01, (0, -0.1, z), WHITE)
    return p


def golden_ball():
    """Les trophées du stade : le ballon, la chaussure, le sifflet."""
    p = Part("body")
    ball(p, (0, 0, 1.02), 0.27, 0xA86A12, 0xFFD24A)
    return [[p], [golden_boot()], [whistle()]]


def fan(p, x, y, z, side, shirt, skin, look):
    """Un supporter : un maillot, une tête, et un téléphone à bout de bras."""
    s = Part("fan")
    s.box(0.42, 0.28, 0.62, (0, 0, 0), shirt, top=(0.8, 0.8))
    s.ball(0.17, (0, 0, 0.78), skin)
    if look % 3 == 0:
        s.ball(0.18, (0, 0.03, 0.86), 0x2A2027, scale=(1, 1, 0.7))
    hand = ((-1, 1)[look % 2]) * 0.2
    s.box(0.09, 0.1, 0.5, (hand, -0.1, 0.42), skin, rot=(24, 0, 0))
    s.box(0.2, 0.03, 0.32, (hand * 0.9, -0.34, 0.86), INK)
    s.front(hand * 0.9, 0.89, 0.16, 0.26, WHITE, y=-0.36)
    p.join(s.moved((x, y, z), side * -90 + 180))


def stadium(variant):
    """Un tronçon de pelouse, entre deux tribunes pleines à craquer."""
    rng = random.Random(81 + variant)
    walk, line, detail, crowd = Part("sidewalk"), Part("line"), Part("detail"), Part("crowd")
    for i in range(10):  # la pelouse tondue en bandes
        for x0, x1 in ((-1.46, -0.52), (-0.48, 0.48), (0.52, 1.46)):
            strip(walk, x0, x1, i * 2.1, (i + 1) * 2.1, shade(0xFFFFFF, 1.0 if (i // 2) % 2 else 0.86))
    for x in (-1.5, -0.5, 0.5, 1.5):
        strip(line, x - 0.04, x + 0.04, 0, CHUNK, 0xFFFFFF)
    boards = (("LIKE", 0xE2483D), ("5G", 0x3B78C4), ("REC", 0x1C2333), ("1 %", 0xF58634), ("OK", 0x3FA66B))
    for side in (-1, 1):
        a, b = sorted((side * 1.56, side * 4.4))
        for i in range(5):
            strip(detail, a, b, i * 4.2, (i + 1) * 4.2, GRASS[i % 2], -0.03)
        for k in range(5):  # les panneaux publicitaires, face au joueur de trois quarts
            text, color = boards[(k + variant * 2 + (side > 0)) % 5]
            y = 2.1 + k * 4.2
            s = Part("board")
            s.box(3.4, 0.16, 0.92, (0, 0, 0), color)
            clean = text.replace(" %", "")
            write(s, clean, 0, 0.2, 0.52, WHITE, y=-0.09)
            detail.join(s.moved((side * 4.6, y, 0), side * -90 + 180))
        for row in range(6):  # les gradins
            x, z = side * (5.6 + row * 1.15), 0.5 + row * 0.72
            detail.box(1.15, CHUNK, 0.72, (x, CHUNK / 2, z - 0.72), (0x2C3E66, 0x35497A)[row % 2])
            for k in range(8):
                y = 1.3 + k * 2.62 + 0.5 * (row % 2) + rng.uniform(-0.2, 0.2)
                fan(crowd, x - side * 0.1, y, z, side, SHIRTS[rng.randrange(6)], (SKIN_TAN, SKIN_DARK, SKIN)[rng.randrange(3)], rng.randrange(6))
        top = 0.5 + 6 * 0.72
        detail.box(0.4, CHUNK, 3.4, (side * 12.8, CHUNK / 2, 0), NIGHT)
        roof = [(0, 0), (-side * 5.2, 1.5), (-side * 5.2, 1.7), (0, 0.4)]
        ys = (0, CHUNK)
        x0 = side * 12.9
        quad = [(x0, ys[0], top + 2.6), (x0 - side * 5.4, ys[0], top + 3.9), (x0 - side * 5.4, ys[1], top + 3.9), (x0, ys[1], top + 2.6)]
        detail.poly(quad, 0x44598C)
        detail.poly(quad[::-1], 0x223257)
        for k in range(4):  # les projecteurs du toit
            detail.box(0.3, 1.6, 0.2, (x0 - side * 5.3, 2.6 + k * 5.25, top + 3.62), WARM)
        for k in range(3):
            detail.box(0.24, 0.24, top + 2.9, (x0 - side * 0.3, 3.5 + k * 7, 0), 0x35497A)
        for k in range(6):  # des drapeaux
            y = 1.8 + k * 3.5
            color = SHIRTS[(k * 2 + variant) % 6]
            detail.box(0.05, 0.05, 1.7, (side * 12.4, y, top - 0.2), WHITE)
            flag = [(side * 12.4, y, top + 0.8), (side * 12.1, y + 1.2, top + 0.7), (side * 12.1, y + 1.2, top + 1.4), (side * 12.4, y, top + 1.5)]
            detail.poly(flag, color)
            detail.poly(flag[::-1], shade(color, 0.8))
    return [walk, line, detail, crowd]


def stadium_end():
    """Au bout : le but, l'écran géant qui montre des gens en train de filmer l'écran géant."""
    p, far, x = Part("backdrop"), 300, 0
    rng = random.Random(4)
    ridge(p, [(-260, -10), (260, -10), (260, 58), (-260, 58)], far + 20, 0x223257)
    for row in range(7):  # la tribune du fond, un point par supporter
        for k in range(64):
            cx, cz = -205 + k * 6.5 + (row % 2) * 3.2, 4 + row * 7.4
            if abs(cx) < 26 and cz < 30:
                continue
            color = rng.choice(SHIRTS)
            ridge(p, [(cx - 2, cz), (cx + 2, cz), (cx + 1.6, cz + 4), (cx - 1.6, cz + 4)], far + 18, color)
            if rng.random() < 0.55:
                ridge(p, [(cx + 0.8, cz + 3.6), (cx + 2.6, cz + 3.6), (cx + 2.6, cz + 6.2), (cx + 0.8, cz + 6.2)], far + 17, WHITE)
    ridge(p, [(-270, 58), (270, 58), (258, 70), (-258, 70)], far + 16, 0x44598C)
    ridge(p, [(-62, 66), (62, 66), (62, 128), (-62, 128)], far + 14, INK)  # l'écran géant
    ridge(p, [(-58, 70), (58, 70), (58, 124), (-58, 124)], far + 13, 0x4FA653)
    for k in range(5):
        ridge(p, [(-58 + k * 24, 70), (-46 + k * 24, 70), (-46 + k * 24, 124), (-58 + k * 24, 124)], far + 12.5, 0x5BB55E)
    write(p, "GOOOL", 0, 88, 24, WARM, y=far + 11)
    write(p, "REC", 44, 113, 6, 0xFF5B4D, y=far + 11)
    p.poly([(28 + 3 * a, far + 11, 116 + 3 * b) for a, b in circle(10)], 0xFF5B4D)
    for side in (-1, 1):
        ridge(p, [(side * 44 - 2, 40), (side * 44 + 2, 40), (side * 44 + 2, 68), (side * 44 - 2, 68)], far + 15, 0x59687A)
        ridge(p, [(side * 118 - 2, 40), (side * 118 + 2, 40), (side * 118 + 2, 150), (side * 118 - 2, 150)], far + 15, 0x59687A)
        for i in range(4):  # les pylônes de lumière
            for j in range(3):
                cx, cz = side * 118 - 12 + i * 8, 150 + j * 8
                ridge(p, [(cx - 3, cz), (cx + 3, cz), (cx + 3, cz + 6), (cx - 3, cz + 6)], far + 14, WARM)
    post = lambda a, b: ridge(p, [(a[0] - 0.8, a[1] - 0.8), (b[0] + 0.8, b[1] - 0.8), (b[0] + 0.8, b[1] + 0.8), (a[0] - 0.8, a[1] + 0.8)], far, WHITE)
    for k in range(9):  # le but
        ridge(p, [(-20 + k * 5 - 0.12, -2), (-20 + k * 5 + 0.12, -2), (-20 + k * 5 + 0.12, 15), (-20 + k * 5 - 0.12, 15)], far + 1, 0xC9D8E8)
    for k in range(5):
        ridge(p, [(-20, k * 3.4), (20, k * 3.4), (20, k * 3.4 + 0.24), (-20, k * 3.4 + 0.24)], far + 1, 0xC9D8E8)
    post((-20, 15), (20, 15))
    for side in (-1, 1):
        ridge(p, [(side * 20 - 0.8, -4), (side * 20 + 0.8, -4), (side * 20 + 0.8, 15.8), (side * 20 - 0.8, 15.8)], far, WHITE)
    beacon = Part("beacon")
    for _ in range(90):  # les flashs
        cx, cz, s = rng.uniform(-230, 230), rng.uniform(6, 56), rng.uniform(0.8, 1.6)
        beacon.poly([(cx + s * a, far - 1, cz + s * b) for a, b in circle(4)], 0xFFFFFF)
    for side in (-1, 1):
        for i in range(3):
            cx = side * 118 - 8 + i * 8
            ridge(beacon, [(cx - 3, 150), (cx + 3, 150), (cx - side * 90 + 26, 0), (cx - side * 90 - 26, 0)], far - 2, 0x1C2333)
    return [[p, beacon]]


MODELS = {
    "passages/header-ball": header_ball,
    "passages/golden-ball": golden_ball,
    "worlds/stadium": lambda: [stadium(0), stadium(1)],
    "worlds/stadium-horizon": stadium_end,
}
