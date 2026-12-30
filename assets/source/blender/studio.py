"""Le passage secret de Mumbai : une piste de danse en pleine rue, et le plateau de tournage où elle mène.

Le nœud `crowd` d'un monde n'est pas figé avec le reste du décor : le jeu le fait sauter en rythme (voir
Scenery.ts). Ici, ce sont les danseurs.
"""

import math
import random

from mumbai import GARLAND, MARIGOLD, arch, garland, opening
from obstacles import face
from palette import *
from street import CHUNK, ridge, strip, write
from tokyo import circle
from toykit import Part, shade

PINK_SET, GOLD_SET, NIGHT_SET = 0xD9368A, 0xE9B33A, 0x4B1F5E
TILES = (0xE83E8C, 0xF2C024, 0x1FA39A, 0x7B4FB0, 0xF2662E, 0x3BB3E0)

FLOOR_LENGTH = 9.45  # 27 unités de jeu, voir `length` dans obstacles.json


def footprints(p, x, y, z=0.03, color=WHITE):
    """Deux pieds peints : la marche à suivre."""
    for side in (-1, 1):
        cx, cy = x + side * 0.12, y + 0.12 * side
        p.poly([(cx + 0.075 * a, cy + 0.13 * b, z) for a, b in circle(8)], color)
        p.poly([(cx + 0.055 * a, cy - 0.2 + 0.06 * b, z) for a, b in circle(6)], color)


def dance_floor():
    """Des dalles qui s'allument, au milieu du trottoir. Il y a des pas dessinés dessus."""
    p = Part("body")
    rows = 9
    d = FLOOR_LENGTH / rows
    p.poly([(-1.5, 0, 0.012), (1.5, 0, 0.012), (1.5, FLOOR_LENGTH, 0.012), (-1.5, FLOOR_LENGTH, 0.012)], INK)
    for j in range(rows):
        for i in range(3):
            color = TILES[(i * 2 + j * 5) % 6]
            x = -1 + i
            x0, x1, y0, y1 = x - 0.46, x + 0.46, j * d + 0.05, (j + 1) * d - 0.05
            p.poly([(x0, y0, 0.02), (x1, y0, 0.02), (x1, y1, 0.02), (x0, y1, 0.02)], color)
            q = 0.14
            p.poly([(x0 + q, y0 + q, 0.024), (x1 - q, y0 + q, 0.024), (x1 - q, y1 - q, 0.024), (x0 + q, y1 - q, 0.024)], shade(color, 1.22))
    for x, j in ((0, 0), (1, 2), (0, 4), (-1, 6), (0, 8)):  # la chorégraphie
        footprints(p, x, (j + 0.5) * d)
    for side in (-1, 1):  # les ampoules du bord
        for k in range(14):
            p.ball(0.06, (side * 1.56, 0.3 + k * 0.68, 0.05), WARM)
    return [[p]]


def film_reel():
    """Une bobine de film : trois heures dix, dont sept chansons."""
    p, z = Part("body"), 1.04
    p.cyl(0.28, 0.09, (0, 0.045, z), 0x5B6B80, rot=(90, 0, 0), sides=16)
    p.cyl(0.24, 0.11, (0, 0.055, z), 0x7F91A8, rot=(90, 0, 0), sides=16)
    for a, b in circle(5, 0.145):
        p.cyl(0.062, 0.125, (a, 0.062, z + b), INK, rot=(90, 0, 0), sides=10)
    p.cyl(0.045, 0.13, (0, 0.065, z), GOLD, rot=(90, 0, 0), sides=8)
    for k in range(4):  # le bout de pellicule
        x, up = 0.2 + 0.085 * k, z - 0.27 + 0.012 * k * k
        p.box(0.09, 0.03, 0.11, (x, 0, up), INK, rot=(0, -8 * k, 0))
        p.box(0.05, 0.035, 0.06, (x, 0, up + 0.025), CREAM, rot=(0, -8 * k, 0))
    return p


def star_glasses():
    """Des lunettes de star. En forme d'étoiles, pour qu'on ait compris."""
    p, z, pink = Part("body"), 1.05, 0xE83E8C
    star = lambda r: [(math.sin(k * math.pi / 5) * (r if k % 2 == 0 else r * 0.56), math.cos(k * math.pi / 5) * (r if k % 2 == 0 else r * 0.56)) for k in range(10)]
    for side in (-1, 1):
        p.prism(star(0.2), 0.05, (side * 0.19, -0.025, z), pink)
        p.prism(star(0.135), 0.06, (side * 0.19, -0.03, z), 0x4B1F5E)
        p.prism([(-0.05, 0.05), (0.0, 0.07), (-0.02, -0.01)], 0.01, (side * 0.19, -0.035, z), 0xF9C3DA)
        p.tube([(side * 0.33, 0.0, z + 0.05), (side * 0.35, 0.3, z + 0.03)], 0.018, pink, sides=4)
    p.box(0.1, 0.04, 0.035, (0, 0, z + 0.03), pink)
    return p


