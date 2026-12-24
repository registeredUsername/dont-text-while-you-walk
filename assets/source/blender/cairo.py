"""Le décor du Caire : des immeubles du centre-ville, un café, des lanternes, et les pyramides au bout de la rue.

Même profil de rue que les autres villes (voir street.py). Les commerces sont inventés, leurs enseignes
sont en arabe.
"""

import math
import random
import re

from arrivals import BEAM_Z, PILLAR, board, frame, mat
from newyork import bus, wheel
from obstacles import face
from palette import *
from street import CHUNK, ROAD_Z, across, awning, crossing, goods, pavement, ridge, ring, strip, write
from tokyo import circle
from toykit import Part, ground_faces, shade

STONE_WARM, STONE_PALE, STONE_DARK = 0xE8CFA0, 0xF1E0BC, 0xC9A878
TEAK, BRASS = 0x7A4A2E, 0xD9A53A
GLASSES = (0xE2483D, 0xF2B632, 0x2FA6A0, 0x3B78C4, 0x9A5FB5, 0x3FA66B)

# Des mots arabes en gros pixels, ligne par ligne. Les lettres se lient entre elles : on dessine donc le
# mot entier, et pas lettre par lettre.
ARABIC = {
    "qahwa": "0000000000000000000000001101100/0000000000000000000000001101100/0000000000000000000000000000000/1101100000000000000000000000000/1101100000000000000000000011110/0000000000000000000000000111111/0111100001111000011111000110111/1111110011111100011011100111111/1110110011101100111111000001111/1111110011111111111111111111110/0111110001111111111111111111100/0000000000011100111011000000000/0000001111111000011111100000000/0000001111100000001111000000000",
    "shay": "0000000000001110000000110000/0000000000001110000000110000/0000000000001110000000000000/0000000000001110000110000110/0000011111001110000110000110/0000111111001110000000000000/0000011110001110001100110011/1100000111001110011100110011/1100000011001111111111111111/1110011111000111111111111110/0111111110000000000000000000/0000000000000000000000000000/0011011000000000000000000000/0011011000000000000000000000",
    "koshary": "0000000000000000000000000110000000000011/0000000000000000000000000110000000011111/0000000000000000000000000000000001111100/0000000000000000000000011001100001110000/0000011111000000000000011001100001110000/0000111011000000000000000000011000111000/0000011110000001100001100110111000011100/1110000111000001110011101110111000001100/1100000111000001111111111111111111111100/1111111111000001111111111011111111111000/0111111100000011100000000000000000000000/0000000000011111000000000000000000000000/0011011000011110000000000000000000000000/0011011000000000000000000000000000000000",
    "kutub": "00000000000000000000000011/00000000000000000000011111/00000000000001101101111100/00000000000001101101110000/00000000000000000001110000/00000000000000000000111000/11100000011000011000011100/11100000111100111000011100/11111111111111111111111100/01111111101111111111111100/00000000000000000000000000/00000110000000000000000000/00000110000000000000000000",
    "fawanis": "000000000000000000000000000001100000000000011000/000000000000000000000000000001100000000000011000/000000000000000000000000110001100000000000000000/000000000000000000000000110001100000000000000000/000000000000000000000000000001100000000000111110/000000000000001100000000000001100000000000110111/000000110011001100011000111001100011111000111111/000000110011001100011100111001100111011000011111/111000111111111111111111111001100111111111111111/110000111110111111111111110001100011111111111100/111001110000000000000000000000000000111000000000/111111100000000000110110000000001111111000000000/011111000000000000110110000000001111100000000000",
    "mobile": "00000001100000000110000000000000000000000/00000001100000000110000000000000000000000/00000001100000000110000000000000000000000/00000001100000000110000000000000000000000/00000001100000000110000000000000000000000/00000001100000000110000000000000000000000/00000001100011100110001110011111000011110/00000001110011100110001110011011100011111/11100001111111100111111110011111111111111/11000011111111000011111100001111111111110/11111111000000000000000000000111000000000/01111110001101100000011001111111000000000/00000000001101100000011001111100000000000",
    "attara": "0000000000000000110001110000000000000000/0000000000000000110001110000000000000000/1101100000000000110001110000000000000000/1101100000000000110001110000000000001100/0000000000000000110001110000000000111100/0111100000000000110001110011110000110000/1111110000011000110001110111111000110001/1110111000011100110001111100111000111111/1111111000011100111111111111111111111110/0111110000011100111111111111100111110000/0000000000111000000000000000000000000000/0000000111110000000000000000000000000000/0000000111100000000000000000000000000000",
    "mabrouk": "0000000011000000000000000000000000000000/0000000111000000000000000000000000000000/0000000111000000000000000000000000000000/0000100111000000000000000000000000000000/0000010111000000000000000000000000000000/0001110111000000000000000000000000000000/0000000111000111110000001100011000011110/1100000111001110110000001100011000011111/1111011110001111110000001111111111111111/0111111100000111110000011111111111111110/0000000000000001110000111000000000000000/0000000000011111100111111000011000000000/0000000000011111000111100000011000000000",
    "felouka": "000000000000011000000000011000011000/011011000011111000000000011000011000/011011001111100000000000011000000000/000000001110000000000000011000000000/000000001110000000000000011000111110/000111000111000000000000011000110111/011111000011100011111100011000111111/111011000011100011111100111000011111/111111111111100011111111111111111111/011111111111000001111111111111111100/000000000000000000011100000000000000/000000000000001111111000000000000000/000000000000001111100000000000000000",
}  # fmt: skip
# Dans l'ordre : café, thé, koshary, livres, lanternes, mobile, épices, « félicitations », felouque.


def arabic(p, word, x, z, h, color, y=0.0):
    """Un mot arabe de face, centré en `x`, posé en `z`, haut de `h`."""
    rows = ARABIC[word].split("/")
    k, width = h / len(rows), len(rows[0])
    for r, row in enumerate(rows):
        for run in re.finditer("1+", row):
            w = run.end() - run.start()
            p.front(x + (run.start() + w / 2 - width / 2) * k, z + (len(rows) - 1 - r) * k, w * k, k, color, y=y)


# ---------------------------------------------------------------------------- sol


def ground(crosswalk):
    """Des carreaux couleur sable, et des bordures noires et blanches."""
    walk, line, detail = pavement(150 + crosswalk, paving=(0.86, 0.97), kerb=WHITE)
    road = Part("road")
    strip(road, 2.8, 9.35, 0, CHUNK, 0xFFFFFF, ROAD_Z)
    for k in range(20):
        y0, y1 = k * 1.05, (k + 1) * 1.05
        color = INK if k % 2 else WHITE
        strip(detail, 2.6, 2.8, y0, y1, color, 0.004)
        strip(detail, 9.35, 9.5, y0, y1, color, 0.004)
        detail.poly([(9.345, y1, ROAD_Z), (9.345, y0, ROAD_Z), (9.345, y0, 0.004), (9.345, y1, 0.004)], shade(color, 0.86))
    paint = ROAD_Z + 0.012
    if crosswalk:
        crossing(detail, WHITE)
    for k in range(5):  # il y a des lignes, mais elles sont décoratives
        y0 = 0.8 + k * CHUNK / 5
        if not crosswalk or not 5.4 < y0 < 11.4:
            strip(detail, 6.98, 7.1, y0, y0 + 1.6, 0xE9E4D6, paint)
    y = 15 if crosswalk else 4.4  # un carrelage à étoile devant une porte
    for n, r, color in ((8, 0.46, 0x2FA6A0), (8, 0.3, WHITE), (8, 0.18, 0xC4613A)):
        star = [(-2.12 + (r if k % 2 else r * 0.72) * a, y + (r if k % 2 else r * 0.72) * b, 0.008 + 0.002 * (0.5 - r)) for k, (a, b) in enumerate(circle(n * 2))]
        detail.poly(star, color)
    return [walk, road, line, detail]


# ---------------------------------------------------------------------------- façades

SHOP, FLOOR = 3.3, 2.9


def shell(width, floors, wall, floor=FLOOR):
    b, fine = Part("facade"), Part("fine")
    top = SHOP + floors * floor
    b.box(width, 4, top, (0, 2, 0), wall)
    return b, fine, top


