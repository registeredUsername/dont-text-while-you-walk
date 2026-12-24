"""Les grands finals : le cortège de l'Escalade à Genève, le marathon à New York.

Mêmes conventions que obstacles.py. Le nœud `flame` vacille et éclaire, même la nuit.
"""

import math
import random

from obstacles import person
from palette import *
from street import write
from toykit import Part, ground_faces, shade

CHOCOLATE = 0x6B3F28
SOUP = 0xF0A23C


def turnip(p, x, y, z, color, r=0.075, lean=0):
    """Un légume rond et ses fanes : navet, radis, betterave."""
    p.ball(r, (x, y, z + r * 0.9), color, scale=(1, 1, 0.92))
    for k in (-1, 0, 1):
        p.cyl(0.014, r * 1.7, (x, y, z + r * 1.6), GREEN, r2=0.03, sides=4, rot=(0, lean + k * 24, 0))


def carrot(p, x, y, z, turn, tilt=90):
    p.cyl(0.055, 0.26, (x, y, z), ORANGE, r2=0.008, sides=6, rot=(tilt, 0, turn))
    r = math.radians(turn)
    p.ball(0.05, (x - 0.05 * math.sin(r), y + 0.05 * math.cos(r), z + 0.02), GREEN)


# ---------------------------------------------------------------------------- l'Escalade


def guard():
    """Un hallebardier de 1602 : morion, cuirasse, hallebarde, et une torche."""

    def soldier(coat, trim, cape):
        parts = person(coat, trim, 0x5A3B2A, shoes=0x4A3226, arms=((-0.36, -0.2, 1.16), (0.38, -0.1, 1.0)))
        body = parts[0]
        body.lathe([(0.25, 0.7), (0.232, 0.98), (0.14, 1.2)], (0, -0.01, 0), STEEL, sides=10, scale=(1, 0.84, 1))
        body.box(0.03, 0.03, 0.42, (0, -0.2, 0.74), shade(STEEL, 1.2), rot=(-6, 0, 0))
        body.cyl(0.17, 0.05, (0, 0, 1.2), WHITE, r2=0.19, sides=12)  # la fraise
        for k in range(6):  # les crevés de la culotte bouffante
            a = 2 * math.pi * k / 6 + 0.5
            body.box(0.07, 0.04, 0.17, (0.23 * math.cos(a), 0.18 * math.sin(a), 0.5), trim, rot=(0, 0, math.degrees(a) + 90))
        body.box(0.44, 0.04, 0.72, (0, 0.2, 0.5), cape, rot=(9, 0, 0), top=(0.7, 1))
        # Le morion : une bombe, une crête, un bord relevé en pointe.
        body.ball(0.235, (0, 0.03, 1.58), STEEL, scale=(1, 1.05, 0.86), sub=2)
        crest = [(-0.24, 0), (0.24, 0), (0.13, 0.15), (0, 0.19), (-0.13, 0.15)]
        body.prism(crest, 0.03, (0.015, 0.03, 1.66), shade(STEEL, 1.15), rot=(0, 0, 90))
        brim = [(-0.27, 0.0), (0.27, 0.0), (0.27, 0.36), (0.0, 0.52), (-0.27, 0.36)]
        body.slab([(x, 0.25 - y) for x, y in brim], 0.025, (0, 0.03, 1.545), shade(STEEL, 0.86))
        body.tube([(0.1, 0.12, 1.72), (0.13, 0.2, 1.9), (0.08, 0.3, 2.0)], 0.03, RED, sides=5)
        # La hallebarde.
        x, y = 0.4, -0.13
        body.tube([(x, y, 0.04), (x, y, 2.02)], 0.022, WOOD, sides=6)
        # La lame est tournée vers lui : il tient dans son couloir.
        axe = [(0, 0.0), (0.05, 0.02), (0.24, -0.05), (0.21, 0.12), (0.24, 0.29), (0.05, 0.22), (0, 0.24)]
        axe += [(-0.04, 0.15), (-0.09, 0.1), (-0.04, 0.07)]
        body.prism([(-a, b) for a, b in axe], 0.03, (x, y - 0.015, 1.86), 0xC9D5DF, side=STEEL)
        body.cyl(0.035, 0.3, (x, y, 2.02), 0xC9D5DF, r2=0.004, sides=4)
        body.cyl(0.05, 0.13, (x, y, 1.66), RED, r2=0.03, sides=7)
        # La torche.
        x, y = -0.38, -0.23
        body.tube([(x, y, 1.0), (x, y, 1.42)], 0.026, WOOD, sides=6)
        body.cyl(0.05, 0.1, (x, y, 1.4), INK, r2=0.07, sides=7)
        flame = Part("flame", pivot=(x, y, 1.48))
        flame.ball(0.1, (x, y, 1.57), ORANGE, scale=(1, 1, 1.35))
        flame.ball(0.068, (x, y - 0.045, 1.56), WARM, scale=(1, 1, 1.4))
        flame.cyl(0.05, 0.17, (x, y, 1.65), ORANGE, r2=0.004, sides=5)
        return [*parts, flame]

    return [soldier(RED, YELLOW, 0x7C2230), soldier(YELLOW, RED, NAVY)]


