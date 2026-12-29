"""Le passage secret de Genève : le fond de la rade.

On y tombe par une flaque. Au-dessus, les cygnes pédalent et une Mouette passe. Au fond, le Jet d'eau
prend son élan. Le nœud `crowd` monte et descend avec les vagues, voir Scenery.ts.
"""

import math
import random

from palette import *
from street import CHUNK, ridge, ring, strip
from tokyo import circle
from toykit import Part, shade

SAND, SILT, DEEP = 0xE6D6A6, 0x9DB08A, 0x1C6B84
WEEDS = (0x3E9B6B, 0x57B071, 0x2F8060, 0x7FBF63)
SURFACE = 7.6  # hauteur de l'eau (m)
MOUETTE_YELLOW, MOUETTE_RED = 0xF7C531, 0xD8372C

# ---------------------------------------------------------------------------- ce qu'on y ramasse


def dial(p, x, z, r, y, ink=INK):
    """Un cadran. Il est 10 h 10, comme sur toutes les publicités."""
    n = 16
    p.poly([(x + r * a, y, z + r * b) for a, b in circle(n)], 0xFFFDF6)
    for k in range(12):
        a = k * math.pi / 6
        long = r * (0.2 if k % 3 == 0 else 0.1)
        cx, cz = x + math.sin(a) * (r * 0.86 - long / 2), z + math.cos(a) * (r * 0.86 - long / 2)
        p.box(r * 0.07, 0.004, long, (cx - math.sin(a) * long / 2, y - 0.003, cz - math.cos(a) * long / 2), ink, rot=(0, math.degrees(a), 0))
    for angle, length, w, color in ((-52, 0.5, 0.1, ink), (52, 0.68, 0.075, ink), (180, 0.6, 0.035, RED)):
        p.box(r * w, 0.006, r * length, (x, y - 0.006, z), color, rot=(0, angle, 0))
    p.cyl(r * 0.08, 0.012, (x, y - 0.002, z), RED, rot=(90, 0, 0), sides=6)


def wrist_watch():
    p, z = Part("body"), 1.05
    strap = 0x2F6EB5
    for up in (-1, 1):
        p.box(0.24, 0.05, 0.2, (0, 0.01, z + 0.19 if up > 0 else z - 0.39), strap, top=(0.86, 1) if up > 0 else (1.16, 1))
        for k in range(2):
            p.box(0.03, 0.055, 0.03, (0, 0.008, z + up * (0.27 + 0.07 * k) - 0.015), shade(strap, 0.6))
    p.cyl(0.24, 0.1, (0, 0.05, z), 0xD8DEE6, rot=(90, 0, 0), sides=18, bevel=0.015)
    dial(p, 0, z, 0.2, -0.053)
    p.box(0.05, 0.05, 0.06, (0.26, 0.0, z - 0.03), GOLD)
    return p


def pocket_watch():
    p, z = Part("body"), 0.98
    p.cyl(0.27, 0.09, (0, 0.045, z), 0xF2B632, rot=(90, 0, 0), sides=18, bevel=0.015)
    dial(p, 0, z, 0.22, -0.048, 0x3A2A1A)
    p.box(0.07, 0.07, 0.07, (0, 0, z + 0.26), 0xD9982A)
    ring(p, (0, 0, z + 0.39), 0.055, 0.016, 0xF2B632, rot=(90, 0, 0), sides=10)
    for k in range(5):  # la chaîne
        a = 0.5 + k * 0.42
        ring(p, (0.04 + 0.3 * math.sin(a), 0.0, z + 0.2 + 0.26 * math.cos(a)), 0.034, 0.012, 0xD9982A, rot=(90 if k % 2 else 60, 0, 30 * k), sides=6)
    return p