def finish(b, fine):
    hidden = lambda c, n, area: n.y > 0.9 or ground_faces(c, n) or (abs(n.z) > 0.9 and area < 0.004)
    return [[b.cull(hidden), fine.cull(hidden)]]


def dish(b, x, y, z, turn):
    """Une antenne parabolique. Le toit en a une par habitant."""
    s = Part("dish")
    s.cyl(0.03, 0.5, (0, 0, 0), STEEL, sides=5)
    s.cyl(0.1, 0.16, (0, 0, 0.6), WHITE, r2=0.42, sides=10, rot=(62, 0, 0))
    b.join(s.moved((x, y, z), turn))


def roof(b, width, top, rng, wall):
    """Le toit-terrasse : un parapet, des paraboles, un pigeonnier de bois."""
    b.box(width, 0.3, 0.7, (0, 0.1, top), shade(wall, 0.95))
    b.box(width, 0.4, 0.12, (0, 0.05, top + 0.7), shade(wall, 1.06))
    for k in range(3):
        dish(b, -width * 0.36 + k * width * 0.22, 0.8, top + 0.5, rng.uniform(-50, 50))
    x = width * 0.3
    for dx in (-0.5, 0.5):
        b.box(0.1, 0.1, 1.6, (x + dx, 1.4, top), TEAK)
    b.box(1.5, 1.2, 1.1, (x, 1.4, top + 1.6), 0x9A5E3C)
    for k in range(4):
        b.front(x - 0.5 + k * 0.33, top + 1.95, 0.18, 0.24, INK, y=0.79)
    b.box(1.7, 1.4, 0.1, (x, 1.4, top + 2.7), 0xC4613A)


def tall_window(b, fine, x, z, w, h, trim, shutter, rng, arch=False, lit=0.35):
    glass = WARM if rng.random() < lit else rng.choice((0x54788C, 0x6C93A6, 0x3F5E70))
    b.box(w + 0.32, 0.1, h + 0.2, (x, -0.03, z - 0.06), trim)
    b.front(x, z, w, h, glass, y=-0.09)
    fine.front(x, z, 0.06, h, trim, y=-0.1)
    fine.front(x, z + h * 0.68, w, 0.06, trim, y=-0.1)
    if arch:
        b.cyl(w / 2 + 0.16, 0.1, (x, 0.02, z + h + 0.1), trim, sides=14, rot=(90, 0, 0))
        b.cyl(w / 2, 0.12, (x, 0.02, z + h + 0.1), glass, sides=14, rot=(90, 0, 0))
    else:
        b.box(w + 0.5, 0.3, 0.1, (x, -0.13, z + h + 0.14), trim)
    if shutter:
        for side in (-1, 1):
            b.box(w * 0.46, 0.06, h, (x + side * (w * 0.76), -0.07, z), shutter)
            for k in range(3):
                fine.front(x + side * (w * 0.76), z + h * (0.12 + 0.28 * k), w * 0.34, 0.1, shade(shutter, 0.8), y=-0.105)


def railing(b, fine, x, z, w, color=INK, depth=0.62):
    b.box(w, depth, 0.1, (x, -depth / 2, z - 0.1), STONE_PALE)
    b.box(w, 0.05, 0.06, (x, -depth + 0.03, z + 0.78), color)
    for k in range(max(3, round(w / 0.24))):
        n = max(3, round(w / 0.24))
        fine.front(x - w / 2 + (k + 0.5) * w / n, z, 0.035, 0.78, color, y=-depth)
    for side in (-1, 1):  # deux consoles
        across(b, [(0, 0), (-depth * 0.8, 0), (0, -0.45)], 0.14, (x + side * w * 0.36, 0, z - 0.1), STONE_DARK)


