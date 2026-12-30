"""Le décor de la Lune : un hôtel en capsules, une serre, un marchand de cailloux, et rien dans le ciel.

Même profil de rue que les autres villes (voir street.py). Entre les bâtiments, le sol continue : chaque
façade apporte son bout de colline. Le ciel est noir à toute heure, et le jeu ne montre pas ce qu'on
devrait y voir : c'est la fin de l'histoire qui s'en charge.
"""

import math
import random

from arrivals import BEAM_Z, PILLAR, mat
from palette import *
from street import CHUNK, ROAD_Z, across, pavement, ridge, ring, strip, write
from tokyo import circle
from toykit import Part, ground_faces, shade

SUIT, VISOR, FOIL = 0xF4F3F8, 0xF0A93C, 0xE9B44C
DUST, DUST_DARK, HOLE = 0xB7B5C8, 0x8D8BA3, 0x2C2A40
HULL, HULL_DARK = 0xE9E8F1, 0xB9B8CB
CORAL, MINT, PLUM, HONEY = 0xF0705A, 0x59C9B0, 0x4B2F63, 0xF2A72E


# ---------------------------------------------------------------------------- les habitants


def astronaut(suit=SUIT, trim=ORANGE, at=(0, 0), arms=("swing", "swing"), visor=VISOR, turned=False, legs=True, prefix=""):
    """Un bonhomme en scaphandre, de la taille des autres. `turned` : il montre son sac à dos."""
    x, y = at
    s = 1 if turned else -1
    body = Part(prefix + "body")
    body.lathe([(0.0, 0.44), (0.25, 0.44), (0.285, 0.7), (0.26, 1.02), (0.15, 1.2)], (x, y, 0), [shade(suit, 0.82), suit, suit, suit], sides=12, scale=(1, 0.86, 1))
    body.cyl(0.298, 0.07, (x, y, 0.66), trim, sides=12, scale=(1, 0.86, 1))
    ring(body, (x, y, 1.21), 0.18, 0.042, trim, sides=12)
    body.ball(0.29, (x, y, 1.49), suit, sub=2)
    body.ball(0.245, (x, y + s * 0.088, 1.5), visor, scale=(1.02, 0.92, 0.82), sub=2)
    for dx, dz, w, h in ((-0.09, 0.08, 0.07, 0.035), (-0.12, 0.03, 0.03, 0.03)):  # un reflet
        body.box(w, 0.012, h, (x - s * dx, y + s * 0.292, 1.5 + dz), WHITE, rot=(s * 14, 0, 0))
    body.box(0.42, 0.2, 0.6, (x, y - s * 0.27, 0.7), shade(suit, 0.88), bevel=0.05)
    for side in (-1, 1):
        body.cyl(0.06, 0.42, (x + side * 0.11, y - s * 0.38, 0.76), trim, sides=7)
    body.box(0.22, 0.05, 0.15, (x, y + s * 0.235, 0.86), shade(suit, 0.7), bevel=0.015)
    for k, color in enumerate((RED, 0x59C9B0, YELLOW)):
        body.box(0.04, 0.02, 0.04, (x - 0.06 + k * 0.06, y + s * 0.262, 0.93), color)
    parts = [body]
    for side, name in ((-1, "l"), (1, "r")):
        if legs:
            leg = Part(f"{prefix}leg_{name}", pivot=(x + side * 0.125, y, 0.56))
            leg.cyl(0.1, 0.46, (x + side * 0.125, y, 0.1), suit, r2=0.12, sides=8)
            leg.cyl(0.115, 0.05, (x + side * 0.125, y, 0.3), trim, sides=8)
            leg.box(0.21, 0.32, 0.15, (x + side * 0.125, y + s * 0.045, 0), shade(suit, 0.62), bevel=0.035)
            parts.append(leg)
        shoulder, pose = (x + side * 0.255, y, 1.08), arms[side > 0]
        if pose == "swing":
            arm = Part(f"{prefix}arm_{name}", pivot=shoulder)
            hand = (x + side * 0.34, y + s * 0.05, 0.68)
            parts.append(arm)
        else:  # bras immobile : `pose` est la position de la main
            arm, hand = body, pose
        arm.tube([shoulder, hand], 0.08, suit, sides=7)
        arm.ball(0.095, shoulder, suit)
        arm.ball(0.092, [h + (h - a) * 0.1 for h, a in zip(hand, shoulder)], trim)
    return parts


def together(part, parts):
    """Réunit un personnage immobile en une seule pièce."""
    for piece in parts:
        part.join(piece)
    return part


def heart_points(k=1.0):
    half = [(0, -0.42), (0.26, -0.14), (0.42, 0.06), (0.44, 0.24), (0.3, 0.42), (0.1, 0.38), (0, 0.24)]
    return [(x * k, z * k) for x, z in half + [(-x, z) for x, z in half[-2:0:-1]]]


def crescent(k=1.0, n=14, bite=0.62):
    """Un croissant de lune, dont le creux regarde à droite."""
    outer = [(math.cos(a), math.sin(a)) for a in (math.radians(62 + 236 * i / n) for i in range(n + 1))]
    inner = [(bite + 0.78 * math.cos(a), 0.78 * math.sin(a)) for a in (math.radians(256 - 152 * i / n) for i in range(n + 1))]
    return [(x * k, z * k) for x, z in outer + inner]


# ---------------------------------------------------------------------------- sol


def pit(p, x, y, r, z=0.0, squash=1.0, rim=0.0):
    """Un petit cratère peint à plat, plus sombre du côté du soleil."""
    n = 9
    for k, color in ((1.0, shade(DUST, 1.1)), (0.8, DUST_DARK), (0.56, shade(DUST_DARK, 0.72))):
        shift = (1 - k) * 0.35 * r
        p.poly([(x + r * k * a, y - shift + r * k * squash * b, z + rim + 0.004 * (2 - k)) for a, b in circle(n, start=0.3)], color)


def boot(p, x, y, turn, z=0.006):
    """Une empreinte. Sans vent pour l'effacer, elle est là pour un million d'années."""
    a = math.radians(turn)
    spot = lambda u, v, lift=0.0: (x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a), z + lift)
    sole = [(-0.045, -0.17), (0.045, -0.17), (0.06, -0.12), (0.055, -0.03), (0.075, 0.06), (0.06, 0.15), (0.0, 0.18), (-0.06, 0.15), (-0.075, 0.06), (-0.055, -0.03), (-0.06, -0.12)]
    p.poly([spot(u, v) for u, v in sole], shade(DUST_DARK, 0.98))
    for k in range(6):
        v, w = -0.135 + k * 0.054, (0.038, 0.046, 0.044, 0.056, 0.06, 0.046)[k]
        p.poly([spot(-w, v - 0.013, 0.002), spot(w, v - 0.013, 0.002), spot(w, v + 0.013, 0.002), spot(-w, v + 0.013, 0.002)], shade(DUST_DARK, 0.8))


def ground(crosswalk):
    """Des dalles, des empreintes, et une chaussée de poussière où tout le monde est déjà passé."""
    rng = random.Random(170 + crosswalk)
    walk, line, detail = pavement(170 + crosswalk, paving=(0.82, 0.96), kerb=0xE4E2EE)
    road = Part("road")
    for i in range(12):  # la poussière n'est jamais de la même couleur
        y0 = i * CHUNK / 12
        for x0, x1 in ((2.8, 4.9), (4.9, 7.1), (7.1, 9.35)):
            strip(road, x0, x1, y0, y0 + CHUNK / 12, shade(0xFFFFFF, rng.uniform(0.88, 1.0)), ROAD_Z)
    for x in (5.25, 6.65, 7.45, 8.85):  # les traces de roues, en chevrons
        for k in range(42):
            y = k * 0.5
            detail.poly([(x - 0.15, y, ROAD_Z + 0.008), (x, y + 0.12, ROAD_Z + 0.008), (x, y + 0.24, ROAD_Z + 0.008), (x - 0.15, y + 0.12, ROAD_Z + 0.008)], 0x6B6982)
            detail.poly([(x, y + 0.12, ROAD_Z + 0.008), (x + 0.15, y, ROAD_Z + 0.008), (x + 0.15, y + 0.12, ROAD_Z + 0.008), (x, y + 0.24, ROAD_Z + 0.008)], 0x6B6982)
    for x, y, r in ((3.5, 3.0, 0.42), (6.0, 17.2, 0.36), (4.1, 14.4, 0.3)) if not crosswalk else ((3.6, 17.4, 0.44), (6.05, 3.2, 0.32)):
        pit(detail, x, y, r, ROAD_Z + 0.004)
    if crosswalk:  # le passage piéton le moins utilisé du système solaire
        for k in range(7):
            x0 = 3.0 + k * 0.9
            strip(detail, x0, x0 + 0.5, 8, 11.2, WHITE, ROAD_Z + 0.014)
    y, side = 0.6, 1
    while y < CHUNK - 0.4:  # quelqu'un est passé le long du mur, à grandes enjambées
        boot(detail, -2.1 + side * 0.15 + rng.uniform(-0.05, 0.05), y, rng.uniform(-12, 12))
        y, side = y + rng.uniform(0.9, 1.3), -side
    return [walk, road, line, detail]


