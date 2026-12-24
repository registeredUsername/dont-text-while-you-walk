"""Les arrivées des niveaux : un portique au-dessus du trottoir, qu'on franchit pour finir.

Les piliers sont hors des couloirs (de -1,5 à 1,5) et la poutre à plus de 2,7 m : même en plein saut,
le joueur passe dessous.
"""

import math

from palette import *
from street import ridge, ring, write
from toykit import Part, ground_faces, shade

PILLAR = 1.98  # distance du milieu du trottoir au milieu d'un pilier
BEAM_Z = 2.78


def frame(p, pillar, beam, w=0.34, depth=0.7, base=None):
    """Deux piliers et une poutre."""
    for side in (-1, 1):
        p.box(w, depth, BEAM_Z + 0.1, (side * PILLAR, depth / 2, 0), pillar)
        p.box(w + 0.14, depth + 0.14, 0.22, (side * PILLAR, depth / 2, 0), base or shade(pillar, 0.8))
    p.box(2 * PILLAR + w + 0.2, depth + 0.1, 0.24, (0, depth / 2, BEAM_Z), beam)


def board(p, text, color, ink, z=BEAM_Z + 0.24, w=3.7, h=0.86, trim=None):
    """Le panneau, lisible de loin."""
    p.box(w + 0.16, 0.16, h + 0.16, (0, 0.2, z - 0.02), trim or shade(color, 0.75))
    p.box(w, 0.16, h, (0, 0.12, z + 0.06), color)
    write(p, text, 0, z + 0.06 + h * 0.18, h * 0.64, ink, y=0.03)


def mat(p, color, w=3, depth=1.1):
    """Un tapis à franchir."""
    p.box(w, depth, 0.03, (0, 0.2, 0), color)


def bush(p, x, y, pot, leaf=GREEN, r=0.34):
    p.cyl(0.24, 0.42, (x, y, 0), pot, r2=0.3, sides=8)
    p.ball(r, (x, y, 0.42 + r * 0.8), leaf)
    p.ball(r * 0.72, (x, y, 0.42 + r * 2.1), shade(leaf, 1.12))


def clock(p, x, z, r, hours, minutes, y=0.02):
    p.cyl(r, 0.14, (x, y + 0.14, z), INK, rot=(90, 0, 0), sides=16)
    p.cyl(r * 0.86, 0.16, (x, y + 0.14, z), WHITE, rot=(90, 0, 0), sides=16)
    for turn, length, w in ((hours / 12 + minutes / 720, 0.48, 0.09), (minutes / 60, 0.72, 0.06)):
        a = 2 * math.pi * turn
        dx, dz, nx, nz = math.sin(a), math.cos(a), math.cos(a), -math.sin(a)
        tip, half = r * length, r * w
        hand = [
            (x - nx * half, z - nz * half),
            (x + nx * half, z + nz * half),
            (x + nx * half + dx * tip, z + nz * half + dz * tip),
            (x - nx * half + dx * tip, z - nz * half + dz * tip),
        ]
        ridge(p, hand, y - 0.03, INK)


def lantern(p, x, z, y=-0.12):
    p.box(0.05, 0.22, 0.05, (x, y / 2, z + 0.34), IRON)
    p.box(0.2, 0.2, 0.26, (x, y, z), WARM)
    p.box(0.26, 0.26, 0.07, (x, y, z + 0.26), IRON, top=(0.5, 0.5))


def office():
    """Le bureau, en retard : l'horloge du fronton dit 9 h 05."""
    p = Part("gate")
    frame(p, STEEL, NAVY, base=IRON)
    for side in (-1, 1):
        p.front(side * PILLAR, 0.4, 0.2, 2.1, GLASS, y=-0.01)
        bush(p, side * 2.36, -0.5, WHITE)
    board(p, "BUREAU", NAVY, WHITE, trim=STEEL)
    clock(p, 0, BEAM_Z + 1.62, 0.42, 9, 5)
    mat(p, IRON)
    return p


