"""Le décor de New York : une avenue en fin de journée, taxis, food truck, escaliers de secours.

Même profil de rue que Genève (voir street.py). Tous les immeubles et commerces sont inventés.
"""

import math
import random

from obstacles import face, person
from palette import *
from street import (
    CHUNK,
    ROAD_Z,
    across,
    blade,
    crossing,
    goods,
    pavement,
    ridge,
    ring,
    shop,
    strip,
    tree,
    write,
)
from toykit import Part, ground_faces, shade

LANES = (5.95, 8.15)  # les deux voies de circulation ; le long du trottoir, on se gare
TAXI = 0xFFC21F


# ---------------------------------------------------------------------------- sol


def ground(crosswalk):
    """Sol d'un tronçon : dalles de béton, grille de métro, plaques d'égout qui fument."""
    walk, line, detail = pavement(40 + crosswalk, paving=(0.88, 0.96), kerb=0xD5D2CC)
    road = Part("road")
    strip(road, 2.8, 4.88, 0, CHUNK, 0xF2F2F2, ROAD_Z)
    strip(road, 4.88, 9.35, 0, CHUNK, 0xFFFFFF, ROAD_Z)
    paint = ROAD_Z + 0.012
    if crosswalk:
        crossing(detail, WHITE)
        strip(detail, 4.95, 7.0, 11.9, 12.2, WHITE, paint)
        strip(detail, 7.1, 9.2, 7.0, 7.3, WHITE, paint)
    for x in (6.97, 7.13):  # la double ligne jaune, coupée au passage piéton
        for y0, y1 in ((0, 7.3), (11.9, CHUNK)) if crosswalk else ((0, CHUNK),):
            strip(detail, x - 0.04, x + 0.04, y0, y1, 0xF2B632, paint)
    for k in range(3):  # places de parking
        y0 = 1.2 + k * 6.6
        if not crosswalk or abs(y0 - 7.8) > 3:
            strip(detail, 2.95, 4.85, y0, y0 + 0.1, 0xE6E6E6, paint)

    y0 = 13.2 if crosswalk else 9.6  # la grille du métro
    strip(detail, 1.62, 2.52, y0, y0 + 3.0, 0x4B515B, 0.006)
    for k in range(11):
        strip(detail, 1.66, 2.48, y0 + 0.08 + k * 0.27, y0 + 0.2 + k * 0.27, 0x8F98A3, 0.012)
    y0 = 3.4 if crosswalk else 16.2  # la trappe de cave d'un commerce
    strip(detail, -2.62, -1.62, y0, y0 + 1.5, 0x6F7884, 0.006)
    for side in (0, 1):
        strip(
            detail, -2.58, -1.66, y0 + 0.04 + side * 0.73, y0 + 0.73 + side * 0.73, 0xA7B0BA, 0.012
        )

    x, y = (8.15, 3.0) if crosswalk else (5.95, 5.2)  # une plaque d'égout et sa vapeur
    ringed = [(x + 0.42 * math.cos(a), y + 0.42 * math.sin(a), paint) for a in turn(12)]
    detail.poly(ringed, 0x3D424B)
    for r, dx, dz in ((0.2, 0, 0.12), (0.32, 0.12, 0.5), (0.42, -0.1, 1.05), (0.36, 0.2, 1.65), (0.24, 0.42, 2.15)):  # fmt: skip
        detail.ball(r, (x + dx, y, ROAD_Z + dz), 0xFFF9EE, rot=(dx * 90, dz * 40, 0))
    return [walk, road, line, detail]


def turn(n, start=0.0):
    """`n` angles régulièrement répartis sur un tour."""
    return [2 * math.pi * k / n + start for k in range(n)]


# ---------------------------------------------------------------------------- façades

SHOP, FLOOR = 3.4, 2.75  # hauteur du rez-de-chaussée et d'un étage


def sash(b, fine, x, z, w, h, trim, glass, frame, cooler=False, hood=False):
    """Fenêtre à guillotine, et parfois son climatiseur."""
    b.front(x, z, w, h, glass, y=-0.02)
    b.box(w + 0.3, 0.14, 0.2, (x, -0.07, z + h), trim)
    b.box(w + 0.24, 0.2, 0.1, (x, -0.1, z - 0.1), trim)
    if hood:
        b.prism(
            [(-0.72, 0), (0.72, 0), (0.5, 0.24), (-0.5, 0.24)], 0.2, (x, -0.2, z + h + 0.18), trim
        )
    for side in (-1, 1):
        b.box(0.08, 0.08, h, (x + side * (w / 2 + 0.02), -0.04, z), frame)
    fine.front(x, z + h * 0.52, w, 0.07, frame, y=-0.04)
    fine.front(x, z, 0.05, h, frame, y=-0.035)
    if cooler:
        b.box(0.6, 0.42, 0.4, (x, -0.2, z), 0xD9DEE0)
        fine.front(x, z + 0.07, 0.48, 0.25, 0x98A4AC, y=-0.42)


def cornice(b, fine, width, z, color, depth=0.62):
    """La grosse corniche à consoles des immeubles du début du XXe siècle."""
    b.box(width, 0.16, 0.5, (0, -0.08, z - 0.5), shade(color, 0.9))
    b.box(width, depth, 0.2, (0, -depth / 2, z), color)
    b.box(width, depth + 0.14, 0.12, (0, -depth / 2 - 0.07, z + 0.2), shade(color, 1.06))
    n = round(width / 0.7)
    for k in range(n):
        x = (k - (n - 1) / 2) * width / n
        fine.box(0.18, depth * 0.55, 0.42, (x, -depth * 0.27, z - 0.42), color, top=(1, 1.5))


def fire_escape(b, fine, x, w, floors, color=IRON):
    """L'escalier de secours en zigzag, un palier par étage."""
    d = 0.95
    for floor in range(floors):
        z = SHOP + floor * FLOOR + 0.3
        b.box(w, d, 0.08, (x, -d / 2, z), color)
        for h in (0.45, 0.88):
            b.box(w, 0.05, 0.05, (x, -d, z + h), color)
            for side in (-1, 1):
                b.box(0.05, d, 0.05, (x + side * w / 2, -d / 2, z + h), color)
        for side in (-1, 1):
            b.box(0.06, 0.06, 0.92, (x + side * w / 2, -d, z), color)
        for k in range(1, round(w / 0.3)):
            fine.box(0.03, 0.03, 0.85, (x - w / 2 + k * 0.3, -d, z), color)
        if floor < floors - 1:
            s = 1 if floor % 2 else -1
            x0, x1 = x - s * w * 0.4, x + s * w * 0.3
            for y in (-0.74, -0.34):
                b.tube([(x0, y, z + 0.06), (x1, y, z + FLOOR)], 0.04, color, sides=4)
            for k in range(1, 9):
                t = k / 9
                fine.box(0.2, 0.4, 0.04, (x0 + (x1 - x0) * t, -0.54, z + FLOOR * t), color)
    z = SHOP + 0.3  # l'échelle du bas, toujours relevée
    for dx in (-0.18, 0.18):
        b.box(0.05, 0.05, 1.5, (x + w * 0.28 + dx, -d + 0.06, z - 0.62), color)
    for k in range(5):
        fine.box(0.36, 0.04, 0.04, (x + w * 0.28, -d + 0.06, z - 0.52 + k * 0.3), color)


