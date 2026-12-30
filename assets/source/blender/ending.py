"""La fin du jeu : la colline au bout du trottoir, et ce qui attendait derrière.

Ces modèles ne servent qu'à la dernière scène, voir src/render/Lookout.ts. Le reste du jeu fait comme si
de rien n'était.
"""

import math
import random

from moon import DUST, boot, rock
from palette import *
from street import ridge
from tokyo import circle
from toykit import Part, bmesh, shade

# Les terres émergées, une case tous les 2 degrés, une ligne par parallèle, du nord au sud (en hexadécimal).
# Tracées d'après Natural Earth, dans le domaine public.
LAND = (
    "000000000000000000000000000000000000000000000/000000000000000000000000000000000000000000000/"
    "000000000000000000000000000000000000000000000/0000000000007f800ffc0000000000000000000000000/"
    "000000000017ff3fffffe000000000000040000000000/00000000061df0ffffff0000f8000000003c000000000/"
    "000000030027c3ffffff8000200000000006000000000/0000000038afc007ffff00000000030007ffc001d8000/"
    "0000000e88b7b003fffe000000000c003ffffec000000/80180009fc33fc00fffa00000300041dffffffeffc801/"
    "00fffbfe725d8f00fff800001ff000edfffffffffffdf/e0ffffffffff87c1ff8000007ffebffdfffffffffffff/"
    "31fffffffffd1f80fc01e000f9ebfffffffffffffffff/00fffffffff8034078000003e7fffffffffffffffffff/"
    "01fdffffffe01e0038000007e7ffffffffffffffff2f0/007807ffffe01e4000000007e3ffffffffffffff82200/"
    "001001fffff80fe000000182c7fffffffffffffe00f00/0080007fffff9ff8000003820ffffffffffffffc00e00/"
    "0000007fffff9ffc000006cfffffffffffffffffc0800/0000003ffffffffc000000dfffffffffffffffff40000/"
    "00000017ffffff460000007fffffffffffffffff40000/0000000fffffffc10000007ffffffffffffffffe40000/"
    "0000000fffffff600000007f7f97cffffffffffc00000/0000000ffffffe00000007f19f03cffffffffff8c0000/"
    "0000000ffffffc00000003c26f7fe7ffffffffe080000/0000000ffffff000000007c02dffe7fffffff84080000/"
    "00000007fffff0000000018740ffe7fffffffe6300000/00000003fffff000000001fe022ffffffffffc4f00000/"
    "00000001ffffc000000003ff000ffffffffffc1800000/00000000ffff8000000007ffef7ffffffffffe0000000/"
    "000000003fc04000000007ffffffdffffffffe0000000/000000005f80400000001fffffefe7fffffffc0000000/"
    "000000002f80000000001fffffe7f41ffffffc0000000/000000000780c00000003ffffff7ff07fffff20000000/"
    "000000000786100000007ffffffbfe07fcff000000000/0000000003cc020000003ffffff9fe03f07e800000000/"
    "0000000000fc000000003ffffff9f801e07f020000000/00000000000f000000007ffffffde001c01f020000000/"
    "000000000003000000003ffffffe8001c01f820000000/0000000000010f0000003fffffff3000c013008000000/"
    "000000000000aff000001fffffffe000a012000000000/0000000000001ff800000fffffffe0002000008000000/"
    "0000000000001fff00000687ffffc000002c180000000/0000000000001fff80000001ffff80000014380000000/"
    "0000000000003fff80000001ffff000000187a0000000/0000000000003fffe0000003fffe0000000c781800000/"
    "0000000000003ffffc000001fffc00000006762b80000/0000000000007fffff000000fffc000000020101e0000/"
    "0000000000003fffff800000fffc00000001c001f0800/0000000000001fffff000000fffc000000000880d0200/"
    "0000000000001ffffe0000007ffc00000000000000000/0000000000000ffffe000000fffc20000000001c40000/"
    "0000000000000ffffe000000fffc2000000000fc60040/00000000000003fffc000000fff8e000000001fe60000/"
    "00000000000001fffc000000fff0e000000001ffe0000/00000000000001fffc0000007ff0c00000000ffff8080/"
    "00000000000001fff00000007ff0c00000001ffff8000/00000000000001ffc00000007fe0800000001ffffc000/"
    "00000000000001ffc00000003fc0000000001ffffe000/00000000000003ff800000003fc0000000001ffffe000/"
    "00000000000003ff800000001f80000000000ffffe000/00000000000003ff000000001f00000000000f07fc000/"
    "00000000000003f8000000000000000000000801f8008/00000000000007fc000000000000000000000000f8004/"
    "00000000000007e000000000000000000000000000006/00000000000007a00000000000000000000000003000c/"
    "00000000000003c000000000000000000000000010018/000000000000078000000000000000000000000000030/"
    "000000000000078000000000000000000000000000000/0000000000000f0000000000000000080000000000000/"
    "0000000000000e0000000000000000000000000000000/000000000000070000000000000000000000000000000/"
    "000000000000030000000000000000000000000000000/000000000000000000000000000000000000000000000/"
    "000000000000000000000000000000000000000000000/000000000000000000000000000000000000000000000/"
    "000000000000000000000000000000000000000000000/000000000000002000000000000000000000000000000/"
    "00000000000000c00000000000001e00020ff9ffe0000/00000000000000c0000000000013fff87fffffffff000/"
    "00000000000003e00000001ffffffff3fffffffffffc0/00000000038400f000001ffffffffffffffffffffffe0/"
    "00000ffff4ffffc000007ffffffffffffffffffffff80/0001ffffffffe000001ffffffffffffffffffffffff00/"
    "004fffffffffe00070fffffffffffffffffffffffff00/0000fffffffffe0080ffffffffffffffffffffffffc00/"
    "0007fffffffffffffffffffffffffffffffffffffff80/ff803ffffffffffffffffffffffffffffffffffffffff/"
    "fffffffffffffffffffffffffffffffffffffffffffff/fffffffffffffffffffffffffffffffffffffffffffff"
).split("/")
ROWS = [f"{int(row, 16):0180b}" for row in LAND]

