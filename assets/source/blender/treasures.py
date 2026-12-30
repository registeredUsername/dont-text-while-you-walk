"""Ce qu'on rapporte des mondes secrets : les gros lots, les cadeaux du bout, et les souvenirs de l'album.

Tous flottent à hauteur de poitrine, comme les bonus : leur milieu est vers z = 1,05. Les petits objets,
eux, sont avec leur monde (passages.py, lake.py, pixels.py, studio.py, stadium.py, tomb.py, cheese.py).
"""

import math

from palette import *
from pixels import cubes
from street import ring, write
from tokyo import circle
from toykit import Part, shade

Z = 1.05  # milieu d'un objet qui flotte

# ---------------------------------------------------------------------------- les cadeaux


def gift_box():
    """Un paquet cadeau. Le nœud `lid` saute quand la jauge est pleine, voir ObstacleActors.ts."""
    out = []
    for paper, ribbon in ((0xE2483D, YELLOW), (0x3B78C4, WHITE), (0x2FA6A0, 0xF39BB0)):
        box, lid = Part("box"), Part("lid", pivot=(0, 0.02, 0.46))
        box.box(0.6, 0.6, 0.46, (0, 0.3, 0), paper)
        box.box(0.13, 0.62, 0.462, (0, 0.3, 0), ribbon)
        box.box(0.62, 0.13, 0.462, (0, 0.3, 0), ribbon)
        box.box(0.52, 0.52, 0.02, (0, 0.3, 0.45), shade(paper, 0.45))
        lid.box(0.68, 0.68, 0.13, (0, 0.3, 0.46), shade(paper, 1.12))
        lid.box(0.14, 0.7, 0.135, (0, 0.3, 0.46), ribbon)
        lid.box(0.7, 0.14, 0.135, (0, 0.3, 0.46), ribbon)
        for side in (-1, 1):
            lid.ball(0.12, (side * 0.12, 0.3, 0.68), ribbon, scale=(1.2, 0.6, 0.75), rot=(0, side * -24, 0))
        lid.ball(0.06, (0, 0.27, 0.64), shade(ribbon, 0.85))
        out.append([box, lid])
    return out


def heart_shape(k):
    half = [(0, -0.3), (0.27, 0.0), (0.32, 0.13), (0.27, 0.26), (0.15, 0.3), (0.05, 0.25), (0, 0.16)]
    return [(x * k, z * k) for x, z in half + [(-x, z) for x, z in half[-2:0:-1]]]


def gift_heart():
    """Un cœur, un gros."""
    p = Part("body")
    p.prism(heart_shape(1.12), 0.2, (0, -0.1, Z), 0xF0405A, side=0xB52A40)
    p.prism(heart_shape(0.94), 0.24, (0, -0.12, Z + 0.01), 0xFF5A70, side=0xD93A52)
    p.prism([(-0.2, 0.13), (-0.13, 0.2), (-0.07, 0.17), (-0.15, 0.06)], 0.02, (0, -0.135, Z), 0xFFD3DA)
    return [[p]]


def gift_points():
    """Une pièce qui vaut cinq cents points. Elle ne s'en cache pas."""
    p, n = Part("body"), 18
    rim = [(0.36 * a, 0.36 * b) for a, b in circle(n)]
    p.prism(rim, 0.12, (0, -0.06, Z), 0xF2B632, side=0xC98A1E)
    for y, flip in ((-0.063, 1), (0.063, -1)):
        p.poly([(0.3 * a, y, Z + 0.3 * b) for a, b in circle(n)][::flip], 0xFFD24A)
    write(p, "500", 0, Z - 0.1, 0.2, 0x8A5A12, y=-0.066)
    return [[p]]


# ---------------------------------------------------------------------------- les gros lots


