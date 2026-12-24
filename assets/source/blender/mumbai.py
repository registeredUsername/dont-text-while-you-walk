"""Le décor de Mumbai : façades art déco, arcades victoriennes, un cinéma, et la Porte de l'Inde sur la mer.

Même profil de rue que les autres villes (voir street.py). Les commerces et les films sont inventés. On
roule à gauche, et il n'y a pas de rickshaw : ils n'ont pas le droit d'entrer dans ce quartier.
"""

import math
import random

from arrivals import BEAM_Z, PILLAR, board, clock, frame, mat
from newyork import wheel
from obstacles import face
from palette import *
from street import CHUNK, ROAD_Z, across, awning, blade, crossing, goods, pavement, ridge, ring, strip, write
from tokyo import both_ways, circle
from toykit import Part, ground_faces, shade

MARIGOLD = 0xF59A1C
GARLAND = (MARIGOLD, YELLOW, MARIGOLD, 0xF2662E)
TANK = 0x343944


# ---------------------------------------------------------------------------- sol


def ground(crosswalk):
    """Pavés autobloquants, et des bordures jaunes et noires d'un bout à l'autre de la ville."""
    walk, line, detail = pavement(110 + crosswalk, paving=(0.84, 0.95), kerb=YELLOW)
    road = Part("road")
    strip(road, 2.8, 9.35, 0, CHUNK, 0xFFFFFF, ROAD_Z)
    for k in range(20):
        y0, y1 = k * 1.05, (k + 1) * 1.05
        color = INK if k % 2 else YELLOW
        strip(detail, 2.6, 2.8, y0, y1, color, 0.004)
        strip(detail, 9.35, 9.5, y0, y1, color, 0.004)
        detail.poly([(9.345, y1, ROAD_Z), (9.345, y0, ROAD_Z), (9.345, y0, 0.004), (9.345, y1, 0.004)], shade(color, 0.85))
    paint = ROAD_Z + 0.012
    if crosswalk:
        crossing(detail, WHITE)
    for k in range(5):
        y0 = 0.8 + k * CHUNK / 5
        if not crosswalk or not 5.4 < y0 < 11.4:
            strip(detail, 6.98, 7.1, y0, y0 + 2.4, WHITE, paint)
    # Un dessin à la craie devant une porte : des pétales, en rond.
    y = 14.4 if crosswalk else 6.6
    for n, r, size, color in ((10, 0.42, 0.13, 0xF39BB0), (8, 0.26, 0.11, WHITE), (6, 0.12, 0.08, YELLOW)):
        for a, c in circle(n, r):
            detail.poly([(-2.12 + a + size * i, y + c + size * j, 0.01) for i, j in circle(6)], color)
    return [walk, road, line, detail]


# ---------------------------------------------------------------------------- façades

SHOP, FLOOR = 3.3, 2.8


def shell(seed, width, floors, wall, trim, floor=FLOOR):
    """Le corps d'un immeuble : corniche, parapet, et les citernes noires du toit."""
    rng = random.Random(seed)
    b, fine = Part("facade"), Part("fine")
    top = SHOP + floors * floor
    b.box(width, 4, top, (0, 2, 0), wall)
    b.box(width, 0.3, 0.24, (0, -0.12, SHOP - 0.12), trim)
    b.box(width, 0.4, 0.6, (0, 0.1, top), shade(wall, 0.95))
    b.box(width, 0.5, 0.12, (0, 0.0, top + 0.6), trim)
    for k in range(2):
        b.cyl(0.62, 1.2, (width * (0.18 + 0.2 * k), 2.2, top), TANK, sides=9, bevel=0.05)
    return b, fine, top, rng


def pane(b, fine, x, z, w, h, trim, rng, shutter=None, hood=True, lit=0.35):
    """Une fenêtre, ses volets à lamelles, et la dalle qui la protège du soleil et de la pluie."""
    glass = WARM if rng.random() < lit else rng.choice((GLASS, GLASS_DARK, 0xA9D8DC))
    b.front(x, z, w, h, glass, y=-0.02)
    fine.front(x, z, 0.06, h, trim, y=-0.035)
    fine.front(x, z + h * 0.62, w, 0.06, trim, y=-0.035)
    b.box(w + 0.2, 0.16, 0.1, (x, -0.08, z - 0.1), trim)
    if hood:
        b.box(w + 0.5, 0.52, 0.08, (x, -0.26, z + h + 0.1), trim)
    if shutter:
        for side in (-1, 1):
            b.box(w * 0.4, 0.05, h, (x + side * (w * 0.72), -0.04, z), shutter)
            for k in range(4):
                fine.front(x + side * (w * 0.72), z + h * (0.12 + 0.22 * k), w * 0.3, 0.05, shade(shutter, 0.8), y=-0.07)


def arch(w, h, pointed=True):
    """Le contour d'une ouverture : ogive ou plein cintre."""
    if pointed:
        side = [(w / 2, 0), (w / 2, h * 0.62), (w * 0.36, h * 0.82)]
        return side + [(0, h)] + [(-x, z) for x, z in side[::-1]]
    r = w / 2
    return [(r, 0)] + [(r * math.cos(a), h - r + r * math.sin(a)) for a in (math.pi * k / 6 for k in range(7))] + [(-r, 0)]


def opening(b, x, z, w, h, color, trim, pointed=True, y=-0.03, rim=0.14):
    """Une arche : sa pierre, puis le vide."""
    at = lambda points, depth: [(x + a, depth, z + c) for a, c in points]
    b.prism(arch(w + 2 * rim, h + rim, pointed), 0.12, (x, y - 0.1, z), trim)
    b.poly(at(arch(w, h, pointed), y - 0.115), color)


def garland(p, a, b, sag=0.25, n=9, r=0.07, colors=GARLAND):
    """Une guirlande d'œillets entre deux points."""
    for k in range(n):
        t = k / (n - 1)
        at = [u + (v - u) * t for u, v in zip(a, b)]
        at[2] -= sag * 4 * t * (1 - t)
        p.ball(r, at, colors[k % len(colors)])


def finish(b, fine):
    hidden = lambda c, n, area: n.y > 0.9 or ground_faces(c, n) or (abs(n.z) > 0.9 and area < 0.004)
    return [[b.cull(hidden), fine.cull(hidden)]]


def bow(b, x, z, r, h, colors, depth=0.62):
    """Un balcon arrondi, rayé comme un paquebot."""
    rim = [(x + r * math.cos(a), depth * r * math.sin(a)) for a in (math.pi * (1 + k / 8) for k in range(9))]
    step = h / len(colors)
    for (x0, y0), (x1, y1) in zip(rim, rim[1:]):
        for k, color in enumerate(colors):
            low, high = z + k * step, z + (k + 1) * step
            b.poly([(x0, y0, low), (x1, y1, low), (x1, y1, high), (x0, y0, high)], color)
    b.poly([(px, py, z) for px, py in rim[::-1]], shade(colors[0], 0.8))