# Les villes du jeu, dans l'ordre où elles passent quand la Terre tourne (latitude, longitude).
CITIES = {
    "tokyo": (35.7, 139.7),
    "mumbai": (19.1, 72.9),
    "cairo": (30.0, 31.2),
    "geneva": (46.2, 6.1),
    "paris": (48.9, 2.4),
    "rio": (-22.9, -43.2),
    "new-york": (40.7, -74.0),
}


def is_land(lat, lon):
    row = min(89, max(0, int((90 - lat) / 2)))
    return ROWS[row][int(((lon + 180) % 360) / 2) % 180] == "1"


def on_globe(lat, lon, r):
    """Un point du globe. Le méridien de Greenwich regarde vers -Y, donc vers nous."""
    a, b = math.radians(lat), math.radians(lon)
    return (r * math.cos(a) * math.sin(b), -r * math.cos(a) * math.cos(b), r * math.sin(a))


def noise(x, y, z, seed=0):
    """Un bruit doux, juste assez pour les nuages."""
    total = 0.0
    for k, (fx, fy, fz, a) in enumerate(((2.1, 3.3, 1.7, 1.0), (4.7, 2.9, 5.3, 0.6), (9.1, 7.7, 8.3, 0.35))):
        total += a * math.sin(fx * x + seed + k) * math.sin(fy * y + 1.7 * seed - k) * math.sin(fz * z + 0.6 * seed)
    return total