def water_tower(b, x, y, z, r=1.1):
    """Le château d'eau en bois, sur presque tous les toits."""
    for sx in (-1, 1):
        for sy in (-1, 1):
            foot, top = (
                (x + sx * r * 0.8, y + sy * r * 0.8, z),
                (x + sx * r * 0.62, y + sy * r * 0.62, z + 1.5),
            )
            b.tube([foot, top], 0.07, IRON, sides=4)
    b.box(r * 1.9, r * 1.9, 0.12, (x, y, z + 1.5), IRON)
    wood = 0xB07A52
    b.cyl(r, 1.9, (x, y, z + 1.62), wood, r2=r * 0.94, sides=10)
    for h in (0.3, 0.95, 1.6):
        b.cyl(r * 1.02, 0.08, (x, y, z + 1.62 + h), shade(wood, 0.7), r2=r * 1.0, sides=10)
    b.cyl(r * 1.12, 0.85, (x, y, z + 3.5), shade(wood, 0.82), r2=0.06, sides=10)


def stars_and_stripes(b, x, z):
    """Le drapeau, version jouet, sur une hampe inclinée."""
    b.tube([(x, 0, z), (x, -1.5, z + 0.8)], 0.03, WHITE, sides=5)
    y0, top, w, h = -1.42, z + 0.66, 1.25, 0.84
    for k in range(7):
        low = top - (k + 1) * h / 7
        b.box(0.04, w, h / 7, (x, y0 + w / 2, low), WHITE if k % 2 else RED)
    b.box(0.06, w * 0.44, h * 4 / 7, (x, y0 + w * 0.22, top - h * 4 / 7), 0x3A5BA0)
    for j in range(2):
        for i in range(3):
            b.box(0.075, 0.07, 0.07, (x, y0 + 0.11 + i * 0.165, top - 0.16 - j * 0.2), WHITE)


def finish(b, fine):
    """Retire ce qu'on ne voit jamais : l'arrière, le dessous posé au sol, les bouts des barreaux."""
    hidden = lambda c, n, area: n.y > 0.9 or ground_faces(c, n) or (abs(n.z) > 0.9 and area < 0.004)
    return [[b.cull(hidden), fine.cull(hidden)]]


def walls(seed, width, floors, wall, trim, frame, bays, w=1.0, h=1.62, coolers=0.0, hood=False):
    """Le corps d'un immeuble ancien et ses rangées de fenêtres."""
    rng = random.Random(seed)
    b, fine = Part("facade"), Part("fine")
    top = SHOP + floors * FLOOR
    b.box(width, 4, top, (0, 2, 0), wall)
    b.box(width, 0.22, 0.2, (0, -0.11, SHOP - 0.05), trim)
    for floor in range(floors):
        z = SHOP + floor * FLOOR + 0.62
        for k in range(bays):
            x = (k - (bays - 1) / 2) * width / bays
            glass = rng.choice((GLASS, GLASS, GLASS_DARK, WARM, WARM))
            sash(b, fine, x, z, w, h, trim, glass, frame, rng.random() < coolers, hood)
    return b, fine, top


def tenement():
    """L'immeuble de briques, son escalier de secours, une pizzeria et une épicerie."""
    width = 8.4
    b, fine, top = walls(3, width, 5, 0xD2684E, CREAM, WHITE, 4, coolers=0.3)
    for floor in range(5):  # chaînes de pierre aux angles
        for k in range(3):
            for side in (-1, 1):
                z = SHOP + floor * FLOOR + 0.25 + k * 0.92
                b.box(0.42, 0.06, 0.42, (side * (width / 2 - 0.21), -0.03, z), CREAM)
    fire_escape(b, fine, 0, 3.4, 5)
    cornice(b, fine, width, top, 0x5E8C78)
    b.box(width, 0.3, 0.9, (0, 0.15, top + 0.3), 0xD2684E)
    b.box(width, 0.42, 0.12, (0, 0.15, top + 1.2), CREAM)
    water_tower(b, 2.0, 1.6, top + 0.4)
    shop(b, fine, -2.1, 3.8, 0xB8392F, (0xE2483D, WHITE), 1, "pizza", "PIZZA")
    shop(b, fine, 2.1, 3.8, 0x2F7A56, (0x3FA66B, 0xF7D35E), -1, "deli", "DELI")
    blade(b, "PIZZA", -3.7, 7.9, RED, 0xFFF3C9, YELLOW)
    # L'étal de fruits devant l'épicerie.
    b.box(2.0, 0.7, 0.62, (2.6, -0.4, 0), 0x3B6E54, top=(1, 0.75))
    for k, color in enumerate((ORANGE, RED, 0xF7D35E, 0x7CC46A)):
        x = 1.86 + k * 0.49
        b.box(0.45, 0.6, 0.12, (x, -0.42, 0.6), WOOD, rot=(16, 0, 0))
        for i in range(3):
            for j in range(3):
                at = (x - 0.14 + i * 0.14, -0.6 + j * 0.17, 0.7 + j * 0.055)
                fine.ball(0.078, at, shade(color, 0.92 + 0.08 * ((i + j) % 2)))
    return finish(b, fine)