def flower():
    """Un œillet d'Inde, gros comme un ballon."""
    p, z = Part("body"), 1.02
    for r, count, y, color in ((0.24, 11, 0.05, 0xF2851C), (0.18, 9, 0.0, MARIGOLD), (0.11, 7, -0.05, YELLOW)):
        for a, b in circle(count, r):
            p.ball(0.085, (a, y, z + b), color, scale=(1, 0.6, 1))
    p.ball(0.08, (0, -0.09, z), 0xE8641A)
    return p


def marigold():
    """Les accessoires du tournage."""
    return [[flower()], [film_reel()], [star_glasses()]]


def dancer(p, x, y, skirt, top, skin, turn, pose):
    """Une danseuse en jupe longue, un bras au ciel."""
    d = Part("dancer")
    d.lathe([(0.42, 0.06), (0.34, 0.32), (0.16, 0.82), (0.17, 1.0)], (0, 0, 0), [GOLD_SET, skirt, skirt], sides=9)
    d.lathe([(0.17, 0.98), (0.21, 1.2), (0.08, 1.34)], (0, 0, 0), top, sides=8)
    d.ball(0.2, (0, 0, 1.53), skin)
    d.ball(0.215, (0, 0.06, 1.58), 0x2A2027, scale=(1, 0.95, 0.95))
    d.ball(0.1, (0, 0.2, 1.52), 0x2A2027)
    for side in (-1, 1):
        d.box(0.035, 0.02, 0.055, (side * 0.07, -0.19, 1.52), INK)
        up = pose * side > 0
        elbow = (side * 0.38, -0.06, 1.42) if up else (side * 0.42, -0.04, 1.08)
        hand = (side * 0.24, -0.1, 1.86) if up else (side * 0.6, -0.16, 1.28)
        d.tube([(side * 0.18, 0, 1.24), elbow, hand], 0.045, skin, sides=5)
        d.ball(0.05, elbow, GOLD_SET)
        d.ball(0.055, hand, skin)
    d.prism([(-0.16, 0), (0.12, 0.4), (0.2, 0.38), (-0.04, 0)], 0.03, (0, -0.2, 0.92), GOLD_SET)
    p.join(d.moved((x, y, 0.1), turn))


def spotlight(p, x, y, height, turn, color):
    """Un gros projecteur de cinéma sur son pied."""
    s = Part("spot")
    for a, b in circle(3, 0.5, 0.5):
        s.tube([(a, b, 0), (0, 0, 0.9)], 0.04, INK, sides=4)
    s.cyl(0.05, height - 0.6, (0, 0, 0.6), INK, sides=6)
    s.cyl(0.3, 0.6, (0, 0.3, height), 0x3A3F4C, sides=10, rot=(78, 0, 0))
    s.cyl(0.33, 0.1, (0, -0.22, height + 0.1), 0x59606F, sides=10, rot=(78, 0, 0))
    s.cyl(0.27, 0.03, (0, -0.32, height + 0.12), color, sides=10, rot=(78, 0, 0))
    p.join(s.moved((x, y, -0.05), turn))


def pavilion(p, x, y, turn, wall, trim):
    """Un palais de carton-pâte : deux arches, des coupoles, et rien derrière."""
    s = Part("set")
    s.box(5.2, 0.24, 3.9, (0, 0.12, 0), wall)
    for k in (-1, 0, 1):
        opening(s, k * 1.65, 0, 1.15, 2.7, NIGHT_SET, trim, y=0.0, rim=0.12)
        s.front(k * 1.65, 0.1, 0.7, 1.5, WARM, y=-0.14)
        s.lathe([(0.56, 0), (0.6, 0.18), (0.5, 0.5), (0.24, 0.8), (0.0, 1.08)], (k * 1.65, 0.2, 3.98), trim, sides=8)
        s.ball(0.09, (k * 1.65, 0.2, 5.1), WARM)
    s.box(5.4, 0.36, 0.16, (0, 0.1, 3.82), trim)
    for k in range(12):
        s.ball(0.06, (-2.5 + k * 0.455, -0.12, 3.9), WARM)
    p.join(s.moved((x, y, -0.05), turn))