def lake_safe():
    """Un coffre de banque, au fond du lac. Personne n'est venu le réclamer."""
    p, z = Part("body"), 0.72
    steel = 0x4D7C8A
    p.box(0.7, 0.5, 0.64, (0, 0.05, z), steel, bevel=0.04)
    p.box(0.58, 0.04, 0.52, (0, -0.2, z + 0.06), shade(steel, 0.55))
    for row in range(3):  # les lingots
        for k in range(3 - row):
            x = 0.08 + (k - (2 - row) / 2) * 0.15
            p.box(0.14, 0.06, 0.1, (x, -0.23, z + 0.09 + row * 0.105), (0xFFC93C, WARM)[(k + row) % 2], top=(0.78, 1))
    door = Part("door")
    door.box(0.56, 0.07, 0.52, (0.28, 0, 0), shade(steel, 1.25), bevel=0.02)
    door.box(0.44, 0.02, 0.4, (0.28, -0.04, 0.06), shade(steel, 1.05))
    ring(door, (0.28, -0.08, 0.26), 0.1, 0.018, GOLD, rot=(90, 0, 0), sides=10)
    for a in (0, 60, 120):
        door.box(0.24, 0.025, 0.028, (0.28, -0.08, 0.246), GOLD, rot=(0, a, 0))
    door.cyl(0.035, 0.06, (0.28, -0.06, 0.26), 0xFFF3C9, rot=(90, 0, 0), sides=8)
    p.join(door.moved((-0.31, -0.24, z + 0.06), -62))
    for x, y, r, tint in ((0.24, -0.02, 0.07, 0xF58634), (0.13, 0.12, 0.05, 0xE8D9B0)):
        p.ball(r, (x, y, z + 0.67), tint, scale=(1.3, 1, 0.5))
    p.tube([(-0.26, 0.1, z + 0.62), (-0.3, 0.08, z + 0.76), (-0.22, 0.06, z + 0.88)], 0.03, 0x4FA66B, sides=5)
    return [[p]]


def saxophone():
    """Le saxophone du musicien du quai. Lui n'est jamais revenu."""
    p, gold = Part("body"), 0xE9B33A
    p.tube([(-0.3, 0, 1.36), (-0.2, 0, 1.42)], 0.03, INK)
    p.tube([(-0.2, 0, 1.42), (-0.08, 0, 1.46), (-0.02, 0, 1.38)], 0.028, gold)
    p.tube([(-0.02, 0, 1.38), (0.03, 0, 1.12)], 0.045, gold, sides=8)
    p.tube([(0.03, 0, 1.12), (0.07, 0, 0.84)], 0.062, gold, sides=8)
    p.tube([(0.07, 0, 0.84), (0.13, 0, 0.75), (0.23, 0, 0.75), (0.29, 0, 0.84)], 0.072, shade(gold, 0.92), sides=8)
    p.cyl(0.075, 0.3, (0.29, 0, 0.83), gold, r2=0.17, sides=10, rot=(0, 10, 0))
    p.cyl(0.15, 0.02, (0.342, 0, 1.118), 0x7A4F12, sides=10, rot=(0, 10, 0))
    for k in range(5):
        x, z = 0.015 + k * 0.012, 1.26 - k * 0.085
        p.cyl(0.034, 0.03, (x, -0.055, z), 0xFFF3C9, rot=(90, 0, 0), sides=8)
    for k in range(2):
        p.cyl(0.04, 0.03, (0.26 + 0.02 * k, -0.09, 0.9 + k * 0.1), 0xFFF3C9, rot=(90, 0, 0), sides=8)
    p.tube([(-0.05, -0.05, 1.3), (0.0, -0.075, 0.9)], 0.01, WHITE, sides=4)
    return [[p]]


def dial_phone():
    """Le téléphone à cadran. L'ancêtre de tous les autres, et le seul qui fonctionne."""
    p, z, red = Part("body"), 0.76, 0xD23F34
    p.box(0.66, 0.44, 0.1, (0, 0, z), shade(red, 0.8), bevel=0.03)
    p.box(0.62, 0.42, 0.28, (0, 0, z + 0.08), red, top=(0.62, 0.5))
    dial = Part("dial")
    dial.cyl(0.155, 0.03, (0, 0, 0), CREAM, sides=16)
    for k in range(10):
        a = math.radians(40 + 28 * k)
        dial.cyl(0.024, 0.012, (0.112 * math.cos(a), 0.112 * math.sin(a), 0.026), INK, sides=6)
    dial.cyl(0.055, 0.02, (0, 0, 0.026), red, sides=10)
    for vert in dial.bm.verts:  # le cadran, penché vers celui qui compose
        a = math.radians(62)
        y, up = vert.co.y, vert.co.z
        vert.co.y, vert.co.z = y * math.cos(a) - up * math.sin(a), y * math.sin(a) + up * math.cos(a)
    for vert in dial.bm.verts:
        vert.co.y -= 0.165
        vert.co.z += z + 0.21
    p.join(dial)
    for side in (-1, 1):
        p.box(0.07, 0.16, 0.12, (side * 0.13, 0, z + 0.33), shade(red, 0.8))
        p.cyl(0.095, 0.13, (side * 0.31, 0, z + 0.36), INK, r2=0.075, sides=10)
    p.tube([(-0.31, 0, z + 0.49), (-0.16, 0, z + 0.55), (0.16, 0, z + 0.55), (0.31, 0, z + 0.49)], 0.055, INK, sides=8)
    cord = [(0.3 + 0.03 * math.cos(k * 1.9), 0.05 + 0.03 * math.sin(k * 1.9), z + 0.34 - 0.035 * k) for k in range(9)]
    p.tube(cord, 0.013, INK, sides=4)
    return [[p]]