def alarm_clock():
    p, z, shell = Part("body"), 1.0, 0xE2483D
    p.cyl(0.24, 0.16, (0, 0.08, z), shell, rot=(90, 0, 0), sides=18, bevel=0.02)
    dial(p, 0, z, 0.195, -0.083)
    for side in (-1, 1):
        p.ball(0.11, (side * 0.17, 0, z + 0.27), GOLD, scale=(1, 1, 0.75), rot=(0, side * 34, 0))
        p.tube([(side * 0.14, 0, z - 0.18), (side * 0.2, 0, z - 0.29)], 0.03, INK, sides=6)
    p.box(0.04, 0.04, 0.12, (0, 0, z + 0.24), INK)
    p.ball(0.045, (0, 0, z + 0.38), INK)
    return p


def lake_watch():
    """Tombées d'un quai, d'une Mouette ou d'un selfie. Toutes à l'heure."""
    return [[wrist_watch()], [pocket_watch()], [alarm_clock()]]


# ---------------------------------------------------------------------------- le décor


def weed(p, x, y, height, rng):
    """Une touffe d'algues, qui penche toute du même côté."""
    lean = rng.uniform(0.1, 0.3)
    for k in range(rng.randint(3, 5)):
        color = rng.choice(WEEDS)
        cx, cy = x + rng.uniform(-0.3, 0.3), y + rng.uniform(-0.3, 0.3)
        h, w = height * rng.uniform(0.6, 1), rng.uniform(0.07, 0.12)
        n = 5
        side = lambda t: cx + lean * h * t * t + 0.08 * math.sin(6 * t + k)
        left = [(side(i / n) - w * (1 - 0.85 * i / n), cy, h * i / n - 0.08) for i in range(n + 1)]
        right = [(side(i / n) + w * (1 - 0.85 * i / n), cy, h * i / n - 0.08) for i in range(n, -1, -1)]
        p.poly(left + right, color)
        p.poly((left + right)[::-1], shade(color, 0.8))


def boulder(p, x, y, r, rng, tint=0x8E9AA0):
    p.ball(r, (x, y, r * 0.35), shade(tint, rng.uniform(0.9, 1.1)), scale=(1.25, 1, 0.8), rot=[rng.uniform(0, 90) for _ in range(3)])


def swan(p, x, y, turn, k=1.0):
    """Un cygne, vu de dessous. En haut il est majestueux. En bas, il pédale."""
    s = Part("swan")
    s.ball(0.55, (0, 0, SURFACE + 0.12), WHITE, scale=(0.75, 1.35, 0.55), sub=2)
    s.ball(0.2, (0, 0.72, SURFACE + 0.08), WHITE, scale=(0.8, 1.4, 0.6))
    for side in (-1, 1):
        y0 = side * 0.22
        s.tube([(side * 0.18, y0 * 0.4, SURFACE - 0.15), (side * 0.2, y0, SURFACE - 0.55)], 0.035, 0xF58634, sides=5)
        web = [(0, 0, 0), (-0.13, -0.24, 0.03), (0, -0.3, 0.03), (0.13, -0.24, 0.03)]
        at = lambda q: (side * 0.2 + q[0], y0 + q[1], SURFACE - 0.56 + q[2] + side * 0.06)
        s.poly([at(q) for q in web], 0xF0642E)
        s.poly([at(q) for q in web[::-1]], 0xF58634)
    p.join(s.moved((x, y, 0), turn))


def little_perch(p, x, y, z, turn, k=1.0):
    """Une perche du lac, en banc."""
    f = Part("fish")
    f.ball(0.2 * k, (0, 0, 0), 0x9AA548, scale=(1.55, 0.5, 0.8))
    f.prism([(0.24 * k, 0.02 * k), (0.42 * k, 0.16 * k), (0.42 * k, -0.16 * k), (0.24 * k, -0.02 * k)], 0.02, (0, -0.01, 0), 0xF0642E)
    f.prism([(-0.08 * k, 0.12 * k), (0.02 * k, 0.27 * k), (0.12 * k, 0.11 * k)], 0.02, (0, -0.01, 0), 0x5E6B34)
    for dx, r in ((-0.1, 0.148), (0.0, 0.163), (0.1, 0.15)):
        f.cyl(r * k, 0.035 * k, ((dx - 0.017) * k, 0, 0), 0x4C5A2A, rot=(0, 90, 0), sides=8, scale=(1, 0.64, 1))
    for side in (-1, 1):
        f.box(0.03 * k, 0.02, 0.03 * k, (-0.21 * k, side * 0.075 * k, 0.03 * k), INK)
    p.join(f.moved((x, y, z), turn))