def drummer():
    """Le tambour de la compagnie, plume au chapeau. Ses bras battent au rythme de ses pas."""
    parts = person(PURPLE, YELLOW, 0x3A2A28, skin=SKIN_TAN, shoes=0x4A3226)
    body = parts[0]
    body.cyl(0.17, 0.05, (0, 0, 1.2), WHITE, r2=0.19, sides=12)
    body.box(0.075, 0.03, 0.62, (0, -0.19, 0.66), YELLOW, rot=(-6, 0, 0))
    body.cyl(0.3, 0.03, (0, 0.03, 1.6), INK, sides=14)
    body.cyl(0.2, 0.17, (0, 0.04, 1.62), INK, r2=0.17, sides=10)
    body.cyl(0.205, 0.045, (0, 0.04, 1.63), YELLOW, sides=10)
    body.tube([(0.16, 0.08, 1.68), (0.27, 0.14, 1.86), (0.24, 0.24, 1.98)], 0.036, RED, sides=5)
    # Le tambour, à ses couleurs, penché vers l'avant.
    at, tilt = (0, -0.34, 0.6), (16, 0, 0)
    body.cyl(0.27, 0.36, at, RED, sides=14, rot=tilt)
    for dz in (0.0, 0.31):
        r = math.radians(tilt[0])
        body.cyl(0.29, 0.05, (0, at[1] - dz * math.sin(r), at[2] + dz * math.cos(r)), GOLD, sides=14, rot=tilt)
    for k in range(5):  # les cordes en zigzag
        a = math.radians(-150 + k * 30)
        x, y = 0.28 * math.cos(a), at[1] - 0.05 + 0.28 * math.sin(a)
        body.tube([(x, y, 0.68), (x * 0.8 + 0.05, y, 0.9)], 0.012, WHITE, sides=4)
    r = math.radians(tilt[0])
    body.cyl(0.255, 0.02, (0, at[1] - 0.355 * math.sin(r), at[2] + 0.355 * math.cos(r)), WHITE, sides=14, rot=tilt)
    arms = []
    for side, name in ((-1, "l"), (1, "r")):
        shoulder = (side * 0.215, 0, 1.15)
        elbow, hand = (side * 0.34, -0.08, 0.95), (side * 0.26, -0.3, 1.06)
        arm = Part(f"arm_{name}", pivot=shoulder)
        arm.tube([shoulder, elbow, hand], 0.06, YELLOW, sides=7)
        arm.ball(0.075, shoulder, PURPLE)
        arm.ball(0.062, elbow, YELLOW)
        arm.ball(0.07, hand, SKIN_TAN)
        arm.tube([hand, (side * 0.08, -0.52, 1.1)], 0.015, WOOD, sides=5)
        arm.ball(0.03, (side * 0.08, -0.52, 1.1), CREAM)
        arms.append(arm)
    legs = [part for part in parts[1:] if part.name.startswith("leg")]
    return [[body, *legs, *arms]]


def marmite():
    """La marmite en chocolat, renversée : les légumes en massepain roulent sur deux couloirs."""
    pot, y = Part("body"), 0.4
    dark, light = CHOCOLATE, shade(CHOCOLATE, 1.35)
    profile = [(0.0, -0.36), (0.18, -0.35), (0.255, -0.18), (0.265, 0.04), (0.215, 0.2), (0.24, 0.25)]
    profile += [(0.24, 0.3), (0.19, 0.3), (0.17, 0.1), (0.0, 0.05)]
    pot.lathe(profile, (0.42, y, 0.265), [dark, dark, dark, dark, light, light, light, 0x4A2A1B, 0x4A2A1B], sides=14, rot=(0, -78, 14))
    for dy, dz in ((-0.17, 0.17), (0.2, 0.17), (0.02, -0.2)):  # les trois pieds
        pot.cyl(0.045, 0.13, (0.72, y + dy * 0.85, 0.265 + dz * 0.78), dark, r2=0.035, sides=6, rot=(0, 78, 14))
    # L'écusson en sucre : l'aigle d'un côté, la clé de l'autre.
    for half, color in ((-1, YELLOW), (1, RED)):
        side = [(0, 0.13), (half * 0.13, 0.13), (half * 0.13, -0.04), (0, -0.16)]
        pot.prism(side, 0.05, (0.43, y - 0.3, 0.29), color, rot=(-6, 0, 0))
    greens = Part("greens")
    rng = random.Random(4)
    greens.ball(0.15, (0.08, y, 0.12), GREEN, scale=(1.1, 1.1, 0.8))
    for k, (x, dy, kind) in enumerate(((-0.12, -0.12, 0), (-0.28, 0.16, 1), (-0.46, -0.08, 2), (-0.62, 0.12, 0), (-0.8, -0.05, 1), (-0.2, 0.3, 2), (0.12, -0.24, 1), (-0.5, 0.34, 1), (-0.92, 0.2, 2))):
        if kind == 0:
            carrot(greens, x, y + dy, 0.055, rng.uniform(40, 140))
        else:
            turnip(greens, x, y + dy, 0, (RED, PURPLE)[kind - 1], rng.uniform(0.07, 0.1), rng.uniform(-40, 40))
    for x, dy, turn in ((-0.02, 0.32, 20), (0.86, -0.2, 50), (-0.7, -0.24, 75)):  # éclats de chocolat
        greens.box(0.16, 0.1, 0.035, (x, y + dy, 0.0), light, rot=(0, 0, turn), top=(0.7, 0.8))
    return [[pot, greens]]