def pixel_star():
    """Une étoile en pixels, plus grosse que tout le reste."""
    p, k = Part("body"), 0.092
    star = ("000010000", "000111000", "000111000", "111111111", "011111110", "001111100", "011111110", "011000110")
    cubes(p, star, 0, 0, Z - 0.37, k, 0xFFC93C, 0.14)
    cubes(p, ("010", "110"), -0.092, -0.02, Z - 0.09, k, 0xFFF3C9, 0.14)
    return [[p]]


def clapperboard():
    """Le clap. Prise 42."""
    p, z = Part("body"), 0.74
    p.box(0.72, 0.05, 0.48, (0, 0, z), 0x2B2F3A)
    write(p, "PRISE", -0.06, z + 0.28, 0.12, WHITE, y=-0.03)
    write(p, "42", -0.02, z + 0.06, 0.16, YELLOW, y=-0.03)
    for bar, tilt, at in ((0, 0, z + 0.48), (1, -17, z + 0.6)):
        stick = Part("stick")
        stick.box(0.72, 0.055, 0.1, (0.36, 0, 0), WHITE)
        for k in range(5):
            x = 0.02 + k * 0.145
            stripe = [(x, 0), (x + 0.07, 0), (x + 0.12, 0.1), (x + 0.05, 0.1)]
            stick.prism(stripe, 0.062, (0, -0.031, 0), INK)
        a = math.radians(-tilt)
        for vert in stick.bm.verts:
            x, up = vert.co.x, vert.co.z
            vert.co.x, vert.co.z = x * math.cos(a) - up * math.sin(a) - 0.36, x * math.sin(a) + up * math.cos(a) + at
        p.join(stick)
    p.cyl(0.03, 0.07, (-0.33, 0.035, z + 0.55), GOLD, rot=(90, 0, 0), sides=8)
    return [[p]]


def world_cup():
    """Une coupe, une vraie, avec des anses."""
    p, gold = Part("body"), 0xF2B632
    p.lathe([(0.0, 0.7), (0.19, 0.7), (0.19, 0.78), (0.12, 0.82), (0.045, 0.88), (0.045, 0.97), (0.13, 1.02), (0.23, 1.14), (0.26, 1.36), (0.28, 1.38)], (0, 0, 0), [0x2F6E5B, 0x2F6E5B, gold, gold, gold, gold, gold, shade(gold, 1.1), 0xFFE08A], sides=12)
    p.cyl(0.25, 0.01, (0, 0, 1.352), 0x9A6A14, sides=12)
    for side in (-1, 1):
        p.tube([(side * 0.24, 0, 1.31), (side * 0.36, 0, 1.3), (side * 0.37, 0, 1.17), (side * 0.18, 0, 1.08)], 0.024, gold, sides=6)
    star = [(math.sin(k * math.pi / 5) * (0.09 if k % 2 == 0 else 0.038), math.cos(k * math.pi / 5) * (0.09 if k % 2 == 0 else 0.038)) for k in range(10)]
    p.prism(star, 0.03, (0, -0.262, 1.23), WHITE)
    write(p, "1", 0, 0.715, 0.055, WHITE, y=-0.192)
    return [[p]]


