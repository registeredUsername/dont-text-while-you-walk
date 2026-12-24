"""Les passages secrets : leur entrée dans la rue, leur décor, et ce qu'on y ramasse.

Un décor est un tronçon de 21 m, comme ceux des villes (voir street.py), en deux variantes.
"""

import math
import random

from palette import *
from street import CHUNK, strip, write
from toykit import Part, ground_faces, shade

# ---------------------------------------------------------------------------- entrées


def bubbling_puddle():
    """Une flaque d'un couloir, turquoise, qui bouillonne : le Jet d'eau n'est pas loin."""
    p = Part("body")
    rng = random.Random(3)
    y0 = 0.45
    for r, z, color in ((0.47, 0.02, 0x2C8FC2), (0.4, 0.028, 0x4FC3E8), (0.24, 0.036, 0x9DEBFA), (0.12, 0.044, WHITE)):
        n = 14
        ring = []
        for k in range(n):
            a = 2 * math.pi * k / n
            k_r = r * rng.uniform(0.9, 1.06)
            ring.append((k_r * math.cos(a), y0 + 0.92 * k_r * math.sin(a), z))
        p.poly(ring, color)
    parts = [p]
    for k in range(7):  # les bulles montent, animées par le jeu
        a = 2.4 * k
        r = 0.08 + 0.05 * k
        drop = Part(f"puff-{k + 1}", pivot=(r * math.cos(a), y0 + r * math.sin(a), 0.1))
        drop.ball(0.05 + 0.012 * (k % 3), (r * math.cos(a), y0 + r * math.sin(a), 0.1), (0xBFF3FF, WHITE, 0x7FDDF5)[k % 3])
        parts.append(drop)
    return [parts]


def subway_door():
    """Une bouche de métro condamnée, éclairée quand même. On y entre par le côté du trottoir."""
    p = Part("body")
    green, length, half = 0x3F7F62, 3.1, 0.46
    p.poly([(-half, 0, 0.02), (half, 0, 0.02), (half, length, 0.02), (-half, length, 0.02)], 0x14161B)
    for k in range(5):  # les marches descendent vers l'arrière
        y = 0.1 + k * 0.42
        strip(p, -half, half, y, y + 0.38, shade(0xE8D9A8, 1 - k * 0.19), 0.03)
    for y in (0, length):
        p.box(half * 2, 0.05, 0.06, (0, y, 0.98), green)
    p.box(0.05, length, 0.06, (-half, length / 2, 0.98), green)
    p.box(0.05, length, 0.06, (-half, length / 2, 0.5), green)
    for k in range(11):
        p.box(0.035, 0.035, 1.0, (-half, 0.05 + k * (length - 0.1) / 10, 0), green)
    for x in (-half, half):
        for y in (0, length):
            p.cyl(0.05, 2.15 if y == 0 else 1.5, (x, y, 0), green, sides=6)
            p.ball(0.17, (x, y, 2.28 if y == 0 else 1.62), WARM, sub=2)
    p.box(half * 2 + 0.2, 0.08, 0.42, (0, 0, 1.62), INK)
    write(p, "METRO", 0, 1.72, 0.22, WARM, y=-0.05)
    p.box(half * 2, 0.04, 0.12, (0, -0.02, 0.62), RED, rot=(0, 9, 0))  # la planche « fermé »
    p.box(half * 2, 0.04, 0.12, (0, -0.02, 0.62), WHITE, rot=(0, -9, 0))
    return [[p.cull(ground_faces)]]


def manhole():
    """Une plaque d'égout mal refermée, d'où sort de la lumière. Il faut se pencher."""
    p = Part("body")
    y = 0.46
    disc = lambda r, z, color, cy=y: p.poly([(r * math.cos(a), cy + r * math.sin(a), z) for a in [2 * math.pi * k / 16 for k in range(16)]], color)
    disc(0.47, 0.012, 0x6E737D)
    disc(0.4, 0.02, WARM)
    disc(0.29, 0.026, 0xFFF3C9)
    for k in range(3):  # les barreaux de l'échelle
        p.box(0.34, 0.035, 0.012, (0, y + 0.2 - k * 0.15, 0.03), IRON)
    lid = Part("lid")  # la plaque, poussée sur le côté
    lid.cyl(0.4, 0.05, (0, 0, 0), 0x59606C, sides=16)
    for r in (0.3, 0.19):
        for k in range(8):
            a = 2 * math.pi * k / 8 + r
            lid.box(0.1, 0.05, 0.016, (r * math.cos(a), r * math.sin(a), 0.05), 0x7B8391, rot=(0, 0, math.degrees(a)))
    p.join(lid.moved((0.06, y + 0.72, 0.012), 20))
    parts = [p]
    for k in range(6):  # des lueurs qui montent
        a = 2.2 * k
        at = (0.22 * math.cos(a), y + 0.2 * math.sin(a), 0.06)
        spark = Part(f"puff-{k + 1}", pivot=at)
        spark.box(0.07, 0.03, 0.07, at, (WARM, YELLOW, WHITE)[k % 3], rot=(0, 45, 0))
        parts.append(spark)
    return [parts]