def deco():
    """Un immeuble art déco du front de mer : balcons ronds, hublots, et un soleil sur la proue."""
    w = 8.4
    cream, mint, coral = 0xF8EBCB, 0x59B8AC, 0xF08A6E
    b, fine, top, rng = shell(5, w, 5, cream, mint)
    for floor in range(5):
        z = SHOP + floor * FLOOR
        for side in (-1, 1):
            pane(b, fine, side * 2.6, z + 0.7, 1.7, 1.45, mint, rng, hood=False)
            bow(b, side * 2.6, z + 0.05, 1.5, 0.72, (mint, cream, mint, cream))
        b.box(w, 0.1, 0.09, (0, -0.05, z + 2.35), mint)
    b.box(2.0, 0.9, top + 1.6 - SHOP, (0, -0.1, SHOP), cream, bevel=0.06)  # la proue
    for k, (tw, th) in enumerate(((1.5, 1.0), (1.0, 0.8), (0.5, 0.9))):
        b.box(tw, 0.7, th, (0, -0.05, top + 1.6 + (0, 1.0, 1.8)[k]), (cream, mint, cream)[k])
    for dx in (-0.55, 0, 0.55):
        b.box(0.14, 0.12, top - SHOP - 1.4, (dx, -0.58, SHOP + 0.6), mint)
    for k in range(4):  # des hublots
        b.cyl(0.3, 0.06, (0, -0.56, SHOP + 2.0 + k * FLOOR), coral, sides=12, rot=(90, 0, 0))
        b.cyl(0.2, 0.08, (0, -0.56, SHOP + 2.0 + k * FLOOR), GLASS_DARK, sides=12, rot=(90, 0, 0))
    sun = (0, -0.58, top - 0.1)
    for k in range(9):
        a = math.radians(10 + 20 * k)
        ray = [(0.16 * math.cos(a - 0.1), 0.16 * math.sin(a - 0.1)), (0.8 * math.cos(a - 0.09), 0.8 * math.sin(a - 0.09)), (0.8 * math.cos(a + 0.09), 0.8 * math.sin(a + 0.09)), (0.16 * math.cos(a + 0.1), 0.16 * math.sin(a + 0.1))]
        b.poly([(sun[0] + u, sun[1], sun[2] + v) for u, v in ray], GOLD)
    # La boutique de douceurs, au rez-de-chaussée.
    b.box(w, 0.14, SHOP - 0.2, (0, -0.07, 0), shade(mint, 0.8))
    b.front(-0.9, 0.7, 5.6, 1.6, WARM, y=-0.15)
    for shelf, count in ((0.72, 11), (1.42, 10)):
        b.box(5.6, 0.3, 0.05, (-0.9, -0.28, shelf - 0.02), WHITE)
        for k in range(count):
            x = -0.9 + (k - (count - 1) / 2) * 0.5
            color = (MARIGOLD, 0xF5D7A0, PINK, 0x8CC66A)[k % 4]
            for dx, dz in ((-0.1, 0), (0.1, 0), (0, 0.13)):
                fine.ball(0.085, (x + dx, -0.3, shelf + 0.1 + dz), color)
    b.box(1.1, 0.05, 2.25, (3.1, -0.15, 0.05), 0x7A4A32)
    b.front(3.1, 0.85, 0.75, 1.2, GLASS, y=-0.185)
    b.box(w, 0.6, 0.62, (0, -0.3, 2.62), coral)
    write(b, "SWEETS", 0, 2.74, 0.4, CREAM, y=-0.61)
    return finish(b, fine)


def library():
    """Une bibliothèque néogothique : ogives, clocheton, et un lion qui garde les livres."""
    w = 8.4
    stone, trim, brick = 0xE3C795, 0xB9895A, 0xB5553C
    rng = random.Random(9)
    b, fine = Part("facade"), Part("fine")
    top = 11.6
    b.box(w, 4, top, (0, 2, 0), stone)
    for z in (4.3, 8.0, top - 0.3):
        b.box(w, 0.36, 0.26, (0, -0.15, z), trim)
        for k in range(14):
            fine.box(0.18, 0.2, 0.2, (-3.9 + k * 0.6, -0.22, z - 0.2), shade(trim, 0.9))
    for k in range(3):  # les arcades
        x = (k - 1) * 2.55
        opening(b, x, 0, 1.9, 3.7, 0x5B4636, trim)
        b.front(x, 0.5, 1.1, 2.0, WARM, y=-0.16)
        fine.front(x, 0.5, 0.07, 2.0, 0x5B4636, y=-0.17)
        fine.front(x, 1.6, 1.1, 0.07, 0x5B4636, y=-0.17)
        for side in (-1, 1):
            b.cyl(0.12, 2.3, (x + side * 1.1, -0.2, 0), shade(stone, 1.05), sides=7)
    for floor, (z, h) in enumerate(((4.9, 2.6), (8.6, 2.1))):
        for k in range(5):
            x = (k - 2) * 1.6
            opening(b, x, z, 0.86, h, WARM if rng.random() < 0.4 else GLASS_DARK, brick if floor else trim)
            fine.front(x, z, 0.06, h * 0.8, trim, y=-0.16)
    gable = [(-2.2, 0), (2.2, 0), (0, 2.9)]
    b.prism(gable, 0.7, (0, -0.2, top), stone, side=brick)
    for side in (-1, 1):
        length = math.hypot(2.2, 2.9) + 0.2
        b.box(length, 0.9, 0.14, (side * 1.12, 0.12, top + 1.42), brick, rot=(0, side * 52.8, 0))
        b.cyl(0.62, 3.2, (side * 3.5, 0.5, top), stone, sides=8)  # les clochetons
        b.lathe([(0.78, 0), (0.7, 0.24), (0.52, 0.9), (0.2, 1.5), (0.0, 2.1)], (side * 3.5, 0.5, top + 3.2), brick, sides=8)
        for k in range(3):
            opening(b, side * 3.5, top + 0.9, 0.34, 1.4, GLASS_DARK, trim, y=-0.12, rim=0.08)
    clock(b, 0, top + 1.0, 0.56, 5, 42, y=-0.24)
    b.box(3.2, 0.14, 0.62, (0, -0.4, 3.9), 0x6E3B2A)
    write(b, "LIBRARY", 0, 4.02, 0.38, WARM, y=-0.48)
    return finish(b, fine)


def film_poster(b, x, z):
    """L'affiche peinte à la main du film de l'année : une histoire d'amour, avec réseau."""
    b.box(6.6, 0.22, 4.1, (x, -0.1, z), INK)
    b.box(6.3, 0.06, 3.8, (x, -0.24, z + 0.15), 0xF2662E)
    y = -0.275
    for k in range(12):  # des rayons
        a0, a1 = math.radians(k * 30), math.radians(k * 30 + 15)
        ray = [(0, 0), (4.4 * math.cos(a0), 4.4 * math.sin(a0)), (4.4 * math.cos(a1), 4.4 * math.sin(a1))]
        clip = lambda u, v: (max(-3.15, min(3.15, u)), max(-1.9, min(1.9, v)))
        pts = [clip(*p) for p in ray]
        if abs(sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(pts, pts[1:] + pts[:1]))) > 0.05:
            b.poly([(x + u, y, z + 2.05 + v) for u, v in pts], YELLOW)
    hero, lady = (x - 1.15, z + 2.35), (x + 1.2, z + 2.2)
    b.ball(0.98, (hero[0], y - 0.05, hero[1]), 0xC98B5C, scale=(0.9, 0.3, 1.05), sub=2)
    b.ball(1.02, (hero[0], y + 0.02, hero[1] + 0.42), 0x2A2027, scale=(1.0, 0.3, 0.75), sub=2)
    for side in (-1, 1):  # les lunettes de soleil, la moustache
        b.box(0.66, 0.1, 0.42, (hero[0] + side * 0.4, y - 0.34, hero[1] - 0.06), INK, bevel=0.03)
        b.front(hero[0] + side * 0.3, hero[1] + 0.12, 0.2, 0.08, 0x6EC1EE, y=y - 0.4)
        b.box(0.42, 0.08, 0.14, (hero[0] + side * 0.2, y - 0.3, hero[1] - 0.52), 0x2A2027, rot=(0, side * 14, 0))
    b.ball(1.14, (lady[0], y + 0.03, lady[1] + 0.1), 0x3A2430, scale=(1.0, 0.25, 1.15), sub=2)
    b.ball(0.88, (lady[0], y - 0.08, lady[1]), 0xD9A074, scale=(0.88, 0.3, 1.05), sub=2)
    for side in (-1, 1):
        b.front(lady[0] + side * 0.32, lady[1] + 0.05, 0.3, 0.2, WHITE, y=y - 0.36)
        b.front(lady[0] + side * 0.32, lady[1] + 0.07, 0.15, 0.17, INK, y=y - 0.37)
        b.front(lady[0] + side * 0.32, lady[1] + 0.3, 0.36, 0.06, 0x3A2430, y=y - 0.36)
        b.ball(0.12, (lady[0] + side * 0.84, y - 0.1, lady[1] - 0.45), GOLD)
    b.box(0.34, 0.06, 0.12, (lady[0], y - 0.32, lady[1] - 0.48), RED, bevel=0.02)
    b.box(6.3, 0.06, 0.86, (x, y - 0.02, z + 0.15), 0x8C1F3F)
    write(b, "DIL 5G", x, z + 0.25, 0.64, WARM, y=y - 0.06)


