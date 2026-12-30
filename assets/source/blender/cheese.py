"""Le passage secret de la Lune : une empreinte où retomber, et ce qu'il y a sous la surface.

C'est de l'emmental, vu les trous. Les souris du nœud `crowd` y dansent autour de la fondue, voir
Scenery.ts.
"""

import math
import random

from moon import DUST, DUST_DARK
from palette import *
from street import CHUNK, ridge, strip
from tokyo import circle
from toykit import Part, shade

CHEESE, RIND, MELTED, HOLLOW = 0xF7CE5B, 0xE0A23A, 0xFFC52E, 0xC98A25
UNIT = 0.35


def footprint():
    """Une empreinte de botte, de trois mètres. On préfère ne pas savoir de qui. Il en sort une lueur
    (nœud `glow`, qui éclaire) : il faut la voir de loin, pour prendre son élan."""
    p, glow, length = Part("body"), Part("glow"), 8 * UNIT
    outline = [(-0.3, 0.0), (0.3, 0.0), (0.38, 0.2), (0.36, 0.8), (0.31, 1.06), (0.4, 1.5), (0.46, 1.95), (0.42, 2.4), (0.24, 2.72), (0.0, 2.8), (-0.24, 2.72), (-0.42, 2.4), (-0.46, 1.95), (-0.4, 1.5), (-0.31, 1.06), (-0.36, 0.8), (-0.38, 0.2)]
    cx, cy = 0.0, length / 2
    grow = lambda k, z: [(cx + (x - cx) * k, cy + (y - cy) * (k + (1 - k) * 0.55), z) for x, y in outline]
    outer, crest, inner = grow(1.0, 0.004), grow(0.95, 0.05), grow(0.86, 0.012)
    n = len(outline)
    for i in range(n):
        j = (i + 1) % n
        p.poly([outer[i], outer[j], crest[j], crest[i]], shade(DUST, 1.2))
        p.poly([crest[i], crest[j], inner[j], inner[i]], shade(DUST, 0.8))
    p.poly(inner, 0x6F6C88)
    p.poly([(x, y, 0.014) for x, y, _ in grow(0.82, 0)], 0x55526C)
    rim, lip = grow(0.87, 0.024), grow(0.8, 0.024)
    for i in range(n):
        j = (i + 1) % n
        glow.poly([rim[i], rim[j], lip[j], lip[i]], 0xFFD75E)
    for k in range(12):  # la semelle
        y = 0.2 + k * 0.212
        if 0.95 < y < 1.18:
            continue
        w = 0.3 if y < 1 else 0.36 - 0.2 * max(0, y - 2.1)
        (glow if k % 3 == 1 else p).poly([(-w * 0.86, y, 0.02), (w * 0.86, y, 0.02), (w * 0.86, y + 0.1, 0.02), (-w * 0.86, y + 0.1, 0.02)], 0xF2B632 if k % 3 == 1 else DUST_DARK)
    return [[p, glow]]


# ---------------------------------------------------------------------------- ce qu'on y ramasse


def fork(p, x, z, tint):
    """Une fourchette à fondue : deux dents, et une couleur pour savoir à qui elle est."""
    p.cyl(0.018, 0.56, (x, 0, z + 0.1), STEEL, sides=6)
    p.cyl(0.03, 0.2, (x, 0, z + 0.62), WOOD, sides=7)
    p.cyl(0.032, 0.06, (x, 0, z + 0.8), tint, sides=7)


