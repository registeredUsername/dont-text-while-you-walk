"""Ce que toutes les villes partagent : trottoir, vitrines, stores, enseignes, arbres.

Profil de la rue, en mètres depuis le milieu du trottoir (les 3 couloirs vont de -1,5 à 1,5) :
  -2,7 façades | trottoir | 2,6 bordure | chaussée | 9,35 bordure | trottoir | 11,6 façades
"""

import math
import random
import re

from palette import *
from toykit import Part, ground_faces, shade

CHUNK = 21.0  # longueur d'un tronçon de rue (m), voir src/render/street3d/streetSets.ts
SLAB = 2.1  # une dalle : 6 unités de jeu
ROAD_Z = -0.12


# ---------------------------------------------------------------------------- sol


def strip(part, x0, x1, y0, y1, tint, z=0.0):
    """Un rectangle posé à plat."""
    part.poly([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], tint)


def pavement(seed, paving, kerb):
    """Les deux trottoirs. Renvoie les nœuds sidewalk et line (teintés par la ville) et detail."""
    rng = random.Random(seed)
    walk, line, detail = Part("sidewalk"), Part("line"), Part("detail")

    def tone(low=0.93, high=1.0):
        return shade(0xFFFFFF, rng.uniform(low, high))

    columns = [(-1.46, -0.52), (-0.48, 0.48), (0.52, 1.46)]
    for i in range(round(CHUNK / SLAB)):
        y0, y1 = i * SLAB, (i + 1) * SLAB
        joint = y0 + 0.05
        for x0, x1 in columns:
            strip(walk, x0, x1, y0, joint, shade(0xFFFFFF, 0.8))
            strip(walk, x0, x1, joint, y1, tone())
        for half in range(2):  # le long des façades et des arbres
            a, b = y0 + half * SLAB / 2, y0 + (half + 1) * SLAB / 2
            strip(walk, -2.7, -1.54, a, b, tone(*paving))
            strip(walk, 1.54, 2.6, a, b, tone(*paving))
            strip(walk, 9.5, 11.6, a, b, tone(0.9, 1.0))
    for x in (-1.5, -0.5, 0.5, 1.5):
        w = 0.04 if abs(x) > 1 else 0.02
        strip(line, x - w, x + w, 0, CHUNK, 0xFFFFFF)
    for i in range(round(CHUNK / SLAB)):
        y0, y1 = i * SLAB, (i + 1) * SLAB
        tint = shade(kerb, rng.uniform(0.93, 1))
        strip(detail, 2.6, 2.8, y0, y1, tint)
        strip(detail, 9.35, 9.5, y0, y1, tint)
        detail.poly([(9.35, y1, ROAD_Z), (9.35, y0, ROAD_Z), (9.35, y0, 0), (9.35, y1, 0)], STONE)
    return walk, line, detail


def crossing(part, color):
    """Un passage piéton en travers de la chaussée."""
    for k in range(7):
        x0 = 3.0 + k * 0.9
        strip(part, x0, x0 + 0.5, 8, 11.2, color, ROAD_Z + 0.012)


# ---------------------------------------------------------------------------- façades


def across(part, points, thickness, at, color, **kw):
    """Contour (y, z) dans le plan perpendiculaire à la façade : enseignes, drapeaux, toits."""
    x, y, z = at
    return part.prism(points, thickness, (x + thickness / 2, y, z), color, rot=(0, 0, 90), **kw)


def awning(b, x, w, z, colors):
    n = max(4, round(w / 0.42))
    sw = w / n
    for k in range(n):
        color = colors[k % 2]
        x0 = x - w / 2 + k * sw
        slope = [(0, 0), (-1.0, -0.42), (-1.0, -0.47), (0, -0.06)]
        across(b, slope, sw, (x0 + sw / 2, 0, z), color)
        tongue = [(0, 0), (0, -0.16), (sw / 2, -0.26), (sw, -0.16), (sw, 0)]
        b.prism(tongue, 0.03, (x0, -1.01, z - 0.42), color)