def brownstone():
    """La maison en grès brun : perron, bow-window, grosse corniche."""
    width, stone = 6.3, 0xB47C5C
    rng = random.Random(6)
    b, fine = Part("facade"), Part("fine")
    parlour, top = 1.5, 1.5 + 4 * 3.0
    trim = 0xD09B78
    b.box(width, 4, top, (0, 2, 0), stone)
    b.box(width, 0.16, parlour, (0, -0.08, 0), shade(stone, 0.84))
    b.box(width, 0.24, 0.14, (0, -0.12, parlour - 0.07), trim)
    door = 1.7
    for floor in range(4):
        z = parlour + floor * 3.0
        b.box(width, 0.12, 0.12, (0, -0.06, z + 2.8), trim)
        # Le bow-window, sur trois étages.
        if floor < 3:
            bow = [(-2.5, 0), (-2.0, -0.62), (0.2, -0.62), (0.7, 0)]
            b.slab(bow, 2.78, (0, 0, z), shade(stone, 1.06))
            b.slab(
                [(-2.62, 0), (-2.05, -0.74), (0.25, -0.74), (0.82, 0)], 0.16, (0, 0, z + 2.66), trim
            )
            b.slab(
                [(-2.62, 0), (-2.05, -0.74), (0.25, -0.74), (0.82, 0)], 0.12, (0, 0, z - 0.02), trim
            )
            for x in (-1.42, -0.38):
                glass = rng.choice((GLASS, GLASS_DARK, WARM))
                b.front(x, z + 0.55, 0.8, 1.8, glass, y=-0.64)
                fine.front(x, z + 1.5, 0.8, 0.07, WHITE, y=-0.66)
                for side in (-1, 1):
                    b.front(x + side * 0.43, z + 0.55, 0.07, 1.8, WHITE, y=-0.65)
            for a, c in (((-2.42, -0.1), (-2.08, -0.52)), ((0.28, -0.52), (0.62, -0.1))):
                nx, ny = (c[1] - a[1]) * 0.03, -(c[0] - a[0]) * 0.03
                quad = [(a[0] + nx, a[1] + ny), (c[0] + nx, c[1] + ny)]
                low, high = z + 0.55, z + 2.35
                points = [(*quad[0], low), (*quad[1], low), (*quad[1], high), (*quad[0], high)]
                b.poly(points, GLASS)
        else:
            for x in (-1.9, 0.0):
                sash(b, fine, x, z + 0.55, 1.0, 1.7, trim, WARM, WHITE, hood=True)
        if floor:
            sash(
                b, fine, door, z + 0.55, 1.0, 1.7, trim, rng.choice((GLASS, WARM)), WHITE, hood=True
            )
    cornice(b, fine, width, top + 0.4, 0x6E4A3A, 0.72)
    b.box(width, 0.3, 0.5, (0, 0.15, top), 0x6E4A3A)
    # La porte, sous son fronton, et le perron.
    b.box(1.5, 0.2, 2.5, (door, -0.1, parlour), trim)
    b.front(door, parlour, 1.06, 2.2, 0x3F2E2A, y=-0.21)
    for side in (-1, 1):
        b.box(0.47, 0.05, 2.1, (door + side * 0.255, -0.22, parlour), 0x2F6B5A)
        fine.front(door + side * 0.255, parlour + 0.95, 0.28, 0.85, WARM, y=-0.25)
        fine.ball(0.05, (door + side * 0.07, -0.27, parlour + 0.9), GOLD)
    b.prism([(-1.0, 0), (1.0, 0), (0, 0.5)], 0.5, (door, -0.45, parlour + 2.5), trim)
    steps = 7
    for k in range(steps):
        h = parlour * (steps - k) / steps
        b.box(1.3, 0.155, h, (door, -0.14 - k * 0.15, 0), shade(trim, 1.05 if k % 2 else 0.97))
    for side in (-1, 1):
        x = door + side * 0.74
        slope = [(0, 0), (-1.14, 0), (-1.14, 0.3), (0, parlour + 0.1)]
        across(b, slope, 0.18, (x, 0, 0), shade(stone, 0.92))
        b.tube([(x, -0.05, parlour + 0.85), (x, -1.08, 0.98)], 0.035, INK, sides=5)
        b.box(0.12, 0.12, 0.98, (x, -1.08, 0), INK)
        b.ball(0.09, (x, -1.08, 1.04), GOLD)
        for k in range(1, 6):
            z = 0.3 + (parlour - 0.2) * (1 - k / 6)
            fine.box(0.03, 0.03, 0.68, (x, -1.08 * k / 6, z), INK)
    # Soupirail, grille et bacs fleuris.
    b.front(-0.9, 0.3, 1.3, 0.8, WARM, y=-0.17)
    for k in range(12):
        fine.box(0.03, 0.03, 0.75, (-2.95 + k * 0.27, -0.95, 0), INK)
    b.box(3.2, 0.05, 0.05, (-1.45, -0.95, 0.72), INK)
    for x in (-2.6, -1.4):
        b.box(0.9, 0.3, 0.3, (x, -0.62, 0), 0x6E4A3A)
        for k in range(3):
            fine.ball(0.17, (x - 0.28 + k * 0.28, -0.62, 0.38), (0x5F9E5C, RED, 0x7CC46A)[k])
    return finish(b, fine)


def loft():
    """L'immeuble à façade de fonte de SoHo, un marchand de donuts au rez-de-chaussée."""
    width, floors, iron = 6.3, 4, 0xF1E8D6
    b, fine = Part("facade"), Part("fine")
    rng = random.Random(9)
    top = SHOP + floors * 3.0
    b.box(width, 4, top, (0, 2, 0), 0xD9CDB8)
    for floor in range(floors):
        z = SHOP + floor * 3.0
        b.box(width, 0.4, 0.2, (0, -0.2, z - 0.1), iron)
        b.box(width, 0.24, 0.24, (0, -0.12, z + 2.66), shade(iron, 0.93))
        for k in range(3):
            x = (k - 1) * 2.0
            b.front(x, z + 0.3, 1.66, 2.3, rng.choice((GLASS, GLASS, GLASS_DARK, WARM)), y=-0.02)
            fine.front(x, z + 1.75, 1.66, 0.08, WHITE, y=-0.04)
            for dx in (-0.42, 0, 0.42):
                fine.front(x + dx, z + 0.3, 0.05, 2.3, WHITE, y=-0.035)
        for k in range(4):  # colonnes de fonte
            x = (k - 1.5) * 2.0
            b.cyl(0.15, 2.4, (x, -0.16, z + 0.2), iron, sides=8)
            b.box(0.44, 0.36, 0.14, (x, -0.18, z + 2.52), iron)
            b.box(0.4, 0.34, 0.16, (x, -0.17, z + 0.1), iron)
    cornice(b, fine, width, top + 0.3, iron, 0.7)
    b.box(width, 0.3, 0.4, (0, 0.15, top), iron)
    b.prism(
        [(-1.4, 0), (1.4, 0), (1.0, 0.55), (0, 0.85), (-1.0, 0.55)],
        0.3,
        (0, -0.4, top + 0.62),
        iron,
    )
    fire_escape_green = 0x4E7A6A
    for floor in range(3):
        z = SHOP + 0.3 + floor * 3.0
        b.box(2.2, 0.9, 0.08, (2.0, -0.62, z), fire_escape_green)
        for h in (0.45, 0.88):
            b.box(2.2, 0.05, 0.05, (2.0, -1.06, z + h), fire_escape_green)
        for side in (-1, 1):
            b.box(0.06, 0.9, 0.05, (2.0 + side * 1.1, -0.62, z + 0.88), fire_escape_green)
            b.box(0.06, 0.06, 0.92, (2.0 + side * 1.1, -1.06, z), fire_escape_green)
        for k in range(1, 7):
            fine.box(0.03, 0.03, 0.85, (0.9 + k * 0.314, -1.06, z), fire_escape_green)
        if floor < 2:
            s = 1 if floor % 2 else -1
            b.tube(
                [(2.0 - s * 0.9, -0.8, z), (2.0 + s * 0.7, -0.8, z + 3.0)],
                0.045,
                fire_escape_green,
                sides=4,
            )
            b.tube(
                [(2.0 - s * 0.9, -0.5, z), (2.0 + s * 0.7, -0.5, z + 3.0)],
                0.045,
                fire_escape_green,
                sides=4,
            )
    water_tower(b, -1.6, 1.8, top + 0.2, 0.95)
    shop(b, fine, 0, 5.7, 0xE07FA2, (0xF39BB0, WHITE), -1, "donut", "DONUTS")
    # Le donut géant.
    x, y, z = -width / 2 + 0.5, -0.78, 4.3
    b.box(0.05, 0.9, 0.05, (x, -0.45, z + 0.62), IRON)
    ring(b, (x, y, z), 0.36, 0.2, [0x9A5B34, 0xC98A4B, PINK, PINK, 0x9A5B34, PINK], (0, 90, 0), 14)
    for side in (-1, 1):
        for k, a in enumerate(turn(9, 0.2)):
            r = 0.36 + 0.07 * (-1) ** k
            at = (x + side * 0.185, y + r * math.cos(a), z + r * math.sin(a))
            fine.ball(0.036, at, (WHITE, YELLOW, SKY, RED)[k % 4])
    return finish(b, fine)