def land_color(lat, lon, rng):
    """Vert, désert ou glace, à la louche."""
    if lat > 70 or lat < -62 or (lat > 60 and -56 < lon < -20):
        return shade(0xF4F8FC, rng.uniform(0.94, 1.0))
    desert = (13 < lat < 33 and -17 < lon < 60) or (24 < lat < 34 and 60 < lon < 72) or (37 < lat < 47 and 55 < lon < 108)
    desert = desert or (-31 < lat < -19 and 117 < lon < 143) or (-28 < lat < -17 and 14 < lon < 24) or (26 < lat < 38 and -116 < lon < -102)
    if desert:
        return shade(0xE8C98A, rng.uniform(0.9, 1.04))
    if -12 < lat < 9:
        return shade(0x3F9A57, rng.uniform(0.9, 1.06))
    if lat > 54:
        return shade(0x7DAE84, rng.uniform(0.92, 1.05))
    return shade(0x66B262, rng.uniform(0.9, 1.06))


def earth():
    """La Terre. Tout le monde y est, sauf toi."""
    rng = random.Random(8)
    globe, clouds = Part("globe"), Part("clouds")
    ball = bmesh.new()
    bmesh.ops.create_icosphere(ball, subdivisions=5, radius=1.0)
    for face in ball.faces:
        x, y, z = face.calc_center_median().normalized()
        lat, lon = math.degrees(math.asin(z)), math.degrees(math.atan2(x, -y))
        if is_land(lat, lon):
            color = land_color(lat, lon, rng)
        elif lat > 80 or lat < -76:
            color = 0xE6F1FA
        else:
            deep = noise(x, y, z, 5) > 0.1
            color = shade(0x2C6FBF if deep else 0x3A83D0, rng.uniform(0.95, 1.04))
        globe.poly([tuple(v.co) for v in face.verts], color)
    ball.free()
    veil = bmesh.new()
    bmesh.ops.create_icosphere(veil, subdivisions=5, radius=1.035)
    for face in veil.faces:
        x, y, z = face.calc_center_median().normalized()
        # De longues écharpes, étirées par les vents, un peu plus serrées loin de l'équateur.
        swirl = noise(2.1 * x + 0.9 * z, 2.1 * y - 0.8 * z, 4.6 * z + 0.7 * x, 2.4) + 0.3 * abs(z)
        if swirl > 0.72:
            clouds.poly([tuple(v.co) for v in face.verts], WHITE)
    veil.free()
    parts = [globe, clouds]
    for name, (lat, lon) in CITIES.items():  # une pièce par ville : le jeu les allume une à une
        at = on_globe(lat, lon, 1.02)
        dot = Part(f"city_{name}", pivot=at)
        dot.ball(0.026, at, 0xFFE9A0, sub=2)
        parts.append(dot)
    return [parts]