# ---------------------------------------------------------------------------- le Cloud


def puffs(p, rng, x0, x1, y0, y1, count, low, high, z=-0.25):
    """Des bosses de nuage, serrées, sous un plan."""
    for _ in range(count):
        r = rng.uniform(low, high)
        at = (rng.uniform(x0, x1), rng.uniform(y0, y1), z - r * 0.35)
        tint = rng.choice((WHITE, 0xF1F7FC, 0xE3EFF8))
        p.ball(r, at, tint, scale=(1.25, 1.25, 0.62))


def server(p, x, y, turn, rng):
    """Une armoire de serveurs : le Cloud, c'est l'ordinateur de quelqu'un d'autre."""
    s = Part("rack")
    s.box(1.0, 0.9, 2.5, (0, 0.45, 0), 0x3A4A66, bevel=0.05)
    s.box(0.86, 0.03, 2.3, (0, 0.0, 0.1), 0x1E2738)
    for k in range(9):
        z = 0.18 + k * 0.245
        s.box(0.8, 0.04, 0.2, (0, -0.02, z), 0x55678A if k % 3 else 0x6C7FA5)
        for j in range(3):
            tint = rng.choice((0x7CF29A, 0x7CF29A, YELLOW, RED, SKY))
            s.front(-0.3 + j * 0.1, z + 0.07, 0.055, 0.055, tint, y=-0.045)
        s.front(0.2, z + 0.06, 0.3, 0.07, 0x1E2738, y=-0.045)
    p.join(s.moved((x, y, -0.05), turn))


def folder(p, x, z, y=0.0, k=1.0):
    p.prism([(-0.3 * k, -0.2 * k), (0.3 * k, -0.2 * k), (0.3 * k, 0.17 * k), (0.02 * k, 0.17 * k), (-0.05 * k, 0.25 * k), (-0.3 * k, 0.25 * k)], 0.08 * k, (x, y, z), GOLD)
    p.box(0.6 * k, 0.05 * k, 0.33 * k, (x, y - 0.03 * k, z - 0.2 * k), YELLOW, bevel=0.01)


def picture(p, x, z, y=0.0, k=1.0):
    p.box(0.56 * k, 0.06 * k, 0.48 * k, (x, y, z - 0.24 * k), WHITE, bevel=0.012)
    p.front(x, z - 0.18 * k, 0.46 * k, 0.36 * k, 0x8FD3F0, y=y - 0.034 * k)
    front = y - 0.037 * k
    hill = [(x - 0.23 * k, front, z - 0.18 * k), (x + 0.23 * k, front, z - 0.18 * k), (x + 0.1 * k, front, z + 0.03 * k), (x - 0.02 * k, front, z - 0.07 * k), (x - 0.1 * k, front, z + 0.0 * k)]
    p.poly(hill, GREEN)
    p.front(x + 0.1 * k, z + 0.06 * k, 0.08 * k, 0.08 * k, YELLOW, y=front)


def heart(p, x, z, y=0.0, k=1.0):
    half = [(0, -0.26), (0.24, 0.0), (0.27, 0.14), (0.18, 0.25), (0.06, 0.22), (0, 0.13)]
    outline = half + [(-px, pz) for px, pz in half[-2:0:-1]]
    p.prism([(px * k, pz * k) for px, pz in outline], 0.12 * k, (x, y - 0.06 * k, z), RED, side=shade(RED, 0.75))