def goods(b, kind, x, w):
    """La vitrine : deux étagères garnies selon l'enseigne."""
    y = -0.24
    b.box(w, 0.2, 0.06, (x, y + 0.01, 1.42), CREAM)
    n = max(3, int(w / 0.5))
    for k in range(n * 2):
        px, z = x + ((k % n) - (n - 1) / 2) * w / n, 0.62 if k < n else 1.48
        tint = (RED, TEAL, ORANGE, PURPLE, SKY)[(k * 2 + (k >= n)) % 5]
        if kind == "cheese":
            b.cyl(
                0.17,
                0.14,
                (px, y + 0.1, z + 0.17),
                YELLOW if k % 2 else 0xE9A23B,
                rot=(90, 0, 0),
                sides=10,
            )
        elif kind == "croissant":
            b.box(0.36, 0.14, 0.16, (px, y, z), 0xD98F3E if k % 2 else 0xEDB45F, top=(0.6, 0.6))
        elif kind == "grapes":
            for dx in (-0.1, 0.1):
                b.cyl(0.06, 0.26, (px + dx, y, z), (0x35614A, 0x6A3552)[k % 2], sides=6)
                b.cyl(0.024, 0.14, (px + dx, y, z + 0.26), GOLD, sides=4)
        elif kind == "cross":
            b.box(0.26, 0.12, 0.34, (px, y, z), WHITE)
            b.front(px, z + 0.14, 0.18, 0.06, GREEN, y=y - 0.07)
            b.front(px, z + 0.08, 0.06, 0.18, GREEN, y=y - 0.07)
        elif kind == "clock":
            b.cyl(0.16, 0.08, (px, y + 0.06, z + 0.17), GOLD, rot=(90, 0, 0), sides=10)
            b.cyl(0.12, 0.1, (px, y + 0.06, z + 0.17), WHITE, rot=(90, 0, 0), sides=10)
            b.front(px, z + 0.16, 0.025, 0.1, INK, y=y - 0.05)
        elif kind == "pizza":
            b.cyl(0.19, 0.03, (px, y + 0.06, z + 0.2), 0xD98F3E, rot=(90, 0, 0), sides=10)
            b.cyl(0.155, 0.05, (px, y + 0.06, z + 0.2), 0xF7C948, rot=(90, 0, 0), sides=10)
            for dx, dz in ((-0.06, 0.05), (0.07, 0.03), (0, -0.07)):
                b.front(px + dx, z + 0.18 + dz, 0.055, 0.055, RED, y=y - 0.02)
        elif kind == "donut":
            ring(b, (px, y, z + 0.17), 0.1, 0.06, (PINK, 0x7A4A32, CREAM)[k % 3], (90, 0, 0), 8)
        elif kind == "deli":
            b.cyl(0.075, 0.3, (px - 0.1, y, z), tint, sides=6)
            b.box(0.17, 0.12, 0.22, (px + 0.09, y, z), shade(tint, 1.2))
        else:
            for j, dx in enumerate((-0.12, -0.03, 0.07)):
                b.box(0.08, 0.14, 0.28 + 0.05 * j, (px + dx, y, z), shade(tint, 0.8 + 0.2 * j))


def shop(b, fine, x, w, color, awnings, door=1, kind="book", name=None):
    """Vitrine, porte, bandeau et store. `name` : vraies lettres sur le bandeau, sinon des traits."""
    b.box(w, 0.12, 2.75, (x, -0.06, 0), shade(color, 0.7))
    dx = x + door * (w / 2 - 0.62)
    vx, vw = x - door * 0.56, w - 1.42
    b.box(vw, 0.03, 1.72, (vx, -0.135, 0.62), WARM)
    b.box(0.86, 0.04, 2.25, (dx, -0.135, 0.08), color)
    b.box(0.6, 0.03, 1.2, (dx, -0.165, 0.86), GLASS)
    fine.box(0.06, 0.08, 0.3, (dx - door * 0.34, -0.17, 0.95), GOLD)
    goods(fine, kind, vx, vw)
    b.box(w, 0.16, 0.46, (x, -0.08, 2.75), color)
    if name:
        write(b, name, x, 2.84, 0.28, CREAM, y=-0.17)
    else:
        letters = round(w / 0.42)
        for k in range(letters):
            lx = x + (k - (letters - 1) / 2) * 0.27
            fine.front(lx, 2.87, 0.17, 0.2 if k % 3 else 0.26, CREAM, y=-0.17)
    if awnings:
        awning(b, x, w, 2.78, awnings)


