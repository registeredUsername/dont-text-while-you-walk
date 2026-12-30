"""Le décor de Rio : des immeubles à balcons d'un côté, la plage et la mer de l'autre, le Pain de Sucre au bout.

Même profil de rue que les autres villes (voir street.py), sauf à droite : au-delà de la promenade, il n'y a
pas de façades mais des morceaux de plage, deux par tronçon. Les commerces sont inventés.
"""

import math
import random

from arrivals import BEAM_Z, PILLAR, board, frame, mat
from newyork import wheel
from obstacles import face
from palette import *
from street import CHUNK, ROAD_Z, across, awning, blade, crossing, goods, pavement, ridge, ring, strip, write
from tokyo import both_ways, circle
from toykit import Part, ground_faces, shade

BLACK_STONE = 0x4A4B52
SAND, WET_SAND = 0xF6E1AE, 0xDDC28C
SEA, SHALLOW, FOAM = 0x2FA3C4, 0x5CC4D4, 0xF4FBFA
FEATHERS = (0xE83E8C, 0xF2C024, 0x1FA39A, 0x7B4FB0, 0xF2662E, 0x3BB3E0)


# ---------------------------------------------------------------------------- sol


def waves(part, x0, x1, bands, length, swing, z=0.008):
    """Les vagues noires de la promenade : des petits pavés, posés par des gens très patients."""
    n = 70
    step = (x1 - x0) / bands
    for b in range(bands):
        cx = x0 + (b + 0.5) * step
        at = lambda y, side: cx + swing * math.sin(math.tau * y / length) + side * step * 0.25
        for k in range(n):
            ya, yb = k * CHUNK / n, (k + 1) * CHUNK / n
            quad = [(at(ya, -1), ya, z), (at(ya, 1), ya, z), (at(yb, 1), yb, z), (at(yb, -1), yb, z)]
            part.poly(quad, BLACK_STONE)


def ground(crosswalk):
    """Du calcaire blanc et du basalte noir, en vagues, des deux côtés de l'avenue."""
    walk, line, detail = pavement(130 + crosswalk, paving=(0.97, 1.0), kerb=0xD9D3C6)
    road = Part("road")
    strip(road, 2.8, 9.35, 0, CHUNK, 0xFFFFFF, ROAD_Z)
    waves(detail, -2.62, -1.62, 3, CHUNK / 7, 0.09)
    waves(detail, 1.62, 2.52, 3, CHUNK / 7, 0.08)
    waves(detail, 9.6, 11.6, 4, CHUNK / 6, 0.16)
    paint = ROAD_Z + 0.012
    if crosswalk:
        crossing(detail, WHITE)
    for k in range(6):
        y0 = 0.7 + k * CHUNK / 6
        if not crosswalk or not 6 < y0 < 11.6:
            strip(detail, 6.98, 7.1, y0, y0 + 1.9, YELLOW, paint)
    return [walk, road, line, detail]


# ---------------------------------------------------------------------------- façades

SHOP, FLOOR = 3.3, 2.75


def shell(width, floors, wall, floor=FLOOR):
    b, fine = Part("facade"), Part("fine")
    top = SHOP + floors * floor
    b.box(width, 4, top, (0, 2, 0), wall)
    return b, fine, top


def finish(b, fine):
    hidden = lambda c, n, area: n.y > 0.9 or ground_faces(c, n) or (abs(n.z) > 0.9 and area < 0.004)
    return [[b.cull(hidden), fine.cull(hidden)]]


def leaves(b, x, y, z, rng, colors=(GREEN, 0x6FB35A, DARK_GREEN)):
    b.ball(rng.uniform(0.16, 0.3), (x, y, z), rng.choice(colors), scale=(1.2, 0.8, 1))


def balcony_tower():
    """L'immeuble du front de mer : des balcons qui ondulent, et des plantes à tous les étages."""
    w = 8.4
    rng = random.Random(2)
    b, fine, top = shell(w, 7, 0xF4F1EA)
    n = 12
    edge = lambda k, floor: -0.62 - 0.32 * math.sin(math.tau * k / n + floor * 0.0)
    for floor in range(7):
        z = SHOP + floor * FLOOR
        for k in range(4):
            x = (k - 1.5) * 2.0
            lit = WARM if rng.random() < 0.4 else rng.choice((GLASS, 0x9ED4DE, GLASS_DARK))
            b.front(x, z + 0.3, 1.7, 2.05, lit, y=-0.02)
            fine.front(x, z + 0.3, 0.07, 2.05, WHITE, y=-0.035)
        for k in range(n):
            xa, xb = -w / 2 + k * w / n, -w / 2 + (k + 1) * w / n
            ya, yb = edge(k, floor), edge(k + 1, floor)
            b.poly([(xa, ya, z), (xb, yb, z), (xb, yb, z + 0.2), (xa, ya, z + 0.2)], 0xFFFFFF)
            b.poly([(xa, ya, z + 0.2), (xb, yb, z + 0.2), (xb, yb, z + 0.95), (xa, ya, z + 0.95)], (0x9FD6E2, 0xB6E2EA)[k % 2])
            b.poly([(xa, 0, z), (xb, 0, z), (xb, yb, z), (xa, ya, z)], shade(0xF4F1EA, 0.85))
        for _ in range(3):
            k = rng.randrange(1, n)
            leaves(b, -w / 2 + k * w / n, edge(k, floor) + 0.1, z + 1.05, rng)
    b.box(w, 0.8, 0.3, (0, -0.2, top), 0xFFFFFF)
    for k in range(5):  # la piscine du toit a débordé de verdure
        leaves(b, -3.2 + k * 1.6, -0.1, top + 0.45, rng)
    b.box(w, 0.14, SHOP - 0.1, (0, -0.07, 0), 0x2F6B57)
    b.front(-1.1, 0.5, 5.4, 2.0, WARM, y=-0.15)
    goods(fine, "deli", -1.1, 5.2)
    b.box(1.2, 0.05, 2.4, (2.9, -0.15, 0.05), 0x1F4F40)
    b.front(2.9, 0.35, 0.86, 1.9, GLASS, y=-0.185)
    b.box(w, 0.5, 0.62, (0, -0.25, 2.62), 0x3FA66B)
    write(b, "MERCADO", 0, 2.74, 0.4, WHITE, y=-0.51)
    return finish(b, fine)


def fruit_heap(b, x, z, kind, n=5):
    """Une pyramide de fruits sur un comptoir."""
    colors = {"orange": (0xF58634, 0xF79A45), "lime": (0x7FBF3F, 0x93CC55), "mango": (0xF2A83B, 0xE9722E), "acai": (0x5B2A66, 0x4B2156), "passion": (0xF2C024, 0xE9B026)}[kind]
    for layer in range(3):
        count = n - layer
        for k in range(count):
            b.ball(0.095, (x + (k - (count - 1) / 2) * 0.18, -0.42 + 0.03 * layer, z + 0.09 + layer * 0.15), colors[(k + layer) % 2])