def mom():
    """Chez Maman : un pignon, des géraniums, et la lumière est allumée."""
    p = Part("gate")
    brick, tile = 0xC4714F, 0x9E3B2F
    frame(p, brick, CREAM, w=0.44, base=STONE)
    roof = [(-2.62, 0), (2.62, 0), (0, 1.35)]
    p.prism(roof, 0.8, (0, -0.06, BEAM_Z + 0.24), CREAM, side=tile)
    for side in (-1, 1):  # les deux pans de tuiles, qui débordent
        length = math.hypot(2.62, 1.35) + 0.2
        p.box(length, 1.0, 0.12, (side * 1.36, 0.34, BEAM_Z + 0.88), tile, rot=(0, side * 27.2, 0))
        lantern(p, side * PILLAR, 1.7)
        p.box(0.62, 0.3, 0.2, (side * PILLAR, -0.2, 1.1), WOOD)
        for k in range(5):
            tint = (RED, PINK, WHITE)[k % 3]
            p.ball(0.09, (side * PILLAR + (k - 2) * 0.12, -0.2 - 0.05 * (k % 2), 1.36), tint)
    write(p, "MAMAN", 0, BEAM_Z + 0.34, 0.46, RED, y=-0.08)
    for dx in (-0.1, 0.1):  # un cœur au sommet
        p.ball(0.13, (dx, -0.08, BEAM_Z + 1.12), RED, scale=(1, 0.4, 1))
    p.cyl(0.0, 0.26, (0, -0.08, BEAM_Z + 0.84), RED, r2=0.2, sides=4, scale=(1, 0.3, 1))
    mat(p, 0x7A9E5F, 1.6, 0.8)
    return p


def suitcase(p, x, y, color, h=0.72, turn=0):
    s = Part("case")
    s.box(0.46, 0.26, h, (0, 0, 0.07), color, bevel=0.04)
    for z in (0.25, 0.5):
        s.box(0.48, 0.28, 0.03, (0, 0, h * z + 0.12), shade(color, 0.75))
    for dx in (-0.12, 0.12):
        s.box(0.03, 0.03, 0.34, (dx, 0.06, h + 0.05), IRON)
        s.ball(0.05, (dx * 1.3, 0, 0.04), INK)
    s.box(0.28, 0.04, 0.04, (0, 0.06, h + 0.38), INK)
    p.join(s.moved((x, y, 0), turn))


def plane(p, x, y, z, size, turn=0, tail=RED):
    """Un avion de jouet, le nez vers la gauche."""
    a = Part("plane")
    a.cyl(0.2, 1.5, (0.75, 0, 0), WHITE, sides=10, rot=(0, -90, 0))
    a.ball(0.2, (-0.75, 0, 0), WHITE, scale=(1.5, 1, 1), sub=2)
    a.cyl(0.2, 0.5, (0.75, 0, 0), WHITE, r2=0.06, sides=10, rot=(0, 90, 0))
    a.slab([(-0.2, 0), (0.18, 0), (0.55, -1.15), (0.32, -1.15)], 0.05, (0, 0, -0.06), STEEL)
    a.slab([(-0.2, 0), (0.18, 0), (0.55, 1.15), (0.32, 1.15)], 0.05, (0, 0, -0.06), STEEL)
    a.prism([(0.72, 0.1), (1.2, 0.1), (1.32, 0.62), (1.08, 0.62)], 0.05, (0, -0.025, 0), tail)
    a.slab([(0.95, -0.4), (1.2, -0.4), (1.2, 0.4), (0.95, 0.4)], 0.04, (0, 0, 0.06), tail)
    for k in range(6):
        a.front(-0.5 + k * 0.2, 0.02, 0.09, 0.09, GLASS_DARK, y=-0.19)
    for vert in a.bm.verts:
        vert.co *= size
    p.join(a.moved((x, y, z), turn))


def airport():
    """L'aéroport : la signalétique jaune, les valises, et l'avion qui part sans toi."""
    p = Part("gate")
    frame(p, 0x4A5568, IRON, base=INK)
    board(p, "DEPARTS", YELLOW, INK, trim=IRON)
    plane(p, 0.1, 0.3, BEAM_Z + 1.75, 1.15)
    p.box(0.06, 0.06, 0.45, (0.1, 0.3, BEAM_Z + 1.2), IRON)
    for side in (-1, 1):
        for k in range(5):  # rayures de guidage
            p.front(side * PILLAR, 0.3 + k * 0.5, 0.34, 0.25, YELLOW, y=-0.01)
    suitcase(p, -2.36, -0.45, RED, turn=18)
    suitcase(p, 2.3, -0.5, TEAL, 0.6, turn=-24)
    suitcase(p, 2.44, -0.1, ORANGE, 0.86, turn=8)
    mat(p, IRON)
    return p