def cinema():
    """Le grand cinéma du quartier : néons, ampoules, et une affiche plus haute que l'écran."""
    w = 8.4
    wall, trim = 0xE9DFF0, 0x8C4F9E
    b, fine, top, rng = shell(17, w, 3, wall, trim)
    b.box(1.5, 1.0, top + 3.0, (3.45, -0.2, 0), trim, bevel=0.06)  # la dérive, et son nom de haut en bas
    for k, char in enumerate("CINEMA"):
        write(b, char, 3.45, top + 1.7 - k * 1.35, 1.0, WARM, y=-0.72)
    for k in range(4):
        b.box(1.7, 1.2, 0.14, (3.45, -0.2, top + 3.0 + k * 0.2), GOLD if k % 2 else trim, top=(0.92, 0.92))
    film_poster(b, -0.75, SHOP + 1.4)
    for k in range(3):
        b.box(5.6, 0.12, 0.12, (-0.9, -0.06, top - 0.5 - k * 0.3), trim)
    # La marquise.
    b.box(w, 0.1, SHOP, (0, -0.05, 0), 0x5B2A66)
    for x in (-3.1, -1.7, 0.6, 2.0):
        b.box(1.2, 0.06, 2.3, (x, -0.12, 0.05), GOLD)
        b.front(x, 0.3, 0.9, 1.9, WARM, y=-0.16)
    b.box(1.0, 0.7, 1.25, (-0.55, -0.3, 0), RED, bevel=0.04)  # la caisse
    b.front(-0.55, 0.75, 0.7, 0.4, WARM, y=-0.66)
    b.box(6.7, 1.05, 0.6, (-0.75, -0.52, 2.65), RED)
    b.box(6.8, 1.12, 0.1, (-0.75, -0.52, 2.6), GOLD)
    b.front(-0.75, 2.75, 6.2, 0.42, CREAM, y=-1.06)
    write(b, "DIL 5G : 3H10", -0.75, 2.82, 0.28, 0x8C1F3F, y=-1.075)
    for k in range(17):
        fine.ball(0.055, (-4.0 + k * 0.41, -1.07, 2.62), WARM)
    return finish(b, fine)


def irani():
    """Un café à l'ancienne : boiseries, bocaux de biscuits, et la liste de tout ce qui est interdit."""
    w = 6.3
    wall, green = 0xF3D9A4, 0x2F6B57
    b, fine, top, rng = shell(23, w, 3, wall, green)
    for floor in range(3):
        for k in range(3):
            pane(b, fine, (k - 1) * 1.95, SHOP + 0.8 + floor * FLOOR, 0.86, 1.4, CREAM, rng, shutter=green)
    b.box(w, 0.14, SHOP - 0.2, (0, -0.07, 0), green)
    b.front(-1.05, 0.95, 3.6, 1.5, WARM, y=-0.15)
    for k in range(5):  # les bocaux
        x = -2.5 + k * 0.72
        b.cyl(0.17, 0.32, (x, -0.26, 0.98), (0xE7B062, 0xC98A4E, 0xF0C987)[k % 3], sides=9)
        b.cyl(0.13, 0.08, (x, -0.26, 1.3), RED, sides=9)
    b.box(3.7, 0.3, 0.08, (-1.05, -0.25, 0.9), 0x7A4A32)
    b.front(-1.05, 0.15, 3.6, 0.68, 0x7A4A32, y=-0.15)
    for k in range(12):  # le soubassement en damier
        b.front(-2.7 + k * 0.3, 0.2 + 0.28 * (k % 2), 0.3, 0.28, CREAM, y=-0.16)
    b.box(1.0, 0.05, 2.3, (1.5, -0.15, 0.05), 0x7A4A32)
    b.front(1.5, 0.95, 0.7, 1.15, WARM, y=-0.185)
    b.box(0.86, 0.06, 1.7, (2.62, -0.16, 0.7), INK)  # l'ardoise
    for k, word in enumerate(("NO", "WI-FI")):
        write(b, word, 2.62, 1.98 - k * 0.34, 0.24, WHITE, y=-0.2)
    for k in range(3):
        fine.front(2.62, 1.36 - k * 0.2, 0.6 - 0.1 * (k % 2), 0.06, 0xC9CED4, y=-0.2)
    b.box(w, 0.44, 0.6, (0, -0.22, 2.62), 0x8E2F2B)
    write(b, "CAFE 1923", 0, 2.73, 0.38, WARM, y=-0.45)
    for side in (-1, 1):  # deux bonnes vieilles chaises, une nappe à carreaux
        x = -1.1 + side * 0.62
        b.box(0.34, 0.34, 0.05, (x, -0.68, 0.44), 0x5B3426)
        b.box(0.05, 0.3, 0.5, (x + side * 0.16, -0.68, 0.46), 0x5B3426)
        for dx in (-0.13, 0.13):
            b.box(0.04, 0.3, 0.44, (x + dx, -0.68, 0), 0x5B3426)
    b.cyl(0.05, 0.7, (-1.1, -0.68, 0), INK, sides=6)
    b.box(0.66, 0.6, 0.06, (-1.1, -0.68, 0.7), RED)
    for k in range(4):
        fine.box(0.16, 0.6, 0.012, (-1.34 + k * 0.32 * 0.5 * 2 / 2, -0.68, 0.76), WHITE)
    b.cyl(0.05, 0.1, (-1.0, -0.72, 0.77), 0xC47A3A, sides=7)
    return finish(b, fine)


def sarees():
    """La boutique de saris : trois étages de tissu qui descendent dans la rue."""
    w = 6.3
    wall, trim = 0xF2B8A0, 0x9A3F5C
    b, fine, top, rng = shell(31, w, 3, wall, trim)
    pane(b, fine, -1.7, top - 1.9, 1.2, 1.2, trim, rng)
    pane(b, fine, 1.7, top - 1.9, 1.2, 1.2, trim, rng)
    colors = (0xE83E8C, 0xF2A21E, 0x1FA39A, 0x7B4FB0, 0xE2483D, 0x3B78C4, 0xF2D024, 0x2F9E5C, 0xD9368A)
    b.box(w - 0.4, 0.2, 0.12, (0, -0.4, 9.1), 0x7A4A32)
    for k, color in enumerate(colors):
        x = (k - 4) * 0.64
        long = 5.4 + 0.5 * math.sin(k * 2.1)
        y0, y1 = -0.46, -0.62 - 0.1 * (k % 2)
        z0, z1 = 9.1, 9.1 - long
        n = 3
        for j in range(n):  # le tissu ondule un peu
            ya, yb = (y0 + (y1 - y0) * t + 0.07 * math.sin(3 * t + k) for t in (j / n, (j + 1) / n))
            za, zb = z0 + (z1 - z0) * j / n, z0 + (z1 - z0) * (j + 1) / n
            b.poly([(x - 0.29, yb, zb), (x + 0.29, yb, zb), (x + 0.29, ya, za), (x - 0.29, ya, za)], shade(color, 1.0 - 0.07 * (j % 2)))
        edge = [(x - 0.29, y1 + 0.0, z1 + 0.42), (x + 0.29, y1 + 0.0, z1 + 0.42)]
        b.poly([(x - 0.29, y1 + 0.04, z1), (x + 0.29, y1 + 0.04, z1), (x + 0.29, y1 - 0.02, z1 + 0.34), (x - 0.29, y1 - 0.02, z1 + 0.34)], GOLD)
    b.box(w, 0.14, SHOP - 0.2, (0, -0.07, 0), trim)
    b.front(-0.75, 0.6, 4.3, 1.7, WARM, y=-0.15)
    for shelf in (0.66, 1.2, 1.74):  # les piles de tissus pliés
        for k in range(9):
            color = colors[(k * 2 + round(shelf * 10)) % 9]
            fine.box(0.4, 0.14, 0.13, (-2.65 + k * 0.475, -0.22, shelf), color)
            fine.box(0.4, 0.14, 0.13, (-2.65 + k * 0.475, -0.22, shelf + 0.14), shade(color, 1.18))
    b.box(1.0, 0.05, 2.3, (2.3, -0.15, 0.05), GOLD)
    b.front(2.3, 0.4, 0.74, 1.7, WARM, y=-0.185)
    b.box(w, 0.5, 0.66, (0, -0.25, 2.6), 0x5B1F3C)
    write(b, "SAREES", 0, 2.72, 0.42, WARM, y=-0.51)
    return finish(b, fine)