def cat_mask():
    """Le masque d'or du chat. Il a régné mille ans, et il le sait."""
    p, gold, lapis = Part("body"), 0xF2B632, 0x2B5FA6
    cloth = [(-0.2, 0.3), (0.2, 0.3), (0.38, 0.02), (0.36, -0.34), (0.2, -0.36), (-0.2, -0.36), (-0.36, -0.34), (-0.38, 0.02)]
    p.prism(cloth, 0.12, (0, 0.03, Z), gold, side=0xC98A1E)
    for side in (-1, 1):
        for k in range(4):
            stripe = [(side * 0.21, 0.16 - k * 0.13), (side * (0.31 + 0.02 * min(k, 2)), 0.1 - k * 0.13), (side * (0.33 + 0.012 * min(k, 2)), 0.045 - k * 0.13), (side * 0.21, 0.1 - k * 0.13)]
            p.prism(stripe, 0.03, (0, 0.012, Z), lapis)
    head = [(-0.2, 0.12), (-0.21, 0.36), (-0.09, 0.24), (0.09, 0.24), (0.21, 0.36), (0.2, 0.12), (0.17, -0.1), (0.07, -0.2), (-0.07, -0.2), (-0.17, -0.1)]
    p.prism(head, 0.14, (0, -0.07, Z), 0xFFD24A, side=0xC98A1E)
    for side in (-1, 1):
        ear = [(side * 0.18, 0.2), (side * 0.185, 0.3), (side * 0.12, 0.23)]
        p.prism(ear, 0.02, (0, -0.08, Z), 0xC4492E)
        eye = [(side * 0.035, 0.06), (side * 0.1, 0.105), (side * 0.165, 0.09), (side * 0.11, 0.035)]
        p.prism(eye, 0.02, (0, -0.085, Z), 0x33251C)
        p.box(0.045, 0.012, 0.045, (side * 0.098, -0.092, Z + 0.05), 0x9CE85B)
        for k in (-1, 0, 1):
            p.box(0.13, 0.012, 0.012, (side * 0.14, -0.08, Z - 0.075 + 0.025 * k), 0x8A5A12, rot=(0, side * -10 * k, 0))
    p.box(0.045, 0.03, 0.035, (0, -0.085, Z - 0.04), 0xC4492E)
    p.box(0.02, 0.02, 0.06, (0, -0.08, Z - 0.1), 0x8A5A12)
    p.box(0.08, 0.02, 0.1, (0, -0.08, Z + 0.14), lapis)
    p.box(0.05, 0.05, 0.14, (0, -0.03, Z - 0.33), lapis, top=(1.4, 1))
    return [[p]]


# ---------------------------------------------------------------------------- les souvenirs


def perch():
    """Une perche du lac, avec ses rayures et ses nageoires orange. L'autre perche est restée au fond."""
    p, back, belly = Part("body"), 0x8E9B3C, 0xF2E6B8
    p.ball(0.25, (0, 0, Z), back, scale=(1.5, 0.52, 0.86), sub=2)
    p.ball(0.235, (-0.02, -0.004, Z - 0.05), belly, scale=(1.42, 0.52, 0.68), sub=2)
    for x in (-0.13, -0.02, 0.09, 0.19):  # les rayures
        r = 0.215 * math.sqrt(max(0.0, 1 - (x / 0.375) ** 2)) + 0.006
        p.cyl(r, 0.045, (x - 0.022, 0, Z), 0x4C5A2A, rot=(0, 90, 0), sides=12, scale=(1.0, 0.62, 1))
    spikes = [(-0.12, 0.17), (-0.09, 0.37), (-0.03, 0.29), (0.01, 0.35), (0.06, 0.27), (0.1, 0.3), (0.17, 0.14)]
    p.prism(spikes, 0.03, (0, -0.015, Z), 0x5E6B34)
    tail = [(0.32, 0.03), (0.55, 0.2), (0.48, 0.0), (0.55, -0.2), (0.32, -0.04)]
    p.prism(tail, 0.035, (0, -0.017, Z), 0xF0642E)
    p.prism([(-0.08, -0.16), (0.03, -0.17), (0.08, -0.34), (-0.02, -0.3)], 0.03, (0, -0.015, Z), 0xF0642E)
    p.prism([(0.15, -0.13), (0.24, -0.09), (0.28, -0.24), (0.19, -0.25)], 0.03, (0, -0.015, Z), 0xF0642E)
    for side in (-1, 1):
        fin = [(0, 0.03), (0.14, 0.07), (0.15, -0.05), (0, -0.03)]
        p.prism(fin, 0.015, (-0.13, side * 0.125, Z - 0.05), 0xF58634, rot=(0, 0, side * 18))
        p.ball(0.042, (-0.265, side * 0.078, Z + 0.045), WHITE)
        p.ball(0.024, (-0.275, side * 0.112, Z + 0.047), INK)
    p.box(0.07, 0.1, 0.016, (-0.35, 0, Z - 0.045), 0x7A4F2A, rot=(0, 14, 0))
    return [[p]]