def fondue_bread():
    """Du pain, une pomme de terre, un cornichon. Tout ce qui se trempe."""
    out = []
    for kind, tint in (("bread", RED), ("potato", BLUE), ("pickle", GREEN)):
        p, z = Part("body"), 0.66
        fork(p, 0, z, tint)
        if kind == "bread":
            p.box(0.34, 0.32, 0.3, (0, 0, z - 0.02), 0xF3DDB0, bevel=0.03, rot=(0, 14, 0))
            p.box(0.35, 0.06, 0.31, (0.0, 0.15, z - 0.02), 0xB9713A, bevel=0.02, rot=(0, 14, 0))
        elif kind == "potato":
            p.ball(0.2, (0, 0, z + 0.1), 0xE9C98A, scale=(1.05, 0.95, 0.88), sub=2, rot=(20, 10, 0))
            for a in (0.6, 2.2, 4.0):
                p.ball(0.02, (0.16 * math.cos(a), -0.12, z + 0.1 + 0.1 * math.sin(a)), 0xB08A52)
        else:
            p.cyl(0.1, 0.36, (-0.04, 0, z - 0.08), 0x5E8F3C, r2=0.085, sides=9, rot=(0, 12, 0))
            p.ball(0.1, (-0.04, 0, z - 0.08), 0x5E8F3C)
            p.ball(0.086, (0.035, 0, z + 0.27), 0x6FA348)
            for k in range(6):
                p.ball(0.022, (0.07 * (-1) ** k, -0.085, z - 0.02 + 0.05 * k), 0x86B85C)
        p.ball(0.2, (0, 0, z - 0.03), MELTED, scale=(1.08, 1.02, 0.62), sub=2)  # le fromage, qui file
        for dx, h in ((-0.1, 0.16), (0.05, 0.24), (0.13, 0.1)):
            p.cyl(0.02, h, (dx, -0.05, z - 0.1 - h), MELTED, r2=0.034, sides=5)
            p.ball(0.03, (dx, -0.05, z - 0.1 - h), MELTED)
        for vert in p.bm.verts:
            vert.co.z += 0.1
        out.append([p])
    return out


# ---------------------------------------------------------------------------- le monde


def dent(p, wall_x, y, z, r, side):
    """Un trou dans la paroi : trois ronds de plus en plus sombres, décalés vers le haut."""
    for k, (size, color, lift) in enumerate(((1.0, shade(CHEESE, 1.08), 0.0), (0.88, RIND, 0.04), (0.7, HOLLOW, 0.14), (0.44, 0x8F5A17, 0.24))):
        x = wall_x - side * (0.02 + 0.012 * k)
        loop = [(x, y + size * r * a, z + r * lift + size * r * b) for a, b in circle(12, start=0.26)]
        p.poly(loop if side < 0 else loop[::-1], color)


def mouse(p, x, y, turn, fur, holds):
    """Une souris d'un mètre, debout. Elle est chez elle."""
    m = Part("mouse")
    m.lathe([(0.0, 0.1), (0.2, 0.12), (0.23, 0.36), (0.15, 0.62), (0.08, 0.7)], (0, 0, 0), fur, sides=9, scale=(1, 0.86, 1))
    m.ball(0.14, (0, -0.12, 0.34), shade(fur, 1.25), scale=(1, 0.7, 1.4))
    m.ball(0.18, (0, -0.02, 0.84), fur, scale=(1, 1.05, 0.92), sub=2)
    m.cyl(0.08, 0.16, (0, -0.14, 0.8), fur, r2=0.03, sides=7, rot=(90, 0, 0))
    m.ball(0.035, (0, -0.31, 0.8), PINK)
    for side in (-1, 1):
        m.cyl(0.13, 0.03, (side * 0.17, 0.03, 1.02), fur, sides=10, rot=(90, 0, 0))
        m.cyl(0.09, 0.035, (side * 0.17, 0.026, 1.02), PINK, sides=10, rot=(90, 0, 0))
        m.ball(0.03, (side * 0.075, -0.165, 0.9), INK)
        m.box(0.1, 0.2, 0.06, (side * 0.1, -0.06, 0.06), PINK, bevel=0.015)
    m.tube([(0, 0.18, 0.2), (0.16, 0.36, 0.14), (0.36, 0.36, 0.26)], 0.022, PINK, sides=5)
    if holds == "fork":
        m.tube([(0.16, -0.02, 0.56), (0.34, -0.1, 0.84)], 0.045, fur, sides=5)
        m.tube([(-0.16, -0.02, 0.56), (-0.26, -0.16, 0.46)], 0.045, fur, sides=5)
        m.cyl(0.02, 0.96, (0.36, -0.1, 0.5), STEEL, sides=5)
        m.box(0.2, 0.2, 0.2, (0.36, -0.1, 1.4), 0xF3DDB0, bevel=0.02)
        m.ball(0.12, (0.36, -0.1, 1.42), MELTED, scale=(1.1, 1.1, 0.7))
    else:  # elle filme, évidemment
        for side in (-1, 1):
            m.tube([(side * 0.15, -0.02, 0.56), (side * 0.1, -0.3, 0.68)], 0.042, fur, sides=5)
        m.box(0.24, 0.03, 0.15, (0, -0.33, 0.66), INK, bevel=0.01)
        m.box(0.2, 0.012, 0.11, (0, -0.31, 0.68), 0x9CE8FF)
    p.join(m.moved((x, y, 0.0), turn))