def cloud(variant):
    """Un tronçon de nuages : une allée blanche entre des serveurs."""
    rng = random.Random(11 + variant)
    walk, line, detail = Part("sidewalk"), Part("line"), Part("detail")
    for i in range(10):
        for x0, x1 in ((-1.46, -0.52), (-0.48, 0.48), (0.52, 1.46)):
            strip(walk, x0, x1, i * 2.1 + 0.04, (i + 1) * 2.1, shade(0xFFFFFF, rng.uniform(0.95, 1)))
    for x in (-1.5, -0.5, 0.5, 1.5):
        strip(line, x - 0.03, x + 0.03, 0, CHUNK, 0xFFFFFF)
    for side in (-1, 1):
        a, b = sorted((side * 1.6, side * 3.2))
        puffs(detail, rng, a, b, 0, CHUNK, 26, 0.5, 0.95, 0.12)
        a, b = sorted((side * 3.0, side * 11))
        puffs(detail, rng, a, b, 0, CHUNK, 34, 1.0, 2.2, -0.2)
        for k in range(4):
            server(detail, side * 3.0, 2.2 + k * 5.25 + rng.uniform(-0.4, 0.4), -side * 90, rng)
        for k in range(3):  # des fichiers géants qui flottent
            x, y, z = side * rng.uniform(4.4, 7.5), 3 + k * 7 + rng.uniform(-1.5, 1.5), rng.uniform(3, 6)
            (folder, picture, heart)[(k + variant) % 3](detail, x, z, y, rng.uniform(2.2, 3.2))
    return [walk, line, detail]


def cloud_horizon():
    """Le ciel du Cloud : des cumulus très loin, et la flèche du téléchargement."""
    p = Part("backdrop")
    rng = random.Random(8)
    for k in range(26):
        x = rng.uniform(-190, 190)
        r = rng.uniform(9, 24)
        p.ball(r, (x, 300 + rng.uniform(0, 30), rng.uniform(-14, 10)), rng.choice((WHITE, 0xEAF4FB, 0xDCEBF6)), scale=(1.6, 0.5, 0.7))
    arrow = [(-9, 100), (9, 100), (9, 66), (24, 66), (0, 38), (-24, 66), (-9, 66)]
    p.prism(arrow, 6, (0, 320, 0), 0x3B78C4)
    p.box(56, 6, 7, (0, 322, 24), 0x3B78C4)
    return [[p]]


# ---------------------------------------------------------------------------- le quai fantôme