def rat():
    """Le rat du quai, et sa part de pizza. Il ne la lâchera pas."""
    p, fur, pink = Part("body"), 0x8A8794, 0xF2A9B4
    p.ball(0.2, (0, 0.06, Z - 0.14), fur, scale=(1.0, 0.95, 1.2), sub=2)
    p.ball(0.15, (0, -0.06, Z - 0.17), 0xC9C5CF, scale=(0.85, 0.7, 1.1), sub=2)
    p.ball(0.15, (0, -0.03, Z + 0.17), fur, scale=(1, 1.05, 0.9), sub=2)
    p.cyl(0.085, 0.16, (0, -0.11, Z + 0.14), fur, r2=0.03, rot=(96, 0, 0), sides=9)
    p.ball(0.032, (0, -0.28, Z + 0.125), pink)
    for side in (-1, 1):
        p.cyl(0.085, 0.03, (side * 0.13, 0.02, Z + 0.28), fur, rot=(90, 0, side * 14), sides=10)
        p.cyl(0.058, 0.035, (side * 0.13, 0.015, Z + 0.28), pink, rot=(90, 0, side * 14), sides=10)
        p.ball(0.03, (side * 0.068, -0.15, Z + 0.21), INK)
        p.box(0.012, 0.012, 0.012, (side * 0.06, -0.182, Z + 0.215), WHITE)
        for k in (-1, 1):
            p.tube([(side * 0.035, -0.24, Z + 0.12), (side * 0.17, -0.23, Z + 0.12 + 0.03 * k)], 0.005, WHITE, sides=3)
        p.tube([(side * 0.16, -0.02, Z - 0.04), (side * 0.15, -0.2, Z - 0.09)], 0.038, fur, sides=6)
        p.ball(0.036, (side * 0.135, -0.235, Z - 0.09), pink)
        p.ball(0.07, (side * 0.12, -0.1, Z - 0.37), pink, scale=(0.8, 1.5, 0.45))
    p.tube([(0.1, 0.2, Z - 0.3), (0.28, 0.22, Z - 0.32), (0.38, 0.14, Z - 0.2), (0.35, 0.1, Z - 0.04), (0.41, 0.08, Z + 0.06)], 0.02, pink, sides=5)
    slice_ = [(-0.21, 0.1), (0.21, 0.1), (0.0, -0.32)]
    p.prism(slice_, 0.03, (0, -0.27, Z - 0.08), 0xF7C948, side=0xD98F3E)
    p.box(0.46, 0.06, 0.07, (0, -0.255, Z + 0.0), 0xD98F3E, bevel=0.015)
    for x, z in ((-0.08, -0.03), (0.09, -0.05), (0.0, -0.17)):
        p.cyl(0.04, 0.012, (x, -0.268, Z - 0.06 + z), RED, rot=(90, 0, 0), sides=8)
    return [[p]]


def minitel():
    """Le Minitel. Il ne capte pas mieux que les autres, mais avec plus d'allure."""
    p, shell, z = Part("body"), 0xC2A581, 0.72
    p.box(0.68, 0.5, 0.56, (0, 0.12, z + 0.08), shell, bevel=0.04, top=(0.94, 0.8))
    p.box(0.52, 0.03, 0.4, (0, -0.128, z + 0.18), 0x6B5442)
    p.box(0.46, 0.03, 0.34, (0, -0.14, z + 0.21), 0x1C2B2A)
    write(p, "3615", 0, z + 0.36, 0.11, 0x9CE8D4, y=-0.158)
    for k, w in enumerate((0.3, 0.2)):
        p.front(-0.17 + w / 2, z + 0.29 - k * 0.05, w, 0.022, 0x5FB8A4, y=-0.158)
    p.front(0.08, z + 0.24, 0.03, 0.03, WHITE, y=-0.158)
    p.box(0.06, 0.02, 0.03, (0.25, -0.135, z + 0.13), 0xE2483D)
    board = Part("keys")
    board.box(0.64, 0.34, 0.05, (0, -0.17, 0), shade(shell, 1.06), bevel=0.015)
    for row in range(3):
        for k in range(8):
            tint = CREAM if (row + k) % 5 else 0x8FB8B0
            board.box(0.052, 0.062, 0.03, (-0.24 + k * 0.069, -0.27 + row * 0.095, 0.045), tint)
    for vert in board.bm.verts:
        a = math.radians(24)
        y, up = vert.co.y, vert.co.z
        vert.co.y, vert.co.z = y * math.cos(a) - up * math.sin(a) - 0.11, y * math.sin(a) + up * math.cos(a) + z + 0.1
    p.join(board)
    return [[p]]