def arch(p, y, seed):
    """Un pont de fromage au-dessus du chemin, avec ses trous et ses fils."""
    rng = random.Random(seed)
    outer = [(-7.2, 4.4), (-5.2, 7.0), (-2.6, 8.4), (0.4, 8.9), (3.2, 8.3), (5.6, 6.8), (7.2, 4.6)]
    inner = [(7.2, 2.6), (5.0, 5.0), (2.8, 6.4), (0.3, 6.9), (-2.2, 6.4), (-4.6, 5.0), (-7.2, 2.4)]
    p.prism(outer + inner, 1.5, (0, y, 0), CHEESE, side=RIND)
    for x, z, r in ((-4.9, 6.0, 0.42), (-2.4, 7.4, 0.5), (0.5, 7.9, 0.44), (2.9, 7.3, 0.54), (5.2, 5.8, 0.4)):
        p.poly([(x + r * a, y - 0.02, z + r * b) for a, b in circle(11)], HOLLOW)
        p.poly([(x + r * 0.74 * a, y - 0.035, z + 0.12 + r * 0.74 * b) for a, b in circle(11)], 0x8F5A17)
    for k in range(9):
        x = -4.2 + k * 1.05
        z = 6.9 - 0.085 * x * x
        h = rng.uniform(0.25, 1.1)
        p.cyl(0.03, h, (x, y + rng.uniform(0.2, 1.2), z - h), MELTED, r2=0.13, sides=6)
        p.ball(0.07, (x, y + 0.6, z - h), MELTED)