# ---------------------------------------------------------------------------- façades


def rise(y):
    """Hauteur du terrain derrière les façades, la même partout : les morceaux se raccordent."""
    return 0.0 if y <= 0.8 else 0.16 * (y - 0.8) ** 0.95


def terrain(b, w, seed, bumps=()):
    """La colline derrière un bâtiment. `bumps` = [(x, y, rayon, hauteur)]."""
    rng = random.Random(seed)
    nx, rows = 6, (0, 1.2, 3, 5.5, 9, 14, 21, 30)

    def height(x, y):
        edge = min(1, (w / 2 - abs(x)) / 1.1)  # aux bords, rien ne dépasse : le voisin s'y raccorde
        z = rise(y)
        for bx, by, r, h in bumps:
            d = math.hypot(x - bx, y - by) / r
            if d < 1:
                z += h * (1 - d * d) ** 2 * edge
        return z

    for y0, y1 in zip(rows, rows[1:]):
        for i in range(nx):
            x0, x1 = -w / 2 + i * w / nx, -w / 2 + (i + 1) * w / nx
            corners = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
            a, c, d, e = [(x, y, height(x, y)) for x, y in corners]
            tint = shade(DUST, rng.uniform(0.86, 1.0) * (1 - y0 * 0.006))
            b.poly([a, c, d], tint)
            b.poly([a, d, e], shade(tint, 0.97))


def rock(p, x, y, z, r, color=None, seed=0):
    rng = random.Random(seed + round(x * 31 + y * 17))
    spin = [rng.uniform(0, 90) for _ in range(3)]
    p.ball(r, (x, y, z), color or shade(DUST, rng.uniform(0.8, 1.05)), scale=(rng.uniform(0.9, 1.25), 1, rng.uniform(0.6, 0.85)), rot=spin)


def finish(b, fine):
    hidden = lambda c, n, area: (n.y > 0.72 and n.z < 0.5) or ground_faces(c, n)
    return [[b.cull(hidden), fine.cull(hidden)]]


def porthole(b, x, y, z, r, rim, glass=WARM, sides=14):
    """Un hublot, tourné vers la rue."""
    b.cyl(r * 1.22, 0.1, (x, y + 0.02, z), rim, sides=sides, rot=(90, 0, 0))
    b.cyl(r, 0.12, (x, y, z), glass, sides=sides, rot=(90, 0, 0))


def neon(b, text, x, z, h, w, color, ink=WARM, y=0.0, pad=0.16):
    """Une enseigne : un bandeau, un liseré, et le mot."""
    b.box(w + 0.12, 0.14, h + pad * 2 + 0.12, (x, y - 0.03, z - 0.06), shade(color, 1.5))
    b.box(w, 0.14, h + pad * 2, (x, y - 0.09, z), color)
    write(b, text, x, z + pad, h, ink, y=y - 0.17)


def hotel():
    """L'hôtel des jeunes mariés : une pyramide de capsules. Toutes les chambres ont vue sur rien."""
    w = 8.4
    b, fine = Part("facade"), Part("fine")
    terrain(b, w, 1, [(2.5, 12, 6, 2.2), (-2.5, 16, 5, 1.4)])
    b.box(7.8, 3.4, 3.1, (0, 1.75, 0), HULL, bevel=0.22)
    b.box(7.86, 3.44, 0.4, (0, 1.75, 0.5), 0xE86A92)
    for row, (count, z) in enumerate(((3, 4.28), (2, 6.5), (1, 8.72))):
        for k in range(count):
            x = (k - (count - 1) / 2) * 2.42
            b.cyl(1.14, 3.2, (x, 3.45, z), (HULL, 0xF6D9E2)[(k + row) % 2], sides=16, rot=(90, 0, 0))
            ring(b, (x, 0.3, z), 1.12, 0.09, 0xE86A92, (90, 0, 0), 16)
            lit = (k + row) % 3 != 1
            porthole(b, x, 0.22, z, 0.62, WHITE, WARM if lit else 0x4C4570)
            for side in (-1, 1):  # des rideaux tirés : c'est une lune de miel
                fine.front(x + side * 0.36, z - 0.42, 0.28, 0.84, 0xE86A92 if lit else 0x6A3B66, y=0.08)
    b.box(1.9, 0.3, 2.5, (0, -0.05, 0), 0xE86A92, bevel=0.08)  # la porte
    b.box(1.5, 0.1, 2.2, (0, -0.2, 0), WARM)
    b.box(0.06, 0.06, 2.2, (0, -0.27, 0), 0xE86A92)
    b.box(2.5, 1.0, 0.16, (0, -0.5, 2.56), 0xE86A92, bevel=0.05)
    for side in (-1, 1):
        for x in (1.75, 2.95):
            porthole(b, side * x, 0.02, 1.75, 0.38, WHITE, WARM)
        b.tube([(side * 1.12, -0.92, 0), (side * 1.12, -0.92, 2.56)], 0.05, WHITE, sides=6)
    neon(b, "HÔTEL", 0, 2.72, 0.84, 3.4, PLUM, y=-0.06, pad=0.13)
    b.cyl(0.07, 1.0, (0, 1.4, 9.8), HULL_DARK, sides=6)
    b.prism(crescent(0.95), 0.2, (-0.1, 1.3, 11.5), WARM)
    b.prism(heart_points(0.75), 0.22, (0.62, 1.26, 11.45), 0xE8365F)
    return finish(b, fine)


def tomato(p, x, y, z, r):
    p.ball(r, (x, y, z), 0xE8432E, scale=(1, 1, 0.86))
    p.cyl(r * 0.5, r * 0.18, (x, y, z + r * 0.72), 0x3F8F4B, r2=0.0, sides=5)