def juice_bar():
    """Le bar à jus : cent quarante-sept parfums, et la file qui attend que tu choisisses."""
    w = 6.3
    rng = random.Random(5)
    b, fine, top = shell(w, 4, 0xFFE3A3)
    for floor in range(4):
        z = SHOP + 0.7 + floor * FLOOR
        for x in (-1.95, 0, 1.95):
            b.front(x, z, 1.2, 1.45, WARM if rng.random() < 0.4 else GLASS, y=-0.02)
            b.box(1.4, 0.14, 0.1, (x, -0.07, z - 0.1), WHITE)
            for side in (-1, 1):
                b.box(0.36, 0.06, 1.45, (x + side * 0.79, -0.04, z), 0x3FA66B)
    b.box(w, 0.4, 0.3, (0, -0.1, top), WHITE)
    b.box(w, 0.12, SHOP - 0.1, (0, -0.06, 0), 0x3FA66B)
    b.front(0, 1.0, w - 0.5, 1.7, WARM, y=-0.13)
    b.box(w - 0.3, 0.6, 1.0, (0, -0.34, 0), 0xF58634)  # le comptoir
    b.box(w - 0.1, 0.7, 0.08, (0, -0.36, 1.0), WHITE)
    for k, kind in enumerate(("orange", "lime", "mango", "acai", "passion")):
        fruit_heap(b if k % 2 else fine, -2.4 + k * 1.2, 1.08, kind)
    for k in range(6):  # des régimes de bananes
        x = -2.6 + k * 1.05
        for j in range(4):
            b.box(0.07, 0.07, 0.3, (x + (j - 1.5) * 0.08, -0.3, 2.12), YELLOW, rot=(0, (j - 1.5) * 14, 0))
        fine.box(0.02, 0.02, 0.2, (x, -0.3, 2.4), INK)
    b.box(w, 0.7, 0.72, (0, -0.35, 2.58), 0xE2483D)
    write(b, "SUCOS", 0, 2.7, 0.48, WARM, y=-0.71)
    for side in (-1, 1):  # deux oranges, une paille
        b.ball(0.42, (side * 2.3, -0.5, 3.6), 0xF58634, sub=2)
        b.ball(0.09, (side * 2.3, -0.52, 4.0), GREEN)
        b.tube([(side * 2.36, -0.55, 3.9), (side * 2.55, -0.6, 4.5)], 0.04, WHITE, sides=5)
    return finish(b, fine)


def boteco():
    """Le bistrot du coin : carreaux bleus, chaises en plastique, et l'ardoise de ceux qui paieront demain."""
    w = 6.3
    rng = random.Random(7)
    b, fine, top = shell(w, 3, 0xF08A6E)
    for floor in range(3):
        z = SHOP + floor * FLOOR
        for x in (-1.6, 1.6):
            b.box(1.2, 0.05, 2.1, (x, -0.03, z + 0.15), 0x2F6FA8)
            b.front(x, z + 0.3, 0.86, 1.8, WARM if rng.random() < 0.5 else 0x3B5C74, y=-0.06)
            b.box(1.9, 0.6, 0.1, (x, -0.32, z + 0.06), WHITE)
            b.box(1.9, 0.05, 0.07, (x, -0.6, z + 0.92), 0x2B2F3A)
            for k in range(7):
                fine.box(0.03, 0.03, 0.8, (x - 0.9 + k * 0.3, -0.6, z + 0.14), 0x2B2F3A)
            if rng.random() < 0.8:
                leaves(b, x + 0.6, -0.42, z + 0.34, rng)
    b.box(w, 0.36, 0.26, (0, -0.12, top - 0.1), WHITE)
    for k in range(8):  # un bord de toit en festons
        b.cyl(0.36, 0.3, (-2.76 + k * 0.788, 0.1, top + 0.1), WHITE, sides=10, rot=(90, 0, 0))
    b.box(w, 0.12, SHOP - 0.1, (0, -0.06, 0), WHITE)
    for i in range(12):  # les azulejos
        for j in range(3):
            if (i + j) % 2:
                b.front(-2.88 + i * 0.524, 0.1 + j * 0.3, 0.5, 0.28, 0x3B78C4, y=-0.13)
    b.front(-0.5, 1.05, 4.6, 1.45, WARM, y=-0.135)
    for k in range(9):
        fine.cyl(0.07, 0.34, (-2.5 + k * 0.5, -0.2, 1.62), (0x3F6B3A, 0x8A5A2A, 0xC9A24A)[k % 3], sides=7)
    b.box(4.6, 0.16, 0.05, (-0.5, -0.2, 1.58), 0x7A4A32)
    b.box(0.9, 0.06, 1.5, (2.5, -0.15, 0.9), INK)
    for k in range(5):
        fine.front(2.5, 1.1 + k * 0.22, 0.6 - 0.14 * (k % 2), 0.06, 0xD9DEE0, y=-0.19)
    b.box(w, 0.44, 0.6, (0, -0.22, 2.62), 0x2F6FA8)
    write(b, "BOTECO", 0, 2.73, 0.4, WARM, y=-0.45)
    for x, color in ((-1.9, YELLOW), (0.5, YELLOW)):  # la table et ses chaises en plastique
        b.box(0.62, 0.6, 0.05, (x, -0.72, 0.66), color)
        for dx in (-0.24, 0.24):
            b.box(0.05, 0.5, 0.66, (x + dx, -0.72, 0), shade(color, 0.85))
        b.cyl(0.05, 0.2, (x + 0.1, -0.72, 0.71), 0x7A4A1E, sides=7)
        for side in (-1, 1):
            b.box(0.36, 0.34, 0.05, (x + side * 0.6, -0.66, 0.4), WHITE)
            b.box(0.05, 0.34, 0.44, (x + side * 0.77, -0.66, 0.42), WHITE)
            b.box(0.3, 0.3, 0.4, (x + side * 0.6, -0.66, 0), shade(WHITE, 0.85))
    return finish(b, fine)


def surf_shop():
    """La boutique de surf. Personne dedans : il y a des vagues."""
    w = 6.3
    rng = random.Random(9)
    b, fine, top = shell(w, 3, 0x7FD0D8)
    for floor in range(3):
        z = SHOP + 0.65 + floor * FLOOR
        for x in (-1.6, 1.6):
            b.box(2.5, 0.1, 1.75, (x, -0.04, z - 0.1), WHITE)
            for k in range(3):
                b.front(x + (k - 1) * 0.78, z, 0.7, 1.5, WARM if rng.random() < 0.35 else GLASS_DARK, y=-0.1)
    b.box(w, 0.4, 0.3, (0, -0.1, top), WHITE)
    b.box(w, 0.12, SHOP - 0.1, (0, -0.06, 0), 0x1F6B8C)
    b.front(-0.7, 0.5, 4.4, 1.95, WARM, y=-0.13)
    colors = ((0xE83E8C, WHITE), (0xF2C024, 0xE2483D), (0x3FA66B, WHITE), (0xF58634, 0x3B78C4), (WHITE, 0xE2483D))
    for k, (color, stripe) in enumerate(colors):  # les planches, debout
        surfboard(b, -2.55 + k * 0.92, -0.42, 0.04, 2.35, color, stripe, lean=5)
    b.box(1.0, 0.05, 2.35, (2.4, -0.14, 0.05), WHITE)
    b.front(2.4, 0.35, 0.74, 1.85, GLASS, y=-0.175)
    b.box(w, 0.5, 0.64, (0, -0.25, 2.62), 0xF2C024)
    write(b, "SURF", 0, 2.74, 0.42, 0x1F6B8C, y=-0.51)
    crest = [(0, 0), (4.6, 0), (4.6, 0.5), (3.4, 0.9), (2.2, 1.7), (1.1, 2.0), (0.4, 1.6), (0.3, 1.0), (0.9, 1.2), (1.2, 0.9), (0.8, 0.4)]
    b.prism([(x - 2.3, z) for x, z in crest], 0.3, (0, -0.42, 3.3), 0x3B9FD0, side=WHITE)  # la vague de l'enseigne
    return finish(b, fine)