def mobile():
    """Le docteur des téléphones. Il a vu passer le tien, trois fois."""
    w = 6.3
    wall, trim = 0xBFD9E8, 0x3C6E9E
    b, fine, top, rng = shell(41, w, 4, wall, trim)
    for floor in range(4):
        z = SHOP + 0.75 + floor * FLOOR
        for x in (-2.1, 2.1) if floor < 2 else (-2.1, 0, 2.1):
            pane(b, fine, x, z, 1.1, 1.35, trim, rng)
    # Le téléphone géant, l'écran étoilé et un pansement dessus.
    x, z = 0, SHOP + 0.35
    b.box(2.1, 0.34, 4.4, (x, -0.28, z), INK, bevel=0.12)
    b.box(1.86, 0.05, 4.1, (x, -0.45, z + 0.15), SKY)
    hub = (x + 0.3, z + 2.9)
    for k in range(7):
        a, r = 0.9 * k + 0.3, (1.0, 1.5, 0.8, 1.7, 1.1, 1.4, 0.9)[k]
        tip = (max(x - 0.9, min(x + 0.9, hub[0] + r * math.cos(a))), max(z + 0.2, min(z + 4.2, hub[1] + r * math.sin(a))))
        nx, nz = -math.sin(a) * 0.04, math.cos(a) * 0.04
        ridge(b, [(hub[0] + nx, hub[1] + nz), (hub[0] - nx, hub[1] - nz), tip], -0.485, WHITE)
    for s in (-1, 1):
        b.box(1.5, 0.05, 0.42, (x - 0.1, -0.5 - 0.02 * s, z + 1.25), 0xF2C9A0, bevel=0.02, rot=(0, s * 38, 0))
    b.front(x - 0.1, z + 1.32, 0.34, 0.28, 0xF9E3CC, y=-0.56)
    b.box(w, 0.14, SHOP - 0.2, (0, -0.07, 0), 0xF2C024)
    b.front(-0.7, 0.75, 4.3, 1.6, WARM, y=-0.15)
    for k in range(24):  # des coques, des coques, des coques
        cx, cz = -2.6 + (k % 12) * 0.345, 0.86 + 0.74 * (k // 12)
        color = (RED, TEAL, PURPLE, ORANGE, BLUE, PINK, GREEN)[(k * 3) % 7]
        fine.box(0.22, 0.05, 0.42, (cx, -0.19, cz), color, bevel=0.02)
        fine.front(cx - 0.05, cz + 0.32, 0.05, 0.05, INK, y=-0.225)
    b.box(1.0, 0.05, 2.3, (2.35, -0.15, 0.05), trim)
    b.front(2.35, 0.4, 0.74, 1.7, WARM, y=-0.185)
    b.box(w, 0.5, 0.66, (0, -0.25, 2.6), 0xD9362B)
    write(b, "MOBILE DOCTOR", 0, 2.73, 0.38, WHITE, y=-0.51)
    return finish(b, fine)


def balconies():
    """Un immeuble d'appartements : galeries de bois, linge au soleil, et quelqu'un à chaque étage."""
    w = 6.3
    wall, trim = 0xA9D3B8, 0xE9E0CB
    b, fine, top, rng = shell(53, w, 4, wall, trim)
    wood = 0x9A5E3C
    cloth = (0xF4F0E6, 0xF39BB0, 0x6EC1EE, 0xF2C024, 0xE2483D, 0x9A5FB5)
    for floor in range(4):
        z = SHOP + floor * FLOOR
        for x in (-2.05, 0, 2.05):
            b.box(0.95, 0.06, 2.0, (x, -0.03, z + 0.2), wood)
            b.front(x, z + 0.35, 0.72, 1.7, WARM if rng.random() < 0.45 else 0x4E6B63, y=-0.07)
        b.box(w - 0.3, 0.95, 0.1, (0, -0.47, z + 0.06), trim)
        b.box(w - 0.3, 0.06, 0.08, (0, -0.92, z + 0.98), wood)
        for k in range(19):
            fine.box(0.045, 0.05, 0.84, (-2.9 + k * 0.322, -0.92, z + 0.16), wood)
        for x in (-3.0, 0, 3.0):
            b.box(0.12, 0.12, FLOOR - 0.1, (x, -0.92, z + 0.1), wood)
        for k in range(4):  # la lessive
            if rng.random() < 0.75:
                x = -2.4 + k * 1.55 + rng.uniform(-0.2, 0.2)
                long = rng.uniform(0.5, 0.95)
                b.box(rng.uniform(0.5, 0.8), 0.03, long, (x, -1.0, z + 2.3 - long), rng.choice(cloth))
        fine.box(w - 0.4, 0.02, 0.02, (0, -1.0, z + 2.3), INK)
        if floor in (0, 2):  # un voisin accoudé, qui a tout vu
            x = (-1.1, 1.2)[floor // 2]
            shirt = (0x3B78C4, 0xE83E8C)[floor // 2]
            b.box(0.44, 0.24, 0.6, (x, -0.76, z + 0.62), shirt, bevel=0.06)
            face(b, x, -0.82, z + 1.42, 0.2, SKIN_TAN)
            b.ball(0.21, (x, -0.76, z + 1.49), 0x2A2027, scale=(1.04, 1, 0.86), sub=2)
    # Une épicerie : des sacs d'épices jusque sur le trottoir.
    b.box(w, 0.14, SHOP - 0.2, (0, -0.07, 0), 0x7A4A32)
    b.front(-0.6, 0.8, 4.5, 1.55, WARM, y=-0.15)
    goods(fine, "deli", -0.6, 4.3)
    b.box(1.0, 0.05, 2.3, (2.4, -0.15, 0.05), wood)
    b.front(2.4, 0.4, 0.74, 1.7, WARM, y=-0.185)
    for k in range(6):
        x = -2.7 + k * 0.72
        b.cyl(0.29, 0.42, (x, -0.48, 0), 0xD9C29A, r2=0.32, sides=9)
        b.cyl(0.27, 0.17, (x, -0.48, 0.4), (0xD9362B, 0xF2B632, 0x8A5A3C, 0xF58634, 0x6F9E4A, 0x9E2F24)[k], r2=0.02, sides=9)
    b.box(w, 0.4, 0.58, (0, -0.2, 2.62), 0x2F6B57)
    write(b, "SPICES", 0, 2.73, 0.36, CREAM, y=-0.41)
    return finish(b, fine)


# ---------------------------------------------------------------------------- mobilier


def banyan(seed, height):
    """Un banian de trottoir : un tronc en faisceau, un toit de feuilles, et des racines qui pendent."""
    rng = random.Random(seed)
    t, bark = Part("tree"), 0x8C745C
    t.cyl(0.62, 0.34, (0, 0, 0), 0xD98F6A, sides=8)
    t.cyl(0.66, 0.08, (0, 0, 0.34), CREAM, sides=8)
    for x, y, dx, dy in ((-0.12, 0, -0.5, 0.1), (0.12, 0.05, 0.55, 0.2), (0, -0.12, 0.1, -0.5), (0.02, 0.12, -0.15, 0.6)):
        t.tube([(x, y, 0.36), (x * 1.6, y * 1.6, height * 0.6), (dx, dy, height + 0.25)], 0.13, bark, sides=6)
    greens = (0x4F9A55, 0x63AD62, 0x3F8A4C)
    blobs = [(0, 0, 0.8, 0.98), (0.85, 0.3, 0.45, 0.74), (-0.85, 0.2, 0.42, 0.76), (0.1, -0.85, 0.45, 0.72), (-0.1, 0.95, 0.5, 0.74), (0.3, -0.1, 1.25, 0.66)]
    for k, (x, y, z, r) in enumerate(blobs):
        t.ball(r, (x, y, height + z - 0.2), greens[k % 3], scale=(1, 1, 0.66), rot=[rng.uniform(0, 90) for _ in range(3)])
    for _ in range(9):
        a, r = rng.uniform(0, math.tau), rng.uniform(0.3, 0.62)
        x, y = r * math.cos(a), r * math.sin(a)
        t.tube([(x, y, height + 0.2), (x * 1.04, y * 1.04, rng.uniform(1.2, 2.2))], 0.018, 0xA38A6C, sides=4)
    return [t.cull(ground_faces)]


def lamp():
    """Un vieux candélabre à deux globes, et une guirlande d'œillets autour du mât."""
    p, iron = Part("lamp"), 0x2F5B52
    p.cyl(0.16, 0.36, (0, 0, 0), iron, r2=0.1, sides=8)
    p.cyl(0.06, 3.7, (0, 0, 0.36), iron, sides=7)
    p.ball(0.1, (0, 0, 4.2), GOLD)
    for side in (-1, 1):
        p.tube([(0, 0, 3.4), (0, side * 0.42, 3.62), (0, side * 0.62, 3.9)], 0.035, iron, sides=5)
        p.ball(0.2, (0, side * 0.62, 4.08), WARM, sub=2)
        p.cyl(0.1, 0.08, (0, side * 0.62, 4.27), iron, r2=0.02, sides=7)
    for k in range(12):
        a, z = k * 0.9, 1.1 + k * 0.14
        p.ball(0.062, (0.1 * math.cos(a), 0.1 * math.sin(a), z), GARLAND[k % 4])
    return [[p.cull(ground_faces)]]


def mango_cart():
    """Une charrette de mangues, rangées comme des bijoux."""
    p = Part("cart")
    for y in (0.35, 1.45):
        for side in (-1, 1):
            p.cyl(0.26, 0.05, (side * 0.4 - 0.025, y, 0.26), INK, sides=12, rot=(0, 90, 0))
            p.cyl(0.18, 0.07, (side * 0.4 - 0.035, y, 0.26), WOOD, sides=10, rot=(0, 90, 0))
    p.box(0.86, 1.8, 0.1, (0, 0.9, 0.62), 0x3FA6A0)
    for side in (-1, 1):
        p.box(0.05, 1.8, 0.16, (side * 0.42, 0.9, 0.7), 0xE2483D)
        for y in (0.3, 1.5):
            p.box(0.05, 0.05, 0.4, (side * 0.3, y, 0.24), 0x7A4A32)
    p.box(0.8, 1.7, 0.03, (0, 0.9, 0.72), 0xE9D9A8)
    for layer, (nx, ny) in enumerate(((5, 11), (4, 10), (3, 9), (1, 8))):
        for i in range(nx):
            for j in range(ny):
                at = ((i - (nx - 1) / 2) * 0.15, 0.9 + (j - (ny - 1) / 2) * 0.15, 0.81 + layer * 0.1)
                if layer < 3 and 0 < i < nx - 1 and 0 < j < ny - 1:
                    continue
                p.ball(0.082, at, (0xF7A823, 0xF7BE3A, 0xE9822A)[(i + j + layer) % 3], scale=(0.9, 1.1, 0.85))
    p.box(0.26, 0.05, 0.34, (-0.18, 0.04, 0.8), WHITE)
    write(p, "100", -0.18, 0.9, 0.12, RED, y=0.01)
    return [[p.cull(ground_faces)]]


def moped():
    """Un scooter pastel sur sa béquille."""

    def build(paint):
        p = Part("moped")
        for y in (0.22, 1.34):
            p.cyl(0.22, 0.1, (-0.05, y, 0.22), INK, sides=12, rot=(0, 90, 0))
            p.cyl(0.11, 0.12, (-0.06, y, 0.22), STEEL, sides=9, rot=(0, 90, 0))
        p.box(0.34, 0.08, 0.72, (0, 0.34, 0.26), paint, bevel=0.03, rot=(-12, 0, 0))
        p.ball(0.17, (0, 0.2, 0.42), paint, scale=(0.7, 1.3, 0.8))
        p.box(0.3, 0.6, 0.07, (0, 0.66, 0.24), shade(paint, 0.85))
        p.ball(0.34, (0, 1.24, 0.5), paint, scale=(0.72, 1.25, 0.72), sub=2)
        p.box(0.26, 0.62, 0.1, (0, 1.12, 0.74), 0x5B3426, bevel=0.03)
        p.tube([(0, 0.42, 0.9), (0, 0.46, 1.04)], 0.03, STEEL, sides=5)
        p.tube([(-0.28, 0.52, 1.08), (0, 0.44, 1.04), (0.28, 0.52, 1.08)], 0.025, INK, sides=5)
        p.cyl(0.085, 0.07, (0, 0.38, 1.0), 0xFFF6D6, sides=9, rot=(90, 0, 0))
        for side in (-1, 1):
            p.tube([(side * 0.2, 0.46, 1.08), (side * 0.27, 0.42, 1.28)], 0.012, STEEL, sides=4)
            p.cyl(0.06, 0.02, (side * 0.27, 0.42, 1.31), STEEL, sides=8, rot=(90, 0, 0))
        return [p.cull(ground_faces)]

    return [build(0x7FC4B8), build(0xF2A98C)]


def stools():
    """Trois tabourets en plastique et un cageot retourné : le meilleur café du quartier."""
    p = Part("stools")
    for (x, y), color in zip(((-0.05, 0.1), (0.16, 1.2), (-0.1, 1.9)), (0xE2483D, 0x3B78C4, 0x3FA66B)):
        p.cyl(0.2, 0.42, (x, y, 0), color, r2=0.15, sides=8)
        p.cyl(0.17, 0.03, (x, y, 0.42), shade(color, 1.15), sides=8)
    p.box(0.5, 0.42, 0.4, (0.02, 0.66, 0), 0xF2C024, bevel=0.02)
    for dx, dy in ((-0.12, 0.6), (0.1, 0.74)):
        p.cyl(0.04, 0.1, (dx, dy, 0.4), 0xC47A3A, r2=0.05, sides=7)
    return [[p.cull(ground_faces)]]


def bunting():
    """Des fanions en travers de la rue, d'un toit à l'autre."""
    p = Part("bunting")
    x0, x1, n = -2.7, 11.6, 17
    point = lambda t: (x0 + (x1 - x0) * t, 6.9 - 1.1 * 4 * t * (1 - t))
    colors = (0xE83E8C, 0xF2C024, 0x1FA39A, 0xF2662E, 0x7B4FB0)
    for k in range(n):
        (xa, za), (xb, zb) = point(k / n), point((k + 1) / n)
        p.poly([(xa, 0, za - 0.03), (xb, 0, zb - 0.03), (xb, 0, zb), (xa, 0, za)], INK)
        xm, zm = (xa + xb) / 2, (za + zb) / 2
        p.poly([(xm, 0, zm - 0.62), (xb - 0.12, 0, zb - 0.03), (xa + 0.12, 0, za - 0.03)], colors[k % 5])
    return [[p]]


# ---------------------------------------------------------------------------- véhicules


def taxi():
    """Le petit taxi noir au toit jaune, increvable."""
    p = Part("taxi")
    length, half, dark = 3.9, 0.76, 0x262A34
    for y in (0.7, length - 0.75):
        for side in (-1, 1):
            wheel(p, side * 0.7, y, 0.3)
    p.box(half * 2, length, 0.52, (0, length / 2, 0.3), dark, bevel=0.09)
    p.box(half * 1.9, 1.2, 0.1, (0, 0.62, 0.8), dark, bevel=0.04)
    across(p, [(1.05, 0), (1.45, 0.52), (2.95, 0.52), (3.4, 0.0)], 1.34, (0, 0, 0.82), GLASS_DARK)
    across(p, [(1.38, 0.48), (3.0, 0.48), (2.92, 0.62), (1.5, 0.62)], 1.42, (0, 0, 0.82), YELLOW)
    p.box(0.9, 1.0, 0.05, (0, 2.2, 1.46), STEEL)  # la galerie
    p.box(0.42, 0.5, 0.26, (-0.1, 2.2, 1.5), 0x8A5A3C, bevel=0.03)
    for side in (-1, 1):
        for y in (1.2, 2.2, 3.18):
            p.box(0.05, 0.09, 0.5, (side * 0.68, y, 0.82), YELLOW)
        p.cyl(0.11, 0.05, (side * 0.5, 0.02, 0.6), 0xFFF6D6, sides=10, rot=(90, 0, 0))
        p.box(0.16, 0.05, 0.14, (side * 0.58, length, 0.58), RED)
        p.poly([(side * (half + 0.004), y, z) for y, z in ((0.3, 0.6), (3.6, 0.6), (3.6, 0.68), (0.3, 0.68))][:: side], YELLOW)
    p.box(0.7, 0.05, 0.14, (0, 0.0, 0.52), 0xC7D0D8)
    p.box(half * 2, 0.08, 0.1, (0, -0.02, 0.32), 0xC7D0D8)
    p.box(half * 2, 0.08, 0.1, (0, length + 0.02, 0.32), 0xC7D0D8)
    p.box(0.34, 0.03, 0.12, (0, length + 0.02, 0.5), YELLOW)
    p.box(0.36, 0.2, 0.16, (0, 1.62, 1.44), 0xFFF3C9, bevel=0.03)
    write(p, "TAXI", 0, 1.48, 0.085, INK, y=1.51)
    face(p, 0.3, 1.66, 1.12, 0.13, SKIN_TAN)
    return p


def double_decker():
    """Le grand bus rouge à deux étages."""
    p = Part("bus")
    length, half, red = 8.6, 1.12, 0xD8342B
    for y in (1.5, length - 1.7):
        for side in (-1, 1):
            wheel(p, side * 1.02, y, 0.44)
    p.box(half * 2, length, 3.7, (0, length / 2, 0.34), red, bevel=0.12)
    for z in (1.3, 2.86):
        for side in (-1, 1):
            for k in range(6):
                y = 1.0 + k * 1.16
                quad = [(side * (half + 0.006), a, c) for a, c in ((y, z), (y + 0.98, z), (y + 0.98, z + 0.78), (y, z + 0.78))]
                p.poly(quad[::side], WARM if (k + round(z)) % 4 == 0 else GLASS_DARK)
        p.front(0, z, 1.9, 0.82, GLASS_DARK, y=-0.006)
        back = [(-0.8, length + 0.006, z), (0.8, length + 0.006, z), (0.8, length + 0.006, z + 0.74), (-0.8, length + 0.006, z + 0.74)]
        p.poly(back[::-1], GLASS_DARK)
    p.box(half * 2 + 0.02, length + 0.02, 0.12, (0, length / 2, 2.3), CREAM)
    p.box(1.5, 0.05, 0.36, (0, 0.0, 2.36), INK)
    write(p, "138", 0.42, 2.42, 0.24, WARM, y=-0.03)
    p.front(-0.3, 2.46, 0.6, 0.16, WARM, y=-0.03)
    for side in (-1, 1):
        p.box(0.3, 0.05, 0.18, (side * 0.78, 0.0, 0.72), 0xFFF6D6)
        p.box(0.16, 0.05, 0.4, (side * 0.92, length, 0.7), 0xF58634)
    p.box(half * 2, 0.1, 0.22, (0, 0.0, 0.36), shade(red, 0.7))
    face(p, 0.5, 0.36, 1.66, 0.2, SKIN_TAN)
    return p


def painted_truck():
    """Le camion peint : des fleurs, des yeux, et sa phrase écrite à l'arrière."""
    p = Part("truck")
    length, half = 6.4, 1.05
    for y in (0.95, 4.5, 5.4):
        for side in (-1, 1):
            wheel(p, side * 0.92, y, 0.42)
    cab, box = 0xF2A21E, 0x2F7FC1
    p.box(half * 2, 1.7, 1.75, (0, 0.88, 0.5), cab, bevel=0.1)
    p.front(0, 1.35, 1.7, 0.66, GLASS_DARK, y=-0.0)
    p.box(half * 2 + 0.1, 0.9, 0.5, (0, 0.5, 2.25), RED, bevel=0.06)
    write(p, "GOODS", 0, 2.36, 0.26, WARM, y=0.03)
    p.box(1.5, 0.06, 0.5, (0, 0.0, 0.66), 0xC7D0D8)
    for side in (-1, 1):
        p.cyl(0.14, 0.06, (side * 0.82, 0.03, 0.9), 0xFFF6D6, sides=10, rot=(90, 0, 0))
        for k in range(3):
            p.ball(0.07, (side * 0.9, -0.02, 2.0 - k * 0.14), GARLAND[k])
    p.box(half * 2, 4.5, 1.7, (0, 4.1, 0.72), box, bevel=0.04)
    for side in (-1, 1):
        for k in range(4):  # des fleurs peintes sur les flancs
            y = 2.4 + k * 1.12
            for n, r, color in ((8, 0.34, YELLOW), (8, 0.22, 0xE83E8C)):
                flower = [(side * (half + 0.01 + 0.004 * (r < 0.3)), y + r * a, 1.6 + r * c) for a, c in circle(n)]
                p.poly(flower[::side], color)
    back = Part("back")  # l'arrière : ce qu'on lit dans les embouteillages
    back.front(0, 0.78, 1.96, 1.58, 0xF2C024, y=-0.012)
    back.front(0, 1.9, 1.86, 0.4, RED, y=-0.02)
    write(back, "HORN OK", 0, 1.98, 0.24, WHITE, y=-0.03)
    write(back, "PLEASE", 0, 0.94, 0.2, 0x8C1F3F, y=-0.02)
    for side in (-1, 1):  # deux fleurs de lotus
        for k in range(5):
            a = math.radians(30 + 30 * k)
            back.poly([(side * 0.5 + u, -0.022, 1.38 + v) for u, v in ((0, 0), (0.26 * math.cos(a - 0.22), 0.26 * math.sin(a - 0.22)), (0.38 * math.cos(a), 0.38 * math.sin(a)), (0.26 * math.cos(a + 0.22), 0.26 * math.sin(a + 0.22)))], 0xE83E8C)
        back.box(0.2, 0.04, 0.14, (side * 0.85, 0, 0.62), RED)
    p.join(back.moved((0, length - 0.05, 0), 180))
    face(p, 0.45, 0.3, 1.66, 0.19, SKIN_TAN)
    return p


# ---------------------------------------------------------------------------- horizon


def backdrop():
    """Le bout de la rue : la Porte de l'Inde, la mer, un grand pont à haubans et des tours."""
    p = Part("backdrop")
    far, x = 300, 15
    rng = random.Random(21)
    sea, foam = 0x6FB3C4, 0x9CD0D8
    ridge(p, [(-280, -8), (300, -8), (300, 20), (-280, 20)], far + 40, sea)
    for _ in range(46):
        cx, cz, w = rng.uniform(-250, 270), rng.uniform(-4, 18), rng.uniform(5, 16)
        ridge(p, [(cx - w, cz), (cx + w, cz), (cx + w * 0.7, cz + 0.7), (cx - w * 0.7, cz + 0.7)], far + 39, foam)
    # Le pont, au loin à gauche : deux pylônes en Y et leurs haubans.
    ridge(p, [(-260, 27), (-22, 27), (-22, 30), (-260, 30)], far + 38, 0xDCE4EA)
    for cx in (-196, -96):
        ridge(p, [(cx - 7, 16), (cx - 3, 16), (cx + 1.6, 92), (cx - 1.6, 92)], far + 37, 0xF1F4F6)
        ridge(p, [(cx + 3, 16), (cx + 7, 16), (cx + 1.6, 92), (cx - 1.6, 92)], far + 37, 0xE3E9EE)
        for k in range(1, 8):
            for side in (-1, 1):
                a, top = cx + side * k * 6.4, 88 - (7 - k) * 5
                ridge(p, [(a, 30), (a + side * 0.9, 30), (cx + side * 0.5, top), (cx, top - 0.8)], far + 37.5, 0xF7FAFB)
    # Les tours de verre, à droite.
    left = 74
    while left < 290:
        w, h = rng.uniform(10, 19), rng.uniform(36, 92)
        tone = rng.choice((0xB7C9D8, 0xC7D3DE, 0xA9BFD2, 0xD9D5C9))
        ridge(p, [(left, -8), (left + w, -8), (left + w, h), (left, h)], far + 34, tone)
        for k in range(int(h // 8)):
            ridge(p, [(left + 1.6, k * 8 + 2), (left + w - 1.6, k * 8 + 2), (left + w - 1.6, k * 8 + 5), (left + 1.6, k * 8 + 5)], far + 33.6, shade(tone, 1.09))
        left += w + rng.uniform(1, 7)
    for k in range(9):  # des palmiers et un front de mer pastel
        cx, w, h = -236 + k * 25, rng.uniform(17, 23), rng.uniform(15, 25)
        ridge(p, [(cx, -8), (cx + w, -8), (cx + w, h), (cx, h)], far + 20, rng.choice((0xF3E3C2, 0xE9C9B4, 0xCFE0D2, 0xF0D9A8)))
        for j in range(3):
            ridge(p, [(cx + 1.5, 3 + j * 6), (cx + w - 1.5, 3 + j * 6), (cx + w - 1.5, 5.6 + j * 6), (cx + 1.5, 5.6 + j * 6)], far + 19.6, 0xA9B8B4)
    # La Porte : trois arches de basalte blond, quatre tourelles, une coupole.
    stone, dark, light = 0xDDB36F, 0xB98A4C, 0xF0CF93
    block = lambda a, c, z0, z1, y, color: ridge(p, [(x + a, z0), (x + c, z0), (x + c, z1), (x + a, z1)], y, color)
    block(-43, 43, -8, 50, far, stone)
    block(-18, 18, -8, 68, far - 1, stone)
    for z0, z1, half in ((50, 53.5, 45), (45, 46.4, 43), (68, 71.5, 20)):
        block(-half, half, z0, z1, far - 1.4, light)
    hole = lambda cx, w, h, y, color: ridge(p, [(x + cx + a, -8 + c) for a, c in arch(w, h)], y, color)
    hole(0, 25, 63, far - 2, light)
    hole(0, 21, 60, far - 2.4, 0xBFE0EA)  # au travers, on voit la mer et le ciel
    ridge(p, [(x - 10.5, -8), (x + 10.5, -8), (x + 10.5, 12), (x - 10.5, 12)], far - 2.6, sea)
    for side in (-1, 1):
        hole(side * 30.5, 14, 44, far - 2, light)
        hole(side * 30.5, 11, 41, far - 2.4, dark)
        for j in range(3):  # les fenêtres ajourées
            for k in range(3):
                block(side * 30.5 - 3.6 + k * 2.6, side * 30.5 - 1.8 + k * 2.6, 2 + j * 8, 7 + j * 8, far - 2.8, 0x8E6635)
        for a in (side * 20.5, side * 40.5):  # les tourelles
            block(a - 2.8, a + 2.8, -8, 76 if abs(a) < 30 else 60, far - 3, shade(stone, 1.04))
            z = 76 if abs(a) < 30 else 60
            for j in range(4):
                block(a - 3.3, a + 3.3, 8 + j * 14, 10 + j * 14, far - 3.2, light)
            ridge(p, [(x + a - 3.8, z), (x + a + 3.8, z), (x + a + 3.4, z + 4), (x + a + 1.8, z + 7.4), (x + a, z + 10.5), (x + a - 1.8, z + 7.4), (x + a - 3.4, z + 4)], far - 3.4, light)
    dome = [(-13, 71.5), (13, 71.5), (12.4, 77), (9, 82.5), (4, 85.6), (0, 90), (-4, 85.6), (-9, 82.5), (-12.4, 77)]
    ridge(p, [(x + a, z) for a, z in dome], far - 0.6, light)
    ridge(p, [(x + a, z) for a, z in ((2, 71.5), (13, 71.5), (12.4, 77), (9, 82.5), (4, 85.6))], far - 0.8, stone)
    for cx, cz, size, color in ((-40, 13, 5, 0xE2483D), (66, 10, 6, 0x3B78C4), (-120, 15, 4, 0xF2C024)):  # des barques
        ridge(p, [(cx - size, cz), (cx + size * 0.8, cz), (cx + size, cz + 2), (cx - size * 1.1, cz + 2)], far + 36, color)
        ridge(p, [(cx - size * 0.5, cz + 2), (cx + size * 0.4, cz + 2), (cx + size * 0.3, cz + 4.4), (cx - size * 0.5, cz + 4.4)], far + 36.2, WHITE)
    for cx, cz, size in ((-64, 124, 13), (92, 138, 12), (150, 118, 15), (-150, 138, 13), (30, 152, 9)):
        for k in range(4):
            r = size * (1 - 0.22 * abs(k - 1.5)) * rng.uniform(0.85, 1.1)
            p.ball(r, (cx + (k - 1.5) * size * 1.05, far + 20, cz + rng.uniform(-1, 2)), WHITE, scale=(1.3, 0.5, 0.52))
    beacon = Part("beacon")  # le soir : la Porte éclairée, et le collier de lumières de la baie
    glow = lambda cx, cz, s, color: beacon.poly([(cx + s * a, far - 6, cz + s * b) for a, b in circle(6)], color)
    for k in range(60):
        t = k / 59
        glow(-250 + 230 * t, 21 + 5 * math.sin(math.pi * t), 1.3, 0xFFD98A)
    for k in range(46):
        glow(rng.uniform(78, 285), rng.uniform(4, 62), 0.9, rng.choice((0xFFE9A8, 0xFFD36B, 0xBFE8FF)))
    ridge(beacon, [(x + a, -8 + c) for a, c in arch(21, 60)], far - 5, 0x5A3E12)
    ridge(beacon, [(x - 43, -8), (x + 43, -8), (x + 43, 40), (x - 43, 40)], far - 5.4, 0x3A2A10)
    return [[p, beacon]]


# ---------------------------------------------------------------------------- arrivées


def tiffin_stack(p, x, y, z, r, tiers, h, lid=True):
    """Une boîte à déjeuner en inox : des étages, une anse, un fermoir."""
    for k in range(tiers):
        p.cyl(r, h * 0.92, (x, y, z + k * h), (0xC9D3DC, 0xB7C3CE)[k % 2], sides=12)
        p.cyl(r * 1.05, h * 0.1, (x, y, z + (k + 0.92) * h), 0xE4EAEF, sides=12)
    top = z + tiers * h
    if lid:
        p.cyl(r, h * 0.3, (x, y, top), 0xDCE4EA, r2=r * 0.6, sides=12)
    for side in (-1, 1):
        p.box(r * 0.12, r * 0.3, tiers * h + h * 0.5, (x + side * r * 1.08, y, z), 0x8E9BA8)
    p.box(r * 2.3, r * 0.3, r * 0.14, (x, y, top + h * 0.5), 0x8E9BA8)
    p.box(r * 0.8, r * 0.36, r * 0.24, (x, y, top + h * 0.5), 0xE2483D)


def tiffin():
    """Le déjeuner est là : deux boîtes à étages en guise de piliers, et ça sent bon."""
    p = Part("gate")
    for side in (-1, 1):
        tiffin_stack(p, side * (PILLAR + 0.16), 0.5, 0, 0.44, 5, 0.52)
    p.box(2 * PILLAR + 1.5, 0.9, 0.2, (0, 0.5, BEAM_Z + 0.1), 0x8A4B2A)
    p.box(4.0, 0.16, 1.02, (0, 0.2, BEAM_Z + 0.34), 0xF2C024)
    p.box(3.84, 0.16, 0.86, (0, 0.12, BEAM_Z + 0.42), 0xD9362B)
    write(p, "TIFFIN", 0, BEAM_Z + 0.6, 0.52, WHITE, y=0.03)
    z = BEAM_Z + 1.42  # le menu du jour : riz, curry, galettes
    p.cyl(1.5, 0.08, (0, 0.6, z), 0xC9D3DC, sides=18, scale=(1, 0.55, 1))
    p.ball(0.5, (0, 0.6, z + 0.12), WHITE, scale=(1.1, 0.8, 0.75), sub=2)
    for dx, color in ((-0.95, 0xE58A2A), (0.95, 0x6F9E3A)):
        p.cyl(0.32, 0.3, (dx, 0.5, z + 0.06), 0xB7C3CE, r2=0.38, sides=12)
        p.cyl(0.33, 0.04, (dx, 0.5, z + 0.34), color, sides=12)
    for k in range(3):
        p.cyl(0.36, 0.03, (0.1 + 0.05 * k, 0.28, z + 0.08 + 0.05 * k), 0xE9BE7E, sides=11, scale=(1, 0.7, 1))
    for dx, h in ((-0.9, 0.0), (0.0, 0.25), (0.95, 0.06)):  # la vapeur
        for k in range(3):
            p.ball(0.12 - 0.02 * k, (dx + 0.09 * (-1) ** k, 0.55, z + 0.75 + h + 0.26 * k), WHITE)
    mat(p, 0xD9362B, 2.4)
    return p


def terminus():
    """La grande gare : ogives, coupole, vitraux, et l'horloge que tout le monde regarde en courant."""
    p = Part("gate")
    stone, trim, brick = 0xE3C795, 0xB9895A, 0xB5553C
    for side in (-1, 1):
        x = side * (PILLAR + 0.14)
        p.box(0.72, 0.9, BEAM_Z + 0.5, (x, 0.5, 0), stone)
        p.box(0.84, 1.0, 0.3, (x, 0.5, 0), trim)
        opening(p, x, 0.6, 0.36, 1.7, WARM, brick, y=0.06, rim=0.08)
        p.box(0.86, 1.0, 0.16, (x, 0.5, BEAM_Z + 0.4), trim)
        p.cyl(0.34, 0.9, (x, 0.5, BEAM_Z + 0.56), stone, sides=8)
        p.lathe([(0.46, 0), (0.4, 0.14), (0.26, 0.5), (0.0, 1.0)], (x, 0.5, BEAM_Z + 1.46), brick, sides=8)
    p.box(2 * PILLAR + 0.4, 0.8, 0.3, (0, 0.5, BEAM_Z), trim)
    p.prism([(-1.7, 0), (1.7, 0), (1.7, 0.95), (0.9, 1.3), (-0.9, 1.3), (-1.7, 0.95)], 0.7, (0, 0.15, BEAM_Z + 0.3), stone)
    p.box(3.3, 0.1, 0.6, (0, 0.1, BEAM_Z + 0.36), 0x24304A)
    write(p, "TERMINUS", 0, BEAM_Z + 0.48, 0.36, WHITE, y=0.03)
    z = BEAM_Z + 1.6
    p.cyl(0.78, 1.0, (0, 0.5, z), stone, sides=8)
    clock(p, 0, z + 0.55, 0.42, 17, 42, y=-0.26)
    p.lathe([(0.96, 0), (0.92, 0.16), (0.86, 0.42), (0.66, 0.78), (0.34, 1.04), (0.1, 1.14), (0.06, 1.5), (0.0, 1.56)], (0, 0.5, z + 1.0), [trim, brick, brick, brick, brick, GOLD, GOLD], sides=10)
    for k in range(9):  # des gens courent encore
        p.box(0.5, 0.5, 0.012, (-1.2 + 0.3 * k, -0.2 + 0.1 * (k % 2), 0.0), (0xC9BFA9, 0xA38E73)[k % 2])
    return p


def rooftop():
    """La terrasse : un escalier, des lampions, et déjà de la couleur partout."""
    p = Part("gate")
    white = 0xF7F3EA
    frame(p, white, white, w=0.42, base=0xD9D2C2)
    rng = random.Random(4)
    splash = (0xE83E8C, 0x1FA39A, 0xF2C024, 0x7B4FB0, 0xF2662E, 0x3FA66B)
    for k in range(18):  # les taches de poudre
        side, r = (-1, 1)[k % 2], rng.uniform(0.07, 0.17)
        cx, cz = side * (PILLAR + rng.uniform(-0.1, 0.1)), rng.uniform(0.4, 2.6)
        p.poly([(cx + min(0.2, max(-0.2, r * a)), -0.012 - 0.001 * k, cz + r * c) for a, c in circle(7)], splash[k % 6])
    board(p, "TERRASSE", 0x7B4FB0, WHITE, w=4.0, trim=0xF2C024)
    for k in range(9):
        r, cx, cz = rng.uniform(0.08, 0.2), rng.uniform(-1.8, 1.8), rng.uniform(BEAM_Z + 0.36, BEAM_Z + 1.1)
        p.poly([(cx + r * a, 0.038 - 0.0008 * k, cz + r * c) for a, c in circle(7)], splash[(k + 2) % 6])
    z = BEAM_Z + 1.2  # la rambarde du toit, et ceux qui sont déjà arrivés
    p.box(4.4, 0.1, 0.09, (0, 0.5, z + 0.7), white)
    for k in range(15):
        p.box(0.05, 0.05, 0.7, (-2.1 + k * 0.3, 0.5, z), white)
    for k, (cx, coat, hair) in enumerate(((-1.35, 0xE83E8C, 0x2A2027), (-0.2, WHITE, 0x1FA39A), (1.05, 0xF2C024, 0x2A2027))):
        p.box(0.46, 0.26, 0.8, (cx, 0.75, z), coat, bevel=0.08)
        face(p, cx, 0.7, z + 1.02, 0.22, (SKIN_TAN, SKIN_DARK, SKIN_TAN)[k])
        p.ball(0.235, (cx, 0.78, z + 1.09), hair, scale=(1.04, 1, 0.9), sub=2)
        for side in (-1, 1):
            p.tube([(cx + side * 0.22, 0.75, z + 0.68), (cx + side * 0.42, 0.7, z + 1.15 + 0.12 * (k % 2))], 0.06, coat, sides=6)
    garland(p, (-2.1, 0.4, z + 2.0), (0, 0.4, z + 2.2), 0.35, 11, 0.065)
    garland(p, (0, 0.4, z + 2.2), (2.1, 0.4, z + 2.0), 0.35, 11, 0.065)
    for cx, h in ((-2.1, 2.0), (0, 2.2), (2.1, 2.0)):
        p.cyl(0.035, h, (cx, 0.45, z), 0x7A4A32, sides=6)
    for cx, cz, color in ((-0.8, 1.9, 0xE83E8C), (0.45, 1.75, 0x1FA39A), (1.7, 1.55, 0xF2C024)):  # des nuages de poudre
        for dx, dz, r in ((0, 0, 0.2), (0.2, 0.08, 0.15), (-0.17, 0.1, 0.13)):
            p.ball(r, (cx + dx, 0.6, z + cz + dz), color)
    mat(p, 0xF2C024, 2.4)
    return p


gate = lambda make: lambda: [[make().cull(ground_faces)]]

MODELS = {
    "mumbai/ground": lambda: [ground(False), ground(True)],
    "mumbai/banyan": lambda: [banyan(3, 2.9), banyan(8, 3.1)],
    "mumbai/lamp": lamp,
    "mumbai/mango-cart": mango_cart,
    "mumbai/moped": moped,
    "mumbai/stools": stools,
    "mumbai/bunting": bunting,
    "mumbai/taxi": lambda: both_ways(taxi, 3.9),
    "mumbai/double-decker": lambda: [[double_decker().cull(ground_faces)]],
    "mumbai/painted-truck": lambda: both_ways(painted_truck, 6.4),
    "mumbai/backdrop": backdrop,
    "mumbai/facade-deco": deco,
    "mumbai/facade-library": library,
    "mumbai/facade-cinema": cinema,
    "mumbai/facade-irani": irani,
    "mumbai/facade-sarees": sarees,
    "mumbai/facade-mobile": mobile,
    "mumbai/facade-balconies": balconies,
    "arrivals/tiffin": gate(tiffin),
    "arrivals/terminus": gate(terminus),
    "arrivals/rooftop": gate(rooftop),
}