def ring(part, at, r, thick, color, rot=(0, 0, 0), sides=12):
    """Un anneau : donut, couronne. `r` = rayon du milieu du boudin."""
    angles = [math.radians(a) for a in range(-90, 271, 60)]
    loop = [(r + thick * math.cos(a), thick * math.sin(a)) for a in angles]
    part.lathe(loop, at, color, sides=sides, rot=rot)


# ---------------------------------------------------------------------------- lettres

# Lettres en gros pixels, 5 de haut.
FONT = {
    "A": "010/101/111/101/101", "B": "110/101/110/101/110", "C": "111/100/100/100/111",
    "D": "110/101/101/101/110", "E": "111/100/110/100/111", "F": "111/100/110/100/100",
    "G": "0110/1000/1011/1001/0110", "H": "101/101/111/101/101", "I": "1/1/1/1/1",
    "J": "001/001/001/101/010", "K": "101/101/110/101/101", "L": "100/100/100/100/111",
    "M": "10001/11011/10101/10001/10001", "N": "1001/1101/1011/1001/1001",
    "O": "111/101/101/101/111", "P": "111/101/111/100/100", "Q": "111/101/101/111/001",
    "R": "110/101/110/101/101", "S": "111/100/111/001/111", "T": "111/010/010/010/010",
    "U": "101/101/101/101/111", "V": "101/101/101/101/010", "W": "10101/10101/10101/10101/01010",
    "X": "101/101/010/101/101", "Y": "101/101/010/010/010", "Z": "111/001/010/100/111",
    "0": "111/101/101/101/111", "1": "1/1/1/1/1", "2": "111/001/111/100/111",
    "3": "111/001/111/001/111", "4": "101/101/111/001/001", "5": "111/100/111/001/111",
    "6": "111/100/111/101/111", "7": "111/001/010/010/010", "8": "111/101/111/101/111",
    "9": "111/101/111/001/111", "!": "1/1/1/0/1", "+": "000/010/111/010/000", " ": "00/00/00/00/00",
    ":": "0/1/0/1/0", "-": "000/000/111/000/000", ".": "0/0/0/0/1",
    # Les accents prennent deux pixels de plus en hauteur.
    "À": "100/010/010/101/111/101/101", "É": "001/010/111/100/110/100/111",
    "È": "100/010/111/100/110/100/111", "Ô": "010/101/111/101/101/101/111",
    # Des katakana sur 7 pixels de haut, pour Tokyo. « | » est le « ー » des enseignes verticales.
    "ラ": "0111110/0000000/1111111/0000001/0000010/0000100/0011000",
    "ー": "0000000/0000000/0000000/1111111/0000000/0000000/0000000",
    "|": "0001000/0001000/0001000/0001000/0001000/0001000/0001000",
    "メ": "0000010/0000010/0100100/0011000/0001100/0010010/1100000",
    "ン": "1100000/0010000/0000001/0000010/0000100/0011000/1100000",
    "カ": "0010000/0010000/1111110/0010010/0010010/0100010/1000110",
    "オ": "0000100/0000100/1111111/0001100/0010100/0100100/1001100",
    "ケ": "0100000/0111111/1000100/0000100/0000100/0001000/0110000",
    "ゲ": "0100101/0111101/1001000/0001000/0001000/0010000/1100000",
    "ム": "0001000/0010000/0010000/0100000/0100010/1000001/1111111",
    "ス": "0111110/0000010/0000100/0001000/0010100/0100010/1000001",
    "シ": "1100000/0010001/1100001/0010010/0000100/0011000/1100000",
    "コ": "1111111/0000001/0000001/0000001/0000001/0000001/1111111",
    "ビ": "1000101/1000010/1011100/1110000/1000000/1000000/0111110",
    "ニ": "0000000/0111110/0000000/0000000/0000000/1111111/0000000",
    "本": "0001000/1111111/0011100/0101010/1001001/0111110/0001000",
}  # fmt: skip