def surfboard(p, x, y, z, h, color, stripe, lean=0, w=0.27):
    outline = [(-w * 0.35, 0), (w * 0.35, 0), (w, h * 0.3), (w, h * 0.66), (w * 0.6, h * 0.9), (0, h), (-w * 0.6, h * 0.9), (-w, h * 0.66), (-w, h * 0.3)]
    s = Part("board")
    s.prism(outline, 0.07, (0, 0, 0), color, side=WHITE)
    s.front(0, h * 0.06, w * 0.3, h * 0.86, stripe, y=-0.006)
    for vert in s.bm.verts:
        vert.co.y += vert.co.z * math.tan(math.radians(lean))
    p.join(s.moved((x, y, z)))


def samba_house():
    """L'école de samba : une vieille maison à arcades, repeinte par tout le quartier."""
    w = 8.4
    rng = random.Random(11)
    b, fine, top = shell(w, 2, 0xE86A9A, 3.3)
    for k in range(5):
        x = (k - 2) * 1.62
        color = FEATHERS[(k * 2 + 1) % 6]
        for floor in range(2):
            z = SHOP + 0.4 + floor * 3.3
            arch = [(-0.5, 0), (0.5, 0), (0.5, 1.5), (0.38, 1.86), (0, 2.04), (-0.38, 1.86), (-0.5, 1.5)]
            b.prism([(a * 1.32, c * 1.07 - 0.02) for a, c in arch], 0.12, (x, -0.1, z), WHITE)
            b.prism(arch, 0.1, (x, -0.16, z), color)
            b.front(x, z + 0.14, 0.7, 1.3, WARM if rng.random() < 0.6 else 0x5B2A4A, y=-0.17)
            if floor == 0:
                b.box(1.3, 0.62, 0.1, (x, -0.33, z - 0.12), WHITE)
                b.box(1.3, 0.05, 0.07, (x, -0.62, z + 0.72), INK)
                for j in range(5):
                    fine.box(0.03, 0.03, 0.78, (x - 0.6 + j * 0.3, -0.62, z - 0.04), INK)
    b.box(w, 0.4, 0.28, (0, -0.16, top), WHITE)
    crown = [(-4.2, 0), (4.2, 0), (4.2, 0.4), (2.4, 0.6), (1.5, 1.5), (0, 1.9), (-1.5, 1.5), (-2.4, 0.6), (-4.2, 0.4)]
    b.prism(crown, 0.3, (0, -0.05, top + 0.28), 0xF2C024, side=WHITE)
    drum = (0, -0.16, top + 1.2)
    b.cyl(0.52, 0.16, (drum[0], drum[1] + 0.1, drum[2]), 0x3B78C4, sides=14, rot=(90, 0, 0))
    b.cyl(0.42, 0.2, (drum[0], drum[1] + 0.1, drum[2]), WHITE, sides=14, rot=(90, 0, 0))
    b.box(w, 0.12, SHOP - 0.1, (0, -0.06, 0), 0x7B4FB0)
    for k in range(3):
        x = (k - 1) * 2.7
        b.front(x, 0.1, 1.7, 2.3, WARM, y=-0.13)
        for j in range(3):  # des silhouettes qui répètent
            fine.ball(0.12, (x - 0.5 + j * 0.5, -0.16, 1.25 + 0.14 * (j % 2)), 0x5B2A4A, scale=(1, 0.3, 1))
            fine.box(0.24, 0.03, 0.9, (x - 0.5 + j * 0.5, -0.15, 0.26 + 0.14 * (j % 2)), 0x5B2A4A)
    b.box(w, 0.5, 0.66, (0, -0.25, 2.62), 0x3FA66B)
    write(b, "SAMBA", 0, 2.74, 0.44, WARM, y=-0.51)
    for side in (-1, 1):  # des plumes, de chaque côté de l'enseigne
        for k in range(5):
            a = math.radians(-50 + 25 * k)
            x, z = side * 3.0 + 0.7 * math.sin(a), 3.2 + 0.75 * math.cos(a)
            b.ball(0.17, (x, -0.42, z), FEATHERS[k], scale=(0.62, 0.3, 2.1), rot=(0, math.degrees(a), 0))
        b.ball(0.18, (side * 3.0, -0.5, 3.05), GOLD)
    return finish(b, fine)


def hotel():
    """Un palace des années vingt, blanc comme une chemise de vacances."""
    w = 8.4
    rng = random.Random(13)
    cream = 0xFBF5E6
    b, fine, top = shell(w, 4, cream, 3.0)
    for floor in range(4):
        z = SHOP + 0.6 + floor * 3.0
        for k in range(4):
            x = (k - 1.5) * 2.0
            b.front(x, z, 1.1, 1.85, WARM if rng.random() < 0.45 else GLASS, y=-0.02)
            b.box(1.4, 0.16, 0.12, (x, -0.08, z + 1.9), 0xE3D3AE)
            b.box(1.5, 0.5, 0.1, (x, -0.26, z - 0.14), 0xE3D3AE)
            for j in range(6):
                fine.cyl(0.05, 0.42, (x - 0.6 + j * 0.24, -0.44, z - 0.04), cream, sides=5)
            b.box(1.5, 0.1, 0.08, (x, -0.46, z + 0.38), cream)
        b.box(w, 0.1, 0.1, (0, -0.05, z + 2.2), 0xE3D3AE)
    b.box(w, 0.5, 0.36, (0, -0.2, top), 0xE3D3AE)
    for k in range(11):
        fine.cyl(0.08, 0.5, (-4 + k * 0.8, -0.3, top + 0.36), cream, sides=6)
    b.box(w, 0.2, 0.12, (0, -0.3, top + 0.86), cream)
    for side in (-1, 1):
        b.cyl(0.05, 2.2, (side * 3.2, 0.2, top + 0.9), STEEL, sides=6)
        flag = [(0, 0), (1.1, 0.08), (1.1, 0.72), (0, 0.66)]
        b.prism(flag, 0.03, (side * 3.2 + 0.04, 0.2, top + 2.4), (0xF2C024, 0x3FA66B)[side > 0])
    b.box(w, 0.12, SHOP - 0.1, (0, -0.06, 0), 0xE3D3AE)
    for k in range(4):
        x = (k - 1.5) * 2.05
        b.front(x, 0.1, 1.4, 2.2, WARM, y=-0.13)
        b.box(0.08, 0.06, 2.2, (x, -0.14, 0.1), WHITE)
    awning(b, 0, w - 0.4, 2.95, (0xF2C024, WHITE))
    b.box(4.4, 0.2, 0.62, (0, -0.16, 2.98), 0x1F4F6B)
    write(b, "HOTEL MAR", 0, 3.08, 0.4, WARM, y=-0.27)
    for side in (-1, 1):
        b.cyl(0.26, 0.5, (side * 3.7, -0.5, 0), WHITE, r2=0.32, sides=8)
        b.ball(0.42, (side * 3.7, -0.5, 0.86), DARK_GREEN)
    return finish(b, fine)