def studio(variant):
    """Un tronçon de plateau : le tapis, les danseurs en rang, les projecteurs et les décors."""
    rng = random.Random(71 + variant)
    walk, line, detail, crowd = Part("sidewalk"), Part("line"), Part("detail"), Part("crowd")
    for i in range(10):
        for x0, x1 in ((-1.46, -0.52), (-0.48, 0.48), (0.52, 1.46)):
            strip(walk, x0, x1, i * 2.1 + 0.03, (i + 1) * 2.1, shade(0xFFFFFF, 1.0 if i % 2 else 0.9))
    for x in (-1.5, -0.5, 0.5, 1.5):
        strip(line, x - 0.035, x + 0.035, 0, CHUNK, 0xFFFFFF)
    for side in (-1, 1):
        a, b = sorted((side * 1.58, side * 15))
        strip(detail, a, b, 0, CHUNK, 0x7A2C6E, -0.05)
        for k in range(5):  # des losanges sur le sol du plateau
            for j in range(4):
                cx, cy = side * (2.8 + j * 2.6), 2.1 + k * 4.2
                detail.poly([(cx - 1.2, cy, -0.04), (cx, cy - 1.8, -0.04), (cx + 1.2, cy, -0.04), (cx, cy + 1.8, -0.04)], (0x8F3A80, 0xA2478F)[(j + k) % 2])
        for k in range(20):
            detail.ball(0.07, (side * 1.62, 0.5 + k * 1.05, 0.04), WARM)
        for row, x in enumerate((2.5, 3.9)):  # les danseurs, par rangées, tous dans le même mouvement
            for k in range(5):
                look = (k + row + variant) % 4
                skirt = (0xE83E8C, 0x1FA39A, 0xF2662E, 0x7B4FB0)[look]
                top = (0x1FA39A, 0xF2C024, 0xE83E8C, 0xF2C024)[look]
                skin = (SKIN_TAN, SKIN_DARK, 0xC08457)[(k + row) % 3]
                dancer(crowd, side * x, 1.6 + k * 4.2 + row * 2.1, skirt, top, skin, side * -38, 1 if (k + row) % 2 else -1)
        pavilion(detail, side * 7.6, (6 if side < 0 else 14) + variant * 2, side * -64, (PINK_SET, 0x2F8FA8)[(variant + (side > 0)) % 2], GOLD_SET)
        for k in range(2):
            spotlight(detail, side * 5.5, 3.2 + k * 10.5 + (side > 0) * 4, 3.1, side * -52, WARM)
    if variant:  # la caméra sur sa grue, et le clap
        detail.box(1.5, 1.5, 0.3, (-6.6, 17.5, -0.05), INK)
        detail.tube([(-6.6, 17.5, 0.3), (-6.0, 17.2, 2.6), (-3.9, 16.4, 4.6)], 0.09, YELLOW, sides=6)
        detail.box(0.9, 0.6, 0.6, (-3.7, 16.2, 4.5), 0x3A3F4C, bevel=0.06)
        detail.cyl(0.2, 0.4, (-3.25, 16.1, 4.8), INK, sides=9, rot=(0, 90, 0))
        for dx in (-0.25, 0.25):
            detail.cyl(0.3, 0.12, (-3.7 + dx, 16.26, 5.36), INK, sides=12, rot=(90, 0, 0))
    else:
        detail.box(2.4, 0.16, 1.6, (6.2, 5.0, 1.4), INK)
        detail.box(2.5, 0.2, 0.34, (6.2, 4.98, 3.2), WHITE, rot=(0, -13, 0))
        for k in range(4):
            detail.box(0.3, 0.22, 0.34, (5.3 + k * 0.58, 4.97, 3.02 + 0.13 * k), INK, rot=(0, -13, 0))
        for k, text in enumerate(("DIL 5G", "TAKE 47")):
            write(detail, text, 6.2, 2.36 - k * 0.6, 0.4, WHITE, y=4.9)
        for dx in (-0.9, 0.9):
            detail.cyl(0.05, 1.5, (6.2 + dx, 5.06, -0.05), WOOD, sides=5)
    return [walk, line, detail, crowd]