def hotel():
    """L'hôtel new-yorkais : un dais bordeaux, des dorures et un tapis rouge."""
    p = Part("gate")
    wine = 0x8E2F3C
    for side in (-1, 1):
        for y in (0.05, 1.5):
            p.cyl(0.06, BEAM_Z, (side * PILLAR, y, 0), GOLD, sides=8)
            p.ball(0.11, (side * PILLAR, y, 0.1), GOLD)
        bush(p, side * 2.34, 0.5, GOLD, DARK_GREEN, 0.3)
    p.box(4.3, 1.7, 0.16, (0, 0.78, BEAM_Z), wine)
    p.box(4.3, 0.1, 0.92, (0, -0.02, BEAM_Z + 0.1), wine)
    p.box(4.4, 0.16, 0.08, (0, -0.02, BEAM_Z + 1.0), GOLD)
    p.box(4.4, 0.16, 0.08, (0, -0.02, BEAM_Z + 0.04), GOLD)
    write(p, "HOTEL", 0, BEAM_Z + 0.26, 0.6, WARM, y=-0.08)
    for k in range(19):  # les franges
        p.ball(0.06, (-2.07 + k * 0.23, -0.06, BEAM_Z - 0.02), GOLD)
    p.box(2.6, 5.2, 0.02, (0, 0.3, 0), 0xB23A3A)
    for x in (-1.24, 1.24):
        p.box(0.08, 5.2, 0.03, (x, 0.3, 0), GOLD)
    return p


def tower():
    """Le gratte-ciel de la réunion : du laiton en éventail et un grand 42."""
    p = Part("gate")
    teal, brass = 0x1F4E57, 0xD8A63C
    frame(p, teal, teal, w=0.44, base=INK)
    for side in (-1, 1):
        for k in range(3):
            p.box(0.07, 0.04, 2.3 - 0.3 * k, (side * (PILLAR - 0.12 + 0.12 * k), -0.02, 0.24), brass)
    fan = 9
    for k in range(fan):  # l'éventail art déco
        a = math.radians(180 * (k + 0.5) / fan)
        b = math.radians(180 / fan * 0.42)
        r = 2.0 if k % 2 else 2.25
        rays = [(0, 0), (r * math.cos(a - b), r * math.sin(a - b)), (r * math.cos(a + b), r * math.sin(a + b))]
        p.prism(rays, 0.12, (0, 0.24, BEAM_Z + 0.3), brass if k % 2 else shade(brass, 0.82))
    p.cyl(1.0, 0.2, (0, 0.2, BEAM_Z + 0.95), teal, rot=(90, 0, 0), sides=20)
    ring(p, (0, 0.06, BEAM_Z + 0.95), 0.98, 0.06, brass, (90, 0, 0), 20)
    write(p, "42", 0, BEAM_Z + 0.55, 0.8, WARM, y=-0.04)
    mat(p, INK)
    return p


def jfk():
    """L'autre aéroport : damier de taxi, et un avion garé sur le toit."""
    p = Part("gate")
    frame(p, YELLOW, YELLOW, base=INK)
    for side in (-1, 1):
        for k in range(10):
            for j in (-1, 1):
                if (k + (j > 0)) % 2:
                    p.front(side * PILLAR + j * 0.085, 0.24 + k * 0.17, 0.17, 0.17, INK, y=-0.01)
    board(p, "JFK", BLUE, WHITE, w=2.7, h=1.0, trim=WHITE)
    plane(p, 0.1, 0.3, BEAM_Z + 1.86, 1.3, tail=BLUE)
    p.box(0.06, 0.06, 0.45, (0.1, 0.3, BEAM_Z + 1.3), IRON)
    suitcase(p, -2.36, -0.4, PURPLE, turn=-14)
    suitcase(p, 2.36, -0.45, GREEN, 0.84, turn=20)
    mat(p, INK)
    return p


def bakery():
    """La boulangerie, juste avant qu'elle ferme : une baguette de trois mètres sur le toit."""
    p = Part("gate")
    wine, bread, crust = 0x7C2B2B, 0xE7B062, 0xC98A3E
    frame(p, wine, wine, base=IRON)
    for side in (-1, 1):
        p.front(side * PILLAR, 0.5, 0.2, 1.9, WARM, y=-0.01)
        for k in range(3):  # les miches en vitrine
            p.box(0.17, 0.05, 0.1, (side * PILLAR, -0.03, 0.62 + k * 0.6), crust, top=(0.7, 1))
    n = 11
    for k in range(n):  # le store
        w = 4.3 / n
        slope = [(0, 0), (-0.8, -0.34), (-0.8, -0.4), (0, -0.07)]
        p.prism(slope, w, (-2.15 + (k + 1) * w, 0.02, BEAM_Z + 0.2), CREAM if k % 2 else 0xD9A441, rot=(0, 0, 90))
    board(p, "BOULANGERIE", wine, WARM, w=4.0, h=0.66, trim=GOLD)
    z = BEAM_Z + 1.28
    p.tube([(-1.45, 0.25, z), (1.45, 0.25, z + 0.1)], 0.2, bread, sides=9)
    for x in (-1.45, 1.45):
        p.ball(0.2, (x, 0.25, z + 0.05 + 0.034 * x), crust, scale=(1.5, 1, 1))
    for k in range(6):
        x = -1.15 + k * 0.46
        p.box(0.32, 0.06, 0.09, (x, 0.07, z + 0.05 + 0.034 * x), CREAM, rot=(0, 38, 0))
    mat(p, IRON)
    return p