def lucky_cat():
    """Le chat porte-bonheur. À la place de la pièce, un téléphone, et la patte qui fait défiler."""
    p, fur, z = Part("body"), WHITE, 0.72
    p.lathe([(0.0, 0.0), (0.21, 0.0), (0.24, 0.12), (0.19, 0.3), (0.13, 0.36)], (0, 0, z), fur, sides=12)
    p.ball(0.185, (0, -0.01, z + 0.48), fur, scale=(1.1, 0.95, 0.92), sub=2)
    p.cyl(0.155, 0.045, (0, 0, z + 0.315), RED, sides=12)
    p.ball(0.038, (0, -0.16, z + 0.31), GOLD)
    for side in (-1, 1):
        p.cyl(0.07, 0.13, (side * 0.125, 0, z + 0.58), fur, r2=0.006, sides=4, rot=(0, side * 14, 0))
        p.cyl(0.04, 0.085, (side * 0.127, -0.028, z + 0.588), PINK, r2=0.005, sides=4, rot=(0, side * 14, 0))
        p.tube([(side * 0.045, -0.172, z + 0.51), (side * 0.075, -0.176, z + 0.53), (side * 0.105, -0.164, z + 0.51)], 0.01, INK, sides=4)
        for k in (-1, 1):
            p.box(0.1, 0.01, 0.01, (side * 0.13, -0.158, z + 0.45 + 0.018 * k), INK, rot=(0, side * -12 * k, 0))
        p.ball(0.065, (side * 0.11, -0.17, z + 0.045), fur, scale=(1, 1.2, 0.8))
    p.box(0.03, 0.02, 0.022, (0, -0.19, z + 0.455), PINK)
    p.tube([(0.17, -0.02, z + 0.24), (0.29, -0.06, z + 0.36), (0.28, -0.08, z + 0.58)], 0.055, fur, sides=8)
    p.ball(0.072, (0.28, -0.085, z + 0.62), fur, scale=(1, 0.85, 1.05))
    for k in (-1, 0, 1):
        p.ball(0.018, (0.28 + 0.032 * k, -0.145, z + 0.655 - 0.01 * abs(k)), PINK)
    p.box(0.2, 0.04, 0.32, (-0.09, -0.235, z + 0.06), INK, bevel=0.012, rot=(-8, 0, -8))
    p.box(0.165, 0.01, 0.26, (-0.092, -0.262, z + 0.09), WARM, rot=(-8, 0, -8))
    p.box(0.07, 0.008, 0.05, (-0.092, -0.262, z + 0.21), RED, rot=(-8, 0, -8))
    p.ball(0.05, (-0.2, -0.2, z + 0.2), fur)
    return [[p]]


def cow():
    """La vache du décor : du carton, un tasseau derrière, et une cloche bien réelle."""
    p, z = Part("body"), 0.72
    card = 0xC99A5C
    hide = [(-0.3, 0.0), (-0.22, 0.0), (-0.21, 0.18), (0.13, 0.18), (0.14, 0.0), (0.22, 0.0), (0.24, 0.3), (0.31, 0.12), (0.33, 0.13), (0.27, 0.44), (-0.17, 0.45), (-0.23, 0.53), (-0.36, 0.55), (-0.48, 0.41), (-0.45, 0.33), (-0.35, 0.34), (-0.3, 0.26)]
    p.prism(hide, 0.045, (0.04, -0.02, z), 0xFBF8F1, side=card)
    patches = ([(-0.14, 0.24), (0.0, 0.22), (0.05, 0.36), (-0.06, 0.42), (-0.16, 0.38)], [(0.1, 0.27), (0.22, 0.24), (0.24, 0.4), (0.14, 0.42)], [(-0.37, 0.52), (-0.28, 0.52), (-0.27, 0.42), (-0.35, 0.42)])
    for patch in patches:
        p.prism(patch, 0.01, (0.04, -0.03, z), 0x9A5B34)
    p.prism([(-0.48, 0.41), (-0.45, 0.33), (-0.39, 0.34), (-0.41, 0.45)], 0.01, (0.04, -0.031, z), 0xF2A9B4)
    p.box(0.024, 0.012, 0.032, (-0.29, -0.034, z + 0.45), WHITE)
    p.box(0.014, 0.014, 0.022, (-0.292, -0.036, z + 0.45), INK)
    p.prism([(-0.23, 0.5), (-0.1, 0.55), (-0.12, 0.47)], 0.03, (0.04, -0.035, z), 0x9A5B34, side=card)
    for x in (-0.33, -0.25):
        p.prism([(x, 0.53), (x + 0.045, 0.53), (x + 0.05, 0.66), (x + 0.02, 0.6)], 0.03, (0.04, -0.012, z), 0xF7E6C4, side=card)
    p.box(0.1, 0.03, 0.07, (0.09, -0.025, z + 0.13), 0xF2A9B4, bevel=0.012)
    p.box(0.045, 0.06, 0.04, (-0.235, -0.02, z + 0.27), 0xC4492E)
    p.cyl(0.055, 0.09, (-0.225, -0.04, z + 0.17), GOLD, r2=0.032, sides=8)
    p.box(0.05, 0.3, 0.04, (0, 0.16, z), WOOD)
    p.tube([(0, 0.03, z + 0.36), (0, 0.3, z + 0.03)], 0.02, WOOD, sides=4)
    grass = [(-0.42, 0.0), (0.4, 0.0), (0.4, 0.08), (0.3, 0.05), (0.22, 0.1), (0.1, 0.05), (0.0, 0.09), (-0.12, 0.05), (-0.22, 0.1), (-0.34, 0.05), (-0.42, 0.09)]
    p.prism(grass, 0.04, (0, -0.07, z - 0.03), 0x5BB55E, side=card)
    return [[p]]