def soup():
    """Les marmites de la Mère Royaume, pendues en travers de la rue à hauteur de front."""
    body = Part("body")
    half, y, beam = 1.68, 0.3, 2.52
    for x in (-half, half):
        body.box(0.3, 0.34, 0.08, (x, y, 0), IRON, bevel=0.02)
        for k in range(9):
            body.cyl(0.085, 0.29, (x, y, 0.06 + k * 0.29), YELLOW if k % 2 else RED, sides=8)
        body.ball(0.12, (x, y, 2.78), GOLD)
    body.box(2 * half + 0.3, 0.13, 0.13, (0, y, beam), WOOD, bevel=0.02)
    n = 14
    for k in range(n):  # des fanions, au-dessus des marmites
        x = -half + 0.13 + k * (2 * half - 0.26) / (n - 1)
        body.prism([(-0.1, 0), (0, -0.2), (0.1, 0)], 0.02, (x, y - 0.09, beam + 0.02), (RED, YELLOW)[k % 2])
    pots = Part("pots", pivot=(0, y, beam))
    for x in (-1.02, 0, 1.02):
        z = 1.42
        profile = [(0.0, 0), (0.24, 0.02), (0.4, 0.16), (0.42, 0.34), (0.36, 0.48), (0.4, 0.51), (0.4, 0.56), (0.34, 0.56), (0.32, 0.5), (0, 0.5)]
        pots.lathe(profile, (x, y, z), [IRON, IRON, IRON, IRON, shade(IRON, 1.4), shade(IRON, 1.4), shade(IRON, 1.4), SOUP, SOUP], sides=12)
        for dx, color in ((-0.14, ORANGE), (0.1, GREEN), (0.02, RED)):
            pots.ball(0.07, (x + dx, y - 0.05, z + 0.52), color)
        for dx, h in ((-0.2, 0.3), (-0.06, 0.18), (0.14, 0.36), (0.26, 0.2)):  # ça déborde
            front = y - math.sqrt(max(0.02, 0.43**2 - dx**2))
            pots.box(0.085, 0.05, h, (x + dx, front, z + 0.56 - h), SOUP, bevel=0.015)
        for side in (-1, 1):
            pots.tube([(x + side * 0.36, y, z + 0.52), (x, y, beam)], 0.018, STEEL, sides=5)
    parts = [body.cull(ground_faces), pots]
    for k, x in enumerate((-1.02, 0, 1.02)):
        puff = Part(f"puff-{k}", pivot=(x, y, 2.0))
        puff.ball(0.15, (x, y, 2.0), WHITE, rot=(k * 40, k * 70, 0))
        parts.append(puff)
    return [parts]


# ---------------------------------------------------------------------------- le marathon