def mouette(p, x, y):
    """La coque d'une Mouette, jaune et rouge, vue d'en dessous."""
    keel = [(-1.25, -4.6), (1.25, -4.6), (1.3, 2.6), (0.75, 4.6), (0.0, 5.6), (-0.75, 4.6), (-1.3, 2.6)]
    b = Part("boat")
    b.slab(keel, 0.62, (0, 0, SURFACE - 0.32), MOUETTE_YELLOW)
    b.slab([(px * 0.74, py * 0.86) for px, py in keel], 0.34, (0, 0, SURFACE - 0.6), MOUETTE_RED)
    b.box(0.12, 6.4, 0.22, (0, -0.4, SURFACE - 0.8), shade(MOUETTE_RED, 0.75))
    b.box(0.08, 0.4, 0.5, (0, -4.5, SURFACE - 0.85), IRON)
    for a in (0, 60, 120):
        b.box(0.62, 0.05, 0.12, (0, -4.15, SURFACE - 0.68), GOLD, rot=(0, a, 0))
    for k in range(9):  # son sillage
        b.ball(0.1 + 0.03 * (k % 3), (0.3 * math.sin(k * 2.1), -4.9 - 0.45 * k, SURFACE - 0.6 + 0.05 * k), WHITE)
    p.join(b.moved((x, y, 0), 0))


def bicycle(p, x, y, turn, rng):
    """Un vélo. Il y en a toujours un."""
    b, frame = Part("bike"), 0xE36F8E
    for wx in (-0.55, 0.55):
        ring(b, (wx, 0, 0.34), 0.32, 0.028, INK, rot=(90, 0, 0), sides=14)
        for a in (0, 60, 120):
            b.box(0.6, 0.012, 0.014, (wx, 0, 0.333), STEEL, rot=(0, a, 0))
    b.tube([(-0.55, 0, 0.34), (-0.2, 0, 0.78), (0.4, 0, 0.8), (0.0, 0, 0.34), (-0.55, 0, 0.34)], 0.028, frame, sides=5)
    b.tube([(-0.2, 0, 0.78), (0.0, 0, 0.34)], 0.028, frame, sides=5)
    b.tube([(0.55, 0, 0.34), (0.38, 0, 0.98), (0.46, -0.2, 1.02)], 0.026, STEEL, sides=5)
    b.box(0.24, 0.12, 0.06, (-0.22, 0, 0.86), INK)
    b.box(0.3, 0.26, 0.2, (0.6, 0, 0.78), 0xC98F55, top=(1.2, 1.2))
    weed(b, 0.6, 0, 0.9, rng)
    for vert in b.bm.verts:  # penché, à moitié ensablé
        a = math.radians(24)
        yy, zz = vert.co.y, vert.co.z
        vert.co.y, vert.co.z = yy * math.cos(a) - zz * math.sin(a), yy * math.sin(a) + zz * math.cos(a) - 0.16
    p.join(b.moved((x, y, 0), turn))


def selfie_stick(p, x, y, turn):
    """La perche à selfie. Elle filme toujours."""
    s = Part("stick")
    s.tube([(0, 0, -0.1), (0.12, 0, 1.5)], 0.028, STEEL, sides=6)
    s.cyl(0.05, 0.4, (0, 0, -0.05), INK, sides=6, rot=(0, 4, 0))
    s.box(0.44, 0.05, 0.24, (0.13, -0.02, 1.5), INK, bevel=0.015)
    s.box(0.36, 0.02, 0.18, (0.13, -0.045, 1.53), 0xBFF3FF)
    s.box(0.05, 0.03, 0.05, (0.27, -0.055, 1.62), RED)
    p.join(s.moved((x, y, 0), turn))