def tunnel(variant):
    """Un quai désaffecté : carrelage, piliers, une rame qui ne repartira pas."""
    rng = random.Random(21 + variant)
    walk, line, detail = Part("sidewalk"), Part("line"), Part("detail")
    for i in range(10):
        for x0, x1 in ((-1.46, -0.52), (-0.48, 0.48), (0.52, 1.46)):
            strip(walk, x0, x1, i * 2.1 + 0.05, (i + 1) * 2.1, shade(0xFFFFFF, rng.uniform(0.9, 1)))
        strip(walk, -2.7, -1.54, i * 2.1, (i + 1) * 2.1, shade(0xFFFFFF, rng.uniform(0.84, 0.92)))
        strip(walk, 1.54, 2.3, i * 2.1, (i + 1) * 2.1, shade(0xFFFFFF, rng.uniform(0.84, 0.92)))
    for x in (-1.5, -0.5, 0.5, 1.5):
        strip(line, x - 0.03, x + 0.03, 0, CHUNK, 0xFFFFFF)
    strip(detail, 2.3, 2.7, 0, CHUNK, YELLOW, 0.0)
    detail.poly([(2.7, 0, 0), (2.7, 0, -1), (2.7, CHUNK, -1), (2.7, CHUNK, 0)][::-1], 0x4C5058)
    strip(detail, 2.7, 7.4, 0, CHUNK, 0x2E3138, -1)
    for x in (3.9, 5.7):
        detail.box(0.1, CHUNK, 0.14, (x, CHUNK / 2, -1), 0xA8AFBA)
    for k in range(14):
        detail.box(2.8, 0.3, 0.06, (4.8, 0.75 + k * 1.5, -1), 0x5B463A)
    # Le mur de gauche : des carreaux blancs, une frise, et le nom de la station.
    wall = -2.7
    for k in range(20):
        y0, y1 = k * CHUNK / 20, (k + 1) * CHUNK / 20
        for z0, z1, low, high in ((0, 0.9, 0.82, 0.9), (0.9, 2.1, 0.92, 1.0), (2.1, 3.3, 0.9, 0.98)):
            detail.poly([(wall, y0 + 0.02, z0), (wall, y0 + 0.02, z1 - 0.02), (wall, y1, z1 - 0.02), (wall, y1, z0)][::-1], shade(0xF1EBDD, rng.uniform(low, high)))
        for z, tint in ((3.3, 0x2F6E5B), (3.44, GOLD if k % 2 else 0x2F6E5B), (3.58, 0x2F6E5B)):
            detail.poly([(wall + 0.01, y0, z), (wall + 0.01, y0, z + 0.14), (wall + 0.01, y1, z + 0.14), (wall + 0.01, y1, z)][::-1], tint)
    for y in (4.5, 15):  # le panneau, tourné vers le quai
        sign = Part("sign")
        sign.box(3.3, 0.08, 0.72, (0, 0.04, 1.5), 0x2F6E5B)
        sign.box(3.1, 0.06, 0.56, (0, -0.01, 1.58), 0x1F2D3A)
        write(sign, "NO SIGNAL" if variant else "RESEAU 0", 0, 1.68, 0.36, WHITE, y=-0.045)
        detail.join(sign.moved((wall + 0.1, y, 0), 90))
    # Plafond, poutres et néons.
    detail.poly([(wall, 0, 3.72), (7.6, 0, 3.72), (7.6, CHUNK, 3.72), (wall, CHUNK, 3.72)][::-1], 0x3B3F49)
    detail.poly([(7.4, 0, -1), (7.4, CHUNK, -1), (7.4, CHUNK, 3.72), (7.4, 0, 3.72)][::-1], 0x3A3D46)
    for k in range(4):
        y = 2.6 + k * CHUNK / 4
        detail.box(10.1, 0.34, 0.26, (2.35, y, 3.46), 0x4B505C)
        detail.box(0.26, 0.26, 3.5, (2.16, y, 0), 0x4E8F74)
        for z in (0.0, 3.2):
            detail.box(0.42, 0.42, 0.16, (2.16, y, z), 0x3C705B)
        detail.box(1.5, 0.16, 0.07, (0, y + 1.6, 3.62), WARM)
    if variant:  # la rame garée
        train = Part("train")
        train.box(2.5, 13, 2.6, (4.9, 9, -0.75), 0x9AA6B4, bevel=0.12)
        train.box(2.56, 13.02, 0.34, (4.9, 9, 0.15), 0x3B78C4)
        for k in range(6):
            train.poly([(3.63, 3.6 + k * 2.05, 0.75), (3.63, 5.0 + k * 2.05, 0.75), (3.63, 5.0 + k * 2.05, 1.5), (3.63, 3.6 + k * 2.05, 1.5)][::-1], WARM if k % 3 else INK)
        train.front(4.9, 0.6, 1.5, 0.9, INK, y=2.49)
        for dx in (-0.8, 0.8):
            train.front(4.9 + dx, -0.2, 0.26, 0.2, WARM, y=2.49)
        detail.join(train)
    else:
        for x, y, h in ((-2.3, 7.4, 0.42), (-2.25, 18.6, 0.3)):  # un banc oublié
            detail.box(0.5, 1.7, 0.09, (x, y, h), WOOD)
            for dy in (-0.7, 0.7):
                detail.box(0.4, 0.08, h, (x, y + dy, 0), IRON)
    return [walk, line, detail]


def tunnel_end():
    """Le bout du tunnel : une lumière."""
    p = Part("backdrop")
    n = 20
    for r, color in ((60, 0x3A3530), (40, 0x6B5A40), (24, 0xC9A35A), (12, 0xFFF0C2)):
        ring = [(r * math.cos(2 * math.pi * k / n), 300 - r * 0.05, 6 + r * math.sin(2 * math.pi * k / n)) for k in range(n)]
        p.poly(ring, color)
    return [[p]]


# ---------------------------------------------------------------------------- les catacombes

BRICKS = (0x3B4F6B, 0x55606E, 0x2F3B4A, 0x6B5B73, 0x4A6358, 0x7A4F4A)  # les vieux portables