def lookout():
    """La plaine au bout du trottoir. Des pas y mènent, et ils ne reviennent pas."""
    rng = random.Random(20)
    p = Part("land")
    n = 22
    xs = [-46.7 + 92 * i / n for i in range(n + 1)]  # aucune couture au milieu : on ne verrait qu'elle
    ys = (-3, 0.8, 3.4, 6.4, 10, 14.5, 21, 30, 42, 58, 74, 92)

    def height(x, y):
        far = max(0.0, (y - 12) / 80)
        swell = 0.5 * math.sin(x * 0.17 + y * 0.09) * min(1, y / 20) + 0.35 * math.sin(x * 0.31 - y * 0.05) * min(1, y / 30)
        crest = 9.5 * far**1.7 * (1 + 0.24 * math.sin(x * 0.11 + 1.1) + 0.12 * math.sin(x * 0.29))
        dip = 1 - 0.42 * math.exp(-((x - 0.5) / 15) ** 2) * far  # un col, pile où il faut
        return swell * (0.0 if y < 10 else 1.0) + crest * dip

    def corner(i, j):  # un maillage un peu bousculé, pour ne pas voir le quadrillage
        x = xs[i] + (0.9 * math.sin(i * 2.7 + j * 1.9) if 0 < i < n else 0)
        y = ys[j] + (0.32 * (ys[j] - ys[j - 1]) * math.sin(i * 1.3 + j * 2.1) if 0 < j < len(ys) - 1 else 0)
        return (x, y, height(x, y))

    for j in range(len(ys) - 1):
        for i in range(n):
            a, b, c, d = corner(i, j), corner(i + 1, j), corner(i + 1, j + 1), corner(i, j + 1)
            low = 0.955 if j < 4 else 0.86  # tout près, les facettes se voient assez comme ça
            tint = shade(DUST, rng.uniform(low, 1.0))
            p.poly([a, b, c], tint)
            p.poly([a, c, d], shade(tint, 0.98))
    for x, y, r in ((-4.6, 6.4, 0.9), (4.9, 4.6, 0.6), (7.5, 9.6, 1.5), (-9.4, 11, 1.9), (1.7, 13.2, 1.1), (-2.4, 16.5, 0.9)):
        n = 14
        z = 0.02
        loop = lambda k, lift, s=0.0: [(x + r * k * a, y - s * r + 0.92 * r * k * b, z + lift) for a, b in circle(n)]
        outer, crest, inner, floor = loop(1.0, 0.0), loop(0.86, 0.13 * r), loop(0.72, 0.012), loop(0.5, 0.014, 0.1)
        for i in range(n):
            j = (i + 1) % n
            p.poly([outer[i], outer[j], crest[j], crest[i]], shade(DUST, 1.1))
            p.poly([crest[i], crest[j], inner[j], inner[i]], shade(DUST, 0.8))
            p.poly([inner[i], inner[j], floor[j], floor[i]], 0x7C7A95)
        p.poly(floor, 0x5E5B78)
    for k in range(26):
        x, y = rng.uniform(-16, 16), rng.uniform(2, 34)
        if abs(x) < 5 and y < 12:
            continue
        r = rng.uniform(0.12, 0.5)
        rock(p, x, y, height(x, y) + r * 0.3, r, seed=k)
    side = 1
    for k in range(11):  # les pas, jusqu'aux autres
        boot(p, 0.0 + side * 0.17, 0.6 + k * 0.62, rng.uniform(-8, 8), 0.02)
        side = -side
    sky = Part("sky")  # des étoiles, plus haut qu'ailleurs
    far = 380
    dot = lambda cx, cz, s, color: sky.poly([(cx + s * a, far, cz + s * b) for a, b in circle(4, start=0.2)], color)
    for _ in range(520):
        dot(rng.uniform(-300, 300), rng.uniform(10, 640), rng.choice((0.5, 0.62, 0.8, 1.1)), rng.choice((0xFFFFFF, 0xFFF1CF, 0xCFE0FF, 0x9FA7D0, 0x7A80A8)))
    for _ in range(22):
        cx, cz, s = rng.uniform(-240, 240), rng.uniform(60, 600), rng.uniform(1.9, 3.2)
        for c, n in ((1, 0), (0, 1)):
            sky.poly([(cx + s * c, far - 0.4, cz + s * n), (cx - 0.22 * n * s, far - 0.4, cz + 0.22 * c * s), (cx - s * c, far - 0.4, cz - s * n), (cx + 0.22 * n * s, far - 0.4, cz - 0.22 * c * s)], 0xFFFFFF)
    glow = Part("glow")  # la lueur qu'on voyait du bout de la rue, sur la crête
    for k in range(14):
        r = 96 - k * 6
        arc = [(0.5 + r * 1.5 * math.cos(math.pi * j / 18), 26 + r * 0.62 * math.sin(math.pi * j / 18)) for j in range(19)]
        ridge(glow, arc, far - 4 - k * 0.2, 0x040B16)
    return [[p, sky, glow]]


MODELS = {
    "ending/earth": earth,
    "ending/lookout": lookout,
}