def glass_tower():
    """La tour de verre : un quadrillage de panneaux qui reflètent le soir."""
    width, floors, floor_h = 8.4, 11, 3.1
    rng = random.Random(12)
    b, fine = Part("facade"), Part("fine")
    base = 5.0
    top = base + floors * floor_h
    frame = 0xE8F1F2
    b.box(width, 4, top, (0, 2, 0), 0x86B9C9)
    tints = (0x8FC9DA, 0x7DBBD0, 0xA5D6E1, 0x6FAEC6, 0xF9D9A0)
    n = 6
    for floor in range(floors):
        z = base + floor * floor_h
        for k in range(n):
            x = (k - (n - 1) / 2) * width / n
            b.front(x, z + 0.34, width / n, floor_h - 0.34, rng.choice(tints[: 4 + (rng.random() < 0.35)]), y=-0.02)  # fmt: skip
        b.box(width, 0.1, 0.3, (0, -0.05, z), frame)
    for k in range(n + 1):
        x = (k - n / 2) * width / n
        b.box(0.12, 0.16, top - base, (x * 0.99, -0.08, base), frame)
    b.box(width, 0.3, 0.7, (0, -0.05, top), frame)
    b.box(width * 0.6, 2.2, 2.0, (0.4, 2.0, top), 0xB9CDD2)
    # Le hall d'entrée : portes à tambour, auvent, bacs à plantes.
    b.box(width, 0.3, 0.7, (0, -0.1, base - 0.7), 0x3D4A57)
    b.front(0, 0, width, base - 0.7, 0x5A7F91, y=-0.03)
    for k in range(5):
        x = (k - 2) * width / 5
        b.box(0.34, 0.34, base - 0.7, (x * 1.18, -0.15, 0), 0xD9D3C7)
        b.front(x + 0.84, 0.2, 1.1, 3.6, WARM if k in (1, 2) else 0x8FC9DA, y=-0.05)
    b.cyl(0.85, 2.5, (0, -0.25, 0), 0xBFE3EC, sides=10)
    b.cyl(0.95, 0.2, (0, -0.25, 2.5), GOLD, sides=10)
    b.box(3.4, 1.15, 0.16, (0, -0.57, 2.95), 0x3D4A57)
    write(b, "HOTEL", 0, 3.16, 0.46, GOLD, y=-1.0)
    for x in (-2.7, 2.7):
        b.box(1.3, 0.55, 0.5, (x, -0.5, 0), 0x3D4A57, bevel=0.03)
        for k in range(3):
            fine.ball(0.26, (x - 0.38 + k * 0.38, -0.5, 0.62), (0x5F9E5C, 0x7CC46A, 0x4E8A57)[k])
    stars_and_stripes(b, -3.2, 5.3)
    stars_and_stripes(b, 3.2, 5.3)
    return finish(b, fine)


def deco_tower():
    """Le gratte-ciel Art déco : des redents, des piliers et une couronne dorée."""
    width, stone = 8.4, 0xEAD3AE
    rng = random.Random(15)
    b, fine = Part("facade"), Part("fine")
    dark = shade(stone, 0.8)
    levels = (
        (width, 0.0, 0.0, 22.0),
        (width * 0.74, 0.7, 22.0, 6.5),
        (width * 0.48, 1.4, 28.5, 4.5),
    )
    for w, y, z0, h in levels:
        b.box(w, 4 - y, h, (0, y + (4 - y) / 2, z0), stone)
        n = round(w / 1.4)
        for k in range(n):
            x = (k - (n - 1) / 2) * w / n
            b.front(
                x,
                z0 + (4.6 if z0 == 0 else 0.4),
                0.74,
                h - (5.2 if z0 == 0 else 1.0),
                dark,
                y=y - 0.02,
            )
            z = z0 + (5.0 if z0 == 0 else 0.6)
            while z < z0 + h - 1.6:
                b.front(x, z, 0.7, 1.35, rng.choice((GLASS, GLASS_DARK, WARM, WARM)), y=y - 0.04)
                z += 2.2
        for k in range(n + 1):
            x = (k - n / 2) * w / n
            b.box(0.34, 0.24, h + 0.5, (x * 0.96, y - 0.12, z0), shade(stone, 1.05), top=(0.8, 1))
        b.box(w, 0.36, 0.3, (0, y - 0.1, z0 + h - 0.3), GOLD)
    b.box(2.2, 1.6, 2.4, (0, 2.4, 33.0), GOLD, top=(0.45, 0.45))
    b.cyl(0.14, 3.2, (0, 2.4, 35.2), GOLD, r2=0.03, sides=6)
    # L'entrée monumentale, son horloge et ses lanternes.
    b.box(width, 0.3, 0.4, (0, -0.15, 4.1), GOLD)
    b.box(width, 0.14, 4.1, (0, -0.07, 0), 0x7A5A48)
    b.box(3.0, 0.3, 3.7, (0, -0.15, 0), stone)
    b.prism(
        [(-1.05, 0), (1.05, 0), (1.05, 2.4), (0.6, 3.0), (-0.6, 3.0), (-1.05, 2.4)],
        0.05,
        (0, -0.33, 0),
        GOLD,
    )
    for k in range(4):
        b.front((k - 1.5) * 0.46, 0.06, 0.38, 2.2, 0x3F2E2A if k % 3 else WARM, y=-0.35)
    b.cyl(0.42, 0.14, (0, -0.28, 4.75), GOLD, sides=14, rot=(90, 0, 0))
    b.cyl(0.34, 0.18, (0, -0.28, 4.75), WHITE, sides=14, rot=(90, 0, 0))
    b.front(0, 4.73, 0.04, 0.26, INK, y=-0.47)
    b.front(0.08, 4.73, 0.2, 0.04, INK, y=-0.47)
    for side in (-1, 1):
        b.box(0.3, 0.3, 0.8, (side * 1.85, -0.3, 2.3), WARM, top=(0.7, 0.7))
        b.box(0.36, 0.36, 0.1, (side * 1.85, -0.3, 3.1), GOLD)
        goods(fine, "book", side * 3.0, 1.6)
        b.box(1.7, 0.04, 1.9, (side * 3.05, -0.15, 0.6), WARM)
        b.box(1.9, 0.2, 0.14, (side * 3.05, -0.12, 2.5), GOLD)
    stars_and_stripes(b, 0, 5.6)
    return finish(b, fine)