def brick_phone(p, x, z, y=0.0, k=1.0, color=0x3B4F6B, screen=0x9FCB6B, lean=0, detail=True):
    """Un téléphone d'avant : une antenne, un écran vert, douze touches, et de la batterie."""
    s = Part("phone")
    s.box(0.24 * k, 0.09 * k, 0.5 * k, (0, 0, -0.25 * k), color, bevel=0.02 * k if detail else 0)
    s.box(0.045 * k, 0.05 * k, 0.12 * k, (0.08 * k, 0, 0.24 * k), shade(color, 0.7))
    s.front(0, 0.03 * k, 0.17 * k, 0.13 * k, screen, y=-0.047 * k)
    if detail:
        s.front(0, 0.1 * k, 0.11 * k, 0.02 * k, INK, y=-0.05 * k)
        for i in range(12):
            s.front((i % 3 - 1) * 0.06 * k, (-0.02 - 0.05 * (i // 3)) * k - 0.03 * k, 0.042 * k, 0.03 * k, 0xE9EDF2, y=-0.05 * k)
    for vert in s.bm.verts:  # penché dans le plan de face
        a = math.radians(lean)
        vert.co.x, vert.co.z = vert.co.x * math.cos(a) - vert.co.z * math.sin(a), vert.co.x * math.sin(a) + vert.co.z * math.cos(a)
    for vert in s.bm.verts:
        vert.co.x += x
        vert.co.y += y
        vert.co.z += z
    p.join(s)


def phone_wall(p, side, rng, variant):
    """Un mur de portables géants, debout, comme les os dans les vraies. Certains captent presque."""
    wall, rows, columns = side * 2.35, 3, 36
    height, length = 2.96 / rows, CHUNK / columns
    for row in range(rows):
        for k in range(columns):
            y, z = k * length, 0.02 + row * height
            if abs(y + length / 2 - 5.2) < 1.15 and row and not variant:
                continue  # la place d'une plaque
            color = shade(rng.choice(BRICKS), rng.uniform(0.85, 1.12))
            x = wall - side * rng.uniform(0, 0.07)

            def tile(y0, y1, z0, z1, tint, lift=0.004):
                """Une face vue de profil, dans le sens de la marche. De 0 à 1 dans le téléphone."""
                px = x - side * lift
                corners = [(px, y + a * length, z + b * height) for a, b in ((y0, z0), (y1, z0), (y1, z1), (y0, z1))]
                p.poly(corners[::-1] if side > 0 else corners, tint)

            tile(0.05, 0.95, 0.03, 0.9, color, 0)
            tile(0.68, 0.86, 0.9, 0.99, shade(color, 0.7), 0)  # l'antenne
            lit = rng.random() < 0.22
            tile(0.18, 0.82, 0.56, 0.82, WARM if lit else rng.choice((0x8DB35C, 0x7A9C50, 0x4E6140)))
            for j in range(3):
                for i in range(2):
                    tile(0.2 + i * 0.33, 0.45 + i * 0.33, 0.1 + j * 0.14, 0.19 + j * 0.14, 0xD8DDE4)


def crypt(variant):
    """Un tronçon de catacombes : des murs de téléphones, une voûte, des bougies."""
    rng = random.Random(31 + variant)
    walk, line, detail = Part("sidewalk"), Part("line"), Part("detail")
    for i in range(10):
        for x0, x1 in ((-1.46, -0.52), (-0.48, 0.48), (0.52, 1.46)):
            strip(walk, x0, x1, i * 2.1 + 0.05, (i + 1) * 2.1, shade(0xFFFFFF, rng.uniform(0.86, 1)))
        for x0, x1 in ((-2.4, -1.54), (1.54, 2.4)):
            strip(walk, x0, x1, i * 2.1, (i + 1) * 2.1, shade(0xFFFFFF, rng.uniform(0.7, 0.8)))
    for x in (-1.5, -0.5, 0.5, 1.5):
        strip(line, x - 0.03, x + 0.03, 0, CHUNK, 0xFFFFFF)
    stone = 0xB59C78
    for side in (-1, 1):
        phone_wall(detail, side, rng, variant)
        for k in range(4):  # des piliers et leurs torches
            y = 0.4 + k * CHUNK / 4
            detail.box(0.42, 0.5, 3.0, (side * 2.22, y, 0), shade(stone, rng.uniform(0.9, 1.05)))
            detail.box(0.56, 0.62, 0.2, (side * 2.2, y, 2.86), shade(stone, 1.1))
            detail.box(0.56, 0.62, 0.22, (side * 2.2, y, 0), shade(stone, 0.8))
            if (k + (side > 0)) % 2:
                x = side * 1.92
                detail.tube([(x, y - 0.26, 1.5), (x, y - 0.36, 1.86)], 0.03, INK, sides=5)
                detail.ball(0.09, (x, y - 0.38, 1.97), WARM, scale=(1, 1, 1.5))
                detail.cyl(0.05, 0.16, (x, y - 0.38, 2.04), WARM, r2=0.004, sides=5)
        for k in range(5):  # des bougies au pied du mur
            x, y = side * rng.uniform(1.75, 2.0), 1.8 + k * 4.1 + rng.uniform(-0.6, 0.6)
            h = rng.uniform(0.1, 0.24)
            detail.cyl(0.045, h, (x, y, 0), CREAM, sides=6)
            detail.cyl(0.022, 0.08, (x, y, h), WARM, r2=0.003, sides=4)
    # La voûte, et ses arcs de pierre.
    arc = [(2.6 * math.cos(math.radians(a)), 3.0 + 1.25 * math.sin(math.radians(a))) for a in range(0, 181, 20)]
    for (x0, z0), (x1, z1) in zip(arc, arc[1:]):
        for i in range(5):
            y0, y1 = i * CHUNK / 5, (i + 1) * CHUNK / 5
            detail.poly([(x0, y0, z0), (x1, y0, z1), (x1, y1, z1), (x0, y1, z0)], shade(0x7D6C55, rng.uniform(0.85, 1.05)))
    ribs = [(2.46 * math.cos(math.radians(a)), 2.96 + 1.1 * math.sin(math.radians(a))) for a in range(0, 181, 20)]
    for k in range(4):
        y = 0.4 + k * CHUNK / 4
        detail.tube([(x, y, z) for x, z in ribs], 0.13, shade(stone, 0.95), sides=5)
    if not variant:  # l'épitaphe, comme dans les vraies
        for side in (-1, 1):
            plate = Part("plate")
            plate.box(1.7, 0.08, 1.5, (0, 0.04, 1.02), 0xD9CDB8)
            for text, z in (("ICI", 2.1), ("REPOSE", 1.72), ("LA 3G", 1.34)):
                write(plate, text, 0, z, 0.26, INK, y=-0.01)
            detail.join(plate.moved((side * 2.3, 5.2, 0), -side * 90))
    return [walk, line, detail]


def crypt_end():
    """Le fond de la galerie, noir, avec une petite lumière."""
    p = Part("backdrop")
    n = 20
    for r, color in ((64, 0x1E1813), (30, 0x3A2C1C), (15, 0x8A6430), (6, 0xFFE3A0)):
        ring = [(r * math.cos(2 * math.pi * k / n), 300 - r * 0.05, 6 + r * math.sin(2 * math.pi * k / n)) for k in range(n)]
        p.poly(ring, color)
    return [[p]]


# ---------------------------------------------------------------------------- objets


def old_phone():
    out = []
    for color, screen in ((0x3B5F8F, 0xA9D66B), (0xC2483B, 0xA9D66B), (0xF2B632, 0x8FC95A)):
        p = Part("body")
        brick_phone(p, 0, 1.05, 0, 1.12, color, screen, lean=-10)
        out.append([p])
    return out


def cloud_file():
    out = []
    for draw in (folder, picture, heart):
        p = Part("body")
        draw(p, 0, 1.05, 0, 0.95)
        out.append([p])
    return out


def subway_token():
    """Un jeton de métro troué, à l'ancienne."""
    p = Part("body")
    brass = 0xE0B040
    n = 14
    outer = [(0.27 * math.cos(2 * math.pi * k / n), 0.27 * math.sin(2 * math.pi * k / n)) for k in range(n)]
    p.prism(outer, 0.08, (0, -0.04, 1.05), brass, side=shade(brass, 0.7))
    inner = [(x * 0.78, z * 0.78) for x, z in outer]
    for y, flip in ((-0.043, 1), (0.043, -1)):
        p.poly([(x, y, 1.05 + z) for x, z in inner][::flip], shade(brass, 1.12))
        p.poly([(x * 0.3, y * 1.1, 1.05 + z * 0.3) for x, z in outer][::flip], INK)
        for a in (90, 210, 330):
            r = math.radians(a)
            cx, cz = 0.14 * math.cos(r), 0.14 * math.sin(r)
            p.poly([(cx + 0.03 * math.cos(t), y * 1.1, 1.05 + cz + 0.03 * math.sin(t)) for t in (0, 1.57, 3.14, 4.71)][::flip], shade(brass, 0.72))
    return [[p]]


MODELS = {
    "passages/bubbling-puddle": bubbling_puddle,
    "passages/subway-door": subway_door,
    "passages/manhole": manhole,
    "passages/cloud-file": cloud_file,
    "passages/subway-token": subway_token,
    "passages/old-phone": old_phone,
    "worlds/cloud": lambda: [cloud(0), cloud(1)],
    "worlds/cloud-horizon": cloud_horizon,
    "worlds/subway": lambda: [tunnel(0), tunnel(1)],
    "worlds/subway-horizon": tunnel_end,
    "worlds/catacombs": lambda: [crypt(0), crypt(1)],
    "worlds/catacombs-horizon": crypt_end,
}