def padaria():
    """La boulangerie, dans une petite maison coloniale jaune."""
    w = 6.3
    rng = random.Random(17)
    b, fine, top = shell(w, 2, 0xF7C948, 3.1)
    for floor in range(2):
        for k in range(3):
            x, z = (k - 1) * 1.95, SHOP + 0.35 + floor * 3.1
            b.box(1.34, 0.1, 2.24, (x, -0.04, z - 0.06), WHITE)
            b.front(x, z, 1.04, 2.0, WARM if rng.random() < 0.4 else 0x4E7B8C, y=-0.1)
            for side in (-1, 1):
                b.box(0.4, 0.06, 2.0, (x + side * 0.86, -0.05, z), 0x3B78C4)
            b.box(1.6, 0.5, 0.1, (x, -0.26, z - 0.14), WHITE)
            b.box(1.6, 0.05, 0.06, (x, -0.48, z + 0.62), 0x3B78C4)
            for j in range(6):
                fine.box(0.03, 0.03, 0.66, (x - 0.72 + j * 0.29, -0.48, z - 0.04), 0x3B78C4)
    tile = 0xC4613A
    b.box(w + 0.1, 0.9, 0.16, (0, -0.2, top), WHITE)
    b.box(w + 0.1, 2.2, 0.14, (0, 0.7, top + 0.66), tile, rot=(28, 0, 0))
    for k in range(12):
        fine.box(0.12, 2.2, 0.1, (-2.9 + k * 0.527, 0.66, top + 0.72), shade(tile, 0.86), rot=(28, 0, 0))
    b.box(w, 0.12, SHOP - 0.1, (0, -0.06, 0), WHITE)
    b.front(-0.75, 0.55, 4.2, 1.8, WARM, y=-0.13)
    goods(fine, "croissant", -0.75, 4.0)
    b.box(1.0, 0.05, 2.35, (2.35, -0.14, 0.05), 0x3B78C4)
    b.front(2.35, 0.9, 0.7, 1.25, GLASS, y=-0.175)
    b.box(w, 0.4, 0.58, (0, -0.2, 2.64), 0x3B78C4)
    write(b, "PADARIA", 0, 2.74, 0.38, WHITE, y=-0.41)
    return finish(b, fine)


# ---------------------------------------------------------------------------- la plage, à la place des façades

HALF = CHUNK / 4  # un morceau de plage fait 10,5 m de long


def parasol(p, x, y, colors, z=0.0, h=2.1, r=1.05, tilt=0):
    """Un parasol à deux couleurs, planté de travers comme il se doit."""
    s = Part("parasol")
    s.cyl(0.03, h, (0, 0, 0), WHITE, sides=5)
    rim = [(r * a, r * b, h - 0.34) for a, b in circle(8, 1, 0.39)]
    for k in range(8):
        a, c = rim[k], rim[(k + 1) % 8]
        s.poly([a, c, (0, 0, h + 0.06)], colors[k % 2])
        s.poly([c, a, (0, 0, h + 0.02)], shade(colors[k % 2], 0.75))
    for vert in s.bm.verts:
        vert.co.x += vert.co.z * math.tan(math.radians(tilt))
    p.join(s.moved((x, y, z)))


def beach_chair(p, x, y, color, turn=0, z=0.0):
    s = Part("chair")
    s.box(0.56, 0.5, 0.05, (0, 0, 0.26), color)
    s.box(0.56, 0.05, 0.62, (0, 0.28, 0.28), color, rot=(-24, 0, 0))
    for side in (-1, 1):
        s.box(0.04, 0.6, 0.04, (side * 0.28, 0.04, 0.44), WHITE)
        s.box(0.04, 0.04, 0.44, (side * 0.28, -0.2, 0), WHITE)
        s.box(0.04, 0.04, 0.44, (side * 0.28, 0.26, 0), WHITE)
    p.join(s.moved((x, y, z), turn))


def bather(p, x, y, suit, skin, hair, turn=0, pose="stand", z=0.0):
    """Quelqu'un à la plage, en short et en débardeur."""
    s = Part("bather")
    s.lathe([(0.0, 0.52), (0.2, 0.5), (0.22, 0.76), (0.19, 1.06), (0.09, 1.22)], (0, 0, 0), [suit, suit, suit, suit], sides=8, scale=(1, 0.75, 1))
    s.ball(0.21, (0, 0, 1.42), skin)
    s.ball(0.22, (0, 0.05, 1.48), hair, scale=(1, 1, 0.9))
    for side in (-1, 1):
        s.cyl(0.075, 0.52, (side * 0.1, 0, 0), skin, sides=6)
        hand = (side * 0.34, -0.1, 1.72) if pose == "reach" else (side * 0.32, -0.04, 0.74)
        s.tube([(side * 0.2, 0, 1.1), hand], 0.05, skin, sides=5)
    p.join(s.moved((x, y, z), turn))