def greenhouse():
    """La serre : des tomates grosses comme des ballons. Sans pesanteur, elles ont pris leurs aises."""
    w = 8.4
    b, fine = Part("facade"), Part("fine")
    terrain(b, w, 2, [(-2.8, 13, 5, 1.8)])
    r, cy = 3.75, 3.95
    b.cyl(r + 0.12, 0.7, (0, cy, 0), HULL, sides=20)
    b.cyl(r + 0.16, 0.16, (0, cy, 0.7), MINT, sides=20)
    b.cyl(r - 0.15, 0.1, (0, cy, 0.78), 0x6B4A3A, sides=20)
    base = 0.86
    for k in range(12):  # les arceaux
        a = math.tau * k / 12 + 0.13
        arc = [(r * math.cos(t) * math.cos(a), cy + r * math.cos(t) * math.sin(a), base + r * 1.12 * math.sin(t)) for t in (math.radians(d) for d in (0, 22, 46, 68, 90))]
        (b if k % 2 else fine).tube(arc, 0.05, WHITE, sides=5)
    for t in (0.42, 0.74):
        rr, z = r * math.cos(t), base + r * 1.12 * math.sin(t)
        b.tube([(rr * x, cy + rr * y, z) for x, y in [*circle(20), circle(20)[0]]], 0.04, WHITE, sides=4)
    b.ball(0.3, (0, cy, base + r * 1.12), MINT)
    for x, z, h, tilt in ((-1.75, 2.0, 1.5, 0.3), (-1.35, 2.2, 0.9, 0.3), (1.5, 3.1, 0.8, -0.3)):  # des reflets de verre
        y = cy - math.sqrt(max(0, (r * 1.0) ** 2 - x * x)) * 0.86
        b.poly([(x, y, z), (x + 0.16, y, z), (x + 0.16 + tilt, y + 0.3, z + h), (x + tilt, y + 0.3, z + h)], 0xDDF6F4)
    for k in range(9):  # les plants de tomates
        x, y = (k % 3 - 1) * 1.7 + 0.3 * (k // 3 % 2), 1.6 + (k // 3) * 1.35
        top = 1.5 + 0.35 * ((k * 5) % 4)
        b.cyl(0.05, top, (x, y, base), 0x4E9A52, sides=5)
        for j in range(3):
            a = k + j * 2.1
            b.ball(0.42 - 0.06 * j, (x + 0.2 * math.cos(a), y + 0.2 * math.sin(a), base + top * (0.55 + 0.22 * j)), (0x4E9A52, 0x65B35F, 0x3F8F4B)[(j + k) % 3])
        for j in range(2):
            a = k * 1.7 + j * 2.6
            tomato(b, x + 0.42 * math.cos(a), y - 0.34, base + top * (0.42 + 0.3 * j), 0.23)
    for x in (-2.3, 2.3):  # la lumière rose des serres
        b.box(0.24, 2.2, 0.1, (x, cy, base + 2.5), 0xFF9AD0)
    for k in range(13):  # et des salades au premier rang
        a = math.radians(200 + k * 11.6)
        b.ball(0.24, ((r - 0.5) * math.cos(a), cy + (r - 0.5) * math.sin(a), base + 0.12), (0x86CF6E, 0x9ADB7F)[k % 2], scale=(1, 1, 0.75))
    neon(b, "SALADES", 0, 0.1, 0.4, 3.0, 0x2A6B50, y=0.0, pad=0.12)
    return finish(b, fine)


def observatory():
    """L'observatoire. Il écoute le silence, donc on est prié de se taire."""
    w = 8.4
    b, fine = Part("facade"), Part("fine")
    terrain(b, w, 3, [(3, 13, 5, 2.0), (-3, 11, 4, 1.2)])
    r, cy = 3.4, 3.6
    b.cyl(r, 4.4, (0, cy, 0), HULL, sides=20)
    b.cyl(r + 0.08, 0.36, (0, cy, 0.4), 0x6C5FB0, sides=20)
    b.cyl(r + 0.16, 0.34, (0, cy, 4.3), 0x6C5FB0, sides=20)
    dome = [(r * math.cos(t), r * math.sin(t)) for t in (math.radians(d) for d in (0, 16, 33, 50, 68, 90))]
    b.lathe(dome, (0, cy, 4.62), [0xD4D2E4, 0xE4E3EE, 0xD4D2E4, 0xE4E3EE, 0xD4D2E4], sides=20)
    slit = [(0.9, 0.35), (0.86, 1.8), (0.72, 3.0), (0.4, 3.35)]
    for (x0, z0), (x1, z1) in zip(slit, slit[1:]):  # la fente, et le télescope qui en sort
        y0, y1 = (cy - math.sqrt(max(0, (r + 0.05) ** 2 - z * z - x * x)) for x, z in ((x0, z0), (x1, z1)))
        b.poly([(-x0, y0, 4.62 + z0), (x0, y0, 4.62 + z0), (x1, y1, 4.62 + z1), (-x1, y1, 4.62 + z1)], 0x2B2745)
    b.cyl(0.56, 3.4, (0, 2.6, 5.7), WHITE, sides=12, rot=(42, 0, 0))
    b.cyl(0.64, 0.4, (0, 0.62, 7.9), 0x6C5FB0, sides=12, rot=(42, 0, 0))
    b.cyl(0.5, 0.06, (0, 0.34, 8.22), 0x9FE3F2, sides=12, rot=(42, 0, 0))
    b.box(1.3, 0.5, 2.4, (0, 0.14, 0), 0x6C5FB0, bevel=0.06)
    b.box(1.0, 0.1, 2.1, (0, -0.12, 0), 0x3A3560)
    b.front(0, 1.2, 0.5, 0.5, WARM, y=-0.175)
    for x, y in ((-2.1, 0.88), (2.1, 0.88), (-2.95, 1.86), (2.95, 1.86)):
        turn = math.degrees(math.atan2(x, cy - y))
        window = Part("w")
        porthole(window, 0, 0, 0, 0.4, WHITE)
        b.join(window.moved((x, y, 2.6), turn))
    neon(b, "CHUT", 0, 2.72, 0.7, 2.7, 0x33305C, y=0.0)
    return finish(b, fine)


def lander():
    """Un module de 1969, garé là depuis. Personne n'a osé mettre d'amende."""
    w = 8.4
    b, fine = Part("facade"), Part("fine")
    terrain(b, w, 4, [(2.2, 9, 5, 2.6), (-2.6, 12, 5, 2.0), (-3.0, 3.4, 1.6, 0.5)])
    x, y, z = -0.9, 3.6, 1.35
    b.cyl(1.35, 1.0, (x, y, z), FOIL, sides=8)
    b.cyl(1.4, 0.12, (x, y, z + 0.94), shade(FOIL, 0.8), sides=8)
    for k in range(6):  # le papier doré, tout froissé
        fine.box(0.5, 0.03, 0.36, (x - 1.0 + 0.4 * k, y - 1.27, z + 0.1 + 0.3 * (k % 2)), shade(FOIL, (1.14, 0.86)[k % 2]), rot=(0, 8 * (-1) ** k, 0))
    b.cyl(0.5, 0.6, (x, y, z - 0.55), 0x5B586E, r2=0.3, sides=10)
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        c, s = math.cos(a), math.sin(a)
        ground_z = rise(y + 2.3 * s) + 0.08
        b.tube([(x + 1.2 * c, y + 1.2 * s, z + 0.7), (x + 2.2 * c, y + 2.2 * s, ground_z)], 0.07, FOIL, sides=6)
        b.tube([(x + 1.2 * c, y + 1.2 * s, z + 0.1), (x + 1.9 * c, y + 1.9 * s, ground_z + 0.5)], 0.045, FOIL, sides=5)
        b.cyl(0.36, 0.1, (x + 2.24 * c, y + 2.24 * s, ground_z - 0.06), HULL_DARK, r2=0.26, sides=10)
    b.box(1.9, 1.7, 1.1, (x, y, z + 1.06), HULL, bevel=0.24)
    b.box(1.1, 1.0, 0.7, (x + 0.2, y, z + 2.1), HULL_DARK, bevel=0.2)
    for side in (-1, 1):
        b.poly([(x + side * 0.55 - 0.24, y - 0.86, z + 1.9), (x + side * 0.55 - side * 0.24 * 0, y - 0.88, z + 1.5), (x + side * 0.55 + 0.24, y - 0.86, z + 1.9)], 0x2F2C48)
    b.box(0.6, 0.06, 0.7, (x, y - 0.88, z + 1.06), 0x5B586E)
    b.cyl(0.5, 0.08, (x - 0.9, y, z + 2.6), WHITE, r2=0.12, sides=10, rot=(-60, 0, 30))
    for side in (-1, 1):
        b.tube([(x + side * 0.2, y - 1.3, z + 0.8), (x + side * 0.2, y - 1.75, 0.3)], 0.025, STEEL, sides=4)
    for k in range(5):
        fine.box(0.42, 0.04, 0.04, (x, y - 1.36 - k * 0.09, z + 0.62 - k * 0.34), STEEL)
    b.box(0.5, 0.05, 0.3, (x + 0.7, y - 1.75, 1.0), YELLOW, rot=(0, 5, 0))  # si, quand même : une amende
    write(b, "P", x + 0.7, 1.05, 0.2, INK, y=y - 1.785)
    hx, hy = 2.6, 1.5  # le neuvième trou du golf
    b.cyl(0.03, 2.2, (hx, hy, rise(hy)), WHITE, sides=5)
    b.poly([(hx, hy - 0.02, 2.3), (hx + 0.86, hy - 0.02, 2.06), (hx, hy - 0.02, 1.8)][::-1], RED)
    b.poly([(hx, hy, 2.3), (hx + 0.86, hy, 2.06), (hx, hy, 1.8)], RED)
    write(b, "9", hx + 0.24, 1.94, 0.24, WHITE, y=hy - 0.04)
    b.ball(0.09, (hx - 0.6, hy - 0.4, rise(hy) + 0.09), WHITE)
    for k, (rx, ry, rr) in enumerate(((3.5, 2.8, 0.4), (-3.5, 1.6, 0.3), (3.2, 0.9, 0.2), (1.2, 6.5, 0.6))):
        rock(b, rx, ry, rise(ry) + rr * 0.3, rr, seed=k)
    return finish(b, fine)


def bottle(p, x, y, z, k, color):
    p.cyl(0.085 * k, 0.26 * k, (x, y, z), color, sides=7)
    p.cyl(0.085 * k, 0.07 * k, (x, y, z + 0.26 * k), color, r2=0.03 * k, sides=7)
    p.cyl(0.03 * k, 0.09 * k, (x, y, z + 0.33 * k), WHITE, sides=5)


def air_bar():
    """Le bar à air : à la pression, évidemment."""
    w = 6.3
    b, fine = Part("facade"), Part("fine")
    terrain(b, w, 5, [(1.5, 11, 4, 1.5)])
    r, cy = 3.0, 3.1
    dome = [(r * math.cos(t), 0.4 + r * 1.05 * math.sin(t)) for t in (math.radians(d) for d in (0, 15, 30, 46, 63, 90))]
    b.cyl(r + 0.06, 0.44, (0, cy, 0), shade(CORAL, 0.8), sides=18)
    b.lathe(dome, (0, cy, 0), [CORAL, HULL, CORAL, HULL, CORAL], sides=18)
    b.box(4.3, 1.9, 2.5, (0, 0.98, 0), HULL, bevel=0.12)
    b.box(4.0, 0.1, 1.15, (0, 0.02, 1.05), WARM)
    for k in range(18):
        x, z = -1.72 + (k % 9) * 0.43, 1.12 + 0.56 * (k // 9)
        bottle(fine, x, -0.12, z, 1.0, (0x7FD4EE, 0xF2A0B8, 0x9BE3B4, 0xF6D66B)[(k * 3) % 4])
    b.box(4.0, 0.24, 0.05, (0, -0.1, 1.64), WHITE)
    b.box(4.4, 0.62, 0.12, (0, -0.32, 0.92), WHITE, bevel=0.03)
    b.box(4.2, 0.4, 0.92, (0, -0.2, 0), CORAL)
    for k in range(3):  # les tabourets, vissés au sol
        x = -1.3 + k * 1.3
        b.cyl(0.05, 0.6, (x, -0.85, 0), HULL_DARK, sides=6)
        b.cyl(0.2, 0.1, (x, -0.85, 0.6), (MINT, YELLOW, MINT)[k], sides=10)
    neon(b, "BAR À AIR", 0, 2.36, 0.68, 4.0, 0x7A2438, y=-0.05, pad=0.12)
    for k in range(3):  # trois bulles qui s'échappent de l'enseigne
        b.ball(0.3 - 0.07 * k, (1.7 + 0.32 * k, 0.4, 3.5 + 0.55 * k), 0xBFF0FA, sub=2)
    return finish(b, fine)


def rock_shop():
    """Le marchand de cailloux. Il y en a partout, mais les siens ont une étiquette."""
    w = 6.3
    rng = random.Random(7)
    b, fine = Part("facade"), Part("fine")
    terrain(b, w, 6, [(-1.5, 10, 4, 1.3)])
    b.box(5.7, 3.6, 3.3, (0, 1.85, 0), 0x3E8E9E, bevel=0.2)
    b.box(5.76, 3.64, 0.3, (0, 1.85, 0.16), shade(0x3E8E9E, 0.75))
    b.box(3.5, 0.1, 1.6, (-0.75, 0.02, 0.72), WARM)
    for row in range(2):
        b.box(3.5, 0.34, 0.06, (-0.75, -0.14, 0.76 + row * 0.8), WHITE)
        for k in range(5):
            x, z, s = -2.1 + k * 0.68, 0.84 + row * 0.8, rng.uniform(0.17, 0.23)
            (b if k % 2 else fine).ball(s, (x, -0.16, z + s * 0.6), (0xC9C6DA, 0xE0B7C9, 0xA9BFE0, 0xD9CFA8, 0xB9D9C6)[(k * 2 + row) % 5], scale=(1.1, 0.8, 0.8), rot=(k * 20, k * 35, 0))
            fine.box(0.17, 0.02, 0.09, (x, -0.34, z - 0.09), YELLOW)
    b.box(1.2, 0.1, 2.4, (1.9, 0.0, 0), WHITE, bevel=0.03)
    b.box(0.92, 0.06, 1.7, (1.9, -0.05, 0.5), 0x9FE3F2)
    fine.box(0.06, 0.08, 0.32, (1.56, -0.1, 1.0), INK)
    neon(b, "CAILLOUX", 0, 2.5, 0.52, 4.6, 0x24505A, y=-0.02)
    b.ball(1.35, (0.2, 1.9, 4.35), DUST, scale=(1.25, 1, 0.92), rot=(20, 30, 10), sub=2)  # la pièce maîtresse
    for a, c, k in ((1.3, 0.4, 0.3), (-0.5, 1.0, 0.36), (0.5, 0.95, 0.24), (-0.9, 0.2, 0.22)):
        b.cyl(k, 0.1, (0.2 + a * 0.9, 0.62 + 0.16 * abs(a), 4.35 + c * 0.7), shade(DUST_DARK, 0.86), sides=9, rot=(90, 0, 0))
    ring(b, (0.2, 1.9, 4.35), 1.52, 0.09, 0xE8365F, (0, 90, 0), 20)
    for side in (-1, 1):
        b.ball(0.34, (0.2 + side * 0.34, 1.7, 5.75), 0xE8365F, scale=(1.2, 0.5, 0.7), rot=(0, side * -24, 0))
    b.box(1.0, 0.05, 0.5, (1.75, 0.5, 3.6), YELLOW, rot=(0, -10, 0))
    write(b, "9.-", 1.78, 3.71, 0.28, INK, y=0.46)
    return finish(b, fine)


def garage():
    """Le garage : révision des 384 000 kilomètres."""
    w = 6.3
    b, fine = Part("facade"), Part("fine")
    terrain(b, w, 7, [(1.8, 12, 4, 1.7)])
    r = 2.85
    arch = [(r * math.cos(a), 0.55 + r * math.sin(a)) for a in (math.radians(180 - 15 * k) for k in range(13))]
    b.prism([(-r, 0), *arch, (r, 0)], 5.0, (0, 0.1, 0), 0xD9D7E6, side=0xF2C24A)
    for y in (0.0, 1.7, 3.4):  # les nervures du hangar
        for (x0, z0), (x1, z1) in zip(arch, arch[1:]):
            b.poly([(x0 * 1.03, y, z0 * 1.02), (x1 * 1.03, y, z1 * 1.02), (x1 * 1.03, y + 0.34, z1 * 1.02), (x0 * 1.03, y + 0.34, z0 * 1.02)], 0xC98F1F)
    b.box(3.4, 0.1, 2.3, (0, 0.04, 0), 0x3A3752)  # la porte, à moitié levée
    for k in range(4):
        b.box(3.4, 0.08, 0.2, (0, -0.02, 1.52 + 0.21 * k), (HULL, HULL_DARK)[k % 2])
    for side in (-1, 1):  # le nez du client précédent
        b.cyl(0.36, 0.3, (side * 0.95 - 0.15, 0.0, 0.36), INK, sides=12, rot=(0, 90, 0))
    b.box(1.5, 0.3, 0.4, (0, -0.02, 0.42), CORAL, bevel=0.05)
    for side in (-1, 1):
        b.cyl(0.13, 0.08, (side * 0.5, -0.16, 0.62), WARM, sides=9, rot=(90, 0, 0))
    for x, n in ((-2.35, 4), (2.4, 2)):  # les pneus
        for k in range(n):
            ring(b, (x, -0.42, 0.13 + k * 0.24), 0.26, 0.12, (INK, 0x3F4358)[k % 2], sides=10)
    neon(b, "GARAGE", 0, 2.42, 0.48, 3.3, 0x5A3A12, y=0.0)
    b.cyl(0.06, 1.9, (-1.5, 1.6, 2.9), HULL_DARK, sides=6)  # une antenne, qui ne capte rien
    b.cyl(0.14, 0.22, (-1.5, 1.6, 4.8), WHITE, r2=0.75, sides=12, rot=(50, 0, 20))
    b.tube([(-1.5, 1.5, 4.95), (-1.26, 0.9, 5.5)], 0.03, INK, sides=4)
    b.ball(0.08, (-1.26, 0.9, 5.5), RED)
    return finish(b, fine)


def rocket():
    """Une fusée, garée en épi. Le moteur est froid, le ticket de parking aussi."""
    w = 6.3
    b, fine = Part("facade"), Part("fine")
    terrain(b, w, 8, [(-2, 12, 4, 1.4)])
    x, y = 0.1, 3.0
    b.cyl(2.3, 0.3, (x, y, 0), HULL_DARK, sides=16)
    b.cyl(2.0, 0.08, (x, y, 0.3), 0x5B586E, sides=16)
    hull = [(0.62, 1.5), (0.98, 2.1), (1.22, 3.6), (1.24, 5.2), (1.02, 6.9), (0.66, 8.2), (0.22, 9.2), (0.0, 9.5)]
    b.lathe(hull, (x, y, 0), [0x2F7F8C, 0xF3EBDD, 0xF3EBDD, 0xF3EBDD, 0xF3EBDD, 0x2F7F8C, 0x2F7F8C], sides=16)
    b.cyl(0.5, 0.7, (x, y, 0.9), 0x5B586E, r2=0.66, sides=12)
    ring(b, (x, y, 4.35), 1.23, 0.06, HONEY, sides=16)
    for k in range(3):
        a = math.radians(-90 + 120 * k)
        c, s = math.cos(a), math.sin(a)
        fin = [(0.9, 3.6), (1.9, 2.2), (2.1, 0.38), (1.8, 0.38), (1.55, 1.3), (0.8, 1.9)]
        blade = Part("fin")
        blade.prism([(u, v) for u, v in fin], 0.16, (0, -0.08, 0), HONEY)
        b.join(blade.moved((x, y, 0), math.degrees(a)))
        del c, s
    for z, r0 in ((5.7, 0.42), (4.75 - 1.6, 0.0)):
        if r0:
            porthole(b, x, y - 1.2, z, r0, HONEY, 0x9FE3F2)
    b.box(0.66, 0.1, 1.2, (x, y - 1.24, 2.5), 0x2F7F8C, bevel=0.03)
    for side in (-1, 1):
        b.tube([(x + side * 0.24, y - 1.3, 2.5), (x + side * 0.24, y - 1.9, 0.3)], 0.03, STEEL, sides=4)
    for k in range(6):
        fine.box(0.5, 0.05, 0.05, (x, y - 1.34 - k * 0.1, 2.25 - k * 0.36), STEEL)
    b.cyl(0.05, 1.7, (2.4, 0.6, 0), HULL_DARK, sides=6)
    b.box(0.95, 0.08, 0.95, (2.4, 0.56, 1.6), 0x2F5FB0, bevel=0.03)
    write(b, "P", 2.4, 1.78, 0.56, WHITE, y=0.51)
    for k in range(4):  # un cordon, pour la forme
        px = -2.7 + k * 0.62
        fine.cyl(0.04, 0.7, (px, 0.5, 0), YELLOW, sides=5)
        if k < 3:
            fine.tube([(px, 0.5, 0.62), (px + 0.31, 0.5, 0.48), (px + 0.62, 0.5, 0.62)], 0.02, RED, sides=4)
    return finish(b, fine)


# ---------------------------------------------------------------------------- mobilier


def lamp():
    """Un lampadaire en col de cygne. Personne ne s'y cogne : il y a de la place au-dessus."""
    p = Part("lamp")
    p.cyl(0.17, 0.3, (0, 0, 0), HULL_DARK, r2=0.1, sides=9)
    p.cyl(0.055, 3.2, (0, 0, 0.3), HULL, sides=7)
    p.tube([(0, 0, 3.5), (-0.12, 0, 3.86), (-0.4, 0, 4.0), (-0.66, 0, 3.86)], 0.045, HULL, sides=6)
    p.ball(0.27, (-0.7, 0, 3.58), WARM, sub=2)
    p.cyl(0.2, 0.09, (-0.7, 0, 3.78), CORAL, r2=0.08, sides=10)
    return [[p.cull(ground_faces)]]


def bell_tree():
    """Un arbre sous cloche. Le seul à trois jours de fusée, alors on le regarde."""

    def one(leaf, fruit, top):
        p = Part("tree")
        p.cyl(0.42, 0.5, (0, 0.42, 0), HULL, r2=0.46, sides=12)
        p.cyl(0.47, 0.08, (0, 0.42, 0.5), MINT, sides=12)
        p.cyl(0.4, 0.03, (0, 0.42, 0.58), 0x6B4A3A, sides=12)
        p.cyl(0.045, 0.66, (0, 0.42, 0.58), 0x8A5A3C, sides=6)
        for k, (dx, dy, dz, r) in enumerate(((0, 0, 0.92, 0.27), (0.14, -0.06, 0.74, 0.19), (-0.15, 0.03, 0.78, 0.2), (0.02, 0, 1.16, 0.17))):
            p.ball(r, (dx, 0.42 + dy, 0.58 + dz * top), shade(leaf, 1 + 0.07 * k))
        for k in range(5):
            a = k * 1.35
            p.ball(0.05, (0.23 * math.cos(a), 0.42 + 0.2 * math.sin(a) - 0.06, 0.58 + (0.72 + 0.1 * (k % 3)) * top), fruit)
        r, base = 0.45, 0.58
        for k in range(4):  # la cloche : on ne voit que ses arêtes et son bouton
            a = math.pi * k / 4 + 0.4
            c, s = r * math.cos(a), r * math.sin(a)
            p.tube([(c, 0.42 + s, base), (c, 0.42 + s, base + 0.9), (c * 0.7, 0.42 + s * 0.7, base + 1.26), (0, 0.42, base + 1.42), (-c * 0.7, 0.42 - s * 0.7, base + 1.26), (-c, 0.42 - s, base + 0.9), (-c, 0.42 - s, base)], 0.014, 0xE8FBFF, sides=3)
        p.ball(0.07, (0, 0.42, base + 1.48), MINT)
        return [p.cull(ground_faces)]

    return [one(0x4E9A52, 0xF58634, 1.0), one(0xE58FB0, 0xFBF8F1, 1.0)]


def dish():
    """Une parabole. Quatre barres de réseau, toutes imaginaires."""
    p = Part("dish")
    for k in range(3):
        a = math.tau * k / 3 + 0.5
        p.tube([(0, 0.4, 0.8), (0.34 * math.cos(a), 0.4 + 0.34 * math.sin(a), 0)], 0.03, HULL_DARK, sides=5)
    p.cyl(0.07, 0.3, (0, 0.4, 0.74), HULL, sides=7)
    p.cyl(0.1, 0.24, (0.02, 0.4, 1.1), WHITE, r2=0.56, sides=14, rot=(48, 0, 14))
    p.cyl(0.02, 0.5, (0.02, 0.36, 1.14), INK, sides=4, rot=(48, 0, 14))
    p.ball(0.06, (0.1, 0.0, 1.48), RED)
    return [[p.cull(ground_faces)]]


def oxygen():
    """Des bouteilles d'air, à disposition. Une par personne, soyez sympas."""
    p = Part("rack")
    p.box(0.44, 1.5, 0.08, (0, 0.75, 0.04), HULL_DARK)
    for y in (0.02, 1.46):
        p.box(0.44, 0.05, 1.0, (0, y, 0.04), YELLOW)
    p.box(0.05, 1.5, 0.06, (-0.2, 0.75, 0.74), YELLOW)
    for k in range(5):
        y, color = 0.2 + k * 0.275, (0x4FA3D9, WHITE, 0x4FA3D9, CORAL, 0x4FA3D9)[k]
        if k == 3:
            continue  # il en manque déjà une
        p.cyl(0.125, 0.86, (0, y, 0.1), color, sides=9)
        p.cyl(0.125, 0.1, (0, y, 0.96), color, r2=0.05, sides=9)
        p.cyl(0.04, 0.1, (0, y, 1.06), INK, sides=6)
    return [[p.cull(ground_faces)]]


def star(p, x, y, z, r, color, thick=0.07):
    points = [((r if k % 2 == 0 else r * 0.45) * math.sin(math.pi * k / 5), (r if k % 2 == 0 else r * 0.45) * math.cos(math.pi * k / 5)) for k in range(10)]
    p.prism(points, thick, (x, y, z), color, side=shade(color, 0.8))


def star_lights():
    """Une guirlande d'étoiles en travers de la rue. Les vraies sont derrière, moins régulières."""
    p = Part("lights")
    x0, x1, n = -2.7, 11.6, 16
    point = lambda t: (x0 + (x1 - x0) * t, 6.6 - 1.1 * 4 * t * (1 - t))
    for side, x in ((-1, x0), (1, x1)):
        p.cyl(0.07, 6.7, (x - side * 0.14, 0, 0), HULL, sides=6)
    for k in range(n):
        (xa, za), (xb, zb) = point(k / n), point((k + 1) / n)
        p.poly([(xa, 0, za - 0.03), (xb, 0, zb - 0.03), (xb, 0, zb), (xa, 0, za)], HULL_DARK)
        if k % 2:
            star(p, (xa + xb) / 2, -0.03, (za + zb) / 2 - 0.26, 0.24, WARM)
        else:
            p.ball(0.08, ((xa + xb) / 2, 0, (za + zb) / 2 - 0.12), (CORAL, MINT)[k // 2 % 2])
    x, z = point(0.5)
    p.prism(crescent(0.62), 0.14, (x, -0.07, z - 0.72), WARM)
    return [[p]]


# ---------------------------------------------------------------------------- véhicules


def mesh_wheel(p, x, y, r=0.42, width=0.3):
    """Une roue en grillage, comme en 1971 : sans air, pas de pneus."""
    # `x` : le flanc extérieur de la roue.
    side = 1 if x > 0 else -1
    p.cyl(r, width, (x - side * width, y, r), 0x9A98B0, sides=12, rot=(0, 90 * side, 0))
    p.cyl(r * 0.72, width + 0.03, (x - side * (width + 0.01), y, r), 0x55526C, sides=10, rot=(0, 90 * side, 0))
    p.cyl(r * 0.26, width + 0.07, (x - side * (width + 0.02), y, r), FOIL, sides=7, rot=(0, 90 * side, 0))


def buggy(paint, trims, length=3.3):
    """Une jeep lunaire et ses deux touristes, l'avant en y = 0."""
    p = Part("buggy")
    for y in (0.55, length - 0.6):
        for side in (-1, 1):
            mesh_wheel(p, side * 0.92, y)
            across(p, [(-0.56, 0), (-0.4, 0.2), (0.4, 0.2), (0.56, 0), (0.5, 0), (0.36, 0.14), (-0.36, 0.14), (-0.5, 0)], 0.34, (side * 0.92, y, 0.8), paint)
    p.box(1.3, length - 0.3, 0.16, (0, length / 2, 0.5), HULL, bevel=0.04)
    p.box(1.2, 0.5, 0.42, (0, 0.42, 0.62), paint, bevel=0.08)
    for side in (-1, 1):
        p.cyl(0.1, 0.06, (side * 0.4, 0.16, 0.86), WARM, sides=8, rot=(90, 0, 0))
        p.box(0.5, 0.5, 0.1, (side * 0.34, 1.75, 0.72), paint, bevel=0.03)
        p.box(0.5, 0.1, 0.62, (side * 0.34, 2.02, 0.76), paint, bevel=0.03)
        rider = Part("rider")
        together(rider, astronaut(trim=trims[side > 0], at=(side * 0.34, 1.7), arms=((side * 0.34 - 0.2, 1.25, 1.06), (side * 0.34 + 0.2, 1.25, 1.06)), legs=False))
        p.join(rider.moved((0, 0, 0.32)))
    p.cyl(0.04, 1.5, (0.6, 0.62, 0.7), HULL_DARK, sides=5)
    p.cyl(0.08, 0.16, (0.6, 0.62, 2.2), FOIL, r2=0.44, sides=12, rot=(-24, 0, 0))
    p.box(1.1, 0.62, 0.36, (0, length - 0.5, 0.66), FOIL, bevel=0.04)
    return p.cull(ground_faces)


def rover_taxi():
    """Le taxi. Le compteur tourne aussi à l'arrêt."""
    p = Part("taxi")
    length = 3.9
    for y in (0.62, length / 2, length - 0.62):
        for side in (-1, 1):
            mesh_wheel(p, side * 0.94, y, 0.4)
    p.box(1.5, length - 0.1, 0.5, (0, length / 2, 0.55), YELLOW, bevel=0.12)
    p.lathe([(0.98, 0.0), (0.96, 0.4), (0.74, 0.86), (0.3, 1.06), (0.0, 1.1)], (0, 1.95, 1.0), [YELLOW, 0x9FE3F2, 0x9FE3F2, YELLOW], sides=14, scale=(0.82, 1.5, 1))
    for side in (-1, 1):
        p.cyl(0.13, 0.08, (side * 0.5, 0.06, 0.8), WARM, sides=9, rot=(90, 0, 0))
        p.box(0.2, 0.06, 0.16, (side * 0.56, length - 0.02, 0.76), RED)
        for k in range(10):
            y = 0.34 + k * 0.33
            quad = [(side * 0.754, a, c) for a, c in ((y, 0.7 + 0.1 * (k % 2)), (y + 0.33, 0.7 + 0.1 * (k % 2)), (y + 0.33, 0.8 + 0.1 * (k % 2)), (y, 0.8 + 0.1 * (k % 2)))]
            p.poly(quad[::side], INK)
    p.box(0.86, 0.3, 0.3, (0, 1.95, 2.04), WHITE, bevel=0.03)
    write(p, "TAXI", 0, 2.1, 0.18, INK, y=1.79)
    return p.cull(ground_faces)


def ice_truck():
    """Le camion de glaces. La glace vient du pôle Sud, la vanille de plus loin."""
    p = Part("truck")
    length = 5.4
    for y in (0.7, length - 1.6, length - 0.65):
        for side in (-1, 1):
            mesh_wheel(p, side * 1.0, y, 0.46, 0.34)
    p.box(1.7, 1.35, 1.35, (0, 0.8, 0.6), 0x7FD4EE, bevel=0.18)
    p.box(1.36, 0.06, 0.56, (0, 0.11, 1.22), 0x2F2C48)
    p.box(1.9, 3.7, 1.75, (0, 3.45, 0.62), WHITE, bevel=0.12)
    for k in range(6):  # le store
        color = (0xF2A0B8, WHITE)[k % 2]
        for side in (-1, 1):
            y = 2.3 + k * 0.42
            quad = [(side * 0.96, y, 2.2), (side * 0.96, y + 0.42, 2.2), (side * 1.24, y + 0.42, 1.94), (side * 1.24, y, 1.94)]
            p.poly(quad[::side], color)
    for side in (-1, 1):
        quad = [(side * 0.956, a, c) for a, c in ((2.3, 1.2), (4.82, 1.2), (4.82, 1.92), (2.3, 1.92))]
        p.poly(quad[::side], WARM)
        p.cyl(0.13, 0.06, (side * 0.56, 0.12, 0.84), WARM, sides=9, rot=(90, 0, 0))
        p.box(0.2, 0.06, 0.2, (side * 0.7, length - 0.08, 0.8), RED)
    p.box(1.66, 0.08, 0.5, (0, length - 0.08, 1.6), 0xE86A92)
    sign = Part("s")
    write(sign, "GLACES", 0, 1.7, 0.3, WHITE, y=-0.005)
    p.join(sign.moved((0, length - 0.03, 0), 180))
    p.cyl(0.02, 0.86, (0, 3.4, 2.36), 0xD99A56, r2=0.42, sides=10)  # un cornet géant
    for k, color in enumerate((0xF2A0B8, 0xFFF3D6, 0x9BE3B4)):
        p.ball(0.4 - 0.06 * k, (0.05 * (-1) ** k, 3.4, 3.34 + 0.42 * k), color, sub=2)
    return p.cull(ground_faces)


# ---------------------------------------------------------------------------- horizon


def backdrop():
    """Des cratères, une fusée qui attend, deux grandes oreilles, et les étoiles. Et une lueur, tout au
    bout : il y a quelque chose derrière la colline."""
    p, beacon = Part("backdrop"), Part("beacon")
    far, x = 300, 14
    rng = random.Random(57)
    for depth, color, low, high, step in ((far + 40, 0x4A4963, 26, 58, 34), (far + 26, 0x67657F, 15, 36, 27), (far + 12, 0x86849E, 6, 17, 22)):
        points, px = [], -330.0
        while px < 350:
            points.append((px, rng.uniform(low, high)))
            px += rng.uniform(step * 0.6, step * 1.4)
        ridge(p, [(-330, -10), *[(a, -10) for a in (350,)], *points[::-1]], depth, color)
        for (xa, za), (xb, zb) in zip(points, points[1:]):  # le versant au soleil
            if zb < za:
                ridge(p, [(xa, za), (xb, zb), (xb, zb - 5), (xa - 2, za - 14)], depth - 0.4, shade(color, 1.22))
    for cx, z, r in ((-90, 12, 34), (96, 9, 28), (188, 14, 38), (-205, 11, 30)):  # les bords des grands cratères
        rim = [(cx + r * a, z + r * 0.2 * b) for a, b in circle(18)]
        ridge(p, rim, far + 9, 0xA3A1BA)
        ridge(p, [(cx + r * 0.88 * a, z - 0.8 + r * 0.14 * b) for a, b in circle(18)], far + 8.6, 0x3B3953)
    for cx, k, lean in ((-54, 1.0, -0.5), (74, 0.8, 0.45)):  # les grandes oreilles
        ridge(p, [(cx - 7 * k, 0), (cx + 7 * k, 0), (cx + 2 * k, 34 * k), (cx - 2 * k, 34 * k)], far + 7, 0xB9B8CB)
        bowl = [(cx + k * (22 * a * math.cos(lean) - 9 * b * math.sin(lean)), 44 * k + k * (22 * a * math.sin(lean) + 9 * b * math.cos(lean))) for a, b in circle(18)]
        ridge(p, bowl, far + 6.6, 0xE9E8F1)
        inner = [(cx + k * (19 * a * math.cos(lean) - 7 * b * math.sin(lean)), 44.6 * k + k * (19 * a * math.sin(lean) + 7 * b * math.cos(lean))) for a, b in circle(18)]
        ridge(p, inner, far + 6.2, 0xBAB8CE)
        ridge(p, [(cx - 0.7, 44 * k), (cx + 0.7, 44 * k), (cx - math.sin(lean) * 18 * k + 0.5, 62 * k), (cx - math.sin(lean) * 18 * k - 0.5, 62 * k)], far + 6, 0xF0705A)
    rx, rz = 128, 10  # une fusée sur son pas de tir
    ridge(p, [(rx + 9, rz - 6), (rx + 15, rz - 6), (rx + 15, rz + 56), (rx + 9, rz + 56)], far + 5, 0xC9543F)
    for k in range(7):
        ridge(p, [(rx + 9, rz + k * 8), (rx + 15, rz + 6 + k * 8), (rx + 15, rz + 7.4 + k * 8), (rx + 9, rz + 1.4 + k * 8)], far + 4.8, 0x8E3A2B)
    ridge(p, [(rx - 7, rz), (rx + 7, rz), (rx + 7, rz + 36), (rx + 4.6, rz + 50), (rx, rz + 60), (rx - 4.6, rz + 50), (rx - 7, rz + 36)], far + 4.6, 0xF3EBDD)
    ridge(p, [(rx + 2, rz), (rx + 7, rz), (rx + 7, rz + 36), (rx + 4.6, rz + 50), (rx + 1, rz + 58)], far + 4.4, 0xD3CBBD)
    ridge(p, [(rx - 13, rz - 5), (rx - 7, rz + 2), (rx - 7, rz + 16)], far + 4.4, HONEY)
    ridge(p, [(rx + 13, rz - 5), (rx + 7, rz + 2), (rx + 7, rz + 16)], far + 4.4, shade(HONEY, 0.8))
    # Les étoiles, et la lueur.
    dot = lambda cx, cz, s, color: beacon.poly([(cx + s * a, far - 1, cz + s * b) for a, b in circle(4, start=0.2)], color)
    for _ in range(330):
        cx, cz = rng.uniform(-300, 330), rng.uniform(30, 268)
        dot(cx, cz, rng.choice((0.42, 0.5, 0.62, 0.9)), rng.choice((0xFFFFFF, 0xFFF1CF, 0xCFE0FF, 0x9FA7D0, 0x7A80A8)))
    for _ in range(14):  # quelques-unes brillent plus que les autres
        cx, cz, s = rng.uniform(-250, 280), rng.uniform(70, 240), rng.uniform(1.6, 2.6)
        for turn in (0, math.pi / 2):
            c, n = math.cos(turn), math.sin(turn)
            beacon.poly([(cx + s * c, far - 1.2, cz + s * n), (cx - 0.22 * n * s, far - 1.2, cz + 0.22 * c * s), (cx - s * c, far - 1.2, cz - s * n), (cx + 0.22 * n * s, far - 1.2, cz - 0.22 * c * s)][:: 1 if turn == 0 else 1], 0xFFFFFF)
    for k in range(14):  # un halo bleu, posé sur la ligne de crête
        r = 74 - k * 4.6
        arc = [(x + r * 1.5 * math.cos(math.pi * j / 18), 30 + r * 0.6 * math.sin(math.pi * j / 18)) for j in range(19)]
        ridge(beacon, arc, far + 60 - k * 0.2, 0x050E1D)
    return [[p, beacon]]


# ---------------------------------------------------------------------------- arrivées


def honeycomb(p, x, y, z, r, color):
    p.cyl(r, 0.1, (x, y + 0.05, z), color, sides=6, rot=(90, 30, 0))


def honeymoon():
    """« Lune de miel » : quelqu'un a pris l'expression au pied de la lettre."""
    p = Part("gate")
    wax, dark = 0xF7C548, 0xD98E1F
    for side in (-1, 1):
        p.box(0.52, 0.5, BEAM_Z + 0.2, (side * PILLAR, 0.36, 0), wax, bevel=0.05)
        for k in range(11):
            honeycomb(p, side * PILLAR + (-0.13 if k % 2 else 0.13), 0.08, 0.2 + k * 0.25, 0.125, dark if k % 3 else 0xFFE08A)
    p.box(4.7, 0.7, 0.34, (0, 0.36, BEAM_Z + 0.06), wax, bevel=0.06)
    for k, h in enumerate((0.2, 0.42, 0.26, 0.34, 0.16, 0.3, 0.44, 0.22, 0.36)):  # le miel coule
        dx = -2.0 + k * 0.5
        p.cyl(0.11, h, (dx, 0.04, BEAM_Z + 0.24 - h), HONEY, r2=0.13, sides=8)
        p.ball(0.13, (dx, 0.04, BEAM_Z + 0.24 - h), HONEY)
    p.prism(crescent(1.45, 18), 0.42, (-0.1, 0.16, BEAM_Z + 1.86), 0xFFF0B8, side=0xE9C860)
    for ex, ez in ((-0.86, 0.32),):  # elle dort
        p.tube([(ex - 0.1 - 0.12, 0.13, BEAM_Z + 1.86 + ez), (ex - 0.1, 0.13, BEAM_Z + 1.8 + ez), (ex - 0.1 + 0.12, 0.13, BEAM_Z + 1.86 + ez)], 0.028, INK, sides=5)
    p.box(0.14, 0.02, 0.09, (-0.72, 0.13, BEAM_Z + 1.84), PINK)
    p.prism(heart_points(1.2), 0.3, (0.72, 0.12, BEAM_Z + 1.95), 0xE8365F, side=0xB02347)
    for k, (bx, bz) in enumerate(((1.75, 1.2), (-1.9, 2.9), (1.55, 3.05))):  # des abeilles, casquées
        by, bz = -0.1, BEAM_Z + bz
        p.ball(0.15, (bx, by, bz), YELLOW, scale=(1.35, 1, 1))
        for dx in (-0.07, 0.06):
            p.cyl(0.155, 0.045, (bx + dx, by, bz), INK, sides=9, rot=(0, 90, 0))
        p.ball(0.125, (bx - 0.2, by, bz + 0.03), 0xCFF1FA, sub=2)
        p.ball(0.07, (bx - 0.2, by - 0.05, bz + 0.03), INK)
        for tilt in (-24, 24):
            p.ball(0.13, (bx + 0.02, by + tilt * 0.003, bz + 0.18), WHITE, scale=(0.6, 0.2, 1), rot=(tilt, 0, 0))
    mat(p, 0xE8365F, 2.4)
    return p


def antenna():
    """Le seul endroit de la face cachée où l'on capte. Tout le monde le sait, sauf toi."""
    p = Part("gate")
    for side in (-1, 1):
        for dx in (-0.2, 0.2):
            for y in (0.12, 0.56):
                p.box(0.07, 0.07, BEAM_Z + 0.2, (side * PILLAR + dx, y, 0), 0xE2483D)
        for k in range(6):
            z = 0.1 + k * 0.46
            p.tube([(side * PILLAR - 0.2, 0.1, z), (side * PILLAR + 0.2, 0.1, z + 0.46)], 0.025, WHITE, sides=4)
            p.box(0.5, 0.54, 0.05, (side * PILLAR, 0.34, z + 0.42), WHITE)
        p.box(0.66, 0.7, 0.2, (side * PILLAR, 0.34, 0), HULL_DARK)
    p.box(4.7, 0.6, 0.24, (0, 0.34, BEAM_Z + 0.06), 0xE2483D)
    for k in range(5):  # cinq barres, enfin
        h = 0.34 + k * 0.28
        p.box(0.36, 0.2, h, (-1.9 + k * 0.46, 0.24, BEAM_Z + 0.36), 0x5EE6B0, bevel=0.03)
    x, z = 1.05, BEAM_Z + 0.3
    p.cyl(0.12, 0.8, (x, 0.4, z), HULL_DARK, sides=8)
    p.lathe([(0.16, 0.0), (0.7, 0.18), (1.05, 0.52), (1.02, 0.56), (0.66, 0.26), (0.0, 0.1)], (x, 0.42, z + 0.95), [HULL_DARK, HULL_DARK, 0xE2483D, WHITE, HULL], sides=16, rot=(62, 0, 0))
    for k in range(3):
        a = math.tau * k / 3 + 0.5
        p.tube([(x + 0.8 * math.cos(a), 0.0, z + 0.95 + 0.22 + 0.74 * math.sin(a)), (x, -0.62, z + 1.36)], 0.022, INK, sides=4)
    p.ball(0.1, (x, -0.62, z + 1.36), YELLOW)
    for r in (0.34, 0.56, 0.78):  # les ondes
        arc = [(x + r * math.cos(t), -0.7, z + 1.36 + r * math.sin(t)) for t in (math.radians(d) for d in range(50, 131, 16))]
        p.tube(arc, 0.03, 0x5EE6B0, sides=4)
    mat(p, 0x2F6B57, 2.4)
    return p


def bench_seat(p, y, turn=False):
    """Un banc public, dos à la rue. Il regarde quelque chose."""
    s = -1 if turn else 1
    for x in (-0.95, 0.95):
        p.box(0.08, 0.44, 0.44, (x, y + s * 0.02, 0), 0x2F6B57)
        p.box(0.08, 0.07, 0.5, (x, y - s * 0.24, 0.42), 0x2F6B57, rot=(s * 8, 0, 0))
    for k in range(3):
        p.box(2.3, 0.12, 0.05, (0, y - s * 0.13 + s * 0.15 * k, 0.44), 0x3F8F6F, bevel=0.01)
    for k in range(3):
        p.box(2.3, 0.04, 0.12, (0, y - s * 0.27 - s * 0.012 * k, 0.56 + 0.15 * k), 0x3F8F6F, bevel=0.01)


def last_hill():
    """Le trottoir s'arrête au pied d'une colline. La chaussée, elle, passe dessous. Le nœud `land` prend
    la lumière du jour : le reste de l'arrivée est éclairé, voir ArrivalGate.ts."""
    p, rng = Part("land"), random.Random(12)
    xs = (-6.5, -4.2, -2.2, 0, 2.3, 4.6, 6.1, 7.6, 9.8, 12, 14.5)
    ys = (10.2, 12.2, 14.5, 17.5, 21.5)
    lift = (0.0, 1.5, 3.6, 5.2, 5.8)

    def at(i, j):
        x, y = xs[i], ys[j]
        side = 1 - 0.35 * (abs(x - 3) / 11) ** 2
        return (x, y + 0.5 * math.sin(i * 1.7), lift[j] * side * (1 + 0.1 * math.sin(i * 2.3 + j)))

    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            tint = shade(DUST, rng.uniform(0.84, 1.02))
            a, b, c, d = at(i, j), at(i + 1, j), at(i + 1, j + 1), at(i, j + 1)
            p.poly([a, b, c], tint)
            p.poly([a, c, d], shade(tint, 0.96))
    cx, r = 6.08, 3.25  # le tunnel
    arc = [(cx + r * math.cos(a), 0.9 + (r - 0.9) * math.sin(a)) for a in (math.radians(15 * k) for k in range(13))]
    p.prism([(cx + r + 0.3, -0.12), *[(x + (x - cx) * 0.1, z + 0.3) for x, z in arc], (cx - r - 0.3, -0.12)], 1.6, (0, 9.9, 0), HULL, side=HULL_DARK)
    ridge(p, [(cx + r, -0.1), *arc, (cx - r, -0.1)], 9.88, 0x1D1B30)
    write(p, "2 M 60", cx, 3.36, 0.2, INK, y=9.86)
    for k, (x, y, s) in enumerate(((-1.9, 10.4, 0.42), (1.7, 10.9, 0.3), (-3.4, 10.0, 0.5), (0.7, 11.6, 0.55))):
        rock(p, x, y, 0.2 + 0.3 * (y - 10), s, seed=k)
    strip(p, -2.7, 2.6, 6.9, 10.6, shade(DUST, 1.04), 0.006)  # la dernière dalle est passée
    for k, (x, y) in enumerate(((-1.2, 7.4), (0.3, 7.8), (1.6, 7.2), (-0.4, 9.7))):
        pit(p, x, y, 0.2 + 0.05 * (k % 3), 0.008)
    return p


def bench():
    """La fin du trottoir : un panneau, un lampadaire, un banc, et plus rien derrière."""
    p = Part("gate")
    for side in (-1, 1):
        p.cyl(0.11, BEAM_Z + 0.5, (side * PILLAR, 0.3, 0), 0x2F6B57, sides=8)
        p.cyl(0.2, 0.3, (side * PILLAR, 0.3, 0), 0x24503F, r2=0.13, sides=8)
        p.ball(0.24, (side * PILLAR, 0.3, BEAM_Z + 0.7), WARM, sub=2)
        p.cyl(0.2, 0.08, (side * PILLAR, 0.3, BEAM_Z + 0.86), 0x24503F, r2=0.06, sides=8)
        for k in range(4):  # du lierre, venu avec le lampadaire
            p.ball(0.09, (side * PILLAR + 0.09 * math.cos(k * 2), 0.24, 0.5 + k * 0.42), 0x4E9A52, scale=(1.2, 0.8, 0.8))
    p.box(3.9, 0.12, 0.1, (0, 0.3, BEAM_Z + 0.06), 0x2F6B57)
    for x in (-1.3, 1.3):
        p.box(0.04, 0.04, 0.24, (x, 0.3, BEAM_Z - 0.12), 0x2F6B57)
    p.box(3.7, 0.12, 0.72, (0, 0.28, BEAM_Z + 0.2), WHITE, bevel=0.02)
    p.box(3.54, 0.12, 0.58, (0, 0.24, BEAM_Z + 0.27), 0x2F5FB0)
    write(p, "FIN DU TROTTOIR", 0, BEAM_Z + 0.42, 0.28, WHITE, y=0.17)
    bench_seat(p, 8.6, turn=True)
    p.cyl(0.18, 0.5, (1.5, 8.6, 0), 0x2F6B57, r2=0.22, sides=9)  # la poubelle, pour le téléphone
    return p


gate = lambda make: lambda: [[make().cull(ground_faces)]]

MODELS = {
    "moon/ground": lambda: [ground(False), ground(True)],
    "moon/lamp": lamp,
    "moon/tree": bell_tree,
    "moon/dish": dish,
    "moon/oxygen": oxygen,
    "moon/lights": star_lights,
    "moon/taxi": lambda: [[rover_taxi()]],
    "moon/buggy": lambda: [[buggy(CORAL, (MINT, YELLOW))], [buggy(0x4FA3D9, (ORANGE, 0xE86A92))]],
    "moon/ice-truck": lambda: [[ice_truck()]],
    "moon/backdrop": backdrop,
    "moon/facade-hotel": hotel,
    "moon/facade-greenhouse": greenhouse,
    "moon/facade-observatory": observatory,
    "moon/facade-lander": lander,
    "moon/facade-bar": air_bar,
    "moon/facade-rocks": rock_shop,
    "moon/facade-garage": garage,
    "moon/facade-rocket": rocket,
    "arrivals/honeymoon": gate(honeymoon),
    "arrivals/antenna": gate(antenna),
    "arrivals/bench": lambda: [[bench().cull(ground_faces), last_hill()]],
}