def downtown():
    """Un immeuble du centre-ville : pierre blonde, volets verts, et une coupole pour faire Paris."""
    w = 8.4
    rng = random.Random(3)
    b, fine, top = shell(w, 4, STONE_WARM)
    for floor in range(4):
        z = SHOP + 0.35 + floor * FLOOR
        for k in range(4):
            x = (k - 1.5) * 2.02
            tall_window(b, fine, x, z, 0.86, 1.75, STONE_PALE, 0x3F7A5C, rng, arch=floor == 3)
        b.box(w, 0.16, 0.12, (0, -0.08, SHOP + (floor + 1) * FLOOR - 0.06), STONE_PALE)
        if floor in (0, 2):
            for x in (-3.03, 3.03):
                railing(b, fine, x, z, 1.9)
        else:
            railing(b, fine, 0, z, 3.6)
    b.box(w, 0.5, 0.4, (0, -0.2, top), STONE_PALE)
    for k in range(14):
        fine.box(0.18, 0.36, 0.26, (-3.9 + k * 0.6, -0.2, top - 0.26), STONE_DARK)
    b.cyl(1.5, 1.1, (-2.3, 1.2, top + 0.4), STONE_WARM, sides=12)  # la coupole d'angle
    b.lathe([(1.66, 0), (1.6, 0.2), (1.42, 0.8), (0.98, 1.4), (0.36, 1.74), (0.12, 1.8), (0.1, 2.3), (0.0, 2.5)], (-2.3, 1.2, top + 1.5), [STONE_PALE, 0x7C8FA3, 0x8A9DB1, 0x7C8FA3, 0x8A9DB1, BRASS, BRASS], sides=12)
    for k in range(3):
        a = math.radians(-130 + 40 * k)
        b.box(0.44, 0.08, 0.7, (-2.3 + 1.5 * math.cos(a), 1.2 + 1.5 * math.sin(a), top + 0.62), 0x54788C, rot=(0, 0, math.degrees(a) + 90))
    for k in range(2):
        dish(b, 1.2 + k * 1.6, 0.8, top + 0.4, rng.uniform(-40, 40))
    # Au rez-de-chaussée, un magasin de téléphones.
    b.box(w, 0.14, SHOP - 0.1, (0, -0.07, 0), 0x2C4A6B)
    b.front(-0.9, 0.55, 5.6, 1.9, WARM, y=-0.15)
    for k in range(16):
        x, z = -3.4 + (k % 8) * 0.72, 0.72 + 0.86 * (k // 8)
        fine.box(0.32, 0.06, 0.62, (x, -0.2, z), INK)
        fine.front(x, z + 0.07, 0.25, 0.47, GLASSES[(k * 5) % 6], y=-0.24)
    b.box(1.2, 0.05, 2.35, (3.0, -0.15, 0.05), WHITE)
    b.front(3.0, 0.4, 0.9, 1.8, GLASS, y=-0.185)
    b.box(w, 0.5, 0.78, (0, -0.25, 2.6), 0xE2483D)
    arabic(b, "mobile", -1.4, 2.68, 0.6, WHITE, y=-0.51)
    for k in range(3):
        b.box(0.26, 0.05, 0.5, (1.7 + k * 0.46, -0.52, 2.72), INK, bevel=0.02)
        b.front(1.7 + k * 0.46, 2.77, 0.2, 0.4, GLASSES[k], y=-0.55)
    return finish(b, fine)


def lattice(b, fine, x, z, w, h, depth=0.8):
    """Un moucharabieh : voir la rue sans qu'elle vous voie. L'ancêtre du mode privé."""
    y = -depth / 2
    b.box(w, depth, h, (x, y, z), TEAK)
    b.box(w + 0.2, depth + 0.12, 0.14, (x, y, z + h), shade(TEAK, 0.8))
    b.box(w + 0.2, depth + 0.12, 0.14, (x, y, z - 0.14), shade(TEAK, 0.8))
    across(b, [(0, 0), (-depth, 0), (-depth * 0.2, -0.6), (0, -0.6)], w * 0.7, (x, 0, z - 0.14), shade(TEAK, 0.9))
    front = -depth - 0.012
    b.front(x, z + 0.14, w - 0.24, h - 0.28, 0xF0B95A, y=front)
    n, m = round((w - 0.24) / 0.2), round((h - 0.28) / 0.2)
    for i in range(n + 1):
        fine.front(x - (w - 0.24) / 2 + i * (w - 0.24) / n, z + 0.14, 0.06, h - 0.28, TEAK, y=front - 0.008)
    for j in range(m + 1):
        fine.front(x, z + 0.11 + j * (h - 0.28) / m, w - 0.24, 0.06, TEAK, y=front - 0.012)
    b.front(x, z + h * 0.52, w - 0.1, 0.12, TEAK, y=front - 0.016)
    b.box(w * 0.4, 0.04, h * 0.3, (x, front - 0.02, z + h * 0.18), 0xF0B95A)


def old_house():
    """Une vieille maison : pierre rayée, bois ajouré, et des épices plein la porte."""
    w = 8.4
    rng = random.Random(5)
    b, fine, top = shell(w, 3, STONE_PALE, 3.1)
    for k in range(9):  # les assises rouges et blondes
        b.front(0, 0.4 + k * 0.7, w, 0.34, 0xD08A66, y=-0.012)
    for x in (-2.5, 2.5):
        for floor in range(2):
            lattice(b, fine, x, SHOP + 0.7 + floor * 3.1, 2.2, 2.0)
    for floor in range(3):
        tall_window(b, fine, 0, SHOP + 0.6 + floor * 3.1, 0.9, 1.6, STONE_DARK, None, rng, arch=True, lit=0.6)
    for x in (-2.5, 2.5):
        for dx in (-0.55, 0.55):
            tall_window(b, fine, x + dx, SHOP + 6.9, 0.5, 1.3, STONE_DARK, None, rng, arch=True)
    roof(b, w, top, rng, STONE_PALE)
    # Une grande porte en arc, à clous de cuivre.
    b.box(2.3, 0.2, 3.0, (2.6, -0.08, 0), STONE_DARK)
    b.cyl(0.95, 0.12, (2.6, -0.08, 2.0), TEAK, sides=16, rot=(90, 0, 0))
    b.box(1.9, 0.12, 2.0, (2.6, -0.14, 0), TEAK)
    for i in range(4):
        for j in range(5):
            fine.box(0.09, 0.04, 0.09, (2.6 - 0.66 + i * 0.44, -0.21, 0.3 + j * 0.42), BRASS)
    # L'épicier : des sacs, des pyramides, et l'enseigne.
    b.box(5.4, 0.14, SHOP - 0.1, (-1.4, -0.07, 0), TEAK)
    b.front(-1.4, 0.95, 4.9, 1.5, WARM, y=-0.15)
    for k in range(14):
        x, z = -3.6 + (k % 7) * 0.72, 1.0 + 0.72 * (k // 7)
        fine.cyl(0.2, 0.34, (x, -0.26, z), (0xC9D3DC, 0xE8C27A)[k % 2], sides=6)
        fine.cyl(0.21, 0.06, (x, -0.26, z + 0.34), GLASSES[k % 6], sides=6)
    for k in range(7):
        x = -3.7 + k * 0.72
        b.cyl(0.29, 0.4, (x, -0.5, 0), 0xD9C29A, r2=0.33, sides=9)
        b.cyl(0.29, 0.26, (x, -0.5, 0.38), (0xD9362B, 0xF2B632, 0x7A2E4A, 0xF58634, 0x6F9E4A, 0x8A5A3C, 0xE8C27A)[k], r2=0.02, sides=9)
    b.box(5.4, 0.44, 0.72, (-1.4, -0.22, 2.58), 0x2F6B57)
    arabic(b, "attara", -1.4, 2.66, 0.56, WARM, y=-0.45)
    return finish(b, fine)


def flats():
    """Un grand immeuble d'habitation. Chacun a fermé son balcon à sa façon."""
    w = 8.4
    rng = random.Random(8)
    wall = 0xD9BE94
    b, fine, top = shell(w, 6, wall, 2.75)
    curtains = (0xE2483D, 0x2FA6A0, 0xF2B632, 0x3B78C4, 0xF1E0BC, 0x7FB36A, 0xC4613A)
    for floor in range(6):
        z = SHOP + floor * 2.75
        for k, x in enumerate((-2.8, 0, 2.8)):
            b.box(2.3, 0.9, 0.12, (x, -0.45, z), shade(wall, 1.08))
            b.box(2.3, 0.07, 0.86, (x, -0.87, z + 0.1), shade(wall, (0.94, 1.02)[(floor + k) % 2]))
            b.front(x, z + 0.4, 1.7, 1.8, WARM if rng.random() < 0.4 else 0x5C6B70, y=-0.02)
            kind = rng.random()
            color = curtains[(floor * 3 + k * 2) % 7]
            if kind < 0.4:  # un store tendu
                n = 6
                for j in range(n):
                    cx = x - 1.1 + (j + 0.5) * 2.2 / n
                    across(b, [(-0.05, 2.45), (-1.25, 1.85), (-1.25, 1.78), (-0.05, 2.36)], 2.2 / n, (cx, 0, z), color if j % 2 else WHITE)
            elif kind < 0.65:  # un rideau, tiré à moitié
                b.box(1.2, 0.05, 1.5, (x - 0.5, -0.84, z + 0.96), color)
            elif kind < 0.85:  # la lessive
                fine.box(2.2, 0.02, 0.02, (x, -1.05, z + 0.86), INK)
                for j in range(4):
                    fine.box(0.4, 0.03, rng.uniform(0.4, 0.7), (x - 0.8 + j * 0.53, -1.06, z + 0.2), curtains[(j + floor) % 7])
            if rng.random() < 0.4:
                b.box(0.7, 0.3, 0.46, (x + 0.7, -1.05, z + 0.3), 0xDDE1E3)
    roof(b, w, top, rng, wall)
    b.box(w, 0.14, SHOP - 0.1, (0, -0.07, 0), 0xC4613A)  # le vendeur de fruits
    b.front(0, 1.05, w - 0.8, 1.5, WARM, y=-0.15)
    kinds = ((0xF58634, 0.1), (0xF2B632, 0.1), (0x6F9E4A, 0.12), (0xD9362B, 0.09), (0x7A2E4A, 0.09), (0xF7A823, 0.1))
    for k, (color, r) in enumerate(kinds):
        x = -3.5 + k * 1.4
        b.box(1.25, 0.62, 0.62, (x, -0.42, 0), WOOD)
        b.box(1.15, 0.55, 0.1, (x, -0.42, 0.62), shade(color, 0.85))
        for j in range(7):
            (b if j < 4 else fine).ball(r, (x - 0.45 + (j % 4) * 0.3 + 0.15 * (j // 4), -0.55 + 0.2 * (j // 4), 0.78 + 0.1 * (j // 4)), color)
    awning(b, 0, w - 0.2, 3.05, (0x2FA6A0, WHITE))
    return finish(b, fine)


def ahwa():
    """Le café : des miroirs, des chaises cannées, et une partie de tawla qui dure depuis lundi."""
    w = 6.3
    rng = random.Random(11)
    b, fine, top = shell(w, 3, 0xF3D9B1)
    for floor in range(3):
        for k in range(3):
            tall_window(b, fine, (k - 1) * 1.98, SHOP + 0.4 + floor * FLOOR, 0.8, 1.7, WHITE, 0x8A5A3C, rng)
    roof(b, w, top, rng, 0xF3D9B1)
    b.box(w, 0.14, SHOP - 0.1, (0, -0.07, 0), TEAK)
    for k in range(3):
        x = (k - 1) * 1.98
        b.cyl(0.78, 0.06, (x, -0.13, 1.62), WARM, sides=16, rot=(90, 0, 0))
        b.front(x, 0.1, 1.56, 1.52, WARM, y=-0.19)
        fine.box(0.05, 0.04, 2.2, (x, -0.21, 0.1), TEAK)
        fine.box(1.5, 0.04, 0.05, (x, -0.21, 1.6), TEAK)
    b.box(w, 0.46, 0.76, (0, -0.23, 2.56), 0x8E2F2B)
    arabic(b, "qahwa", 0, 2.62, 0.62, WARM, y=-0.47)
    for x in (-1.9, 0.9):  # les petites tables rondes en laiton
        b.cyl(0.03, 0.62, (x, -0.7, 0), INK, sides=5)
        b.cyl(0.27, 0.04, (x, -0.7, 0.62), BRASS, sides=12)
        for dx, dy in ((-0.1, 0.05), (0.09, -0.04)):
            b.cyl(0.045, 0.1, (x + dx, -0.7 + dy, 0.66), 0x9E3F1F, r2=0.055, sides=7)
        for side in (-1, 1):
            cx = x + side * 0.56
            b.box(0.36, 0.36, 0.05, (cx, -0.62, 0.42), 0xE0B676)
            b.box(0.05, 0.36, 0.52, (cx + side * 0.16, -0.62, 0.46), 0xE0B676)
            for sx in (-0.14, 0.14):
                b.box(0.04, 0.32, 0.42, (cx + sx, -0.62, 0), TEAK)
    for x in (-2.8, 2.8):
        hanging_lantern(b, x, -0.6, 2.4, 0.9, GLASSES[0 if x < 0 else 2])
    return finish(b, fine)


def hanging_lantern(p, x, y, z, k, color, chain=0.3):
    """Une lanterne de cuivre ajouré, aux verres de couleur. `z` : son point d'accroche."""
    p.box(0.02, 0.02, chain, (x, y, z - chain), INK)
    base = z - chain - 0.46 * k
    p.lathe([(0.03 * k, 0.0), (0.1 * k, 0.05 * k)], (x, y, base), BRASS, sides=6)
    p.lathe([(0.1 * k, 0.05 * k), (0.17 * k, 0.16 * k), (0.13 * k, 0.32 * k)], (x, y, base), [color, shade(color, 1.2)], sides=6)
    p.lathe([(0.15 * k, 0.32 * k), (0.07 * k, 0.42 * k), (0.0, 0.48 * k)], (x, y, base), BRASS, sides=6)
    for a, b in circle(6):  # les arêtes de cuivre
        cx, cy, dx, dy = x + a * 0.185 * k, y + b * 0.185 * k, -b * 0.014 * k, a * 0.014 * k
        low, high = base + 0.05 * k, base + 0.33 * k
        p.poly([(cx - dx, cy - dy, low), (cx + dx, cy + dy, low), (cx + dx, cy + dy, high), (cx - dx, cy - dy, high)], BRASS)


def lantern_shop():
    """La boutique de lanternes. Elle éclaire la rue à elle toute seule."""
    w = 6.3
    rng = random.Random(13)
    b, fine, top = shell(w, 3, 0xE2B98A)
    for floor in range(1, 3):
        for k in range(3):
            tall_window(b, fine, (k - 1) * 1.98, SHOP + 0.4 + floor * FLOOR, 0.8, 1.7, STONE_PALE, 0x2FA6A0, rng)
    lattice(b, fine, 0, SHOP + 0.55, 3.0, 1.9)
    roof(b, w, top, rng, 0xE2B98A)
    b.box(w, 0.14, SHOP - 0.1, (0, -0.07, 0), 0x5B2F4A)
    b.front(0, 0.3, w - 0.6, 2.2, WARM, y=-0.15)
    for k in range(21):  # des lanternes, du sol au plafond
        x = -2.76 + (k % 7) * 0.92 + 0.2 * (k // 7 % 2)
        row = k // 7
        hanging_lantern(b if row < 2 else fine, x, -0.36 - 0.14 * (row % 2), 2.54 - row * 0.74, 1.0 + 0.24 * ((k * 5) % 3), GLASSES[(k * 7) % 6], chain=0.1 + 0.06 * (k % 3))
    b.box(w, 0.62, 0.76, (0, -0.31, 2.56), 0x2C4A6B)
    arabic(b, "fawanis", 0, 2.64, 0.6, WARM, y=-0.63)
    for x in (-2.6, 2.6):
        hanging_lantern(b, x, -0.95, 3.7, 1.9, GLASSES[1 if x < 0 else 4], chain=0.36)
        b.box(0.05, 0.9, 0.05, (x, -0.5, 3.68), INK)
    return finish(b, fine)


def koshary():
    """Le roi du koshary : des marmites énormes, et une cadence de métronome."""
    w = 6.3
    rng = random.Random(17)
    b, fine, top = shell(w, 4, 0xEFD9C0)
    for floor in range(4):
        for x in (-1.6, 1.6):
            z = SHOP + 0.4 + floor * FLOOR
            tall_window(b, fine, x, z, 1.1, 1.6, WHITE, 0xC4613A, rng)
            if (floor + (x > 0)) % 2:
                railing(b, fine, x, z, 1.8)
    roof(b, w, top, rng, 0xEFD9C0)
    b.box(w, 0.14, SHOP - 0.1, (0, -0.07, 0), 0xE2483D)
    b.front(0, 1.0, w - 0.5, 1.6, WARM, y=-0.15)
    b.box(w - 0.3, 0.6, 0.96, (0, -0.36, 0), 0xF2B632)
    b.box(w - 0.1, 0.7, 0.07, (0, -0.38, 0.96), 0xC9D3DC)
    for k, color in enumerate((0xF0D28A, 0xF7F0DE, 0x7A4A2E, 0xE2483D)):  # pâtes, riz, lentilles, sauce
        x = -2.2 + k * 1.2
        b.cyl(0.42, 0.42, (x, -0.38, 1.03), 0xC9D3DC, sides=12)
        b.cyl(0.38, 0.1, (x, -0.38, 1.42), color, r2=0.16, sides=12)
    for k in range(6):  # la pile de bols
        fine.cyl(0.13, 0.09, (2.6, -0.4, 1.04 + k * 0.1), WHITE, r2=0.17, sides=9)
    cook = (0.4, -0.12)
    b.box(0.5, 0.2, 0.7, (cook[0] + 0.2, cook[1] - 0.1, 1.2), WHITE, bevel=0.06)
    face(b, cook[0] + 0.2, -0.24, 2.12, 0.2, SKIN_TAN)
    b.cyl(0.19, 0.2, (cook[0] + 0.2, -0.2, 2.26), WHITE, r2=0.22, sides=9)
    b.box(w, 0.7, 0.8, (0, -0.35, 2.54), 0xE2483D)
    b.box(w + 0.06, 0.76, 0.08, (0, -0.35, 3.34), 0xF2B632)
    arabic(b, "koshary", 0, 2.62, 0.62, WARM, y=-0.71)
    b.lathe([(0.34, 0), (0.4, 0.06), (0.86, 0.5), (0.98, 0.72), (0.0, 0.94)], (0, -0.7, 3.46), [WHITE, 0x3B78C4, WHITE, 0xF0D28A], sides=14)
    for k in range(9):  # des oignons frits, des pois chiches
        a = k * 0.7
        b.ball(0.09, (0.5 * math.cos(a), -0.7 + 0.42 * math.sin(a), 4.3), (0xC4763A, 0xE8C27A, 0xE2483D)[k % 3])
    return finish(b, fine)


def bookshop():
    """Le bouquiniste. Les livres tiennent les murs, et peut-être l'immeuble."""
    w = 6.3
    rng = random.Random(19)
    b, fine, top = shell(w, 3, 0xCFE0D0)
    for floor in range(3):
        for k in range(3):
            tall_window(b, fine, (k - 1) * 1.98, SHOP + 0.4 + floor * FLOOR, 0.82, 1.7, WHITE, 0x5C7F9A, rng, arch=floor == 2)
        b.box(w, 0.14, 0.12, (0, -0.07, SHOP + (floor + 1) * FLOOR - 0.06), WHITE)
    roof(b, w, top, rng, 0xCFE0D0)
    b.box(w, 0.14, SHOP - 0.1, (0, -0.07, 0), 0x3E5C76)
    b.front(0, 0.3, w - 0.5, 2.2, WARM, y=-0.15)
    covers = (0xE2483D, 0x3B78C4, 0xF2B632, 0x3FA66B, 0x9A5FB5, 0xC4613A, 0xF1E0BC, 0x2FA6A0)
    for shelf in range(4):  # des étagères jusqu'au plafond
        z = 0.3 + shelf * 0.55
        b.box(w - 0.7, 0.24, 0.04, (0, -0.26, z), TEAK)
        x = -2.7
        while x < 2.65:
            t, h = rng.uniform(0.07, 0.15), rng.uniform(0.3, 0.46)
            (b if shelf in (1, 2) else fine).front(x + t / 2, z + 0.04, t, h, rng.choice(covers), y=-0.36)
            x += t + (0.32 if rng.random() < 0.08 else 0.012)
    for x, n in ((-2.6, 9), (-1.9, 6), (2.0, 7), (2.65, 11)):  # et des piles sur le trottoir
        for k in range(n):
            b.box(rng.uniform(0.36, 0.5), rng.uniform(0.3, 0.4), 0.075, (x + rng.uniform(-0.04, 0.04), -0.72, k * 0.077), covers[(k * 3 + n) % 8], rot=(0, 0, rng.uniform(-14, 14)))
    b.box(w, 0.46, 0.74, (0, -0.23, 2.58), 0xF1E0BC)
    arabic(b, "kutub", -0.7, 2.64, 0.58, 0x3E5C76, y=-0.47)
    for k in range(3):
        b.box(0.13, 0.1, 0.48 - 0.06 * k, (1.2 + k * 0.17, -0.5, 2.68), covers[k], rot=(0, 5 * k, 0))
    return finish(b, fine)


# ---------------------------------------------------------------------------- mobilier


def date_palm(seed, height):
    """Un palmier dattier, avec ses régimes."""
    rng = random.Random(seed)
    t, bark = Part("tree"), 0x8E7352
    t.box(1.0, 1.0, 0.03, (0, 0, 0), 0xB08C62)
    for k in range(9):  # le tronc en écailles
        z = k * height / 9
        t.cyl(0.19 - 0.004 * k, height / 9 + 0.02, (0, 0, z), (bark, shade(bark, 0.86))[k % 2], r2=0.225 - 0.004 * k, sides=7)
    for ring_, (count, rise, reach, drop) in enumerate(((7, 0.95, 0.95, 0.25), (9, 0.42, 1.35, -0.45))):
        for k in range(count):
            a = math.tau * (k + 0.5 * ring_) / count + rng.uniform(-0.1, 0.1)
            c, s = math.cos(a), math.sin(a)
            root, mid, tip = (0, 0, height), (c * reach * 0.52, s * reach * 0.52, height + rise), (c * reach, s * reach, height + drop)
            color = (0x5E9150, 0x73A65E)[k % 2]
            left, right = [(mid[0] - s * 0.2 * j, mid[1] + c * 0.2 * j, mid[2] - 0.1) for j in (-1, 1)]
            for tri in ([root, left, mid], [root, mid, right], [left, tip, mid], [mid, tip, right]):
                t.poly(tri, color)
                t.poly(tri[::-1], shade(color, 0.72))
    for k in range(5):
        a = k * 1.26
        t.ball(0.13, (0.3 * math.cos(a), 0.3 * math.sin(a), height - 0.3), (0xC4613A, 0xB5502E)[k % 2], scale=(0.8, 0.8, 1.5))
    return [t.cull(ground_faces)]


def lamp():
    """Un mât de fonte et sa grosse lanterne de cuivre."""
    p = Part("lamp")
    p.cyl(0.16, 0.4, (0, 0, 0), INK, r2=0.09, sides=8)
    p.cyl(0.055, 3.5, (0, 0, 0.4), INK, sides=6)
    p.tube([(0, 0, 3.7), (-0.1, 0, 4.0), (-0.42, 0, 4.08), (-0.6, 0, 3.96)], 0.035, INK, sides=5)
    hanging_lantern(p, -0.6, 0, 3.98, 1.9, WARM, chain=0.12)
    return [[p.cull(ground_faces)]]


def water_jars():
    """Des jarres d'eau fraîche, pour qui passe. Il y a un gobelet, attaché quand même."""
    p, clay = Part("jars"), 0xC98A5E
    p.box(0.62, 1.6, 0.5, (0, 0.8, 0), 0xF1E0BC)
    p.box(0.68, 1.66, 0.08, (0, 0.8, 0.5), 0x2FA6A0)
    for k in range(5):
        p.front(-0.2 + 0.1 * k, 0.14, 0.07, 0.24, (0x3B78C4, WHITE)[k % 2], y=-0.004)
    for y in (0.4, 1.2):
        p.lathe([(0.1, 0.0), (0.27, 0.26), (0.24, 0.5), (0.13, 0.64), (0.17, 0.72)], (0, y, 0.58), [shade(clay, 0.92), clay, shade(clay, 1.06), clay], sides=10)
        p.cyl(0.18, 0.04, (0, y, 1.3), TEAK, sides=10)
    p.cyl(0.05, 0.12, (0.26, 0.76, 0.58), 0xC9D3DC, sides=7)
    return [[p.cull(ground_faces)]]


def cat(p, x, y, z, fur, k=1.0, turn=0, white=False):
    """Un chat assis, très digne."""
    c = Part("cat")
    c.lathe([(0.13, 0.0), (0.15, 0.1), (0.1, 0.3), (0.06, 0.36)], (0, 0, 0), fur, sides=8, scale=(0.9, 1.15, 1))
    c.ball(0.095, (0, -0.05, 0.42), fur, scale=(1.05, 1, 0.95))
    for side in (-1, 1):
        c.cyl(0.036, 0.075, (side * 0.055, -0.03, 0.48), fur, r2=0.003, sides=4)
        c.box(0.018, 0.012, 0.026, (side * 0.036, -0.142, 0.42), INK)
        c.box(0.05, 0.08, 0.03, (side * 0.055, -0.13, 0), WHITE if white else shade(fur, 0.9))
    c.tube([(0.1, 0.1, 0.03), (0.2, 0.02, 0.03), (0.16, -0.1, 0.03)], 0.026, fur, sides=5)
    for vert in c.bm.verts:
        vert.co *= k
    p.join(c.moved((x, y, z), turn))


def cat_corner():
    """Trois chats sur des cageots. C'est leur trottoir, ils te tolèrent."""
    p = Part("cats")
    for x, y, z, w in ((0, 0.3, 0, 0.62), (0.02, 1.02, 0, 0.62), (0, 0.62, 0.36, 0.56)):
        p.box(w, 0.6, 0.34, (x, y, z), WOOD)
        for k in range(3):
            p.box(w + 0.02, 0.62, 0.05, (x, y, z + 0.05 + k * 0.11), shade(WOOD, 0.86))
    cat(p, -0.02, 0.56, 0.72, 0xE58A3C, 1.1, -30, True)
    cat(p, 0.08, 0.14, 0.36, 0x4A4550, 1.0, 20)
    cat(p, -0.06, 1.2, 0.36, 0xF1E9D8, 1.0, 140)
    return [[p.cull(ground_faces)]]


def newsstand():
    """Le kiosque à journaux, ses magazines pendus comme du linge."""
    p = Part("stand")
    p.box(0.92, 1.9, 2.2, (0, 0.95, 0), 0x2FA6A0)
    p.box(1.12, 2.1, 0.12, (0, 0.95, 2.2), 0xF2B632)
    p.box(0.96, 1.94, 0.3, (0, 0.95, 2.32), 0xE2483D)
    x = -0.468  # côté trottoir
    side = lambda y0, y1, z0, z1, color, lift=0.0: p.poly([(x - lift, y1, z0), (x - lift, y0, z0), (x - lift, y0, z1), (x - lift, y1, z1)], color)
    side(0.15, 1.75, 0.95, 2.05, WARM)
    p.box(0.3, 1.7, 0.06, (x - 0.12, 0.95, 0.9), WOOD)
    for k in range(10):
        y, z = 0.24 + (k % 5) * 0.32, 1.5 - 0.5 * (k // 5)
        side(y, y + 0.24, z, z + 0.4, GLASSES[(k * 5) % 6], 0.02 + 0.004 * k)
        side(y + 0.04, y + 0.2, z + 0.26, z + 0.34, WHITE, 0.07)
    for k in range(6):  # et face au joueur
        fx, fz = -0.3 + (k % 3) * 0.3, 1.45 - 0.55 * (k // 3)
        p.box(0.24, 0.03, 0.42, (fx, -0.02, fz), GLASSES[(k * 7 + 1) % 6])
        p.front(fx, fz + 0.28, 0.18, 0.08, WHITE, y=-0.04)
    return [[p.cull(ground_faces)]]


def night_lights():
    """Des ampoules en travers de la rue, et une lanterne au milieu, plus grosse qu'une voiture."""
    p = Part("lights")
    x0, x1, n = -2.7, 11.6, 18
    point = lambda t: (x0 + (x1 - x0) * t, 7.0 - 1.2 * 4 * t * (1 - t))
    for k in range(n):
        (xa, za), (xb, zb) = point(k / n), point((k + 1) / n)
        p.poly([(xa, 0, za - 0.03), (xb, 0, zb - 0.03), (xb, 0, zb), (xa, 0, za)], INK)
        color = (0xE2483D, WARM, 0x2FA6A0, WARM, 0x3B78C4, WARM)[k % 6]
        p.ball(0.1, ((xa + xb) / 2, 0, (za + zb) / 2 - 0.13), color)
    x, z = point(0.56)
    hanging_lantern(p, x, 0, z, 3.0, 0xE2483D, chain=0.2)
    return [[p]]


# ---------------------------------------------------------------------------- véhicules


def white_taxi():
    """Le taxi blanc à damier noir."""
    p = Part("taxi")
    length, half = 4.1, 0.82
    for y in (0.76, length - 0.8):
        for side in (-1, 1):
            wheel(p, side * 0.76, y, 0.31)
    p.box(half * 2, length, 0.54, (0, length / 2, 0.3), WHITE, bevel=0.09)
    across(p, [(0.98, 0), (1.5, 0.56), (3.2, 0.58), (3.75, 0.0)], 1.44, (0, 0, 0.84), GLASS_DARK)
    across(p, [(1.45, 0.52), (3.25, 0.54), (3.15, 0.67), (1.6, 0.65)], 1.5, (0, 0, 0.84), WHITE)
    for side in (-1, 1):
        for y in (1.24, 2.35, 3.45):
            p.box(0.05, 0.1, 0.54, (side * 0.725, y, 0.84), WHITE)
        for k in range(12):  # le damier, sur deux rangs
            for j in range(2):
                if (k + j) % 2:
                    y, z = 0.22 + k * 0.305, 0.52 + j * 0.1
                    quad = [(side * (half + 0.004), a, c) for a, c in ((y, z), (y + 0.305, z), (y + 0.305, z + 0.1), (y, z + 0.1))]
                    p.poly(quad[::side], INK)
        p.box(0.34, 0.06, 0.16, (side * 0.54, 0.0, 0.6), 0xFFF6D6)
        p.box(0.2, 0.06, 0.18, (side * 0.62, length, 0.6), RED)
    p.box(half * 1.6, 0.05, 0.12, (0, -0.01, 0.42), INK)
    p.box(0.6, 0.24, 0.18, (0, 2.1, 1.5), YELLOW, bevel=0.03)
    write(p, "TAXI", 0, 1.54, 0.1, INK, y=1.97)
    face(p, 0.34, 1.66, 1.12, 0.14, SKIN_TAN)
    return p.cull(ground_faces)


def microbus():
    """Le minibus qui s'arrête partout, sauf aux arrêts."""
    p = Part("van")
    length, half = 4.6, 0.86
    for y in (0.85, length - 0.9):
        for side in (-1, 1):
            wheel(p, side * 0.78, y, 0.33)
    p.box(half * 2, length, 1.5, (0, length / 2, 0.36), WHITE, bevel=0.12)
    p.box(half * 2 + 0.01, length - 0.3, 0.26, (0, length / 2, 0.62), 0x3B78C4)
    p.box(half * 1.9, length - 0.2, 0.24, (0, length / 2 + 0.05, 1.84), WHITE, bevel=0.06, top=(0.92, 0.96))
    p.front(0, 1.22, 1.5, 0.56, GLASS_DARK, y=-0.004)
    for side in (-1, 1):
        for k in range(4):
            y = 0.5 + k * 1.0
            quad = [(side * (half + 0.004), a, c) for a, c in ((y, 1.2), (y + 0.84, 1.2), (y + 0.84, 1.72), (y, 1.72))]
            p.poly(quad[::side], GLASS_DARK if k % 3 else WARM)
        p.box(0.3, 0.06, 0.2, (side * 0.6, 0.0, 0.72), 0xFFF6D6)
        p.box(0.12, 0.05, 0.34, (side * 0.76, length, 0.8), RED)
    p.box(half * 2, 0.08, 0.16, (0, 0.0, 0.36), 0x59687A)
    for k in range(3):  # tout ce qui n'est pas rentré à l'intérieur
        p.box((0.7, 0.5, 0.9)[k], (0.8, 0.6, 0.5)[k], (0.4, 0.55, 0.3)[k], ((-0.3, 0.35, 0.05)[k], (1.5, 2.3, 3.3)[k], 2.06), (0xC4613A, 0x2FA6A0, 0xF2B632)[k], bevel=0.04)
    face(p, 0.4, 0.4, 1.4, 0.16, SKIN_TAN)
    return p.cull(ground_faces)


def old_car(paint):
    from newyork import car

    return car(paint, False)


# ---------------------------------------------------------------------------- horizon


# Position, demi-largeur, hauteur, côté soleil, côté ombre, assises, et ce qu'il reste du parement.
PYRAMIDS = (
    (4, 104, 152, 0xEFC677, 0xC08F4C, 15, None),
    (-118, 84, 128, 0xEDC981, 0xC49653, 12, 0xF7E8C4),
    (140, 52, 74, 0xEFC677, 0xC08F4C, 8, None),
)


def pyramid(p, x, half, height, y, light, dark, courses=9, cap=None, base=0):
    """Une pyramide de trois quarts : une face au soleil, une face à l'ombre, et ses assises."""
    edge = x + half * 0.28  # l'arête du milieu
    ridge(p, [(x - half, base), (edge, base), (x, base + height)], y, light)
    ridge(p, [(edge, base), (x + half, base), (x, base + height)], y, dark)
    for k in range(1, courses):
        t = k / courses
        z = base + height * t
        left, mid, right = x - half * (1 - t), x + half * 0.28 * (1 - t), x + half * (1 - t)
        ridge(p, [(left, z), (mid, z), (mid, z + height * 0.012), (left, z + height * 0.012)], y - 0.4, shade(light, 0.93))
        ridge(p, [(mid, z), (right, z), (right, z + height * 0.012), (mid, z + height * 0.012)], y - 0.4, shade(dark, 0.93))
    if cap:  # le reste du parement lisse, au sommet
        t = 0.76
        z = base + height * t
        left, mid, right = x - half * (1 - t) * 1.06, x + half * 0.28 * (1 - t), x + half * (1 - t) * 1.06
        ridge(p, [(left, z), (left + half * 0.05, z - 2), (mid, z + 1.5), (x, base + height)], y - 0.8, cap)
        ridge(p, [(mid, z + 1.5), (right - half * 0.05, z - 2), (right, z), (x, base + height)], y - 0.8, shade(cap, 0.86))


def minaret(p, x, h, y, color, base=0):
    """Une tour fine à balcons, coiffée d'un bulbe."""
    trim = shade(color, 1.1)
    ridge(p, [(x - 3.6, base), (x + 3.6, base), (x + 3.4, base + h * 0.5), (x - 3.4, base + h * 0.5)], y, color)
    ridge(p, [(x - 2.4, base + h * 0.5), (x + 2.4, base + h * 0.5), (x + 2.2, base + h * 0.8), (x - 2.2, base + h * 0.8)], y, shade(color, 0.96))
    for t, w in ((0.5, 4.8), (0.8, 3.6)):
        ridge(p, [(x - w, base + h * t), (x + w, base + h * t), (x + w * 0.8, base + h * t - 2.4), (x - w * 0.8, base + h * t - 2.4)], y - 0.3, trim)
    ridge(p, [(x - 1.6, base + h * 0.8), (x + 1.6, base + h * 0.8), (x + 1.4, base + h * 0.88), (x + 2.2, base + h * 0.92), (x + 1.2, base + h * 0.97), (x, base + h * 1.06), (x - 1.2, base + h * 0.97), (x - 2.2, base + h * 0.92), (x - 1.4, base + h * 0.88)], y - 0.2, trim)


def backdrop():
    """Le bout de la rue : trois pyramides, le Nil et ses voiles, des toits, des coupoles, des palmiers."""
    p = Part("backdrop")
    far, x = 300, 14
    rng = random.Random(41)
    sand, dune = 0xEBCB8E, 0xDDB878
    ridge(p, [(-320, 0), (330, 0), (330, 16), (250, 24), (150, 18), (60, 25), (-40, 19), (-130, 26), (-230, 18), (-320, 24)], far + 46, sand)
    for cx, half, height, light, dark, courses, cap in PYRAMIDS:
        pyramid(p, x + cx, half, height, far + 44 + cx / 100, light, dark, courses, cap, 8)
    ridge(p, [(-320, -4), (330, -4), (330, 12), (210, 17), (110, 11), (20, 16), (-90, 11), (-190, 18), (-320, 12)], far + 40, dune)
    left = -300  # la ville, au pied
    while left < 310:
        w, h = rng.uniform(10, 21), rng.uniform(12, 34)
        gap = -30 < left - x < 34
        if gap:
            h *= 0.45
        tone = rng.choice((0xD9BE94, 0xE6D2AC, 0xCBA97C, 0xDCC6A4))
        ridge(p, [(left, -8), (left + w, -8), (left + w, h), (left, h)], far + 28, tone)
        for k in range(int(h // 6)):
            for j in range(int(w // 4.6)):
                if rng.random() < 0.7:
                    cx, cz = left + 1.6 + j * 4.4, k * 6 + 2
                    ridge(p, [(cx, cz), (cx + 1.9, cz), (cx + 1.9, cz + 2.6), (cx, cz + 2.6)], far + 27.6, shade(tone, 0.8))
        left += w + rng.uniform(-1, 2)
    for cx, r, color in ((-74, 13, 0xD6BD96), (78, 15, 0xD0B48A), (-168, 11, 0xD6BD96), (186, 12, 0xD6BD96)):  # les coupoles
        ridge(p, [(cx - r * 1.2, 8), (cx + r * 1.2, 8), (cx + r * 1.2, 26), (cx - r * 1.2, 26)], far + 24, shade(color, 0.96))
        dome = [(cx - r, 26), (cx + r, 26), (cx + r * 0.98, 26 + r * 0.5), (cx + r * 0.7, 26 + r * 0.96), (cx + r * 0.2, 26 + r * 1.3), (cx, 26 + r * 1.5), (cx - r * 0.2, 26 + r * 1.3), (cx - r * 0.7, 26 + r * 0.96), (cx - r * 0.98, 26 + r * 0.5)]
        ridge(p, dome, far + 23.6, color)
        ridge(p, dome[1:6] + [(cx + r * 0.25, 26)], far + 23.4, shade(color, 0.88))
    for cx, h in ((-92, 74), (-54, 66), (58, 78), (98, 70), (-150, 60), (168, 64)):
        minaret(p, cx, h, far + 22, 0xDEC59C)
    # Le Nil, en bas, et deux felouques.
    ridge(p, [(-320, -8), (330, -8), (330, 3), (-320, 3)], far + 14, 0x5E9FB3)
    for _ in range(26):
        cx, cz, w = rng.uniform(-260, 280), rng.uniform(-6, 2), rng.uniform(5, 13)
        ridge(p, [(cx - w, cz), (cx + w, cz), (cx + w * 0.7, cz + 0.6), (cx - w * 0.7, cz + 0.6)], far + 13.6, 0x8FC2CE)
    for cx, k, lean in ((-16, 1.0, 1), (40, 0.8, -1), (118, 0.9, 1), (-128, 0.8, -1)):
        ridge(p, [(cx - 8 * k, 0), (cx + 8 * k, 0), (cx + 10 * k, 2.4 * k), (cx - 9 * k, 2.4 * k)], far + 12, 0x7A4A2E)
        ridge(p, [(cx - lean * 6 * k, 3 * k), (cx + lean * 7 * k, 5 * k), (cx + lean * 2 * k, 27 * k)], far + 11.8, 0xFBF5E6)
        ridge(p, [(cx - lean * 6 * k, 3 * k), (cx - lean * 5.2 * k, 3 * k), (cx + lean * 2.6 * k, 28 * k), (cx + lean * 2 * k, 28 * k)], far + 11.6, 0x7A4A2E)
    for _ in range(20):  # des palmiers sur la rive
        cx = rng.uniform(-240, 260)
        if abs(cx - x) < 22:
            continue
        h = rng.uniform(13, 21)
        ridge(p, [(cx - 0.6, 2), (cx + 0.6, 2), (cx + 0.4, h), (cx - 0.4, h)], far + 13, 0x8E7352)
        for k in range(7):
            a = math.pi * (k / 6) * 1.15 - 0.24
            tip = (cx + 6.4 * math.cos(a), h + 3.6 * math.sin(a) - 0.6)
            ridge(p, [(cx - 0.3, h), (cx + 3.4 * math.cos(a), h + 3.4 * math.sin(a) + 1), tip, (cx + 3.0 * math.cos(a), h + 2.0 * math.sin(a))], far + 12.8, 0x5E9150)
    for cx, cz, size in ((-40, 158, 9), (130, 132, 11), (-200, 138, 10)):
        for k in range(4):
            r = size * (1 - 0.22 * abs(k - 1.5)) * rng.uniform(0.85, 1.1)
            p.ball(r, (cx + (k - 1.5) * size * 1.1, far + 30, cz + rng.uniform(-1, 1)), 0xFFF7E8, scale=(1.5, 0.5, 0.32))
    beacon = Part("beacon")  # le soir : les pyramides éclairées, et mille fenêtres
    glow = lambda cx, cz, s, color: beacon.poly([(cx + s * a, far - 1, cz + s * b) for a, b in circle(6)], color)
    for _ in range(150):
        cx, cz = rng.uniform(-280, 300), rng.uniform(2, 24)
        if abs(cx - x) > 26 or cz < 9:
            glow(cx, cz, 0.95, rng.choice((0xFFE9A8, 0xFFD36B, 0xFFC27A, 0x9CE8D4)))
    for cx, h in ((-92, 74), (-54, 66), (58, 78), (98, 70)):
        for t in (0.5, 0.8):
            for k in range(3):
                glow(cx - 3 + k * 3, h * t, 0.9, 0x9CF0C0)
    for cx, half, height, *_ in PYRAMIDS:  # des projecteurs, au pied
        ridge(beacon, [(x + cx - half, 9), (x + cx + half * 0.28, 9), (x + cx, 9 + height)], far + 42, 0x33230C)
        ridge(beacon, [(x + cx - half * 0.72, 9), (x + cx + half * 0.2, 9), (x + cx - half * 0.1, 9 + height * 0.55)], far + 41.8, 0x1F1507)
    return [[p, beacon]]


# ---------------------------------------------------------------------------- arrivées


def tea():
    """Le thé, enfin : un verre de deux mètres, de la menthe, et bien trop de sucre."""
    p = Part("gate")
    sugar = 0xFDFAF2
    for side in (-1, 1):  # les piliers sont des morceaux de sucre
        for k in range(5):
            dx = 0.03 * math.sin(k * 2.2 + side)
            p.box(0.62, 0.62, 0.56, (side * PILLAR + dx, 0.36, k * 0.565), shade(sugar, 1.0 if k % 2 else 0.95), bevel=0.05, rot=(0, 0, 6 * math.sin(k * 1.7)))
    p.box(2 * PILLAR + 1.0, 0.8, 0.14, (0, 0.36, BEAM_Z + 0.08), BRASS)
    p.box(2.3, 0.16, 1.16, (-0.95, 0.2, BEAM_Z + 0.3), BRASS)
    p.box(2.16, 0.16, 1.02, (-0.95, 0.12, BEAM_Z + 0.37), 0x2F6B57)
    arabic(p, "shay", -0.95, BEAM_Z + 0.46, 0.84, WARM, y=0.03)
    x, z = 1.15, BEAM_Z + 0.24
    glass = [(0.44, 0.0), (0.4, 0.3), (0.42, 0.7), (0.56, 1.3)]
    p.lathe(glass, (x, 0.36, z), [0xB5432A, 0xC4522E, 0xCF5F34], sides=14)
    p.lathe([(0.56, 1.3), (0.59, 1.62)], (x, 0.36, z), 0xF4E9E0, sides=14)
    p.cyl(0.55, 0.02, (x, 0.36, z + 1.3), 0xD9713E, sides=14)
    ring(p, (x, 0.36, z + 1.62), 0.58, 0.03, BRASS, sides=14)
    for k in range(7):  # la menthe
        a = k * 0.9
        p.ball(0.17, (x + 0.24 * math.cos(a), 0.36 + 0.2 * math.sin(a), z + 1.62 + 0.13 * (k % 3)), (0x4F9A55, 0x63AD62)[k % 2], scale=(1.2, 0.6, 0.8), rot=(0, 40 * math.cos(a), 0))
    for k in range(3):
        p.ball(0.13 - 0.02 * k, (x - 0.2 + 0.12 * (-1) ** k, 0.36, z + 2.2 + 0.26 * k), WHITE)
    mat(p, 0x9E2F24, 2.6)
    for k in range(6):
        p.box(0.2, 1.12, 0.032, (-1.1 + k * 0.44, 0.2, 0), (0x2FA6A0, BRASS)[k % 2])
    return p


def felucca():
    """La felouque : une grande voile penchée au-dessus du ponton."""
    p = Part("gate")
    for side in (-1, 1):  # les pieux du ponton
        p.cyl(0.17, BEAM_Z + 0.2, (side * PILLAR, 0.3, 0), TEAK, r2=0.14, sides=8)
        for z in (0.5, 1.9):
            ring(p, (side * PILLAR, 0.3, z), 0.18, 0.035, 0xE9D9B6, sides=9)
        p.cyl(0.13, 0.7, (side * 2.35, -0.5, 0), TEAK, sides=7)
        p.ball(0.14, (side * 2.35, -0.5, 0.7), WHITE)
    hull = [(-2.7, 0.62), (-2.2, 0.1), (-1.4, -0.12), (1.4, -0.12), (2.3, 0.14), (2.9, 0.74), (2.4, 0.62), (-2.2, 0.52)]
    p.prism(hull, 0.9, (0, -0.1, BEAM_Z + 0.24), 0x2FA6A0, side=TEAK)
    p.box(4.6, 0.95, 0.09, (0.05, 0.36, BEAM_Z + 0.76), 0xF2B632)
    arabic(p, "felouka", 0, BEAM_Z + 0.2, 0.48, WHITE, y=-0.115)
    base = BEAM_Z + 0.85
    p.cyl(0.07, 2.0, (-0.3, 0.4, base), TEAK, sides=7)
    p.tube([(-2.0, 0.34, base + 0.1), (0.9, 0.34, base + 3.1)], 0.055, TEAK, sides=6)
    sail = [(-1.9, base + 0.22), (1.9, base + 0.34), (0.9, base + 3.0)]
    p.poly([(a, 0.3, b) for a, b in sail], 0xFBF5E6)
    p.poly([(a, 0.32, b) for a, b in sail[::-1]], 0xE9DFC8)
    for t in (0.33, 0.6):  # les coutures de la voile
        a = (sail[0][0] + (sail[2][0] - sail[0][0]) * t, sail[0][1] + (sail[2][1] - sail[0][1]) * t)
        b = (sail[1][0] + (sail[2][0] - sail[1][0]) * t, sail[1][1] + (sail[2][1] - sail[1][1]) * t)
        ridge(p, [(a[0], a[1]), (b[0], b[1]), (b[0], b[1] + 0.05), (a[0], a[1] + 0.05)], 0.28, 0xD9C9A4)
    for k in range(7):  # les planches du ponton
        p.box(3.4, 0.24, 0.03, (0, -0.6 + k * 0.28, 0), (WOOD, shade(WOOD, 0.88))[k % 2])
    return p


def wedding():
    """Le mariage : une arche de fleurs, des ampoules partout, et « félicitations » en grand."""
    p = Part("gate")
    rng = random.Random(6)
    petals = (0xF39BB0, WHITE, 0xF9D3DC, 0xE83E8C)
    for side in (-1, 1):
        p.box(0.34, 0.5, BEAM_Z + 0.1, (side * PILLAR, 0.3, 0), WHITE)
        p.box(0.5, 0.66, 0.24, (side * PILLAR, 0.3, 0), BRASS)
        for k in range(15):
            a, z = k * 1.4, 0.36 + k * 0.17
            p.ball(rng.uniform(0.11, 0.17), (side * PILLAR + 0.2 * math.cos(a), 0.24 + 0.24 * math.sin(a), z), petals[k % 4])
            if k % 3 == 0:
                p.ball(0.1, (side * PILLAR - 0.22 * math.cos(a), 0.0, z + 0.05), 0x5FA76E, scale=(1.3, 0.6, 0.7))
    for k in range(23):
        t = k / 22
        x, z = -2.15 + 4.3 * t, BEAM_Z + 0.12 + 0.1 * math.sin(k * 1.9)
        p.ball(rng.uniform(0.15, 0.22), (x, 0.2 + 0.08 * math.cos(k * 2.3), z), petals[(k * 3) % 4])
    p.box(4.0, 0.16, 1.14, (0, 0.2, BEAM_Z + 0.36), BRASS)
    p.box(3.84, 0.16, 0.98, (0, 0.12, BEAM_Z + 0.44), 0x8E2F5C)
    arabic(p, "mabrouk", 0, BEAM_Z + 0.52, 0.84, WARM, y=0.03)
    for k in range(17):
        for z in (BEAM_Z + 0.36, BEAM_Z + 1.5):
            p.ball(0.048, (-1.98 + k * 0.2475, 0.08, z), WARM)
    z = BEAM_Z + 2.0  # deux alliances
    for dx, tilt in ((-0.3, -14), (0.3, 14)):
        ring(p, (dx, 0.2, z), 0.42, 0.07, 0xF2C94C, (90, 0, tilt), 18)
    p.cyl(0.12, 0.16, (-0.44, 0.2, z + 0.44), 0xBFEFF8, r2=0.2, sides=6, rot=(0, -14, 0))
    p.cyl(0.2, 0.1, (-0.48, 0.2, z + 0.6), 0xDDF7FB, r2=0.12, sides=6, rot=(0, -14, 0))
    for side in (-1, 1):  # des guirlandes d'ampoules qui retombent
        for k in range(9):
            t = k / 8
            p.ball(0.05, (side * (0.7 + 1.5 * t), 0.2, z + 0.2 - 0.7 * t - 0.3 * math.sin(math.pi * t)), WARM)
    for _ in range(24):
        cx, cy = rng.uniform(-1.9, 1.9), rng.uniform(-0.7, 1.0)
        p.box(0.09, 0.06, 0.008, (cx, cy, 0), rng.choice(petals), rot=(0, 0, rng.uniform(0, 90)))
    mat(p, 0x8E2F5C, 2.2, 1.6)
    return p


gate = lambda make: lambda: [[make().cull(ground_faces)]]

MODELS = {
    "cairo/ground": lambda: [ground(False), ground(True)],
    "cairo/palm": lambda: [date_palm(2, 4.3), date_palm(5, 4.9)],
    "cairo/lamp": lamp,
    "cairo/jars": water_jars,
    "cairo/cats": cat_corner,
    "cairo/newsstand": newsstand,
    "cairo/lights": night_lights,
    "cairo/taxi": lambda: [[white_taxi()]],
    "cairo/microbus": lambda: [[microbus()]],
    "cairo/car": lambda: [[old_car(0x4E7FA3)], [old_car(0xC4613A)]],
    "cairo/bus": lambda: bus(0xD9362B, "357"),
    "cairo/backdrop": backdrop,
    "cairo/facade-downtown": downtown,
    "cairo/facade-old-house": old_house,
    "cairo/facade-flats": flats,
    "cairo/facade-ahwa": ahwa,
    "cairo/facade-lanterns": lantern_shop,
    "cairo/facade-koshary": koshary,
    "cairo/facade-books": bookshop,
    "arrivals/tea": gate(tea),
    "arrivals/felucca": gate(felucca),
    "arrivals/wedding": gate(wedding),
}