def cheese(variant):
    """Un tronçon du cœur de la Lune : un chemin de croûte entre deux lacs de fondue."""
    rng = random.Random(61 + variant)
    walk, line, detail, crowd = Part("sidewalk"), Part("line"), Part("detail"), Part("crowd")
    rows, columns = 40, 6
    for i in range(rows):  # une nappe à carreaux : sur du fromage, on ne verrait pas le pain
        y0, y1 = i * CHUNK / rows, (i + 1) * CHUNK / rows
        for j in range(columns):
            x0 = -1.5 + j * 0.5
            strip(walk, x0, x0 + 0.5, y0, y1, ((0xD9574C, 0xF0A89E), (0xF0A89E, 0xFFF6E8))[i % 2][j % 2])
    for x in (-1.5, -0.5, 0.5, 1.5):
        strip(line, x - 0.03, x + 0.03, 0, CHUNK, 0xFFFFFF)
    wall = 7.2
    for side in (-1, 1):
        for i in range(20):  # la rive, puis la fondue
            y0, y1 = i * 1.05, (i + 1) * 1.05
            edge0, edge1 = (3.3 + 0.35 * math.sin(math.tau * k / 20 * 2 + side) for k in (i, i + 1))
            quad = [(side * 1.54, y0, 0), (side * edge0, y0, -0.04), (side * edge1, y1, -0.04), (side * 1.54, y1, 0)]
            detail.poly(quad if side > 0 else quad[::-1], shade(CHEESE, rng.uniform(0.93, 1.0)))
            quad = [(side * edge0, y0, -0.05), (side * wall, y0, -0.05), (side * wall, y1, -0.05), (side * edge1, y1, -0.05)]
            detail.poly(quad if side > 0 else quad[::-1], shade(MELTED, rng.uniform(0.97, 1.04)))
        x = side * wall
        for i in range(10):  # la paroi, en gros blocs
            y0, y1 = i * 2.1, (i + 1) * 2.1
            t0, t1 = (7.6 + 0.8 * math.sin(math.tau * k / 10 + variant * 0 + side) for k in (i, i + 1))
            quad = [(x, y0, -0.1), (x, y1, -0.1), (x, y1, t1), (x, y0, t0)]
            detail.poly(quad[:: -side], shade(CHEESE, 0.9 + 0.05 * (i % 3)))
        for k, (y, z, r) in enumerate(((1.7, 2.3, 1.15), (4.4, 5.0, 0.7), (6.2, 1.6, 0.6), (8.9, 3.7, 1.35), (12.4, 1.7, 0.85), (13.4, 5.4, 0.8), (16.2, 3.0, 1.2), (19.2, 5.0, 0.75), (19.3, 1.5, 0.55))):
            dent(detail, x, (y + variant * 1.3 + (side > 0) * 3.1) % 19 + 1, z, r, side)
        for k in range(12):  # la fondue bout
            bx, by, r = side * rng.uniform(4.0, 6.6), rng.uniform(0.4, 20.6), rng.uniform(0.1, 0.3)
            (crowd if k % 3 else detail).ball(r, (bx, by, -0.05), (0xFFD95E, MELTED)[k % 2], scale=(1, 1, 0.75))
        for k in range(3):  # des bouts de pain y flottent
            bx, by = side * rng.uniform(4.2, 6.3), 3.4 + k * 6.6 + rng.uniform(-1, 1)
            detail.box(0.62, 0.6, 0.5, (bx, by, -0.16), 0xF3DDB0, bevel=0.05, rot=(rng.uniform(-18, 18), rng.uniform(-14, 14), rng.uniform(0, 90)))
            detail.box(0.64, 0.12, 0.52, (bx, by + 0.28, -0.16), 0xB9713A, rot=(0, 0, 10))
        for k in range(2):  # les fourchettes des géants
            fx, fy, tint = side * 5.0, 6.2 + k * 10.4 - (side > 0) * 3.4, (RED, 0x3B78C4, 0x3FA66B, 0x9A5FB5)[(k + (side > 0) * 2 + variant) % 4]
            lean = side * -9
            detail.cyl(0.09, 4.4, (fx, fy, -0.2), STEEL, sides=7, rot=(0, lean, 0))
            top = (fx + 4.4 * math.sin(math.radians(lean)), fy, 4.1)
            detail.cyl(0.17, 1.5, top, WOOD, r2=0.2, sides=9, rot=(0, lean, 0))
            detail.cyl(0.21, 0.3, (top[0] + 1.4 * math.sin(math.radians(lean)), fy, top[2] + 1.4), tint, sides=9, rot=(0, lean, 0))
        furs = (0xC9C3CE, 0xA98F7A, 0xF3EFE9)
        for k in range(5):
            mouse(crowd, side * (2.25 + 0.55 * (k % 2)), 1.6 + k * 4.2 + (side > 0) * 1.7, side * -52, furs[(k + variant) % 3], "fork" if (k + (side > 0)) % 2 else "phone")
    arch(detail, 4.0 if variant else 14.5, 7 + variant)
    return [walk, line, detail, crowd]