def beach(kind):
    """Dix mètres et demi de plage : le sable, l'écume, la mer jusqu'au bout."""
    rng = random.Random({"parasols": 3, "volley": 4, "posto": 6}[kind])
    b, fine = Part("facade"), Part("fine")
    lift = -0.06
    strip(b, -HALF, HALF, 0, 15, SAND, lift)
    strip(b, -HALF, HALF, 15, 18.4, WET_SAND, lift - 0.02)
    b.poly([(-HALF, 0, 0), (-HALF, 0, lift), (HALF, 0, lift), (HALF, 0, 0)][::-1], 0xD9D3C6)
    for y0, y1, color in ((18.4, 24, SHALLOW), (24, 44, 0x43B3CC), (44, 240, SEA)):
        strip(b, -HALF, HALF, y0, y1, color, lift - 0.06)
    n = 6
    for row, (y, reach) in enumerate(((17.6, 1.5), (22.5, 0.7), (29, 0.8), (39, 1.0))):  # les vagues
        for k in range(n):
            xa, xb = -HALF + k * CHUNK / 2 / n, -HALF + (k + 1) * CHUNK / 2 / n
            wave = lambda x: 0.55 * math.sin(math.tau * (x + HALF) / (CHUNK / 2) + row)
            b.poly([(xa, y + wave(xa), lift + 0.02), (xb, y + wave(xb), lift + 0.02), (xb, y + reach + wave(xb) * 0.6, lift + 0.02), (xa, y + reach + wave(xa) * 0.6, lift + 0.02)], FOAM)
    for _ in range(16):  # des traces de pas
        x, y = rng.uniform(-5, 5), rng.uniform(0.8, 14)
        fine.poly([(x + 0.14 * a, y + 0.08 * c, lift + 0.012) for a, c in circle(6)], shade(SAND, 0.9))
    sets = ((0xE2483D, WHITE), (0xF2C024, 0x3FA66B), (0x3B78C4, WHITE), (0xF58634, 0xF2C024), (0xE83E8C, WHITE), (0x1FA39A, WHITE))
    skins, hairs = (SKIN_TAN, SKIN_DARK, SKIN), (0x2A2027, 0x5A3B2A, 0x2A2027)
    if kind == "parasols":
        for k, (x, y) in enumerate(((-3.7, 2.4), (-0.4, 3.6), (3.2, 2.0), (-2.4, 7.0), (1.6, 7.8), (4.3, 6.4), (-4.4, 11.4), (0.2, 12), (3.8, 11.2))):
            parasol(b, x, y, sets[k % 6], lift, tilt=rng.uniform(-9, 9))
            beach_chair(b if k < 6 else fine, x + 0.55, y - 0.35, sets[(k + 2) % 6][0], rng.uniform(-30, 30), lift)
            if k in (1, 2, 5):
                bather(b, x - 0.8, y - 0.5, sets[(k + 1) % 6][0], skins[k % 3], hairs[k % 3], rng.uniform(-60, 60), z=lift)
            else:  # une serviette
                fine.box(0.7, 1.5, 0.02, (x - 0.7, y - 0.3, lift + 0.01), sets[(k + 3) % 6][0], rot=(0, 0, rng.uniform(-30, 30)))
    elif kind == "volley":
        for x in (-3.4, 3.4):
            b.cyl(0.05, 2.5, (x, 5.2, lift), 0xF2C024, sides=6)
        for k in range(3):
            b.box(6.8, 0.02, 0.05, (0, 5.2, 1.4 + 0.42 * k), WHITE)
        for k in range(13):
            fine.box(0.02, 0.02, 0.84, (-3.2 + k * 0.533, 5.2, 1.4), WHITE)
        for k, (x, y, pose) in enumerate(((-1.6, 3.6, "reach"), (1.5, 3.2, "stand"), (-1.0, 7.0, "stand"), (1.9, 6.8, "reach"))):
            bather(b, x, y, (0xF2C024, 0xF2C024, 0x3B78C4, 0x3B78C4)[k], skins[k % 3], hairs[k % 3], 0 if y > 5 else 180, pose, lift + (0.35 if pose == "reach" else 0))
        b.ball(0.16, (0.3, 4.9, 2.7), WHITE)
        for k, (x, y) in enumerate(((-3.9, 11.4), (0.6, 12.2), (4.2, 10.8))):
            parasol(b, x, y, sets[(k * 2 + 1) % 6], lift, tilt=rng.uniform(-9, 9))
    else:
        b.box(3.4, 2.4, 0.4, (-1.4, 5.0, lift), WHITE)  # le poste de secours
        b.cyl(1.0, 5.2, (-1.4, 5.0, lift), 0xF1EDE2, sides=10)
        b.cyl(1.35, 0.25, (-1.4, 5.0, 3.4), 0xE2483D, sides=10)
        b.cyl(1.25, 1.2, (-1.4, 5.0, 3.65), GLASS, sides=10)
        b.cyl(1.6, 0.3, (-1.4, 5.0, 4.85), 0xE2483D, r2=1.2, sides=10)
        write(b, "7", -1.4, 1.3, 1.5, 0xE2483D, y=3.97)
        b.cyl(0.04, 2.0, (-1.4, 5.0, 5.1), STEEL, sides=5)
        b.prism([(0, 0), (1.1, 0.1), (1.1, 0.7), (0, 0.66)], 0.03, (-1.38, 5.0, 6.4), 0x3FA66B)
        for k in range(4):  # des planches plantées dans le sable
            surfboard(b, 1.7 + k * 0.7, 3.0 + 0.3 * (k % 2), lift, 2.3, sets[k][0], sets[k + 1][0], lean=4, w=0.3)
        bather(b, 1.2, 6.2, 0xE2483D, SKIN_TAN, 0x5A3B2A, 20, z=lift)
        parasol(b, 3.6, 8.8, sets[4], lift, tilt=6)
        beach_chair(b, 4.1, 8.3, sets[2][0], 12, lift)
        for x, y in ((-4.2, 9.5), (-3.2, 10.2)):
            fine.slab([(x - 0.3, y), (x, y - 1.6), (x + 0.3, y), (x, y + 1.6)], 0.3, (0, 0, lift), (0xF58634, 0xF2C024)[x > -4])
    return [[b, fine]]


# ---------------------------------------------------------------------------- mobilier


def palm(seed, height, lean):
    """Un cocotier, le tronc un peu penché vers la mer."""
    rng = random.Random(seed)
    t, bark = Part("tree"), 0xA98A66
    t.box(0.9, 0.9, 0.03, (0, 0, 0), 0x8FA36A)
    trunk = [(lean * (k / 5) ** 2, 0.05 * math.sin(k), height * k / 5) for k in range(6)]
    for k, (a, b) in enumerate(zip(trunk, trunk[1:])):
        t.tube([a, b], 0.16 - 0.014 * k, bark if k % 2 else shade(bark, 0.9), sides=7)
    x, y, z = trunk[-1]
    for k in range(8):  # les palmes, en deux segments
        a = math.tau * k / 8 + rng.uniform(-0.15, 0.15)
        c, s = math.cos(a), math.sin(a)
        rise, reach = rng.uniform(0.3, 0.55), rng.uniform(1.25, 1.55)
        root, mid, tip = (x, y, z), (x + c * reach * 0.55, y + s * reach * 0.55, z + rise), (x + c * reach, y + s * reach, z - 0.32)
        nx, ny, wide = -s, c, 0.24
        color = (0x4FA05A, 0x63B36A)[k % 2]
        left, right = [(mid[0] + nx * wide * j, mid[1] + ny * wide * j, mid[2] - 0.1) for j in (-1, 1)]
        for tri in ([root, left, mid], [root, mid, right], [left, tip, mid], [mid, tip, right]):
            t.poly(tri, color)
            t.poly(tri[::-1], shade(color, 0.72))
    for k in range(4):
        a = k * 1.6
        t.ball(0.12, (x + 0.16 * math.cos(a), y + 0.16 * math.sin(a), z - 0.14), 0x7FAF4A)
    return [t.cull(ground_faces)]


def lamp():
    """Un grand mât d'avenue, quatre globes et deux haut-parleurs qui ne se taisent jamais."""
    p = Part("lamp")
    p.cyl(0.12, 0.4, (0, 0, 0), 0x3E4B5C, r2=0.09, sides=8)
    p.cyl(0.055, 4.5, (0, 0, 0.4), 0x59687A, sides=7)
    for k in range(4):
        a = math.tau * k / 4 + 0.78
        x, y = 0.36 * math.cos(a), 0.36 * math.sin(a)
        p.tube([(0, 0, 4.6), (x, y, 4.86)], 0.03, 0x59687A, sides=4)
        p.ball(0.16, (x, y, 5.0), WARM)
    for side in (-1, 1):
        p.cyl(0.05, 0.24, (0, side * 0.08, 3.5), 0xC9D3DC, r2=0.17, sides=8, rot=(-side * 90, 0, 0))
    return [[p.cull(ground_faces)]]


def coconuts():
    """Le tas de noix de coco vertes du vendeur d'à côté."""
    p = Part("coconuts")
    p.box(0.74, 1.3, 0.12, (0, 0.65, 0), WOOD)
    for layer, (nx, ny) in enumerate(((3, 5), (2, 4), (1, 3))):
        for i in range(nx):
            for j in range(ny):
                at = ((i - (nx - 1) / 2) * 0.24, 0.65 + (j - (ny - 1) / 2) * 0.24, 0.25 + layer * 0.19)
                p.ball(0.135, at, (0x7FB347, 0x93C25A, 0x6A9E3C)[(i + j + layer) % 3], scale=(1, 1, 1.12))
    p.box(0.42, 0.04, 0.32, (0, -0.02, 0.5), YELLOW)
    write(p, "COCO", 0, 0.6, 0.12, 0x2F6B3A, y=-0.045)
    p.box(0.04, 0.04, 0.5, (0, 0.02, 0.1), WOOD)
    return [[p.cull(ground_faces)]]