def turf():
    """Un bout de pelouse, avec sa ligne blanche et sa pâquerette."""
    p, z = Part("body"), 0.86
    p.box(0.72, 0.5, 0.2, (0, 0, z), 0x7A4F34, top=(1.12, 1.1))
    for x, y, r in ((-0.24, -0.14, 0.09), (0.1, -0.16, 0.11), (0.26, 0.1, 0.09), (-0.08, 0.14, 0.1)):
        p.ball(r, (x, y, z + 0.0), 0x6A4229, scale=(1.2, 1, 0.8))
    p.box(0.83, 0.57, 0.07, (0, 0, z + 0.19), 0x4FA653)
    p.box(0.835, 0.12, 0.074, (0, 0.03, z + 0.19), WHITE)
    for k in range(17):
        x, y = -0.38 + 0.048 * k, (-0.24, -0.15, 0.2, -0.2)[k % 4]
        p.cyl(0.022, 0.1 + 0.03 * (k % 3), (x, y, z + 0.25), (0x5BB55E, 0x7BCB6B, 0x4FA653)[k % 3], r2=0.002, sides=3, rot=(0, (-1) ** k * 14, 0))
    p.tube([(0.24, -0.16, z + 0.25), (0.25, -0.17, z + 0.44)], 0.012, 0x3F8F49, sides=4)
    for a, b in circle(7, 0.055):
        p.ball(0.028, (0.25 + a, -0.185, z + 0.45 + b), WHITE, scale=(1, 0.5, 1))
    p.ball(0.032, (0.25, -0.2, z + 0.45), YELLOW)
    return [[p]]