def cheese_end():
    """Au fond : le caquelon. Le tout premier, paraît-il."""
    p, far = Part("backdrop"), 300
    ridge(p, [(-260, -20), (260, -20), (260, 230), (-260, 230)], far + 40, 0xE8A52E)
    rng = random.Random(3)
    for k, (color, high) in enumerate(((0xEDB23F, 120), (0xF2BF4E, 70), (0xF7CE5B, 34))):
        points = [(-260 + 40 * j, high + rng.uniform(-14, 14)) for j in range(14)]
        ridge(p, [(-260, -20), (260, -20), *points[::-1]], far + 34 - k * 4, color)
    for cx, cz, r in ((-150, 88, 26), (-92, 40, 17), (120, 96, 30), (178, 44, 20), (76, 34, 12), (-196, 30, 15), (-52, 118, 14), (52, 128, 16)):
        for k, (size, color) in enumerate(((1.0, 0xF9DA7C), (0.88, RIND), (0.66, HOLLOW), (0.4, 0x8F5A17))):
            ridge(p, [(cx + r * size * a, cz + r * 0.12 * k + r * size * b) for a, b in circle(16)], far + 20 - k * 0.3, color)
    red, dark = 0xC63A32, 0x8E2620
    ridge(p, [(-26, -6), (26, -6), (20, 6), (-20, 6)], far + 11, 0x4A3B36)  # le réchaud, et sa flamme
    for cx in (-8, 0, 8):
        ridge(p, [(cx - 4, 5), (cx + 4, 5), (cx + 2.4, 13), (cx, 19), (cx - 2.4, 13)], far + 10.6, 0x6FC5F2)
    bowl = [(-46, 58), (-50, 44), (-44, 26), (-30, 17), (30, 17), (44, 26), (50, 44), (46, 58)]
    ridge(p, bowl, far + 10, red)
    ridge(p, [(-44, 26), (-30, 17), (30, 17), (44, 26), (36, 24), (-36, 24)], far + 9.8, dark)
    ridge(p, [(46, 48), (92, 60), (96, 68), (90, 72), (46, 57)], far + 9.6, red)
    ridge(p, [(-15, 34), (15, 34), (15, 40), (-15, 40)], far + 9.5, WHITE)  # une croix, tout de même
    ridge(p, [(-3, 28), (3, 28), (3, 46), (-3, 46)], far + 9.4, WHITE)
    ridge(p, [(48 * a, 58 + 9 * b) for a, b in circle(20)], far + 9.2, MELTED)
    ridge(p, [(43 * a, 58 + 7 * b) for a, b in circle(20)], far + 9.0, 0xFFE07A)
    for cx, w, drop in ((-34, 4, 20), (-14, 3, 13), (10, 5, 25), (31, 3.4, 15)):  # ça déborde
        ridge(p, [(cx - w, 52), (cx + w, 52), (cx + w * 0.8, 52 - drop), (cx, 47 - drop), (cx - w * 0.8, 52 - drop)], far + 8.8, MELTED)
    for cx, lean, tint in ((-26, -26, BLUE), (4, 6, GREEN), (24, 34, PURPLE)):
        ridge(p, [(cx - 1, 58), (cx + 1, 58), (cx + lean + 1, 118), (cx + lean - 1, 118)], far + 8.6, STEEL)
        ridge(p, [(cx + lean - 2.4, 114), (cx + lean + 2.4, 114), (cx + lean * 1.4 + 2.6, 142), (cx + lean * 1.4 - 2.2, 142)], far + 8.4, WOOD)
        ridge(p, [(cx + lean * 1.4 - 2.8, 140), (cx + lean * 1.4 + 3, 140), (cx + lean * 1.44 + 3, 147), (cx + lean * 1.44 - 2.8, 147)], far + 8.2, tint)
    beacon = Part("beacon")
    for k in range(6):  # la vapeur, dorée
        cx, cz = -30 + k * 12, 80 + 16 * (k % 3)
        beacon.poly([(cx + (13 + k) * a, far - 2, cz + (10 + k) * b) for a, b in circle(12)], 0x3A2A0A)
    for _ in range(50):
        cx, cz, s = rng.uniform(-180, 180), rng.uniform(6, 170), rng.uniform(0.6, 1.4)
        beacon.poly([(cx + s * a, far - 3, cz + s * b) for a, b in circle(5)], 0xFFE9A8)
    return [[p, beacon]]


MODELS = {
    "passages/footprint": footprint,
    "passages/fondue-bread": fondue_bread,
    "worlds/cheese": lambda: [cheese(0), cheese(1)],
    "worlds/cheese-horizon": cheese_end,
}
