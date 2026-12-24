"""Le décor de Paris : pierre de taille, toits de zinc, colonne Morris, et la tour au bout de la rue.

Même profil de rue que Genève (voir street.py). Les commerces sont inventés.
"""

import math
import random

from geneva import balcony, mansard, window
from newyork import bus, car, wheel
from obstacles import face
from palette import *
from street import (
    CHUNK,
    ROAD_Z,
    across,
    blade,
    crossing,
    pavement,
    ridge,
    ring,
    shop,
    strip,
    tree,
    write,
)
from toykit import Part, ground_faces, shade

STONE_CREAM = 0xF1E4C8
ZINC = 0x8C9DB3
LAMP_GREEN = 0x2F4F46


def turn(n, start=0.0):
    return [2 * math.pi * k / n + start for k in range(n)]


# ---------------------------------------------------------------------------- sol


def ground(crosswalk):
    """Sol d'un tronçon : asphalte, bordure de granit, couloir de bus et pavés le long du trottoir."""
    walk, line, detail = pavement(70 + crosswalk, paving=(0.87, 0.95), kerb=0xCFCAC0)
    road = Part("road")
    strip(road, 2.8, 9.35, 0, CHUNK, 0xFFFFFF, ROAD_Z)
    paint = ROAD_Z + 0.012
    rng = random.Random(3)
    for k in range(42):  # les pavés du caniveau
        for j, x in enumerate((2.8, 3.1)):
            tint = shade(0xA9A7A6, rng.uniform(0.86, 1.08))
            strip(detail, x + 0.02, x + 0.29, k * 0.5 + 0.02, k * 0.5 + 0.48, tint, paint)
    if crosswalk:
        crossing(detail, WHITE)
    for x in (4.95, 7.1):
        for k in range(5):
            y0 = 0.9 + k * CHUNK / 5
            if not crosswalk or not 5.6 < y0 < 11.6:
                strip(detail, x - 0.05, x + 0.05, y0, y0 + 2, WHITE, paint)
    x, y = (6.0, 16.0) if crosswalk else (5.9, 6.5)
    detail.poly([(x + 0.42 * math.cos(a), y + 0.42 * math.sin(a), paint) for a in turn(12)], 0x3D424B)
    y0 = 4.4 if crosswalk else 12.2  # une grille d'arbre qui ne sert à rien, comme il se doit
    strip(detail, 1.62, 2.52, y0, y0 + 0.9, 0x6E665C, 0.006)
    for k in range(5):
        strip(detail, 1.68, 2.46, y0 + 0.08 + k * 0.17, y0 + 0.16 + k * 0.17, 0x4E4942, 0.012)
    return [walk, road, line, detail]


# ---------------------------------------------------------------------------- façades

SHOP, FLOOR = 3.4, 2.75


