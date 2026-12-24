"""Les obstacles de Mumbai, et la fête des couleurs de son grand final. Mêmes conventions que obstacles.py."""

import math
import random

from mumbai import GARLAND, MARIGOLD, garland, tiffin_stack
from obstacles import face, person
from palette import *
from street import ring, write
from tokyo import circle
from toykit import Part, ground_faces, shade

HAIR = 0x2A2027
SKINS = (SKIN_TAN, SKIN_DARK, 0xC08457)


def together(part, parts):
    """Réunit un personnage immobile en une seule pièce."""
    for piece in parts:
        part.join(piece)
    return part


# ---------------------------------------------------------------------------- la rue


def dabbawala():
    """Il livre deux cents déjeuners à l'heure, sans une erreur. Laisse-le passer."""

    def carrier(skin, scarf):
        up = ((-0.3, -0.06, 1.72), (0.3, -0.06, 1.72))
        parts = person(WHITE, WHITE, HAIR, skin=skin, shoes=0x7A4A32, arms=up)
        body = parts[0]
        body.box(0.38, 0.36, 0.09, (0, 0.03, 1.66), WHITE, bevel=0.03, top=(0.7, 0.86))  # le calot
        body.box(0.07, 0.03, 0.46, (0.1, -0.19, 0.68), scarf, rot=(-5, 0, 0))
        tray = Part("tray")
        tray.box(0.94, 0.66, 0.06, (0, 0.04, 1.78), WOOD)
        for side in (-1, 1):
            tray.box(0.94, 0.04, 0.1, (0, 0.04 + side * 0.31, 1.84), shade(WOOD, 0.85))
        for k in range(8):
            x, y = -0.33 + (k % 4) * 0.22, -0.1 + (k // 4) * 0.28
            tray.cyl(0.095, 0.26, (x, y, 1.84), (0xC9D3DC, 0xB7C3CE)[k % 2], sides=9)
            tray.cyl(0.1, 0.03, (x, y, 1.96), 0xE9EEF2, sides=9)
            tray.cyl(0.08, 0.05, (x, y, 2.1), (RED, YELLOW, TEAL, 0xE83E8C)[k % 4], sides=9)
        return [*parts, tray]

    return [carrier(SKIN_TAN, RED), carrier(SKIN_DARK, MARIGOLD)]


def chai_stall():
    """Le thé du trottoir, versé d'un mètre de haut sans en perdre une goutte."""
    p = Part("body")
    p.box(1.66, 0.66, 0.1, (0, 0.36, 0.76), 0x3FA6A0)
    p.box(1.6, 0.6, 0.5, (0, 0.36, 0.26), 0xF2C024)
    write(p, "CHAI", -0.2, 0.36, 0.28, 0xB5322A, y=0.05)
    write(p, "10", 0.56, 0.36, 0.28, 0x1F6B66, y=0.05)
    for side in (-1, 1):
        for y in (0.14, 0.6):
            p.cyl(0.15, 0.06, (side * 0.68 - 0.03, y, 0.15), INK, sides=10, rot=(0, 90, 0))
        p.cyl(0.03, 1.5, (side * 0.78, 0.62, 0.8), 0x7A4A32, sides=5)
        p.cyl(0.03, 1.3, (side * 0.78, 0.1, 0.8), 0x7A4A32, sides=5)
    awn = Part("awning")
    for k in range(6):
        x = -0.75 + k * 0.3
        color = (0xE2483D, WHITE)[k % 2]
        awn.poly([(x - 0.15, -0.02, 2.04), (x + 0.15, -0.02, 2.04), (x + 0.15, 0.74, 2.34), (x - 0.15, 0.74, 2.34)], color)
        awn.poly([(x - 0.15, 0.74, 2.33), (x + 0.15, 0.74, 2.33), (x + 0.15, -0.02, 2.03), (x - 0.15, -0.02, 2.03)], shade(color, 0.8))
        awn.prism([(-0.15, 0), (0.15, 0), (0.15, -0.09), (0, -0.17), (-0.15, -0.09)], 0.02, (x, -0.03, 2.04), color)
    p.cyl(0.17, 0.12, (0.42, 0.36, 0.86), INK, sides=9)  # le réchaud et sa bouilloire
    p.lathe([(0.17, 0), (0.24, 0.1), (0.2, 0.26), (0.08, 0.32)], (0.42, 0.36, 0.98), 0xC9D3DC, sides=11)
    p.ball(0.045, (0.42, 0.36, 1.34), INK)
    p.tube([(0.22, 0.34, 1.12), (0.06, 0.3, 1.3)], 0.035, 0xB7C3CE, sides=6)
    ring(p, (0.42, 0.36, 1.3), 0.17, 0.016, INK, (90, 0, 0), 10)
    for k in range(6):  # les verres
        p.cyl(0.045, 0.11, (-0.66 + (k % 3) * 0.14, 0.14 + 0.16 * (k // 3), 0.86), 0xC47A3A, r2=0.055, sides=7)
    for k, color in enumerate((0xE7B062, 0xC98A4E)):
        p.cyl(0.1, 0.24, (0.68 - 0.02 * k, 0.12 + 0.24 * k, 0.86), color, sides=9)
        p.cyl(0.08, 0.05, (0.68 - 0.02 * k, 0.12 + 0.24 * k, 1.1), RED, sides=9)
    seller = Part("seller")
    high, low = (-0.6, 0.66, 1.84), (-0.46, 0.62, 1.12)
    together(seller, person(0x6E8FC2, 0x4A4038, HAIR, skin=SKIN_TAN, at=(-0.24, 0.92), arms=(high, low)))
    seller.cyl(0.05, 0.1, (high[0] + 0.02, 0.56, 1.84), 0xC9D3DC, sides=7, rot=(0, 110, 0))
    seller.cyl(0.05, 0.1, (low[0], 0.54, 1.08), 0xC9D3DC, sides=7)
    stream = [(-0.54, 0.56, 1.84), (-0.49, 0.54, 1.7), (-0.465, 0.54, 1.45), (-0.46, 0.54, 1.16)]
    seller.tube(stream, 0.02, 0xB5713A, sides=5)
    puffs = []
    for k, (dx, dz, r) in enumerate(((0.02, 0.2, 0.1), (0.1, 0.45, 0.13), (0.0, 0.75, 0.1))):
        at = (0.42 + dx, 0.36, 1.28 + dz)
        puff = Part(f"puff-{k + 1}", pivot=at)
        puffs.append(puff.ball(r, at, WHITE))
    return [[p.cull(ground_faces), awn, seller, *puffs]]


def cricketer():
    """Le match du trottoir. Le guichet est une caisse, la règle change à chaque lancer."""

    def batter(shirt, skin):
        hands = ((-0.02, -0.26, 0.86), (0.1, -0.26, 0.92))
        parts = person(shirt, 0xF1E9D8, HAIR, skin=skin, shoes=WHITE, arms=hands)
        body = parts[0]
        body.ball(0.246, (0, 0.03, 1.55), shade(shirt, 0.75), scale=(1.02, 1, 0.8), sub=2)
        body.box(0.3, 0.2, 0.035, (0, -0.22, 1.56), shade(shirt, 0.75), bevel=0.01, rot=(8, 0, 0))
        write(body, "10", 0, 0.82, 0.2, WHITE, y=-0.21)
        bat = Part("bat")
        bat.tube([(0.1, -0.27, 1.02), (-0.05, -0.28, 0.8)], 0.026, INK, sides=6)
        bat.box(0.15, 0.05, 0.62, (-0.32, -0.29, 0.24), 0xE3B676, bevel=0.015, rot=(0, 32, 0))
        return [*parts, bat]

    return [batter(0x3B78C4, SKIN_TAN), batter(0x2FA6A0, SKIN_DARK)]


def wicket():
    """Trois bâtons dans une caisse de sodas. C'est officiel."""
    crate, sticks, y = Part("body"), Part("sticks"), 0.16
    crate.box(0.62, 0.3, 0.2, (0, y, 0), 0xE2483D, bevel=0.015)
    for k in range(4):
        crate.front(-0.21 + k * 0.14, 0.05, 0.09, 0.1, shade(0xE2483D, 0.7), y=y - 0.153)
    for x in (-0.17, 0, 0.17):
        sticks.cyl(0.022, 0.36, (x, y, 0.18), 0xE3B676, sides=6)
    sticks.box(0.42, 0.04, 0.025, (0, y, 0.53), 0xE3B676)
    sticks.ball(0.045, (0.24, y - 0.14, 0.045), 0xC5221F)
    return [[crate.cull(ground_faces), sticks]]


def flood():
    """La flaque de la mousson. Elle a un nom, sur certaines cartes."""
    p, toys = Part("body"), Part("toys")
    shore = [(-1.5, 0.1), (-0.9, -0.02), (0.1, 0.06), (0.9, -0.01), (1.52, 0.12), (1.6, 0.7), (1.45, 1.3), (0.8, 1.46), (-0.2, 1.38), (-1.0, 1.5), (-1.58, 1.24), (-1.62, 0.6)]
    p.poly([(x, y, 0.012) for x, y in shore], 0x7FA9B5)
    p.poly([(x * 0.9, 0.72 + (y - 0.72) * 0.86, 0.018) for x, y in shore], 0x5E94AB)
    for x, y, r in ((-0.8, 0.5, 0.26), (0.75, 1.0, 0.3), (0.3, 0.4, 0.2)):  # les gouttes font des ronds
        ringed = [(x + r * a, y + r * 0.7 * b) for a, b in circle(12)]
        inner = [(x + r * 0.78 * a, y + r * 0.55 * b) for a, b in circle(12)]
        for k in range(12):
            j = (k + 1) % 12
            p.poly([(*ringed[k], 0.024), (*ringed[j], 0.024), (*inner[j], 0.024), (*inner[k], 0.024)], 0xBFE0E8)
    toys.ball(0.16, (-0.35, 0.62, 0.12), YELLOW, scale=(1, 1.25, 0.75), sub=2)  # un canard
    toys.ball(0.1, (-0.35, 0.5, 0.28), YELLOW, sub=2)
    toys.box(0.09, 0.09, 0.03, (-0.35, 0.39, 0.26), ORANGE)
    for side in (-1, 1):
        toys.box(0.025, 0.02, 0.03, (-0.35 + side * 0.045, 0.405, 0.3), INK)
    for x, y, turn in ((0.62, 0.62, 25), (0.95, 0.78, -10)):  # une paire de tongs, sans personne
        shoe = Part("shoe")
        shoe.box(0.13, 0.32, 0.035, (0, 0, 0.03), 0xE83E8C, bevel=0.012)
        shoe.tube([(-0.05, 0.02, 0.06), (0, -0.08, 0.1), (0.05, 0.02, 0.06)], 0.012, INK, sides=4)
        toys.join(shoe.moved((x, y, 0), turn))
    return [[p, toys]]


def garland_seller():
    """Des colliers d'œillets au kilomètre. Le stand prend un peu de place."""
    p, flowers = Part("body"), Part("flowers")
    p.box(1.7, 0.56, 0.42, (0, 0.34, 0), 0x7B4FB0, bevel=0.02)
    for k, (color, top) in enumerate(((0xE83E8C, 0.95), (MARIGOLD, 1), (WHITE, 0.9), (YELLOW, 1))):
        x = -0.6 + k * 0.4
        p.cyl(0.19, 0.12, (x, 0.24, 0.42), 0xC79A5C, r2=0.2, sides=9)
        for j in range(7):
            a = j * 0.9
            r = 0.1 if j else 0
            flowers.ball(0.075, (x + r * math.cos(a), 0.24 + r * math.sin(a), 0.57 + (0.08 if j == 0 else 0)), shade(color, 0.92 + 0.02 * j))
    for side in (-1, 1):
        p.cyl(0.03, 1.72, (side * 0.86, 0.5, 0.36), 0x7A4A32, sides=5)
    p.tube([(-0.9, 0.5, 2.06), (0.9, 0.5, 2.06)], 0.03, 0x7A4A32, sides=5)
    for k, x in enumerate((-0.74, -0.56, -0.38, 0.38, 0.56, 0.74)):  # les colliers qui pendent
        for j in range(8):
            flowers.ball(0.058, (x, 0.44, 1.96 - j * 0.105), (GARLAND[j % 4], 0xE83E8C, WHITE)[k % 3 if j % 2 else 0])
    seller = Part("seller")
    together(seller, person(0x1FA39A, 0x1FA39A, HAIR, skin=SKIN_TAN, at=(0, 0.86), skirt=True, arms=((-0.3, 0.56, 0.86), (0.28, 0.56, 0.86))))
    seller.prism([(-0.24, 0), (0.02, 0.62), (0.16, 0.62), (-0.04, 0)], 0.04, (0, 0.64, 0.62), 0xF2C024)
    seller.ball(0.11, (0, 1.06, 1.5), HAIR, sub=2)
    garland(seller, (-0.13, 0.7, 1.26), (0.13, 0.7, 1.26), 0.2, 7, 0.045)
    return [[p.cull(ground_faces), flowers, seller]]


def umbrella_man():
    """Le grand parapluie noir. Lui, il l'a gardé."""

    def walker(shirt, canopy):
        parts = person(shirt, 0x4A4F5E, HAIR, skin=SKIN_TAN, arms=((-0.17, -0.2, 1.16), (0.13, -0.27, 1.1)))
        body = parts[0]
        body.box(0.13, 0.025, 0.22, (0.1, -0.33, 1.06), INK, bevel=0.008, rot=(-20, 0, 0))
        body.box(0.1, 0.01, 0.18, (0.1, -0.314, 1.08), SKY, rot=(-20, 0, 0))
        umbrella = Part("umbrella")
        x, y = -0.1, -0.05
        umbrella.cyl(0.016, 1.0, (x * 1.6, y - 0.14, 1.0), INK, sides=5)
        rim = [(0.48 * a, 0.02 + 0.48 * b, 1.86) for a, b in circle(8, 1, 0.39)]
        mid = [(0.32 * a, 0.02 + 0.32 * b, 2.05) for a, b in circle(8, 1, 0.39)]
        top = (0, 0.02, 2.14)
        for k in range(8):
            j = (k + 1) % 8
            tint = shade(canopy, 1.0 if k % 2 else 1.25)
            umbrella.poly([rim[k], rim[j], mid[j], mid[k]], tint)
            umbrella.poly([mid[k], mid[j], top], tint)
            umbrella.poly([mid[k], mid[j], rim[j], rim[k]], shade(canopy, 0.7))
        umbrella.cyl(0.012, 0.09, (0, 0.02, 2.13), INK, sides=5)
        return [*parts, umbrella]

    return [walker(0xF1E9D8, 0x343B4C), walker(0xA7C7E7, 0xB5322A)]


def tarp():
    """La bâche au-dessus de l'étal. Il y a cent litres dedans, et ils cherchent la sortie."""
    p, sheet, water = Part("body"), Part("sheet"), Part("glass")
    blue = 0x2F7FC1
    for side in (-1, 1):
        for y in (0.06, 1.0):
            p.cyl(0.045, 2.5, (side * 1.86, y, 0), 0xB98A4C, sides=6)
        p.box(0.3, 0.3, 0.16, (side * 1.86, 0.06, 0), 0x8D979E)
    n, m = 10, 4
    # Un hamac plein d'eau : bas au milieu, tendu sur les bords.
    height = lambda u, v: 2.44 - 0.94 * math.sin(math.pi * u) ** 0.8 * (0.55 + 0.45 * math.sin(math.pi * v))
    at = lambda i, j: (-1.86 + 3.72 * i / n, 0.02 + 1.04 * j / m, height(i / n, j / m))
    for i in range(n):
        for j in range(m):
            quad = [at(i, j), at(i + 1, j), at(i + 1, j + 1), at(i, j + 1)]
            tint = shade(blue, 1.0 if (i + j) % 2 else 1.12)
            sheet.poly(quad, tint)
            sheet.poly(quad[::-1], shade(blue, 0.86))
    for i in range(n):  # l'ourlet jaune, face au joueur
        (x0, y0, z0), (x1, y1, z1) = at(i, 0), at(i + 1, 0)
        sheet.poly([(x0, y0 - 0.01, z0 - 0.07), (x1, y1 - 0.01, z1 - 0.07), (x1, y1 - 0.01, z1 + 0.02), (x0, y0 - 0.01, z0 + 0.02)], YELLOW)
    for side in (-1, 1):  # le trop-plein s'écoule des deux côtés
        for k in range(3):
            x = side * (1.6 + 0.09 * k)
            water.tube([(x, 0.0, height(0.07 + 0.02 * k, 0)), (x + side * 0.02, -0.06, 1.1), (x + side * 0.02, -0.07, 0)], 0.028, 0xCFEFF8, sides=4)
        for k in range(4):
            water.ball(0.05, (side * (1.6 + 0.08 * k), -0.12 + 0.05 * (k % 2), 0.05 + 0.05 * (k % 3)), 0xE3F6FB)
    return [[p.cull(ground_faces), sheet, water]]


# ---------------------------------------------------------------------------- Holi

POWDERS = (0xE83E8C, 0x1FA39A, 0xF2C024, 0x7B4FB0, 0xF2662E, 0x3FA66B)


def stained(body, rng, x=0.0, y=0.0):
    """Des taches de poudre sur la chemise, les joues et les cheveux."""
    for k in range(9):
        a, z = math.radians(rng.uniform(-160, -20)), rng.uniform(0.58, 1.12)
        r = 0.235 - 0.09 * max(0, z - 0.9)
        body.ball(rng.uniform(0.05, 0.085), (x + r * math.cos(a), y + r * 0.76 * math.sin(a), z), POWDERS[k % 6], scale=(1, 0.5, 1))
    for side in (-1, 1):
        body.ball(0.07, (x + side * 0.13, y - 0.19, 1.42), POWDERS[(3 + side) % 6], scale=(1, 0.4, 0.9))


def powder(at, color, k, r=0.16):
    """Un nuage de poudre qui s'élève."""
    puff = Part(f"puff-{k}", pivot=at)
    for dx, dy, dz, s in ((0, 0, 0, 1), (0.7, 0.2, 0.3, 0.72), (-0.6, -0.1, 0.4, 0.66)):
        puff.ball(r * s, (at[0] + dx * r, at[1] + dy * r, at[2] + dz * r), color)
    return puff


def color_thrower():
    """« Joyeuse Holi ! » Ton écran y est aussi."""

    def reveller(skin, hair, hands, seed, extra):
        rng = random.Random(seed)
        parts = person(WHITE, 0xF1E9D8, hair, skin=skin, shoes=0x8A5A3C, arms=hands)
        stained(parts[0], rng)
        extra(parts[0])
        tint = POWDERS[seed % 6]
        clouds = [powder((x, y, z), color, k + 1, r) for k, (x, y, z, color, r) in enumerate(((0.33, -0.28, 1.66, tint, 0.1), (0.2, -0.2, 1.96, POWDERS[(seed + 2) % 6], 0.12), (0.3, -0.12, 2.24, tint, 0.09)))]
        return [*parts, *clouds]

    def plate(body):
        body.cyl(0.17, 0.03, (-0.2, -0.33, 0.98), 0xD9A53A, sides=11)
        for k in range(3):
            body.cyl(0.055, 0.07, (-0.27 + 0.07 * k, -0.34 + 0.04 * (k % 2), 1.01), POWDERS[k * 2], r2=0.01, sides=7)

    def water_gun(body):
        body.cyl(0.05, 0.42, (0.2, -0.24, 1.18), 0x3BB3E0, sides=8, rot=(112, 0, 0))
        body.cyl(0.026, 0.14, (0.2, -0.62, 1.33), YELLOW, sides=7, rot=(112, 0, 0))
        body.box(0.05, 0.05, 0.14, (0.2, -0.26, 1.04), RED)

    def shades(body):
        for side in (-1, 1):
            body.box(0.13, 0.04, 0.09, (side * 0.085, -0.235, 1.44), INK, bevel=0.015)
        body.box(0.24, 0.05, 0.02, (0, -0.22, 1.51), INK)
        plate(body)

    return [
        reveller(SKIN_TAN, POWDERS[0], ((-0.2, -0.27, 0.96), (0.33, -0.22, 1.5)), 0, plate),
        reveller(SKIN_DARK, POWDERS[2], ((0.12, -0.3, 1.14), (0.26, -0.18, 1.12)), 1, water_gun),
        reveller(0xC08457, HAIR, ((-0.2, -0.27, 0.96), (0.33, -0.22, 1.5)), 3, shades),
    ]


def color_tubs():
    """Cinq bassines de poudre, en pyramides parfaites. Plus pour longtemps."""
    p, heaps = Part("body"), Part("heaps")
    for k in range(5):
        x, y = -1.16 + k * 0.58, 0.32 + 0.1 * (k % 2)
        p.cyl(0.24, 0.15, (x, y, 0), 0xD9A53A, r2=0.28, sides=12)
        p.cyl(0.285, 0.03, (x, y, 0.14), 0xF0C766, sides=12)
        heaps.cyl(0.25, 0.34, (x, y, 0.16), POWDERS[k], r2=0.02, sides=11)
        heaps.cyl(0.13, 0.17, (x, y, 0.345), shade(POWDERS[k], 1.14), r2=0.01, sides=11)
    return [[p.cull(ground_faces), heaps]]


def holi_garland():
    """Une guirlande d'œillets et de fanions, accrochée par quelqu'un de très petit."""
    p, row, y = Part("body"), Part("flowers"), 0.14
    for side in (-1, 1):
        p.cyl(0.05, 2.5, (side * 1.86, y, 0), 0xB98A4C, sides=7)
        for k in range(7):
            p.cyl(0.056, 0.12, (side * 1.86, y, 0.3 + k * 0.32), POWDERS[k % 6], sides=7)
        p.ball(0.09, (side * 1.86, y, 2.54), GOLD)
        p.box(0.34, 0.34, 0.1, (side * 1.86, y, 0), 0x8D979E)
    p.tube([(-1.86, y, 2.38), (1.86, y, 2.38)], 0.028, 0x7A4A32, sides=5)
    for k in range(4):
        x0, x1 = -1.8 + k * 0.9, -0.9 + k * 0.9
        garland(row, (x0, y - 0.05, 2.34), (x1, y - 0.05, 2.34), 0.42, 11, 0.066)
        for j in range(5):  # la pointe du feston
            row.ball(0.066, ((x0 + x1) / 2, y - 0.05, 1.88 - j * 0.095), (WHITE, 0xE83E8C, MARIGOLD, YELLOW, 0xE83E8C)[j])
    for k in range(3):
        x = -0.9 + k * 0.9
        row.prism([(-0.17, 0), (0.17, 0), (0.17, -0.42), (0, -0.56), (-0.17, -0.42)], 0.02, (x, y - 0.07, 2.32), POWDERS[k * 2])
        row.poly([(x + 0.08 * a, y - 0.075, 2.1 + 0.08 * b) for a, b in circle(8)], WHITE)
    return [[p.cull(ground_faces), row]]


def dhol_player():
    """Le tambour qu'on sent dans le ventre avant de l'entendre."""
    rng = random.Random(8)
    parts = person(WHITE, 0xF1E9D8, HAIR, skin=SKIN_TAN, at=(0, 0.44), shoes=0x8A5A3C)
    body = parts[0]
    stained(body, rng, 0, 0.44)
    for side in (-1, 1):  # des lunettes de soleil
        body.box(0.13, 0.04, 0.09, (side * 0.085, 0.2, 1.44), INK, bevel=0.015)
    body.tube([(-0.19, 0.38, 1.18), (-0.1, 0.2, 0.98), (-0.3, 0.12, 0.86)], 0.022, 0xE2483D, sides=5)
    body.tube([(0.19, 0.38, 1.18), (0.1, 0.2, 0.98), (0.3, 0.12, 0.86)], 0.022, 0xE2483D, sides=5)
    drum = Part("drum")
    drum.lathe([(0.17, -0.38), (0.23, -0.2), (0.235, 0.2), (0.17, 0.38)], (0, 0.1, 0.8), [0xB5322A, 0xD9A53A, 0xB5322A], sides=12, rot=(0, 90, 0))
    for side in (-1, 1):
        drum.cyl(0.175, 0.02, (side * 0.385 - 0.01, 0.1, 0.8), CREAM, sides=12, rot=(0, 90, 0))
        for k in range(6):
            a = math.tau * k / 6
            drum.tube([(side * 0.37, 0.1 + 0.17 * math.cos(a), 0.8 + 0.17 * math.sin(a)), (0, 0.1 + 0.24 * math.cos(a + 0.5), 0.8 + 0.24 * math.sin(a + 0.5))], 0.01, WHITE, sides=3)
    arms = []
    for side, name in ((-1, "l"), (1, "r")):
        shoulder, hand = (side * 0.215, 0.44, 1.15), (side * 0.4, 0.2, 1.06)
        arm = Part(f"arm_{name}", pivot=shoulder)
        arm.tube([shoulder, (side * 0.36, 0.4, 0.98), hand], 0.055, WHITE, sides=7)
        arm.ball(0.068, hand, SKIN_TAN)
        arm.ball(0.07, shoulder, WHITE)
        arm.tube([hand, (side * 0.44, 0.02, 0.92)], 0.016, WOOD, sides=5)
        arms.append(arm)
    legs = [part for part in parts[1:] if part.name.startswith("leg")]
    return [[body, *legs, *arms, drum]]


MODELS = {
    "obstacles/dabbawala": dabbawala,
    "obstacles/chai-stall": chai_stall,
    "obstacles/cricketer": cricketer,
    "obstacles/wicket": wicket,
    "obstacles/flood": flood,
    "obstacles/garland-seller": garland_seller,
    "obstacles/umbrella-man": umbrella_man,
    "obstacles/tarp": tarp,
    "obstacles/color-thrower": color_thrower,
    "obstacles/color-tubs": color_tubs,
    "obstacles/holi-garland": holi_garland,
    "obstacles/dhol-player": dhol_player,
}