def anchor(p, x, y, turn):
    a = Part("anchor")
    a.box(0.14, 0.12, 1.5, (0, 0, 0.1), IRON)
    a.box(0.7, 0.12, 0.12, (0, 0, 1.2), IRON)
    ring(a, (0, 0, 1.74), 0.13, 0.04, IRON, rot=(90, 0, 0), sides=10)
    a.tube([(-0.62, 0, 0.62), (-0.42, 0, 0.24), (0, 0, 0.1), (0.42, 0, 0.24), (0.62, 0, 0.62)], 0.08, IRON, sides=6)
    for side in (-1, 1):
        a.prism([(side * 0.5, 0.55), (side * 0.78, 0.55), (side * 0.66, 0.84)], 0.1, (0, -0.05, 0), IRON)
    for k in range(7):
        ring(a, (0.12 * k + 0.1, 0.2 * k, 1.7 - 0.24 * k if k < 7 else 0.05), 0.09, 0.028, 0x6B7686, rot=(90 if k % 2 else 0, 20, 40), sides=6)
    for vert in a.bm.verts:
        t = math.radians(-20)
        xx, zz = vert.co.x, vert.co.z
        vert.co.x, vert.co.z = xx * math.cos(t) - zz * math.sin(t), xx * math.sin(t) + zz * math.cos(t) - 0.1
    p.join(a.moved((x, y, 0), turn))


def niton(p, x, y, rng):
    """Une des pierres du Niton. En Suisse, toutes les altitudes se mesurent à partir d'elle."""
    for k in range(9):
        z = k * 1.02
        r = 2.5 - 0.17 * k
        p.ball(r, (x + rng.uniform(-0.3, 0.3), y + rng.uniform(-0.3, 0.3), z), shade(0x8A9490, rng.uniform(0.86, 1.06)), scale=(1, 1.1, 0.52), rot=(0, 0, rng.uniform(0, 90)))
    face = -math.copysign(1, x)
    plate = Part("plate")
    plate.box(1.1, 0.1, 0.7, (0, 0, 0), 0xB08A3E, bevel=0.03)
    for k in range(3):
        plate.front(0, 0.16 + k * 0.17, 0.8 - 0.2 * (k % 2), 0.07, 0x6A4F1E, y=-0.06)
    p.join(plate.moved((x + face * 2.35, y - 0.6, 1.5), face * 62))