def jazz_club():
    """Le petit club de jazz : enseigne au néon et marquise à ampoules."""
    width = 6.3
    b, fine, top = walls(21, width, 3, 0x8573A8, 0xE9D9F2, WHITE, 3, coolers=0.35, hood=True)
    cornice(b, fine, width, top, 0x5B4A80)
    b.box(width, 0.3, 0.8, (0, 0.15, top + 0.3), 0x8573A8)
    b.box(width, 0.1, SHOP, (0, -0.05, 0), 0x4A3B69)
    for x, tint in ((-2.45, 0xF39BB0), (2.45, 0x6EC1EE)):  # affiches, avec deux croches
        b.box(1.0, 0.06, 1.5, (x, -0.13, 0.75), GOLD)
        b.front(x, 0.83, 0.84, 1.34, tint, y=-0.17)
        for dx in (-0.2, 0.2):
            b.cyl(0.11, 0.02, (x + dx - 0.07, -0.17, 1.2 + dx * 0.3), INK, sides=10, rot=(90, 0, 0))
            b.front(x + dx, 1.2 + dx * 0.3, 0.05, 0.62, INK, y=-0.19)
        b.prism(
            [(-0.225, 0.56), (0.225, 0.68), (0.225, 0.8), (-0.225, 0.68)],
            0.01,
            (x, -0.195, 1.14),
            INK,
        )
    for side in (-1, 1):
        b.box(0.8, 0.05, 2.3, (side * 0.45, -0.13, 0.05), 0xB8392F)
        fine.front(side * 0.45, 0.9, 0.45, 1.1, WARM, y=-0.165)
        fine.box(0.05, 0.08, 0.5, (side * 0.12, -0.18, 0.95), GOLD)
    # La marquise.
    b.box(4.0, 1.1, 0.62, (0, -0.55, 2.62), 0xF6EFE2)
    b.box(4.12, 1.18, 0.1, (0, -0.57, 3.24), RED)
    b.box(4.12, 1.18, 0.1, (0, -0.57, 2.54), RED)
    write(b, "JAZZ!", 0, 2.76, 0.36, RED, y=-1.115)
    for k in range(11):
        fine.ball(0.055, (-1.95 + k * 0.39, -1.18, 2.59), WARM)
        fine.ball(0.055, (-1.95 + k * 0.39, -1.18, 3.29), WARM)
    for side in (-1, 1):
        for k in range(3):
            fine.ball(0.055, (side * 2.08, -0.25 - k * 0.36, 2.59), WARM)
            fine.ball(0.055, (side * 2.08, -0.25 - k * 0.36, 3.29), WARM)
    blade(b, "JAZZ", -1.4, 8.6, 0xE63977, 0xFFF3C9, YELLOW, 0.72)
    return finish(b, fine)


def corner_shop():
    """L'immeuble bas et son panneau publicitaire, pour un téléphone évidemment."""
    width = 6.3
    b, fine, top = walls(27, width, 2, 0x6FB3A8, WHITE, WHITE, 3, coolers=0.4)
    b.box(width, 0.3, 0.7, (0, 0.05, top), WHITE)
    b.box(width, 0.4, 0.14, (0, 0.0, top + 0.7), 0x3E8074)
    shop(b, fine, 0, 5.7, 0xE8973A, (0xF5B041, 0xFFF3C9), 1, "croissant", "BAGELS")
    # Deux panneaux en V : on en voit un en venant, l'autre en repartant.
    for side in (-1, 1):
        ad = Part("ad")
        ad.box(4.4, 0.14, 3.3, (0, 0.07, 0), IRON)
        ad.front(0, 0.1, 4.2, 3.1, 0xFF5D8F, y=-0.01)
        ad.box(1.5, 0.08, 2.6, (-1.15, -0.05, 0.35), INK, bevel=0.05)
        ad.front(-1.15, 0.5, 1.3, 2.3, 0xF2F2F5, y=-0.1)
        for k, tint in enumerate((0xE76F51, 0x3C7FD6, 0x2A9D8F)):
            ad.front(-1.15, 1.95 - k * 0.55, 1.1, 0.42, tint, y=-0.11)
        ad.cyl(0.36, 0.08, (-0.42, -0.03, 2.75), RED, rot=(90, 0, 0), sides=12)
        ad.front(-0.42, 2.58, 0.09, 0.34, WHITE, y=-0.12)
        write(ad, "NEW", 0.85, 1.95, 0.75, WHITE, y=-0.02)
        write(ad, "X27", 0.85, 0.75, 0.75, 0xFFE08A, y=-0.02)
        for x in (-1.8, 0, 1.8):
            ad.box(0.12, 0.12, 1.4, (x, 0.2, -1.4), IRON)
        b.join(ad.moved((side * 1.5, 1.35, top + 1.6), side * 48))
    return finish(b, fine)


# ---------------------------------------------------------------------------- mobilier


def street_lamp():
    """Le lampadaire en crosse, penché sur la chaussée."""
    p = Part("lamp")
    grey = 0x7C8894
    p.cyl(0.13, 0.4, (0, 0, 0), grey, r2=0.09, sides=8)
    p.cyl(0.06, 5.2, (0, 0, 0.4), grey, r2=0.045, sides=6)
    p.tube([(0, 0, 5.5), (0.35, 0, 6.0), (1.0, 0, 6.25), (1.7, 0, 6.25)], 0.04, grey, sides=5)
    p.box(0.75, 0.26, 0.14, (1.95, 0, 6.17), grey, bevel=0.03)
    p.box(0.55, 0.2, 0.05, (1.98, 0, 6.12), WARM)
    return [[p.cull(ground_faces)]]


def hydrant():
    p = Part("hydrant")
    red, cap = 0xC9594A, 0xD9DEE0
    p.cyl(0.17, 0.06, (0, 0, 0), red, sides=8)
    p.cyl(0.115, 0.48, (0, 0, 0.06), red, sides=8)
    p.cyl(0.15, 0.05, (0, 0, 0.5), red, sides=8)
    p.ball(0.125, (0, 0, 0.57), cap, scale=(1, 1, 0.8))
    p.cyl(0.04, 0.08, (0, 0, 0.64), cap, sides=5)
    p.cyl(0.065, 0.34, (-0.17, 0, 0.36), cap, sides=8, rot=(0, 90, 0))
    p.cyl(0.075, 0.1, (0, -0.1, 0.32), cap, sides=8, rot=(90, 0, 0))
    return [[p.cull(ground_faces)]]