def bike_rack():
    """Trois vélos en libre-service. Un seul a une selle."""
    p = Part("bikes")
    orange = 0xF58634
    p.box(0.16, 2.3, 0.06, (0.3, 1.15, 0), 0x59687A)
    for k in range(3):
        y = 0.3 + k * 0.8
        for dx in (-0.36, 0.34):  # vus de profil, en travers du trottoir
            ring(p, (dx, y, 0.27), 0.24, 0.026, INK, (90, 0, 0), 12)
        p.tube([(-0.36, y, 0.27), (-0.18, y, 0.72), (0.12, y, 0.66), (0.34, y, 0.27)], 0.025, orange, sides=5)
        p.tube([(-0.18, y, 0.62), (0.0, y, 0.27), (0.12, y, 0.66)], 0.025, orange, sides=5)
        p.tube([(-0.2, y - 0.2, 0.88), (-0.2, y + 0.2, 0.88)], 0.02, INK, sides=5)
        p.box(0.2, 0.26, 0.16, (-0.36, y, 0.62), shade(orange, 0.8))
        if k == 1:
            p.box(0.22, 0.12, 0.06, (0.14, y, 0.74), INK, bevel=0.02)
    return [[p.cull(ground_faces)]]


# ---------------------------------------------------------------------------- véhicules


def rio_taxi():
    """Le taxi jaune à bande bleue."""
    p = Part("taxi")
    length, half, yellow = 4.1, 0.82, 0xF7C61F
    for y in (0.76, length - 0.8):
        for side in (-1, 1):
            wheel(p, side * 0.76, y, 0.31)
    p.box(half * 2, length, 0.56, (0, length / 2, 0.3), yellow, bevel=0.12)
    across(p, [(0.8, 0), (1.45, 0.58), (3.0, 0.62), (3.9, 0.0)], 1.46, (0, 0, 0.84), GLASS_DARK)
    across(p, [(1.4, 0.54), (3.05, 0.58), (2.95, 0.7), (1.55, 0.68)], 1.5, (0, 0, 0.84), yellow)
    for side in (-1, 1):
        for y in (1.1, 2.2, 3.3):
            p.box(0.05, 0.1, 0.56, (side * 0.735, y, 0.84), yellow)
        p.poly([(side * (half + 0.004), y, z) for y, z in ((0.2, 0.54), (3.9, 0.54), (3.9, 0.74), (0.2, 0.74))][:: side], 0x2456A6)
        p.box(0.34, 0.06, 0.15, (side * 0.54, 0.0, 0.62), 0xFFF6D6)
        p.box(0.2, 0.06, 0.18, (side * 0.62, length, 0.6), RED)
    p.box(half * 1.7, 0.05, 0.12, (0, -0.01, 0.4), INK)
    p.box(0.56, 0.24, 0.18, (0, 2.0, 1.52), WHITE, bevel=0.03)
    write(p, "TAXI", 0, 1.56, 0.1, 0x2456A6, y=1.87)
    face(p, 0.34, 1.6, 1.14, 0.14, SKIN_DARK)
    return p.cull(ground_faces)


def surf_van(color):
    """Le vieux minibus rond, trois planches sur le toit et du sable jusque dans le moteur."""
    p = Part("van")
    length, half = 4.2, 0.86
    for y in (0.8, length - 0.85):
        for side in (-1, 1):
            wheel(p, side * 0.78, y, 0.33)
    p.box(half * 2, length, 0.68, (0, length / 2, 0.34), color, bevel=0.14)
    p.box(half * 2 - 0.06, length - 0.16, 0.86, (0, length / 2, 0.98), WHITE, bevel=0.16, top=(0.9, 0.95))
    p.front(-0.37, 1.16, 0.64, 0.48, GLASS_DARK, y=0.02)
    p.front(0.37, 1.16, 0.64, 0.48, GLASS_DARK, y=0.02)
    for side in (-1, 1):
        for k in range(4):
            y = 0.5 + k * 0.92
            quad = [(side * (half - 0.055 - 0.02 * j), a, z) for j, (a, z) in enumerate(((y, 1.18), (y + 0.74, 1.18), (y + 0.74, 1.6), (y, 1.6)))]
            p.poly([(side * 0.845, a, z) for _, a, z in quad][:: side], GLASS_DARK)
        p.cyl(0.13, 0.06, (side * 0.56, 0.03, 0.76), 0xFFF6D6, sides=10, rot=(90, 0, 0))
        p.box(0.12, 0.05, 0.2, (side * 0.7, length, 0.7), RED)
    p.box(half * 2 + 0.04, 0.1, 0.13, (0, 0.0, 0.36), WHITE, bevel=0.02)
    for k in range(3):  # la calandre
        p.front(0, 0.64 + k * 0.1, 0.62, 0.045, shade(color, 0.7), y=-0.01)
    for k, paint in enumerate((0xE83E8C, 0xF2C024, 0x3FA66B)):  # les planches
        x = -0.46 + k * 0.46
        p.slab([(x, 0.3), (x + 0.2, 1.0), (x + 0.2, 2.9), (x, 3.7), (x - 0.2, 2.9), (x - 0.2, 1.0)], 0.07, (0, 0, 1.94 + 0.03 * (k % 2)), paint)
    for y in (1.0, 2.9):
        p.box(1.5, 0.06, 0.06, (0, y, 1.86), INK)
    face(p, 0.36, 0.42, 1.34, 0.15, SKIN_TAN)
    return p.cull(ground_faces)


def rio_bus():
    from newyork import bus

    return bus(0x2FA06A, "RIO 7")


# ---------------------------------------------------------------------------- horizon


def cable_curve(a, b, sag, n=12):
    (x0, z0), (x1, z1) = a, b
    return [(x0 + (x1 - x0) * k / n, z0 + (z1 - z0) * k / n - sag * 4 * (k / n) * (1 - k / n)) for k in range(n + 1)]