def studio_horizon():
    """La toile peinte du fond, sur son châssis : la Suisse, vue depuis un studio. Il manque un coin."""
    p, far = Part("backdrop"), 300
    rng = random.Random(5)
    x, w, h = 6, 124, 128
    for k in range(9):  # le châssis de bois, qu'on voit dépasser
        cx = x - w + 2 + k * (2 * w - 4) / 8
        ridge(p, [(cx - 2, -8), (cx + 2, -8), (cx + 2, h + 12), (cx - 2, h + 12)], far + 12, 0x9A6B42)
    ridge(p, [(x - w - 6, h + 4), (x + w + 6, h + 4), (x + w + 6, h + 9), (x - w - 6, h + 9)], far + 11, 0x9A6B42)
    ridge(p, [(x - w, -8), (x + w, -8), (x + w, h - 20), (x + w - 26, h), (x - w, h)], far + 10, 0x9AD6F2)
    ridge(p, [(x + w, h - 20), (x + w - 26, h), (x + w - 30, h - 24)], far + 9, 0xF1E9D8)  # le coin décollé
    for cx, cz, half, color in ((x - 84, 74, 52, 0x8FA9CF), (x + 82, 66, 48, 0x8FA9CF), (x - 34, 88, 50, 0xA3BADB), (x + 36, 102, 54, 0xA3BADB)):
        peak = [(cx - half, 16), (cx + half, 16), (cx + half * 0.3, cz * 0.78), (cx + 4, cz), (cx - half * 0.25, cz * 0.8)]
        clip = [(max(x - w, min(x + w, a)), b) for a, b in peak]
        ridge(p, clip, far + 8 - (color == 0xA3BADB), color)
        snow = [(cx + 4, cz), (cx + half * 0.3, cz * 0.78), (cx + half * 0.16, cz * 0.7), (cx + half * 0.05, cz * 0.78), (cx - half * 0.1, cz * 0.68), (cx - half * 0.25, cz * 0.8)]
        ridge(p, [(max(x - w, min(x + w, a)), b) for a, b in snow], far + 7 - (color == 0xA3BADB), WHITE)
    ridge(p, [(x - w, -8), (x + w, -8), (x + w, 26), (x + 40, 20), (x - 20, 27), (x - 70, 21), (x - w, 30)], far + 5, 0x6FBF6A)
    ridge(p, [(x - 62, -8), (x + 78, -8), (x + 66, 12), (x + 6, 15), (x - 50, 11)], far + 4, 0x4F9FD0)
    jet = [(x + 22, 11), (x + 25, 11), (x + 28, 58), (x + 38, 70), (x + 44, 58), (x + 41, 74), (x + 30, 82), (x + 22, 66)]
    ridge(p, jet, far + 3, WHITE)  # un jet d'eau, qui rappelle quelqu'un
    for cx, cz, k in ((x - 86, 24, 1.0), (x + 98, 22, 0.8)):  # des chalets
        ridge(p, [(cx - 14 * k, cz), (cx + 14 * k, cz), (cx + 14 * k, cz + 14 * k), (cx - 14 * k, cz + 14 * k)], far + 3, 0xA5673F)
        ridge(p, [(cx - 19 * k, cz + 12 * k), (cx + 19 * k, cz + 12 * k), (cx, cz + 27 * k)], far + 2.6, 0x7A3E2A)
        for j in (-1, 1):
            ridge(p, [(cx + j * 7 * k - 3 * k, cz + 4 * k), (cx + j * 7 * k + 3 * k, cz + 4 * k), (cx + j * 7 * k + 3 * k, cz + 10 * k), (cx + j * 7 * k - 3 * k, cz + 10 * k)], far + 2.2, WARM)
    for cx, cz in ((x - 48, 21), (x + 70, 19)):  # et des vaches, évidemment
        ridge(p, [(cx - 6, cz), (cx + 6, cz), (cx + 6, cz + 6), (cx - 6, cz + 6)], far + 2, WHITE)
        ridge(p, [(cx - 3, cz + 2), (cx + 1, cz + 1.4), (cx + 2, cz + 5), (cx - 2, cz + 5.6)], far + 1.8, INK)
        ridge(p, [(cx + 5, cz + 4), (cx + 10, cz + 4), (cx + 10, cz + 8.4), (cx + 5, cz + 8.4)], far + 1.9, WHITE)
        for dx in (-5, -2.6, 2, 4.4):
            ridge(p, [(cx + dx, cz - 4), (cx + dx + 1.4, cz - 4), (cx + dx + 1.4, cz + 1), (cx + dx, cz + 1)], far + 2, WHITE)
    for k in range(8):  # le noir du studio, et ses projecteurs
        cx = -210 + k * 60
        ridge(p, [(cx - 5, 164), (cx + 5, 164), (cx + 7, 152), (cx - 7, 152)], far + 1, 0x59606F)
        ridge(p, [(cx - 6.4, 152), (cx + 6.4, 152), (cx + 6, 149), (cx - 6, 149)], far + 0.8, WARM)
    ridge(p, [(-230, 164), (240, 164), (240, 167), (-230, 167)], far + 1, 0x3A3F4C)
    beacon = Part("beacon")
    for k in range(8):
        cx = -210 + k * 60
        ridge(beacon, [(cx - 6, 150), (cx + 6, 150), (cx + 26 + rng.uniform(-10, 10), 20), (cx - 20, 20)], far - 2, 0x2A2018)
    return [[p, beacon]]


MODELS = {
    "passages/dance-floor": dance_floor,
    "passages/marigold": marigold,
    "worlds/studio": lambda: [studio(0), studio(1)],
    "worlds/studio-horizon": studio_horizon,
}