def trash_bags():
    """Les sacs-poubelle du soir, sur le bord du trottoir."""
    p = Part("bags")
    rng = random.Random(5)
    for x, y, r in (
        (0, 0, 0.3),
        (0.05, 0.55, 0.34),
        (-0.02, 1.15, 0.29),
        (0.04, 0.3, 0.26),
        (0.02, 0.85, 0.27),
    ):
        z = r * 0.72 if y not in (0.3, 0.85) else 0.62
        color = rng.choice((0x4A505E, 0x3D434F, 0x565D6C))
        p.ball(
            r,
            (x, y, z),
            color,
            scale=(1, 1.05, 0.85),
            rot=(rng.uniform(0, 60), 0, rng.uniform(0, 90)),
        )
        p.cyl(0.03, 0.12, (x, y, z + r * 0.72), color, r2=0.08, sides=5)
    p.box(0.5, 0.34, 0.42, (0.02, 1.68, 0), 0xCFA070, rot=(0, 0, 14))
    p.front(0.0, 0.16, 0.2, 0.14, 0xB98A5B, y=1.5)
    return [[p.cull(ground_faces)]]


def news_boxes():
    """Les distributeurs de journaux et la boîte aux lettres bleue."""
    p = Part("boxes")
    for k, color in enumerate((0xE5B04A, 0xCC5F4F)):
        y = k * 0.62
        p.box(0.46, 0.44, 0.06, (0, y, 0), IRON)
        p.box(0.1, 0.1, 0.3, (0, y, 0.06), IRON)
        p.box(0.5, 0.48, 0.72, (0, y, 0.34), color, bevel=0.03)
        p.box(0.03, 0.36, 0.34, (-0.25, y, 0.62), 0xF4EFE4)
        p.front(0, 0.62, 0.36, 0.32, 0xF4EFE4, y=y - 0.245)
        p.front(0, 0.82, 0.3, 0.06, INK, y=y - 0.25)
    blue, y = 0x4C74B5, 1.55
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.box(0.06, 0.06, 0.2, (sx * 0.22, y + sy * 0.2, 0), IRON)
    p.box(0.58, 0.54, 0.75, (0, y, 0.18), blue)
    arch = [(0.29 * math.cos(a), 0.29 * math.sin(a)) for a in [math.pi * k / 6 for k in range(7)]]
    p.prism(arch, 0.54, (0, y - 0.27, 0.93), blue)
    p.front(0, 0.92, 0.36, 0.07, INK, y=y - 0.275)
    p.front(0, 0.5, 0.3, 0.2, WHITE, y=y - 0.275)
    return [[p.cull(ground_faces)]]


def traffic_light():
    """Le feu jaune, suspendu au-dessus de l'avenue, et la plaque de la rue."""
    p = Part("light")
    pole = 0x8A9490
    p.cyl(0.14, 0.3, (0, 0, 0), pole, r2=0.09, sides=8)
    p.cyl(0.07, 5.2, (0, 0, 0.3), pole, sides=6)
    p.tube([(0, 0, 5.3), (3.6, 0, 5.75)], 0.05, pole, sides=5)

    def head(x, z, colors):
        p.box(0.4, 0.3, 1.14, (x, 0, z), 0xE9B32E, bevel=0.03)
        for k, color in enumerate(colors):
            at = (x, -0.13, z + 0.2 + k * 0.36)
            p.cyl(0.13, 0.06, at, color, sides=10, rot=(90, 0, 0))
            p.box(0.3, 0.16, 0.03, (x, -0.23, z + 0.33 + k * 0.36), 0xC9962A)

    head(3.3, 4.6, (0x3E5A48, 0x6A5A32, 0xFF4A3D))
    head(1.7, 4.4, (0x3E5A48, 0x6A5A32, 0xFF4A3D))
    # Le bonhomme : la main orange, qu'aucun piéton n'a jamais respectée.
    p.box(0.44, 0.22, 0.44, (0, -0.16, 2.5), INK, bevel=0.03)
    p.front(0.0, 2.6, 0.17, 0.15, ORANGE, y=-0.28)
    for k in range(4):
        p.front(-0.066 + k * 0.044, 2.75, 0.032, 0.1, ORANGE, y=-0.28)
    p.box(1.25, 0.05, 0.34, (0.7, -0.06, 3.3), 0x3B8A5F)
    write(p, "W 42 ST", 0.7, 3.37, 0.2, WHITE, y=-0.095)
    return [[p.cull(ground_faces)]]


def subway():
    """Une bouche de métro : garde-corps verts, globes et escalier qui descend."""
    p = Part("subway")
    green, length, half = 0x3F7F62, 3.2, 0.46
    p.poly(
        [(-half, 0, 0.02), (half, 0, 0.02), (half, length, 0.02), (-half, length, 0.02)], 0x23262D
    )
    for k in range(5):
        y = length - 0.2 - k * 0.32
        p.poly(
            [(-half, y - 0.3, 0.03), (half, y - 0.3, 0.03), (half, y, 0.03), (-half, y, 0.03)],
            shade(0xB9B2A6, 1 - k * 0.17),
        )
    for side in (-1, 1):
        x = side * half
        for z in (0.5, 0.98):
            p.box(0.05, length, 0.06, (x, length / 2, z), green)
        for k in range(12):
            p.box(0.035, 0.035, 1.0, (x, 0.05 + k * (length - 0.1) / 11, 0), green)
    p.box(half * 2, 0.05, 0.06, (0, 0, 0.98), green)
    p.box(half * 2, 0.05, 0.5, (0, 0, 0.44), 0x23262D)
    for k, color in enumerate((0xE2483D, YELLOW, 0x3B78C4)):
        p.cyl(0.12, 0.03, (-0.28 + k * 0.28, -0.025, 0.69), color, sides=12, rot=(90, 0, 0))
    for x, y in ((-half, 0), (half, 0)):
        p.cyl(0.05, 1.75, (x, y, 0), green, sides=6)
        p.ball(0.19, (x, y, 1.9), 0x5FC48D, sub=2)
        p.cyl(0.195, 0.05, (x, y, 1.88), WHITE, sides=12)
    return [[p.cull(ground_faces)]]


# ---------------------------------------------------------------------------- véhicules


def wheel(p, x, y, r=0.33):
    p.cyl(r, 0.22, (x - 0.11, y, r), INK, sides=12, rot=(0, 90, 0))
    p.cyl(r * 0.55, 0.25, (x - 0.125, y, r), STEEL, sides=8, rot=(0, 90, 0))