def backdrop():
    """Le bout de l'avenue : le Pain de Sucre, son petit frère, le téléphérique, et la baie."""
    p = Part("backdrop")
    far, x = 300, 12
    rng = random.Random(31)
    ridge(p, [(-300, -8), (320, -8), (320, 9), (-300, 9)], far + 46, SEA)
    for _ in range(40):
        cx, cz, w = rng.uniform(-260, 300), rng.uniform(-5, 7), rng.uniform(5, 15)
        ridge(p, [(cx - w, cz), (cx + w, cz), (cx + w * 0.7, cz + 0.6), (cx - w * 0.7, cz + 0.6)], far + 45, 0x6CC7DA)
    hill = lambda pts, y, color: ridge(p, [(x + a, z) for a, z in pts], y, color)
    # Des collines rondes, de plus en plus pâles.
    hill([(110, 6), (300, 6), (282, 34), (250, 52), (222, 48), (196, 62), (168, 58), (140, 36)], far + 44, 0xA9CDC4)
    hill([(-310, 6), (-120, 6), (-136, 30), (-160, 56), (-182, 74), (-204, 66), (-226, 44), (-256, 50), (-290, 30)], far + 43, 0xA0C8BC)
    hill([(-210, 0), (-60, 0), (-74, 22), (-100, 40), (-128, 44), (-160, 30), (-190, 16)], far + 40, 0x7FB59A)
    # Le rocher, d'un seul bloc de granit, et son manteau de forêt.
    rock = [(-44, 0), (46, 0), (43, 30), (38, 62), (31, 88), (21, 107), (8, 117), (-6, 118), (-18, 110), (-28, 92), (-35, 66), (-40, 34)]
    hill(rock, far + 30, 0xA08D80)
    hill([(6, 0), (46, 0), (43, 30), (38, 62), (31, 88), (21, 107), (8, 117), (14, 90), (12, 52)], far + 29, 0x8A786E)
    for a, b0, b1 in ((-20, 24, 84), (-8, 40, 104), (3, 20, 70)):
        hill([(a - 1.4, b0), (a + 0.4, b0), (a + 2.6, b1), (a + 1.2, b1)], far + 28.5, 0x8F7C70)
    hill([(-58, -4), (64, -4), (54, 14), (44, 24), (24, 20), (4, 28), (-16, 21), (-38, 27), (-50, 14)], far + 28, 0x4F9A63)
    hill([(-14, 113), (-5, 121), (6, 121), (15, 112), (4, 115)], far + 27.8, 0x5FA76E)
    # La première colline, où l'on change de cabine.
    hill([(-128, -4), (-40, -4), (-46, 14), (-60, 34), (-78, 46), (-98, 46), (-112, 34), (-122, 14)], far + 24, 0x5FA76E)
    hill([(-84, -4), (-40, -4), (-46, 14), (-60, 34), (-78, 46), (-88, 47), (-76, 28)], far + 23.5, 0x4A8E5C)
    for (a, z), color in (((-88, 46), 0xE9E4D8), ((-4, 118), 0xE9E4D8)):
        hill([(a - 8, z - 2), (a + 8, z - 2), (a + 8, z + 5), (a - 8, z + 5)], far + 22, color)
        hill([(a - 9, z + 5), (a + 9, z + 5), (a + 6, z + 8), (a - 6, z + 8)], far + 21.8, 0xC4613A)
    for dz in (0, 2.2):  # les câbles
        pts = cable_curve((-80, 50 + dz), (-10, 121 + dz), 7)
        for (a0, z0), (a1, z1) in zip(pts, pts[1:]):
            hill([(a0, z0), (a1, z1), (a1, z1 + 0.7), (a0, z0 + 0.7)], far + 21, 0x3A3F4C)
    a, z = cable_curve((-80, 51), (-10, 122), 7)[7]
    hill([(a - 0.5, z), (a + 0.5, z), (a + 0.5, z - 5), (a - 0.5, z - 5)], far + 20.8, 0x3A3F4C)
    hill([(a - 6, z - 12), (a + 6, z - 12), (a + 7, z - 8), (a + 6, z - 4.6), (a - 6, z - 4.6), (a - 7, z - 8)], far + 20.6, 0xF2C024)
    hill([(a - 5, z - 9), (a + 5, z - 9), (a + 5, z - 6), (a - 5, z - 6)], far + 20.4, GLASS_DARK)
    left = -290  # le front de mer
    while left < 300:
        w, h = rng.uniform(9, 17), rng.uniform(9, 26)
        if not -50 < left - x < 52:
            tone = rng.choice((0xF6EFE2, 0xEBDCC6, 0xE3E8E6, 0xF3D9C0))
            ridge(p, [(left, -8), (left + w, -8), (left + w, h), (left, h)], far + 14, tone)
            for k in range(int(h // 5)):
                ridge(p, [(left + 1.2, k * 5 + 1.6), (left + w - 1.2, k * 5 + 1.6), (left + w - 1.2, k * 5 + 3.6), (left + 1.2, k * 5 + 3.6)], far + 13.6, 0xA9C0C6)
        left += w + rng.uniform(0, 2)
    for cx, size, color in ((46, 6, WHITE), (92, 5, WHITE), (-34, 4, 0xF2C024), (150, 7, WHITE)):  # des voiliers
        ridge(p, [(cx - size, 1), (cx + size, 1), (cx + size * 0.7, -1.4), (cx - size * 0.7, -1.4)], far + 12, 0x3E5C76)
        ridge(p, [(cx - size * 0.1, 2), (cx + size * 0.9, 2), (cx - size * 0.1, 3 + size * 2)], far + 11.8, color)
    for cx, cz, size in ((-78, 138, 14), (96, 112, 15), (170, 136, 12), (-170, 122, 13), (52, 152, 10)):
        for k in range(4):
            r = size * (1 - 0.22 * abs(k - 1.5)) * rng.uniform(0.85, 1.1)
            p.ball(r, (cx + (k - 1.5) * size * 1.05, far + 20, cz + rng.uniform(-1, 2)), WHITE, scale=(1.3, 0.5, 0.52))
    beacon = Part("beacon")  # la nuit : les immeubles, les gares du téléphérique, et un feu d'artifice
    glow = lambda cx, cz, s, color: beacon.poly([(cx + s * u, far - 1, cz + s * v) for u, v in circle(6)], color)
    for _ in range(120):
        cx, cz = rng.uniform(-280, 290), rng.uniform(0, 18)
        if not -46 < cx - x < 50:
            glow(cx, cz, 0.9, rng.choice((0xFFE9A8, 0xFFD36B, 0xFFC27A)))
    for a, z in ((-88, 49), (-4, 121)):
        for k in range(7):
            glow(x + a - 7 + k * 2.3, z, 1.1, 0xFFE9A8)
    for cx, cz, r, color in ((62, 128, 26, 0xFF6FB0), (-52, 150, 22, 0xFFD34D), (118, 158, 20, 0x6FE3D0)):
        for k in range(14):
            a = math.tau * k / 14
            for t, s in ((0.45, 0.9), (0.7, 1.3), (1.0, 1.9)):
                glow(cx + r * t * math.cos(a), cz + r * t * math.sin(a), s, color)
    return [[p, beacon]]


# ---------------------------------------------------------------------------- arrivées


def plage():
    """La plage : deux parasols en guise de piliers, et une serviette comme paillasson."""
    p = Part("gate")
    for side, colors in ((-1, (0xE2483D, WHITE)), (1, (0x3B78C4, WHITE))):
        x = side * (PILLAR + 0.12)
        p.cyl(0.34, 0.5, (x, 0.5, 0), SAND, r2=0.12, sides=9)
        p.cyl(0.07, BEAM_Z + 0.2, (x, 0.5, 0), WHITE, sides=7)
        parasol(p, side * 2.5, -0.5, colors, 0, h=2.0, r=0.72, tilt=side * 6)
    p.box(2 * PILLAR + 1.0, 0.16, 0.2, (0, 0.5, BEAM_Z + 0.05), 0x9A6B42)
    for k, dx in enumerate((-1.5, -0.75, 0, 0.75, 1.5)):  # des planches de bois peintes, une par lettre
        color = (0xE2483D, 0xF2C024, 0x3FA66B, 0x3B78C4, 0xE83E8C)[k]
        p.box(0.7, 0.12, 0.98, (dx, 0.3, BEAM_Z + 0.28), color, rot=(0, (-3, 2, -1, 3, -2)[k], 0))
        write(p, "PLAGE"[k], dx, BEAM_Z + 0.48, 0.6, WHITE, y=0.22)
    p.ball(0.62, (0, 0.5, BEAM_Z + 1.98), 0xF2C024, sub=2)  # le soleil
    for k in range(10):
        a = math.tau * k / 10
        p.box(0.16, 0.1, 0.36, (0.86 * math.sin(a), 0.5, BEAM_Z + 1.98 + 0.78 * math.cos(a)), 0xF58634, rot=(0, math.degrees(a), 0), top=(0.2, 1))
    for k in range(5):  # la serviette
        p.box(2.6, 0.28, 0.02, (0, -0.36 + k * 0.28, 0), (0xE83E8C, WHITE)[k % 2])
    return p


def goal():
    """Le match : on entre directement par le but."""
    p = Part("gate")
    post = 0xFDFDFB
    for side in (-1, 1):
        p.cyl(0.09, BEAM_Z + 0.1, (side * PILLAR, 0.1, 0), post, sides=9)
        p.tube([(side * PILLAR, 0.1, BEAM_Z), (side * PILLAR, 1.1, BEAM_Z - 0.1), (side * PILLAR, 2.0, 0)], 0.035, STEEL, sides=5)
    p.tube([(-PILLAR - 0.08, 0.1, BEAM_Z + 0.08), (PILLAR + 0.08, 0.1, BEAM_Z + 0.08)], 0.09, post, sides=9)
    for side in (-1, 1):  # les filets, sur les côtés et le dessus
        for k in range(6):
            y = 0.25 + k * 0.3
            top = BEAM_Z - 0.02 if y < 1.1 else BEAM_Z - 0.1 - (y - 1.1) * 2.95
            p.box(0.015, 0.02, max(0.1, top), (side * PILLAR, y, 0), post)
        for k in range(8):
            z = 0.25 + k * 0.33
            p.box(0.015, min(1.8, 1.0 + (BEAM_Z - z) * 0.34), 0.02, (side * PILLAR, 0.1 + min(1.8, 1.0 + (BEAM_Z - z) * 0.34) / 2, z), post)
    for k in range(13):
        p.box(0.02, 1.0, 0.015, (-1.86 + k * 0.31, 0.6, BEAM_Z - 0.02), post)
    for k in range(4):
        p.box(2 * PILLAR, 0.02, 0.015, (0, 0.3 + k * 0.27, BEAM_Z - 0.02), post)
    p.box(3.2, 0.2, 1.24, (0, 0.3, BEAM_Z + 0.42), 0x1C2333)  # le tableau d'affichage
    for side in (-1, 1):
        p.box(0.09, 0.1, 0.36, (side * 1.1, 0.3, BEAM_Z + 0.12), STEEL)
    write(p, "0 - 0", 0, BEAM_Z + 0.94, 0.56, 0xFFE08A, y=0.19)
    write(p, "89:41", 0, BEAM_Z + 0.56, 0.24, 0x7CF29A, y=0.19)
    p.ball(0.3, (0.0, 0.3, BEAM_Z + 2.02), WHITE, sub=2)
    for a, c in circle(5, 0.2, 0.3):
        p.ball(0.075, (a, 0.12, BEAM_Z + 2.02 + c), INK, scale=(1, 0.5, 1))
    p.box(4.2, 0.12, 0.024, (0, 0.0, 0), WHITE)  # la ligne
    p.box(4.2, 1.6, 0.018, (0, 0.9, 0), 0x5FB35A)  # par-dessus les vagues du trottoir
    return p


def feather_fan(p, x, y, z, r, count, colors, spread=170, depth=0.28, k0=0):
    """Un éventail de plumes."""
    for k in range(count):
        a = math.radians(-spread / 2 + spread * k / (count - 1))
        cx, cz = x + r * 0.6 * math.sin(a), z + r * 0.6 * math.cos(a)
        color = colors[(k + k0) % len(colors)]
        p.ball(r * 0.17, (cx, y, cz), color, scale=(0.62, depth, 2.7), rot=(0, math.degrees(a), 0))
        p.ball(r * 0.085, (x + r * 1.0 * math.sin(a), y - 0.02, z + r * 1.0 * math.cos(a)), shade(color, 1.25), scale=(1, 0.5, 1))


def parade():
    """Le défilé : des plumes de trois mètres, des paillettes, et les tribunes sont pleines."""
    p = Part("gate")
    frame(p, 0x7B4FB0, GOLD, w=0.4, base=GOLD)
    for side in (-1, 1):
        for k in range(8):
            p.ball(0.075, (side * PILLAR, -0.03, 0.42 + k * 0.32), FEATHERS[k % 6], scale=(1, 0.5, 1))
        feather_fan(p, side * PILLAR, 0.3, BEAM_Z + 0.2, 1.15, 7, FEATHERS, 150)
        p.ball(0.17, (side * PILLAR, 0.1, BEAM_Z + 0.24), GOLD)
    feather_fan(p, 0, 0.42, BEAM_Z + 0.9, 1.75, 11, FEATHERS, 176, k0=2)
    p.box(4.1, 0.2, 1.06, (0, 0.2, BEAM_Z + 0.22), GOLD)
    p.box(3.92, 0.2, 0.88, (0, 0.12, BEAM_Z + 0.31), 0xC2246B)
    write(p, "CARNAVAL", 0, BEAM_Z + 0.5, 0.5, WARM, y=0.01)
    for k in range(15):
        for z in (BEAM_Z + 0.24, BEAM_Z + 1.26):
            p.ball(0.05, (-1.96 + k * 0.28, 0.08, z), WARM)
    rng = random.Random(3)
    for _ in range(26):  # des confettis par terre
        cx, cy, s = rng.uniform(-1.9, 1.9), rng.uniform(-0.7, 1.0), rng.uniform(0.04, 0.08)
        p.box(s, s, 0.008, (cx, cy, 0), rng.choice(FEATHERS), rot=(0, 0, rng.uniform(0, 90)))
    return p


gate = lambda make: lambda: [[make().cull(ground_faces)]]

MODELS = {
    "rio/ground": lambda: [ground(False), ground(True)],
    "rio/palm": lambda: [palm(3, 4.6, 0.7), palm(8, 5.1, 0.45)],
    "rio/lamp": lamp,
    "rio/coconuts": coconuts,
    "rio/bike-rack": bike_rack,
    "rio/taxi": lambda: [[rio_taxi()]],
    "rio/surf-van": lambda: [[surf_van(0x4FB8C4)], [surf_van(0xE8694A)]],
    "rio/bus": rio_bus,
    "rio/backdrop": backdrop,
    "rio/facade-tower": balcony_tower,
    "rio/facade-samba": samba_house,
    "rio/facade-hotel": hotel,
    "rio/facade-sucos": juice_bar,
    "rio/facade-boteco": boteco,
    "rio/facade-surf": surf_shop,
    "rio/facade-padaria": padaria,
    "rio/beach-parasols": lambda: beach("parasols"),
    "rio/beach-volley": lambda: beach("volley"),
    "rio/beach-posto": lambda: beach("posto"),
    "arrivals/beach": gate(plage),
    "arrivals/goal": gate(goal),
    "arrivals/parade": gate(parade),
}