def haussmann(seed, width, floors, stone, shops, sign=None, extras=None, flowers=RED):
    """Un immeuble de rapport : bossages, balcons filants au 2e et sous le toit, combles en zinc."""
    rng = random.Random(seed)
    b, fine = Part("facade"), Part("fine")
    top = SHOP + floors * FLOOR
    trim = shade(stone, 1.05)
    b.box(width, 4, top + 0.16, (0, 2, 0), stone)
    b.box(width, 0.1, SHOP, (0, -0.05, 0), shade(stone, 0.82))
    b.box(width, 0.34, 0.24, (0, -0.17, SHOP - 0.04), trim)
    for k in range(5):  # les bossages du premier
        fine.box(width, 0.04, 0.05, (0, -0.02, SHOP + 0.42 + k * 0.48), shade(stone, 0.86))
    n = int(width // 2.05)
    bays = [(k - (n - 1) / 2) * width / n for k in range(n)]
    for floor in range(floors):
        base = SHOP + floor * FLOOR
        tall = floor in (1, floors - 1)  # les étages à balcon ont de vraies portes-fenêtres
        for x in bays:
            z, h = (base + 0.16, 2.16) if tall else (base + 0.56, 1.7)
            glass = rng.choice((GLASS, GLASS, GLASS_DARK, WARM))
            pots = flowers if not tall and rng.random() < 0.3 else None
            shutter = 0xEDEBE4 if floor < 3 else None  # plus haut, personne ne les voit
            window(b, fine, x, z, 0.98, h, trim, WHITE, glass, shutter, 0, pots)
            if floor == 0:  # clé de voûte
                b.prism([(-0.13, 0), (0.13, 0), (0.19, 0.36), (-0.19, 0.36)], 0.14, (x, -0.15, z + h), trim)
        if tall:
            balcony(b, fine, 0, base + 0.1, width - 0.1, None, 0.34)
        elif floor:
            b.box(width, 0.14, 0.12, (0, -0.07, base), trim)
    b.box(width, 0.3, 0.18, (0, -0.15, top - 0.2), trim)
    b.box(width, 0.5, 0.18, (0, -0.25, top), trim)
    mansard(b, width, top + 0.18, ZINC, bays[::2] if n > 3 else bays)
    for x in (-width / 2 + 0.7, width / 2 - 0.7):  # les souches de cheminée, bien alignées
        b.box(1.0, 0.5, 1.5, (x, 2.2, top + 1.6), shade(stone, 0.78))
        for dx in (-0.33, -0.11, 0.11, 0.33):
            b.cyl(0.08, 0.32, (x + dx, 2.2, top + 3.1), 0xC4603F, r2=0.065, sides=6)
    x = -width / 2
    for w, color, awnings, door, kind, name in shops:
        shop(b, fine, x + w / 2, w - 0.5, color, awnings, door, kind, name)
        x += w
    if sign:
        blade(b, *sign)
    if extras:
        extras(b, fine)
    hidden = lambda c, n, area: n.y > 0.9 or ground_faces(c, n) or (abs(n.z) > 0.9 and area < 0.004)
    return [[b.cull(hidden), fine.cull(hidden)]]


def bistro_table(p, x, y, cloth=None):
    """Un guéridon et sa tasse."""
    p.cyl(0.17, 0.03, (x, y, 0), INK, sides=10)
    p.cyl(0.025, 0.7, (x, y, 0.03), INK, sides=6)
    p.cyl(0.3, 0.035, (x, y, 0.72), cloth or 0xE8E2D6, sides=14)
    p.cyl(0.055, 0.08, (x + 0.06, y - 0.08, 0.755), WHITE, r2=0.07, sides=8)
    p.cyl(0.055, 0.01, (x + 0.06, y - 0.08, 0.83), 0x5A3422, sides=8)


def bistro_chair(p, x, y, heading, color):
    """Une chaise en rotin tressé."""
    c = Part("chair")
    for sx in (-1, 1):
        for sy in (-1, 1):
            c.tube([(sx * 0.19, sy * 0.18, 0), (sx * 0.16, sy * 0.16, 0.44)], 0.018, WOOD, sides=5)
        c.tube([(sx * 0.17, 0.17, 0.44), (sx * 0.15, 0.24, 0.92)], 0.02, WOOD, sides=5)
    c.box(0.42, 0.4, 0.05, (0, 0, 0.43), WHITE, bevel=0.015)
    c.box(0.36, 0.34, 0.02, (0, 0, 0.48), color)
    for k in range(3):
        c.box(0.34, 0.03, 0.09, (0, 0.2 + k * 0.018, 0.56 + k * 0.12), color if k % 2 else WHITE)
    p.join(c.moved((x, y, 0), heading))


def cafe_front(b, fine):
    for k, x in enumerate((-3.4, -1.9)):
        bistro_table(b, x, -0.62)
        bistro_chair(b, x + 0.52, -0.6, 90, RED if k else DARK_GREEN)


def flower_stall(b, fine):
    """Les seaux de fleurs du trottoir."""
    rng = random.Random(6)
    for k in range(7):
        x, y = -2.5 + k * 0.62, -0.42 - 0.2 * (k % 2)
        b.cyl(0.14, 0.32, (x, y, 0), STEEL, r2=0.18, sides=8)
        color = (PINK, YELLOW, RED, 0xB98BD9, WHITE)[k % 5]
        for j in range(5):
            a = 2 * math.pi * j / 5
            at = (x + 0.12 * math.cos(a), y + 0.12 * math.sin(a), 0.48 + rng.uniform(0, 0.12))
            fine.ball(0.085, at, color if j % 4 else GREEN)


def carrot_sign(b, fine):
    """Le losange rouge des bureaux de tabac, la « carotte »."""
    x, y, z = -2.9, -0.62, 4.3
    b.box(0.05, 0.7, 0.05, (x, -0.35, z), IRON)
    across(b, [(0, -0.62), (0.26, 0), (0, 0.62), (-0.26, 0)], 0.16, (x, y, z), RED)
    across(b, [(0, -0.34), (0.13, 0), (0, 0.34), (-0.13, 0)], 0.19, (x, y, z), WARM)


FACADES = {
    "boulangerie": dict(
        seed=2, width=8.4, floors=5, stone=STONE_CREAM,
        shops=[
            (4.7, 0x7C2B2B, (0xD9A441, 0xFBF3DD), 1, "croissant", "BOULANGERIE"),
            (3.7, 0x2E5E8C, None, -1, "book", "LIVRES"),
        ],
        sign=("PAIN", 0.35, 6.05, 0x7C2B2B, 0xFFE08A, GOLD, 0.5),
    ),
    "cafe": dict(
        seed=9, width=8.4, floors=4, stone=0xF5EAD2,
        shops=[
            (5.2, 0xA32A2A, (RED, RED), 1, "deli", "CAFE DE LA GARE"),
            (3.2, 0x2F6B5A, None, -1, "grapes", "CAVE"),
        ],
        extras=cafe_front,
    ),
    "fromager": dict(
        seed=14, width=6.3, floors=5, stone=0xEADBBB,
        shops=[(6.3, 0x3A6EA5, (0x5B95CF, WHITE), 1, "cheese", "FROMAGES")],
    ),
    "fleuriste": dict(
        seed=20, width=6.3, floors=4, stone=0xF7EFDD, flowers=PINK,
        shops=[(6.3, 0x3E7A52, (0x3FA66B, 0xF7E6C4), -1, "deli", "FLEURS")],
        extras=flower_stall,
    ),
    "pharmacie": dict(
        seed=27, width=6.3, floors=5, stone=0xEFE2C6,
        shops=[(6.3, 0x2F8F6B, None, 1, "cross", "PHARMACIE")],
    ),
    "tabac": dict(
        seed=31, width=6.3, floors=4, stone=0xE9DCC2, flowers=YELLOW,
        shops=[(6.3, 0x5A3A2C, (0x8A2F2F, CREAM), -1, "book", "TABAC")],
        extras=carrot_sign,
    ),
}  # fmt: skip


# ---------------------------------------------------------------------------- mobilier


def street_lamp():
    """Le candélabre, une seule lanterne."""
    p = Part("lamp")
    p.cyl(0.17, 0.14, (0, 0, 0), LAMP_GREEN, sides=8)
    p.lathe([(0.13, 0.14), (0.15, 0.4), (0.08, 0.62), (0.1, 0.72), (0.05, 0.95)], (0, 0, 0), LAMP_GREEN, sides=8)
    p.cyl(0.045, 2.5, (0, 0, 0.9), LAMP_GREEN, sides=6)
    p.box(0.7, 0.04, 0.04, (0, 0, 3.05), LAMP_GREEN)
    p.cyl(0.09, 0.1, (0, 0, 3.36), LAMP_GREEN, r2=0.14, sides=6)
    p.cyl(0.13, 0.44, (0, 0, 3.46), 0xFFF3C9, r2=0.22, sides=6)
    p.cyl(0.26, 0.2, (0, 0, 3.9), LAMP_GREEN, r2=0.05, sides=6)
    p.ball(0.05, (0, 0, 4.13), GOLD)
    return [[p.cull(ground_faces)]]


def morris():
    """La colonne Morris et ses affiches."""
    p = Part("column")
    green, sides = 0x2A5A48, 12
    p.cyl(0.46, 0.28, (0, 0.45, 0), green, sides=sides)
    p.cyl(0.4, 2.2, (0, 0.45, 0.28), 0xE9E0CC, sides=sides)
    p.lathe([(0.42, 2.44), (0.52, 2.54), (0.52, 2.72), (0.42, 2.78), (0.45, 2.9), (0.36, 3.12), (0.16, 3.32), (0.0, 3.36)], (0, 0.45, 0), green, sides=sides)
    p.ball(0.08, (0, 0.45, 3.42), GOLD)
    for k in range(8):
        a = 2 * math.pi * k / 8
        p.box(0.1, 0.05, 0.2, (0.5 * math.cos(a), 0.45 + 0.5 * math.sin(a), 2.42), GOLD, rot=(0, 0, math.degrees(a) + 90))
    posters = ((0, RED, WHITE), (-52, TEAL, YELLOW), (52, YELLOW, INK), (100, PURPLE, WHITE), (-104, 0xE3BE78, RED))
    for angle, color, ink in posters:
        s = Part("poster")
        s.box(0.42, 0.02, 1.5, (0, -0.395, 0.62), color)
        s.cyl(0.12, 0.012, (0, -0.4, 1.72), ink, sides=10, rot=(90, 0, 0))
        for k in range(3):
            s.front(0, 0.82 + k * 0.17, 0.3 - 0.06 * k, 0.07, ink, y=-0.41)
        p.join(s.moved((0, 0.45, 0), angle))
    return [[p.cull(ground_faces)]]


def kiosk():
    """Le kiosque à journaux, ouvert côté trottoir."""
    p = Part("kiosk")
    green, w, length = 0x2F5F4C, 0.98, 2.3
    p.box(w, length, 0.2, (0, length / 2, 0), shade(green, 0.8))
    p.box(w - 0.06, length - 0.06, 2.0, (0, length / 2, 0.2), green)
    p.box(w + 0.34, length + 0.34, 0.14, (0, length / 2, 2.2), shade(green, 0.85))
    p.lathe([(0.62, 0), (0.52, 0.3), (0.2, 0.5), (0.0, 0.54)], (0, length / 2, 2.34), green, sides=10, scale=(1, 1.9, 1))
    p.ball(0.07, (0, length / 2, 2.92), GOLD)
    p.front(0, 0.5, w - 0.2, 1.5, 0xF4EFE4, y=0.02)
    p.front(0, 1.55, w - 0.3, 0.3, RED, y=0.01)
    for k in range(3):
        p.front(-0.24 + k * 0.24, 0.62, 0.2, 0.8, (SKY, YELLOW, PINK)[k], y=0.01)
    x = -w / 2 + 0.02
    p.box(0.03, length - 0.4, 1.0, (x, length / 2, 1.0), WARM)
    p.box(0.22, length - 0.3, 0.06, (x - 0.08, length / 2, 0.95), WOOD)
    for k in range(7):
        color = (RED, SKY, YELLOW, WHITE, PINK, TEAL, ORANGE)[k]
        p.box(0.16, 0.2, 0.03 + 0.03 * (k % 3), (x - 0.08, 0.42 + k * 0.24, 1.01), color)
        p.box(0.02, 0.2, 0.28, (x - 0.02, 0.42 + k * 0.24, 1.5), (YELLOW, WHITE, RED, SKY, TEAL, ORANGE, PINK)[k])
    p.cyl(0.13, 0.36, (x + 0.05, 1.5, 1.0), NAVY, r2=0.1, sides=8)
    p.ball(0.14, (x + 0.05, 1.5, 1.48), SKIN, sub=2)
    return [[p.cull(ground_faces)]]


def fountain():
    """La fontaine verte à quatre dames, où l'on remplit sa gourde."""
    p = Part("fountain")
    green, y = 0x2E6B57, 0.4
    p.cyl(0.42, 0.16, (0, y, 0), green, sides=8)
    p.lathe([(0.3, 0.16), (0.24, 0.3), (0.26, 0.8), (0.4, 0.92), (0.4, 1.0), (0.0, 1.0)], (0, y, 0), green, sides=8)
    p.cyl(0.34, 0.02, (0, y, 1.0), SKY, sides=10)
    for a in turn(4, math.pi / 4):
        x, dy = 0.27 * math.cos(a), 0.27 * math.sin(a)
        p.cyl(0.07, 0.42, (x, y + dy, 1.0), green, r2=0.045, sides=6)
        p.ball(0.06, (x, y + dy, 1.47), green)
    p.cyl(0.02, 0.5, (0, y, 1.02), 0xD6F3FC, sides=5)
    p.lathe([(0.4, 1.52), (0.42, 1.6), (0.32, 1.78), (0.12, 1.96), (0.0, 2.0)], (0, y, 0), green, sides=10)
    p.cyl(0.035, 0.24, (0, y, 1.98), green, r2=0.005, sides=5)
    return [[p.cull(ground_faces)]]


def bench():
    """Le banc double, en lattes vertes."""
    p = Part("bench")
    green = 0x3E7A5C
    for y in (0.15, 1.75):
        p.box(0.5, 0.07, 0.42, (0, y, 0), IRON)
        p.box(0.06, 0.07, 0.5, (0, y, 0.42), IRON)
    for x in (-0.36, -0.22, 0.22, 0.36):
        p.box(0.12, 1.9, 0.05, (x, 0.95, 0.42), green)
    for z in (0.6, 0.76):
        p.box(0.04, 1.9, 0.12, (0, 0.95, z), green)
    return [[p.cull(ground_faces)]]


def terrace_corner():
    """Deux guéridons contre le mur."""
    p = Part("terrace")
    bistro_table(p, 0, 0, RED)
    bistro_chair(p, 0, -0.55, 180, 0x3FA66B)
    bistro_chair(p, 0, 0.55, 0, 0x3FA66B)
    return [[p.cull(ground_faces)]]


# ---------------------------------------------------------------------------- véhicules


def round_car(paint):
    """La petite voiture ronde des cartes postales."""
    p = Part("car")
    for y in (0.62, 3.0):
        for side in (-1, 1):
            wheel(p, side * 0.64, y, 0.3)
            p.lathe([(0.42, 0), (0.36, 0.16), (0.16, 0.26), (0, 0.27)], (side * 0.62, y, 0.42), shade(paint, 0.82), sides=10, scale=(0.5, 1, 1))
    p.box(1.12, 1.0, 0.44, (0, 0.62, 0.44), paint, bevel=0.14)
    p.box(1.34, 2.3, 0.5, (0, 2.3, 0.4), paint, bevel=0.1)
    cabin = [(0.98, 0), (1.4, 0.52), (1.9, 0.66), (2.7, 0.6), (3.36, 0.0)]
    across(p, cabin, 1.2, (0, 0, 0.88), GLASS_DARK)
    roof = [(1.32, 0.48), (1.9, 0.72), (2.74, 0.66), (3.44, 0.02), (3.36, -0.04), (2.7, 0.58), (1.9, 0.62), (1.4, 0.44)]
    across(p, roof, 1.26, (0, 0, 0.88), paint)
    for side in (-1, 1):
        for y0, z0, y1, z1 in ((0.98, 0.88, 1.4, 1.4), (2.15, 0.88, 2.15, 1.54)):
            p.tube([(side * 0.6, y0, z0), (side * 0.6, y1, z1)], 0.04, paint, sides=4)
        p.ball(0.13, (side * 0.5, 0.18, 0.94), STEEL)
        p.cyl(0.11, 0.05, (side * 0.5, 0.09, 0.94), 0xFFF6D6, sides=10, rot=(90, 0, 0))
    for k in range(4):
        p.front(0, 0.5 + k * 0.09, 0.5 - 0.05 * k, 0.04, STEEL, y=0.115)
    p.box(1.3, 0.1, 0.1, (0, 0.06, 0.34), 0xC7D0D8, bevel=0.02)
    p.box(1.3, 0.1, 0.1, (0, 3.62, 0.34), 0xC7D0D8, bevel=0.02)
    face(p, 0.28, 1.85, 1.16, 0.14, SKIN)
    p.cyl(0.13, 0.05, (0.28, 1.87, 1.27), INK, r2=0.09, sides=9)  # le béret, évidemment
    return p.cull(ground_faces)


# ---------------------------------------------------------------------------- horizon


def tower_outline():
    """Demi-silhouette de la tour, de bas en haut : (demi-largeur extérieure, hauteur)."""
    return [(31, 0), (25, 10), (20.5, 22), (17, 34), (13.6, 48), (10.5, 62), (7.6, 80), (5.2, 100), (3.4, 122), (2.2, 144), (1.4, 160)]


def backdrop():
    """Le bout de la rue : la tour, les toits de zinc, une butte et son église blanche."""
    p = Part("backdrop")
    far, x = 300, 14
    rng = random.Random(12)
    # La butte et l'église, à gauche.
    ridge(p, [(-190, -8), (-20, -8), (-40, 14), (-66, 27), (-92, 30), (-120, 24), (-160, 9)], far + 34, 0x9FC0A0)
    dome = lambda cx, z, r, h, color: ridge(p, [(cx - r, z), (cx + r, z), (cx + r * 0.94, z + h * 0.45), (cx + r * 0.6, z + h * 0.82), (cx + r * 0.12, z + h), (cx, z + h * 1.28), (cx - r * 0.12, z + h), (cx - r * 0.6, z + h * 0.82), (cx - r * 0.94, z + h * 0.45)], far + 32, color)
    ridge(p, [(-100, 22), (-64, 22), (-64, 38), (-100, 38)], far + 33, 0xF3EFE4)
    dome(-82, 38, 8, 19, WHITE)
    for cx in (-96, -68):
        dome(cx, 37, 4, 10, 0xF7F3E9)
    # Des toits à perte de vue.
    for row, (color, wall, low, high) in enumerate(((0xAEBBCB, 0xE4DAC6, 14, 24), (0x94A5BA, 0xF0E6D0, 6, 15))):
        left = -220
        while left < 260:
            w, h = rng.uniform(16, 27), rng.uniform(low, high)
            if not (-8 - row * 3 < left + w and left < 36 + row * 3) or row == 0:
                y = far + 28 - row * 8
                ridge(p, [(left, -8), (left + w, -8), (left + w, h), (left, h)], y, wall)
                ridge(p, [(left - 0.5, h), (left + w + 0.5, h), (left + w - 2, h + 6), (left + 2, h + 6)], y - 0.5, shade(color, rng.uniform(0.94, 1.05)))
                for k in range(3):
                    cx = left + w * (0.2 + 0.3 * k)
                    ridge(p, [(cx, h + 5), (cx + 1.8, h + 5), (cx + 1.8, h + 9), (cx, h + 9)], y - 1, 0xC98A6E)
            left += w
    # La tour, d'un seul brun, ajourée par des croisillons clairs.
    iron, light = 0xA9805F, 0xC9A685
    outer = tower_outline()
    inner = [(19, 0), (15.5, 8), (11, 15), (5, 19.5), (0, 21)]
    legs = [(x + a, z) for a, z in outer] + [(x - a, z) for a, z in outer[::-1]]
    ridge(p, legs + [(x - a, z) for a, z in inner] + [(x + a, z) for a, z in inner[::-1]], far + 2, iron)
    for z, half, h in ((34, 19.5, 4), (62, 12.4, 3.4), (146, 3.6, 3)):  # les trois étages
        ridge(p, [(x - half, z), (x + half, z), (x + half, z + h), (x - half, z + h)], far + 1, shade(iron, 0.86))
    ridge(p, [(x - 1, 158), (x + 1, 158), (x + 0.4, 178), (x - 0.4, 178)], far + 1.5, iron)
    width_at = lambda z: next(a0 + (a1 - a0) * (z - z0) / (z1 - z0) for (a0, z0), (a1, z1) in zip(outer, outer[1:]) if z <= z1)
    steps = [38.5, 46, 54, 61.5, 66, 76, 87, 99, 112, 126, 141]
    for low, high in zip(steps, steps[1:]):
        if (low, high) == (61.5, 66):
            continue
        a, b = width_at(low) * 0.74, width_at(high) * 0.74
        t = 0.055 * (high - low) + 0.25
        for s in (-1, 1):  # une croix par étage
            ridge(p, [(x - s * a, low), (x - s * (a - t * 2), low), (x + s * b, high), (x + s * (b - t * 2), high)], far + 1.2, light)
    for s in (-1, 1):
        for low, high in ((3, 12), (12, 22), (22, 33)):
            mid = lambda z, k: x + s * (width_at(z) * (1 - k) + max(0, width_at(z) - 11.5) * k)
            ridge(p, [(mid(low, 0.12), low), (mid(low, 0.12) - s * 1.4, low), (mid(high, 0.88), high), (mid(high, 0.88) + s * 1.4, high)], far + 1.2, light)
    for cx, cz, size in ((-70, 98, 12), (74, 128, 11), (120, 86, 14), (-20, 160, 9), (190, 130, 14), (-150, 128, 13)):
        for k in range(4):
            dx, r = (k - 1.5) * size * 1.05, size * (1 - 0.22 * abs(k - 1.5)) * rng.uniform(0.85, 1.1)
            p.ball(r, (cx + dx, far + 20, cz + rng.uniform(-1, 2)), WHITE, scale=(1.3, 0.5, 0.52))
    # Le soir, elle s'allume : ce nœud n'est montré que vitrines allumées, voir Scenery.ts.
    beacon = Part("beacon")
    for k in range(120):
        z = rng.uniform(2, 156) if k % 3 else rng.uniform(2, 60)
        half = width_at(z)
        gap = 0 if z > 22 else max(0, half - 11)
        dx = rng.uniform(gap, half * 0.94) * rng.choice((-1, 1))
        s = rng.uniform(0.35, 0.8)
        beacon.poly([(x + dx - s, far - 1, z), (x + dx, far - 1, z - s), (x + dx + s, far - 1, z), (x + dx, far - 1, z + s)], rng.choice((0xFFE9A8, 0xFFD36B, 0xFFFFFF)))
    beam = [(x, 159), (x - 210, 208), (x - 210, 176)]
    ridge(beacon, beam, far + 6, 0x39405F)
    return [[p, beacon]]


MODELS = {
    "paris/ground": lambda: [ground(False), ground(True)],
    "paris/tree": lambda: [
        tree(8, (0x7DB36A, 0x93C47A, 0x6AA25C), 2.9),
        tree(9, (0x6AA25C, 0x7DB36A, 0xA3CC85), 2.75),
    ],
    "paris/street-lamp": street_lamp,
    "paris/morris": morris,
    "paris/kiosk": kiosk,
    "paris/fountain": fountain,
    "paris/bench": bench,
    "paris/terrace": terrace_corner,
    "paris/bus": lambda: bus(0x2E9C84, "72"),
    "paris/round-car": lambda: [[round_car(0xD9534A)], [round_car(0x7FB2C9)], [round_car(0xE8D9B0)]],
    "paris/car": lambda: [[car(0x3E5C76, False)], [car(0xC9CED4, False)]],
    "paris/backdrop": backdrop,
    **{
        f"paris/facade-{name}": (lambda spec=spec: haussmann(**spec))
        for name, spec in FACADES.items()
    },
}
