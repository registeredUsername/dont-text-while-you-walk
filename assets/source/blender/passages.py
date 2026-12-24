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


# ---------------------------------------------------------------------------- objets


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
    "passages/cloud-file": cloud_file,
    "passages/subway-token": subway_token,
    "worlds/cloud": lambda: [cloud(0), cloud(1)],
    "worlds/cloud-horizon": cloud_horizon,
    "worlds/subway": lambda: [tunnel(0), tunnel(1)],
    "worlds/subway-horizon": tunnel_end,
}