def lakebed(variant):
    """Un tronçon du fond de la rade."""
    rng = random.Random(41 + variant)
    walk, line, detail, crowd = Part("sidewalk"), Part("line"), Part("detail"), Part("crowd")
    for i in range(10):  # le sable, ridé par le courant
        for x0, x1 in ((-1.46, -0.52), (-0.48, 0.48), (0.52, 1.46)):
            strip(walk, x0, x1, i * 2.1, i * 2.1 + 1.0, shade(0xFFFFFF, rng.uniform(0.95, 1)))
            strip(walk, x0, x1, i * 2.1 + 1.0, (i + 1) * 2.1, shade(0xFFFFFF, rng.uniform(0.9, 0.94)))
    for x in (-1.5, -0.5, 0.5, 1.5):
        strip(line, x - 0.03, x + 0.03, 0, CHUNK, 0xFFFFFF)
    for side in (-1, 1):
        columns = (1.54, 2.8, 4.4, 6.6, 10.0, 15.0)
        for i in range(10):  # le fond remonte vers les bords
            for a, b in zip(columns, columns[1:]):
                za, zb = 0.05 * (a - 1.54) ** 1.2 - 0.04, 0.05 * (b - 1.54) ** 1.2 - 0.04
                y0, y1 = i * 2.1, (i + 1) * 2.1
                mix = (b - 1.5) / 13.5
                tint = shade(SAND if mix < 0.4 else SILT, rng.uniform(0.86, 1.0) * (1 - 0.25 * mix))
                quad = [(side * a, y0, za), (side * b, y0, zb), (side * b, y1, zb), (side * a, y1, za)]
                detail.poly(quad if side > 0 else quad[::-1], tint)
        for k in range(8):
            weed(detail, side * rng.uniform(1.95, 3.0), 1.3 + k * 2.6 + rng.uniform(-0.5, 0.5), rng.uniform(0.6, 1.5), rng)
        for k in range(7):
            weed(detail, side * rng.uniform(3.8, 8.5), 1.5 + k * 3 + rng.uniform(-0.8, 0.8), rng.uniform(1.8, 4.2), rng)
        for k in range(6):
            boulder(detail, side * rng.uniform(2.2, 6.5), rng.uniform(0.5, 20.5), rng.uniform(0.22, 0.62), rng)
        for k in range(12):  # des galets
            detail.ball(rng.uniform(0.05, 0.12), (side * rng.uniform(1.62, 2.4), rng.uniform(0, CHUNK), 0.02), rng.choice((0xC9C2B0, 0xA7B4B8, 0xE8E0CC)), scale=(1.3, 1, 0.6))
        for k in range(3):  # un banc de perches
            x, y, z = side * rng.uniform(3.2, 5.5), 3.5 + k * 6.6, rng.uniform(2.0, 4.2)
            for j in range(4):
                little_perch(crowd, x + 0.75 * j - 1.1, y + 0.3 * (j % 2), z + 0.42 * ((j * 2) % 3), (180 if k % 2 else 0) + rng.uniform(-14, 14), rng.uniform(1.1, 1.7))
        for k in range(3):  # les cygnes
            swan(crowd, side * (2.3 + 1.6 * (k % 2)) + rng.uniform(-0.3, 0.3), 2.8 + k * 7 + (side > 0) * 3, rng.uniform(-40, 40))
        for k in range(4):  # des bulles qui montent
            x, y = side * rng.uniform(1.9, 5.5), 2.4 + k * 5.2
            for j in range(6):
                crowd.ball(0.05 + 0.014 * j, (x + 0.12 * math.sin(j * 1.8), y, 0.6 + j * 0.72), (0xE9FBFF, 0xBFEFF7)[j % 2])
    for i in range(14):  # la surface, vue d'en bas, qui miroite
        for j in range(15):
            if (i * 5 + j * 3 + variant) % 4 == 0:
                continue
            x0, y0 = -15 + j * 2.0 + 0.7 * (i % 2), i * 1.5
            tint = (0x8FE3EE, 0x6FD0E0, 0xC9F6FA, 0x7ADAE8)[(i * 3 + j * 7 + variant) % 4]
            w, d = rng.uniform(1.1, 1.8), rng.uniform(0.7, 1.2)
            detail.poly([(x0, y0, SURFACE + 0.35), (x0 + w * 0.4, y0 + d, SURFACE + 0.35), (x0 + w, y0 + d * 0.7, SURFACE + 0.35), (x0 + w * 0.8, y0, SURFACE + 0.35)], tint)
    if variant:
        mouette(detail, 5.6, 9)
        bicycle(detail, -3.1, 5.4, 62, rng)
        anchor(detail, 3.3, 15.8, -40)
    else:
        niton(detail, 8.6, 10.5, rng)
        selfie_stick(detail, -2.25, 6.2, 34)
        bicycle(detail, 3.2, 3.4, -70, rng)
        for k in range(4):  # un banc public, qui a glissé
            detail.box(0.12, 1.9, 0.07, (-3.5 + k * 0.17, 14.8, 0.5 + 0.02 * k), 0x3E9B6B, rot=(0, 6, 8))
        for dy in (-0.7, 0.7):
            detail.box(0.62, 0.1, 0.55, (-3.25, 14.8 + dy, 0), IRON, rot=(0, 6, 8))
    return [walk, line, detail, crowd]