def pixels(text):
    """Les rectangles (x, z, largeur) d'un mot, hauts de 1, et la largeur du mot."""
    x, out = 0, []
    for char in text:
        rows = FONT[char].split("/")
        for r, row in enumerate(rows):
            z = len(rows) - 1 - r
            out += [(x + m.start(), z, m.end() - m.start()) for m in re.finditer("1+", row)]
        x += len(rows[0]) + 1
    return out, x - 1


def tall(text):
    """Hauteur des lettres d'un mot, en pixels."""
    return max(FONT[char].count("/") + 1 for char in text)


def write(part, text, x, z, h, color, y=0.0):
    """Un mot de face, centré en `x`, posé en `z`."""
    rects, width = pixels(text)
    k = h / tall(text)
    for px, pz, w in rects:
        part.front(x + (px + w / 2 - width / 2) * k, z + pz * k, w * k, k, color, y=y)


def blade(b, text, x, top, color, ink, trim=None, size=0.62):
    """Enseigne verticale en drapeau, une lettre par ligne, lisible des deux côtés."""
    step = size * 1.24
    w, h, y = size * 1.1, step * len(text) + 0.2, -0.28
    across(b, [(0, 0), (-w, 0), (-w, h), (0, h)], 0.16, (x, y, top - h), color, side=trim or color)
    for z in (top - h * 0.12, top - h * 0.88):
        b.box(0.05, -y, 0.05, (x, y / 2, z), IRON)
    k = size / tall(text)
    for row, char in enumerate(text):
        rects, width = pixels(char)
        z = top - 0.14 - (row + 1) * step + (step - size) / 2
        for px, pz, run in rects:
            for side in (
                -1,
                1,
            ):  # vu de la gauche, le mot se lit vers la rue ; vu de droite, vers le mur
                start = side * (px - width / 2) * k + y - w / 2
                ends = (start, start + side * run * k)
                xs = x + side * 0.09
                low, high = z + pz * k, z + (pz + 1) * k
                b.poly([(xs, ends[0], low), (xs, ends[1], low), (xs, ends[1], high), (xs, ends[0], high)], ink)  # fmt: skip


# ---------------------------------------------------------------------------- arbre


def tree(seed, greens, height):
    """Un platane : tronc tacheté, houppier en grosses boules."""
    rng = random.Random(seed)
    t = Part("tree")
    t.box(1.0, 1.0, 0.03, (0, 0, 0), 0x9C8468)
    for a in (0, 90, 180, 270):
        r = math.radians(a)
        t.box(1.1, 0.09, 0.05, (0.5 * math.sin(r), 0.5 * math.cos(r), 0), 0xE4DCCB, rot=(0, 0, a))
    bark = 0xBCAE93
    t.cyl(0.15, height, (0, 0, 0), bark, r2=0.1, sides=7)
    for z, a in ((0.5, 20), (1.0, 200), (1.5, 110), (1.9, 300)):
        r = math.radians(a)
        t.ball(0.1, (0.07 * math.cos(r), 0.07 * math.sin(r), z), 0xE3DAC4, scale=(1, 1, 1.5))
    t.tube([(0, 0, height - 0.45), (0.4, 0.1, height + 0.25)], 0.06, bark, sides=5)
    t.tube([(0, 0, height - 0.6), (-0.36, -0.12, height + 0.2)], 0.06, bark, sides=5)
    blobs = [(0, 0, 0.95, 0.82), (0.5, 0.22, 0.6, 0.62), (-0.48, 0.28, 0.66, 0.62)]
    blobs += [(-0.28, -0.42, 0.52, 0.56), (0.32, -0.4, 0.78, 0.54), (0.04, 0.08, 1.5, 0.56)]
    for k, (x, y, z, r) in enumerate(blobs):
        spin = [rng.uniform(0, 90) for _ in range(3)]
        t.ball(r, (x, y, height + z - 0.35), greens[k % len(greens)], scale=(1, 1, 0.86), rot=spin)
    return [t.cull(ground_faces)]


def ridge(part, points, y, color):
    """Une silhouette plate au loin, dans l'ordre qu'on veut : elle se tourne toute seule vers nous."""
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(points, points[1:] + points[:1]))
    part.poly([(x, y, z) for x, z in (points if area > 0 else points[::-1])], color)