def car(paint, taxi):
    """Une voiture de face, l'avant en y = 0."""
    p = Part("car")
    length, half = 4.4, 0.88
    for y in (0.8, length - 0.85):
        for side in (-1, 1):
            wheel(p, side * 0.8, y)
    p.box(half * 2, length, 0.42, (0, length / 2, 0.3), paint, bevel=0.09)
    p.box(half * 2 - 0.06, length - 0.16, 0.24, (0, length / 2, 0.66), paint, bevel=0.07)
    cabin = [(1.25, 0), (1.85, 0.56), (3.35, 0.56), (3.95, 0)]
    across(p, cabin, 1.56, (0, 0, 0.88), GLASS_DARK)
    p.box(1.5, 1.5, 0.08, (0, 2.6, 1.42), paint, bevel=0.03)
    for side in (-1, 1):
        for a, b in ((cabin[0], cabin[1]), (cabin[2], cabin[3])):
            ends = [(side * 0.76, y, 0.88 + z) for y, z in (a, b)]
            p.tube(ends, 0.045, paint, sides=4)
        p.box(0.05, 0.12, 0.54, (side * 0.78, 2.6, 0.88), paint)
        p.cyl(0.13, 0.06, (side * 0.6, 0.02, 0.72), 0xFFF6D6, sides=10, rot=(90, 0, 0))
        p.box(0.3, 0.05, 0.16, (side * 0.62, length - 0.02, 0.62), RED)
        p.box(0.2, 0.12, 0.13, (side * 0.96, 1.5, 0.92), paint)
    p.box(1.0, 0.06, 0.18, (0, 0.0, 0.56), INK)
    p.box(half * 2 + 0.04, 0.16, 0.15, (0, 0.02, 0.32), 0xC7D0D8, bevel=0.03)
    p.box(half * 2 + 0.04, 0.16, 0.15, (0, length - 0.02, 0.32), 0xC7D0D8, bevel=0.03)
    if taxi:
        p.box(0.72, 0.3, 0.24, (0, 2.45, 1.5), 0xFFF3C9, bevel=0.03)
        for y, flip in ((2.29, 1), (2.61, -1)):
            if flip > 0:
                write(p, "TAXI", 0, 1.555, 0.14, INK, y=y)
        for side in (-1, 1):  # le damier
            for k in range(11):
                x, y = side * (half + 0.004), 0.55 + k * 0.32
                low = 0.66 if k % 2 else 0.58
                quad = [
                    (x, y, low),
                    (x, y + 0.32, low),
                    (x, y + 0.32, low + 0.08),
                    (x, y, low + 0.08),
                ]
                p.poly(quad if side > 0 else quad[::-1], INK)
    # Quelqu'un au volant, casquette de travers.
    face(p, 0.36, 2.35, 1.17, 0.15, SKIN_TAN)
    return p.cull(ground_faces)


def taxi():
    return [[car(TAXI, True)]]


def cars():
    return [[car(0xB8443C, False)], [car(0x5C86B8, False)], [car(0xF2EFE8, False)]]


def bus(color=0x2F63A8, sign="42 ST"):
    """Un bus de ville, blanc et d'une couleur."""
    p = Part("bus")
    length, w = 9.0, 2.3
    for y in (1.6, length - 2.0):
        for side in (-1, 1):
            wheel(p, side * 1.02, y, 0.42)
    p.box(w, length, 0.72, (0, length / 2, 0.36), color, bevel=0.06)
    p.box(w, length, 0.14, (0, length / 2, 1.08), YELLOW)
    p.box(w, length, 1.62, (0, length / 2, 1.22), 0xF7F4EC, bevel=0.08)
    p.box(w * 0.9, length - 0.6, 0.12, (0, length / 2, 2.84), 0xD5DBDE)
    p.box(w - 0.3, 0.06, 1.0, (0, 0.0, 1.3), GLASS_DARK)
    p.box(w - 0.5, 0.06, 0.28, (0, -0.01, 2.42), INK)
    write(p, sign, 0, 2.47, 0.18, ORANGE, y=-0.045)
    for side in (-1, 1):
        for k in range(7):
            x, y = side * (w / 2 + 0.005), 0.55 + k * 1.18
            quad = [(x, y, 1.45), (x, y + 1.0, 1.45), (x, y + 1.0, 2.4), (x, y, 2.4)]
            p.poly(quad if side > 0 else quad[::-1], GLASS if k % 3 else WARM)
        p.cyl(0.14, 0.06, (side * 0.86, 0.0, 0.72), 0xFFF6D6, sides=10, rot=(90, 0, 0))
        p.tube([(side * 1.1, 0.05, 2.3), (side * 1.32, -0.2, 2.2)], 0.03, INK, sides=4)
        p.box(0.12, 0.08, 0.34, (side * 1.34, -0.22, 1.86), INK)
    face(p, 0.5, 0.35, 1.75, 0.18, SKIN_DARK)
    return [[p.cull(ground_faces)]]


def food_truck():
    """Le food truck garé : auvent, menu, et un hamburger géant sur le toit."""
    p = Part("truck")
    teal, length, w = 0x3FB8AF, 5.6, 2.0
    for y in (1.1, length - 1.2):
        for side in (-1, 1):
            wheel(p, side * 0.88, y, 0.4)
    p.box(w, length - 1.3, 2.1, (0, 1.3 + (length - 1.3) / 2, 0.45), teal, bevel=0.07)
    p.box(w + 0.03, length - 1.36, 0.3, (0, 1.3 + (length - 1.3) / 2, 0.62), 0xFFF3C9)
    p.box(w - 0.1, 1.4, 0.75, (0, 0.72, 0.42), teal, bevel=0.07)
    across(p, [(0.25, 0), (0.75, 0.75), (1.4, 0.75), (1.4, 0)], w - 0.2, (0, 0, 1.15), GLASS_DARK)
    p.box(w - 0.2, 0.75, 0.07, (0, 1.08, 1.88), teal)
    p.box(w, 0.14, 0.16, (0, 0.02, 0.4), 0xC7D0D8, bevel=0.03)
    for side in (-1, 1):
        p.cyl(0.13, 0.06, (side * 0.68, 0.03, 0.82), 0xFFF6D6, sides=10, rot=(90, 0, 0))
    face(p, 0.0, 1.05, 1.5, 0.16, SKIN)
    # Côté trottoir : le comptoir, l'auvent rayé, le cuisinier.
    x = -w / 2
    p.box(0.05, 2.5, 1.0, (x - 0.01, 3.5, 1.25), 0x23434A)
    p.box(0.34, 2.6, 0.07, (x - 0.16, 3.5, 1.2), STEEL)
    n = 7
    for k in range(n):
        y0 = 2.25 + k * 2.6 / n
        color = RED if k % 2 else WHITE
        slope = [(0, 0), (-0.72, -0.3), (-0.72, -0.36), (0, -0.07)]
        p.prism(slope, 2.6 / n, (x, y0, 2.4), color)
    for y, skin in ((3.0, SKIN_DARK), (4.1, SKIN)):
        p.cyl(0.17, 0.4, (x - 0.1, y, 1.25), WHITE, r2=0.12, sides=8)
        p.ball(0.15, (x - 0.1, y, 1.76), skin, sub=2)
        p.cyl(0.13, 0.17, (x - 0.1, y, 1.86), WHITE, r2=0.16, sides=8)
        for dy in (-0.05, 0.05):
            p.box(0.02, 0.03, 0.05, (x - 0.245, y + dy, 1.75), INK)
    for k, color in enumerate((RED, YELLOW, GREEN)):
        p.cyl(0.05, 0.2, (x - 0.2, 2.5 + k * 0.14, 1.27), color, r2=0.03, sides=6)
    p.box(0.04, 0.6, 0.95, (x - 0.02, 1.8, 1.2), INK)
    for k in range(5):
        p.box(0.02, 0.4 - 0.06 * (k % 2), 0.05, (x - 0.045, 1.8, 1.32 + k * 0.15), CREAM)
    # Le hamburger.
    y, z = 3.4, 2.55
    p.cyl(0.8, 0.24, (0, y, z), 0xD98F3E, r2=0.86, sides=12)
    p.cyl(0.95, 0.12, (0, y, z + 0.24), 0x7CC46A, sides=9)
    p.cyl(0.88, 0.22, (0, y, z + 0.34), 0x7A4A32, sides=12)
    p.box(1.4, 1.4, 0.07, (0, y, z + 0.55), YELLOW, rot=(0, 0, 40))
    p.cyl(0.86, 0.1, (0, y, z + 0.61), RED, sides=12)
    p.lathe([(0.88, 0.7), (0.84, 0.95), (0.6, 1.2), (0.0, 1.32)], (0, y, z), 0xE3A04C, sides=12)
    for k, a in enumerate(turn(9, 0.3)):
        r = 0.32 if k % 3 == 0 else 0.6
        p.ball(0.05, (r * math.cos(a), y + r * math.sin(a), z + (1.27 if r < 0.5 else 1.16)), CREAM)
    return [[p.cull(ground_faces)]]