def lake_end():
    """Au fond : la buse du Jet d'eau. Cinq cents litres par seconde, et personne ne filme de ce côté."""
    p, far = Part("backdrop"), 300
    rng = random.Random(9)
    for k, (h, color) in enumerate(((190, 0x3AA5BC), (120, 0x2F97B0), (74, 0x2788A3), (40, 0x1F7893), (16, DEEP))):
        ridge(p, [(-260, -20), (260, -20), (260, h), (-260, h)], far + 40 - k * 2, color)
    for side in (-1, 1):  # les murs du quai
        for k in range(5):
            x0 = side * (120 + k * 26)
            ridge(p, [(x0 - 13, -10), (x0 + 13, -10), (x0 + 13, 88 + 4 * (k % 2)), (x0 - 13, 88 + 4 * (k % 2))], far + 26, shade(0x3C7F8C, 1 - 0.05 * (k % 3)))
    hills = [(-200, -10), (-160, 22), (-96, 12), (-50, 24), (-24, 8), (24, 8), (58, 26), (112, 12), (160, 24), (200, -10)]
    ridge(p, hills, far + 20, 0x2B7F8E)
    ridge(p, [(-10, -4), (10, -4), (7, 10), (4.6, 20), (-4.6, 20), (-7, 10)], far + 8, 0x5B6B76)  # la buse
    for z in (6, 13):
        ridge(p, [(-8.6, z), (8.6, z), (8.2, z + 2.6), (-8.2, z + 2.6)], far + 7, GOLD)
    ridge(p, [(-3.4, 20), (3.4, 20), (9, 96), (17, 132), (-17, 132), (-9, 96)], far + 6, 0xE9FBFF)
    ridge(p, [(-1.4, 20), (1.6, 20), (4, 100), (6, 128), (-6, 128), (-4, 100)], far + 5, WHITE)
    for k in range(60):  # l'écume
        z = 26 + 1.8 * k
        x = rng.uniform(-1, 1) * (5 + z * 0.13)
        r = rng.uniform(1.2, 3.6)
        p.poly([(x + r * a, far + 4, z + r * b) for a, b in circle(7)], rng.choice((WHITE, 0xD3F5FA, 0xB7ECF4)))
    ridge(p, [(-240, 128), (240, 128), (240, 210), (-240, 210)], far + 3, 0x9FE6F0)  # la surface, au loin
    for k in range(46):
        x, z = rng.uniform(-220, 220), 131 + rng.uniform(0, 40)
        w = rng.uniform(8, 26)
        ridge(p, [(x - w, z), (x, z + 1.6), (x + w, z), (x, z - 1.6)], far + 2, rng.choice((0xD9F9FC, 0xC2F1F7)))
    for k in range(9):  # des poissons, très loin
        x, z = -86 + 21 * k + rng.uniform(-6, 6), 34 + rng.uniform(0, 44)
        if abs(x) < 20:
            continue
        s = rng.choice((-1, 1))
        ridge(p, [(x - 5, z), (x, z + 2), (x + 5, z), (x, z - 2)], far + 1, 0x2A6F80)
        ridge(p, [(x + s * 4, z), (x + s * 8, z + 2.4), (x + s * 8, z - 2.4)], far + 1, 0x2A6F80)
    beacon = Part("beacon")
    for x, w, lean in ((-120, 16, 40), (-62, 11, 26), (-20, 8, 8), (34, 12, -10), (84, 15, -28), (150, 18, -46)):  # le soleil, à travers l'eau
        ridge(beacon, [(x - w, 190), (x + w, 190), (x + lean + w * 2.4, -10), (x + lean - w * 2.4, -10)], far - 4, 0x1B4048)
    return [[p, beacon]]


MODELS = {
    "passages/lake-watch": lake_watch,
    "worlds/rade": lambda: [lakebed(0), lakebed(1)],
    "worlds/rade-horizon": lake_end,
}