def runner():
    """Un marathonien, dossard et bandeau. Il ne s'arrêtera pas."""

    def athlete(shirt, shorts, band, skin, hair, number, bun=False):
        parts = person(shirt, skin, hair, skin=skin, shoes=(0xF4FF52, 0xFF6FB0, 0x52E0FF)[len(number) % 3])
        body = parts[0]
        body.lathe([(0.0, 0.47), (0.25, 0.46), (0.24, 0.66)], (0, 0, 0), [shorts, shorts], sides=10, scale=(1, 0.8, 1))
        body.cyl(0.246, 0.06, (0, 0.025, 1.56), band, sides=12)
        body.box(0.27, 0.02, 0.2, (0, -0.187, 0.83), WHITE, rot=(-5, 0, 0))
        write(body, number, 0, 0.87, 0.12, INK, y=-0.215)
        if bun:
            body.ball(0.1, (0, 0.27, 1.62), hair)
        for side in (-1, 1):  # essoufflé, mais heureux
            body.ball(0.02, (side * 0.17, -0.19, 1.6), SKY)
        legs = [part for part in parts[1:] if part.name.startswith("leg")]
        arms = []
        for side, name in ((-1, "l"), (1, "r")):
            shoulder = (side * 0.215, 0, 1.15)
            elbow, hand = (side * 0.31, 0.08, 0.92), (side * 0.25, -0.2, 0.98)
            arm = Part(f"arm_{name}", pivot=shoulder)
            arm.tube([shoulder, elbow, hand], 0.055, skin, sides=7)
            arm.ball(0.08, shoulder, shirt)
            arm.ball(0.057, elbow, skin)
            arm.ball(0.07, hand, skin)
            arms.append(arm)
        return [body, *legs, *arms]

    return [
        athlete(ORANGE, NAVY, WHITE, SKIN, BROWN, "42"),
        athlete(TEAL, INK, RED, SKIN_DARK, 0x2E2220, "7"),
        athlete(PINK, PURPLE, YELLOW, SKIN_TAN, 0x3A2A28, "13", bun=True),
    ]


def marathon_banner():
    """L'arche du kilomètre 41, dégonflée : elle tombe à hauteur de front."""
    body = Part("body")
    half, y, low, high = 1.78, 0.2, 1.42, 2.14
    for x in (-half, half):
        body.box(0.5, 0.5, 0.1, (x, y, 0), IRON, bevel=0.03)
        for k in range(5):  # des boudins gonflables
            body.cyl(0.19, 0.44, (x, y, 0.08 + k * 0.43), BLUE if k % 2 else SKY, sides=10, bevel=0.06)
    banner = Part("banner")
    n = 12
    w = 2 * half / n
    sag = lambda x: 0.05 * math.cos(x * math.pi / (2 * half))
    for k in range(n):  # la toile fait un ventre
        x0, x1 = -half + k * w, -half + (k + 1) * w
        d0, d1 = sag(x0), sag(x1)
        pts = [(x0, low + 0.05 - d0), (x1, low + 0.05 - d1), (x1, high - d1), (x0, high - d0)]
        banner.prism(pts, 0.08, (0, y - 0.04, 0), YELLOW, side=shade(YELLOW, 0.8))
        edge = [(x0, low + 0.03 - d0), (x1, low + 0.03 - d1), (x1, low + 0.13 - d1), (x0, low + 0.13 - d0)]
        banner.prism(edge, 0.1, (0, y - 0.05, 0), RED if k % 2 else WHITE)
    write(banner, "KM 41", 0, low + 0.17, 0.42, NAVY, y=y - 0.062)
    return [[body.cull(ground_faces), banner]]


def water_cups():
    """Le ravitaillement : une table basse couverte de gobelets, et autant par terre."""
    body, y = Part("body"), 0.32
    half, top = 1.42, 0.36
    body.box(2 * half, 0.5, 0.05, (0, y, top), WHITE)
    n = 11
    w = 2 * half / n
    for k in range(n):
        tint = SKY if k in (0, 2, n - 3, n - 1) else BLUE
        body.box(w, 0.03, top - 0.04, (-half + (k + 0.5) * w, y - 0.26, 0.05), tint)
    write(body, "WATER", 0, 0.11, 0.22, WHITE, y=y - 0.281)
    for x in (-half + 0.08, half - 0.08):
        for dy in (-0.18, 0.18):
            body.cyl(0.03, top, (x, y + dy, 0), IRON, sides=5)
    cups = Part("cups")
    rng = random.Random(9)
    for k in range(13):
        x = -half + 0.14 + k * (2 * half - 0.28) / 12
        for j, dy in enumerate((-0.14, 0.1)):
            if rng.random() < 0.14:
                continue
            tint = (WHITE, 0xFFE3E0)[(k + j) % 2]
            cups.cyl(0.055, 0.14, (x, y + dy, top + 0.05), tint, r2=0.075, sides=7)
            cups.cyl(0.066, 0.012, (x, y + dy, top + 0.178), SKY, sides=7)
    litter = Part("litter")
    for x, dy, turn in ((-1.1, -0.45, 30), (-0.35, -0.52, 100), (0.5, -0.44, 60), (1.2, -0.5, 150)):
        litter.cyl(0.05, 0.13, (x, y + dy + 0.15, 0.06), WHITE, r2=0.07, sides=7, rot=(90, 0, turn))
    return [[body.cull(ground_faces), cups, litter]]


MODELS = {
    "obstacles/escalade-guard": guard,
    "obstacles/escalade-drummer": drummer,
    "obstacles/marmite": marmite,
    "obstacles/soup": soup,
    "obstacles/runner": runner,
    "obstacles/marathon-banner": marathon_banner,
    "obstacles/water-cups": water_cups,
}