def papyrus():
    """Un papyrus, et sa pastille rouge. Quatre mille cinq cents ans qu'il attend une réponse."""
    p, sheet = Part("body"), 0xEBD7A4
    p.box(0.46, 0.02, 0.56, (0, 0, Z - 0.28), sheet)
    for k in range(6):
        p.front(0, Z - 0.26 + k * 0.095, 0.46, 0.012, shade(sheet, 0.9), y=-0.0125)
    for up in (-1, 1):
        p.cyl(0.055, 0.5, (-0.25, 0, Z + up * 0.29), shade(sheet, 0.94), rot=(0, 90, 0), sides=10)
        for side in (-1, 1):
            p.cyl(0.032, 0.05, (side * 0.275 - 0.025, 0, Z + up * 0.29), WOOD, rot=(0, 90, 0), sides=8)
            p.ball(0.04, (side * 0.32, 0, Z + up * 0.29), GOLD)
    kohl, lapis, red = 0x33251C, 0x2B5FA6, 0xC4492E
    marks = [("0110", "1001", "1111", "0110"), ("10101", "11111", "00100", "00100"), ("0011", "0111", "1110", "0101"), ("1111", "1001", "1011", "1111"), ("010", "111", "010", "010"), ("11011", "11111", "01110", "00100")]
    for i, rows in enumerate(marks):
        x, z0, k = -0.13 + 0.13 * (i % 3), Z + 0.04 - 0.19 * (i // 3), 0.021
        for r, row in enumerate(rows):
            for c, bit in enumerate(row):
                if bit == "1":
                    p.front(x + (c - len(row) / 2 + 0.5) * k, z0 + (len(rows) - 1 - r) * k, k, k, (kohl, lapis, red)[i % 3], y=-0.016)
    p.cyl(0.095, 0.05, (0.23, -0.01, Z + 0.27), 0xE2483D, rot=(90, 0, 0), sides=14)
    write(p, "1", 0.23, Z + 0.225, 0.09, WHITE, y=-0.064)
    return [[p]]


def caquelon():
    """Le caquelon. La croûte du fond revient à qui le trouve."""
    p, z = Part("body"), 0.78
    red = 0xC63A32
    p.lathe([(0.0, 0.0), (0.24, 0.0), (0.36, 0.12), (0.37, 0.3), (0.35, 0.36)], (0, 0, z), [shade(red, 0.7), shade(red, 0.85), red, shade(red, 1.15)], sides=16)
    p.cyl(0.34, 0.02, (0, 0, z + 0.33), 0xFFC52E, sides=16)
    p.tube([(0.34, 0, z + 0.24), (0.52, 0, z + 0.3)], 0.045, red, sides=7)
    p.ball(0.05, (0.53, 0, z + 0.303), shade(red, 0.8))
    p.front(0, z + 0.17, 0.2, 0.06, WHITE, y=-0.378)
    p.front(0, z + 0.1, 0.06, 0.2, WHITE, y=-0.38)
    for x, y, r in ((-0.14, -0.08, 0.05), (0.1, 0.06, 0.06), (0.02, -0.16, 0.035), (-0.05, 0.14, 0.04)):
        p.ball(r, (x, y, z + 0.35), 0xFFDF7A, scale=(1, 1, 0.7))
    for x, h in ((-0.2, 0.16), (0.12, 0.22)):  # ça déborde, sinon ce n'est pas une fondue
        y = -math.sqrt(0.372**2 - x * x)
        p.cyl(0.036, h, (x, y, z + 0.35 - h), 0xFFC52E, sides=6)
        p.ball(0.042, (x, y - 0.004, z + 0.35 - h), 0xFFC52E)
    for x, lean, tint in ((-0.1, -20, BLUE), (0.08, 16, 0x3FA66B)):
        p.cyl(0.014, 0.42, (x, 0.02, z + 0.3), STEEL, sides=5, rot=(0, lean, 0))
        top = (x + 0.42 * math.sin(math.radians(lean)), 0.02, z + 0.3 + 0.42 * math.cos(math.radians(lean)))
        p.cyl(0.026, 0.14, top, tint, sides=6, rot=(0, lean, 0))
    return [[p]]


def moon_piece():
    """Un bout de Lune, sous cloche. Il a un trou au milieu, et il sent un peu."""
    p, z = Part("body"), 0.74
    p.cyl(0.36, 0.07, (0, 0, z), WOOD, sides=16)
    p.cyl(0.38, 0.03, (0, 0, z + 0.05), shade(WOOD, 1.15), sides=16)
    wedge = [(-0.27, 0.0), (0.27, 0.0), (0.27, 0.3), (-0.27, 0.2)]
    p.prism(wedge, 0.3, (0, -0.15, z + 0.08), 0xF7CE5B, side=0xFFDF85)
    p.box(0.02, 0.31, 0.31, (0.275, -0.005, z + 0.08), 0xB9B7C8)  # la croûte est en poussière de Lune
    for x, dz, r in ((-0.12, 0.1, 0.055), (0.1, 0.16, 0.075), (0.02, 0.06, 0.03), (0.2, 0.06, 0.035)):
        p.cyl(r, 0.012, (x, -0.146, z + 0.08 + dz), 0xE0A23A, sides=11, rot=(90, 0, 0))
        p.cyl(r * 0.7, 0.014, (x, -0.147, z + 0.09 + dz), 0x9C6318, sides=10, rot=(90, 0, 0))
    for k in range(2):
        a = math.pi * k / 2 + 0.5
        c, s = 0.35 * math.cos(a), 0.35 * math.sin(a)
        p.tube([(c, s, z + 0.08), (c, s, z + 0.36), (c * 0.7, s * 0.7, z + 0.54), (0, 0, z + 0.61), (-c * 0.7, -s * 0.7, z + 0.54), (-c, -s, z + 0.36), (-c, -s, z + 0.08)], 0.01, 0xE8FBFF, sides=4)
    p.ball(0.045, (0, 0, z + 0.65), GOLD)
    p.box(0.1, 0.015, 0.16, (-0.27, -0.2, z + 0.26), WHITE, rot=(-10, 0, 14))  # une étiquette, sans prix
    return [[p]]


MODELS = {
    "gifts/box": gift_box,
    "gifts/heart": gift_heart,
    "gifts/points": gift_points,
    "gifts/lake-safe": lake_safe,
    "gifts/saxophone": saxophone,
    "gifts/dial-phone": dial_phone,
    "gifts/pixel-star": pixel_star,
    "gifts/clapperboard": clapperboard,
    "gifts/world-cup": world_cup,
    "gifts/cat-mask": cat_mask,
    "gifts/caquelon": caquelon,
    "souvenirs/perch": perch,
    "souvenirs/rat": rat,
    "souvenirs/minitel": minitel,
    "souvenirs/lucky-cat": lucky_cat,
    "souvenirs/cow": cow,
    "souvenirs/turf": turf,
    "souvenirs/papyrus": papyrus,
    "souvenirs/moon": moon_piece,
}