def cafe():
    """Le café du rendez-vous : deux guéridons, des guirlandes, et un cœur qui clignote presque."""
    from paris import bistro_chair, bistro_table

    p = Part("gate")
    red = 0xA32A2A
    frame(p, red, red, base=0x5A2020)
    for side in (-1, 1):
        lantern(p, side * PILLAR, 1.75)
        bistro_table(p, side * 2.5, -0.35, WHITE)
        bistro_chair(p, side * 2.5, -0.9, 180, RED)
    board(p, "CAFE", red, WARM, w=3.1, h=0.92, trim=GOLD)
    heart = [(0, -0.42), (0.4, 0.02), (0.44, 0.24), (0.3, 0.42), (0.1, 0.38), (0, 0.22)]
    heart += [(-x, z) for x, z in heart[-2:0:-1]]
    p.prism(heart, 0.16, (0, 0.12, BEAM_Z + 1.72), RED, side=shade(RED, 0.7))
    for k in range(17):  # la guirlande
        t = k / 16
        x, dz = -PILLAR + 2 * PILLAR * t, 0.34 * math.sin(math.pi * t)
        p.ball(0.055, (x, -0.06, BEAM_Z + 0.02 - dz * 0.35), (WARM, YELLOW, PINK)[k % 3])
    mat(p, 0x5A2020)
    return p


def metro():
    """La bouche du dernier métro : des tiges de fonte, deux lampes en bourgeon, et la nuit derrière."""
    p = Part("gate")
    green, amber = 0x3E7A5C, 0xFFB347
    for side in (-1, 1):
        x = side * PILLAR
        stem = [(x, 0.2, 0), (x + side * 0.04, 0.2, 1.3), (x - side * 0.03, 0.2, 2.4), (x - side * 0.02, 0.2, 3.5), (x + side * 0.16, 0.2, 4.1), (x + side * 0.46, 0.2, 4.24)]
        for (a, b), r in zip(zip(stem, stem[1:]), (0.13, 0.11, 0.095, 0.08, 0.065)):
            p.tube([a, b], r, green, sides=8)
        p.ball(0.19, (x, 0.2, 0.12), green, scale=(1, 1, 0.8))
        p.ball(0.12, (x + side * 0.04, 0.2, 1.3), green)
        head = (x + side * 0.54, 0.2, 4.08)
        p.cyl(0.05, 0.12, (head[0], 0.2, 4.14), green, r2=0.13, sides=8)
        p.ball(0.24, (head[0], 0.2, 3.92), WARM, scale=(0.82, 0.82, 1.2))
        p.ball(0.15, (head[0], 0.02, 3.86), amber, scale=(0.8, 0.6, 1.3))
        for k in range(6):  # la balustrade
            p.box(0.05, 0.05, 1.0, (side * 2.3, 0.4 + k * 0.42, 0), green)
        p.box(0.07, 2.3, 0.08, (side * 2.3, 1.4, 0.98), green)
        p.box(0.03, 2.1, 0.5, (side * 2.3, 1.4, 0.36), shade(green, 1.25))
    z = BEAM_Z + 0.12
    p.box(3.5, 0.12, 1.02, (0, 0.18, z), green)
    p.box(3.3, 0.12, 0.84, (0, 0.13, z + 0.09), 0xF0D67A)
    write(p, "METRO", 0, z + 0.22, 0.58, DARK_GREEN, y=0.05)
    p.cyl(0.42, 0.12, (0, 0.24, z + 1.44), 0xF0D67A, rot=(90, 0, 0), sides=18)
    write(p, "M", 0, z + 1.23, 0.42, DARK_GREEN, y=0.1)
    ring(p, (0, 0.18, z + 1.44), 0.42, 0.04, green, (90, 0, 0), 18)
    for k in range(5):  # les marches descendent
        p.box(2.9, 0.34, 0.02, (0, 0.3 + k * 0.36, 0), shade(0xD9CDB8, 1 - k * 0.17))
    return p


def model(make):
    return lambda: [[make().cull(ground_faces)]]


MODELS = {
    f"arrivals/{name}": model(make)
    for name, make in {
        "office": office,
        "mom": mom,
        "airport": airport,
        "hotel": hotel,
        "tower": tower,
        "jfk": jfk,
        "bakery": bakery,
        "cafe": cafe,
        "metro": metro,
    }.items()
}