# ---------------------------------------------------------------------------- horizon


def backdrop():
    """Le bout de l'avenue : le soleil pile dans l'axe, des tours, un dirigeable de bon conseil."""
    p = Part("backdrop")
    far = 300
    disc = lambda x, z, r, y, color: ridge(
        p, [(x + r * math.cos(a), z + r * math.sin(a)) for a in turn(28)], y, color
    )
    disc(9, 24, 46, far + 40, 0xFBDFA6)
    disc(9, 24, 33, far + 39, 0xFFE9B4)
    disc(9, 24, 22, far + 38, 0xFFF8DC)
    rng = random.Random(8)
    for row, (color, low, high) in enumerate(((0xEBB898, 40, 92), (0xD79C8C, 18, 58))):
        x = -200
        while x < 260:
            w, h = rng.uniform(11, 21), rng.uniform(low, high)
            if not (-7 - row * 4 < x + w and x < 26 + row * 6):  # la trouée de l'avenue
                roof = rng.choice(("flat", "step", "spire", "slant"))
                top = {
                    "flat": [(x + w, h), (x, h)],
                    "step": [(x + w, h), (x + w * 0.8, h), (x + w * 0.8, h + 7), (x + w * 0.2, h + 7), (x + w * 0.2, h), (x, h)],
                    "spire": [(x + w, h), (x + w * 0.7, h + 6), (x + w * 0.54, h + 10), (x + w * 0.5, h + 30), (x + w * 0.46, h + 10), (x + w * 0.3, h + 6), (x, h)],
                    "slant": [(x + w, h + 9), (x, h)],
                }[roof]  # fmt: skip
                ridge(
                    p,
                    [(x, -8), (x + w, -8), *top],
                    far + 30 - row * 8,
                    shade(color, rng.uniform(0.95, 1.05)),
                )
            x += w * rng.uniform(0.8, 1.05)
    # La grande tour, juste à droite du soleil.
    x, color = 38, 0xDDA48F
    crown = [
        (-9, -8),
        (9, -8),
        (9, 78),
        (6.5, 78),
        (6.5, 98),
        (4, 98),
        (4, 110),
        (1.6, 114),
        (0.5, 142),
    ]
    ridge(p, [(x + a, b) for a, b in crown + [(-a, b) for a, b in crown[::-1]]], far + 12, color)
    for k in range(3):
        ridge(
            p,
            [(x - 5 + k * 4, 6), (x - 3.6 + k * 4, 6), (x - 3.6 + k * 4, 74), (x - 5 + k * 4, 74)],
            far + 11,
            0xF2C9A8,
        )
    # Le dirigeable.
    x, z, w, h = 18, 148, 24, 9.5
    for s in (-1, 1):
        fin = [(15, 2), (24, 2), (28, 12), (20, 12)]
        ridge(p, [(x + a, z + s * c) for a, c in fin], far + 1, 0xC23B33)
    p.box(9, 2, 4, (x - 1, far + 2, z - h - 2.6), 0x5A6B7C, bevel=0.8)
    ridge(p, [(x + w * math.cos(a), z + h * math.sin(a)) for a in turn(28)], far, 0xFFFFFF)
    belly = [-math.pi + 0.35 + (math.pi - 0.7) * k / 12 for k in range(13)]
    ridge(p, [(x + w * math.cos(a), z + h * math.sin(a)) for a in belly], far - 0.4, RED)
    write(p, "LOOK UP!", x - 0.5, z - 2.2, 7.6, INK, y=far - 0.8)
    for cx, cz, size in ((-60, 118, 11), (70, 196, 12), (120, 128, 13), (8, 214, 10)):
        for k in range(4):
            dx, r = (
                (k - 1.5) * size * 1.05,
                size * (1 - 0.22 * abs(k - 1.5)) * rng.uniform(0.85, 1.1),
            )
            p.ball(r, (cx + dx, far + 20, cz + rng.uniform(-1, 2)), 0xFFF3DD, scale=(1.3, 0.5, 0.5))
    return [[p]]


MODELS = {
    "newyork/ground": lambda: [ground(False), ground(True)],
    "newyork/facade-tenement": tenement,
    "newyork/facade-brownstone": brownstone,
    "newyork/facade-loft": loft,
    "newyork/facade-glass": glass_tower,
    "newyork/facade-deco": deco_tower,
    "newyork/facade-jazz": jazz_club,
    "newyork/facade-corner": corner_shop,
    "newyork/tree": lambda: [
        tree(4, (0xF2A541, 0xF7C25C, 0xE98B3A), 2.7),
        tree(5, (0xE98B3A, 0xF2A541, 0xD96F3C), 2.9),
    ],
    "newyork/street-lamp": street_lamp,
    "newyork/hydrant": hydrant,
    "newyork/trash-bags": trash_bags,
    "newyork/news-boxes": news_boxes,
    "newyork/traffic-light": traffic_light,
    "newyork/subway": subway,
    "newyork/taxi": taxi,
    "newyork/car": cars,
    "newyork/bus": bus,
    "newyork/food-truck": food_truck,
    "newyork/backdrop": backdrop,
}
