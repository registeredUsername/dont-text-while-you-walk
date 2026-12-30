"""Les obstacles de la Lune, et le rappel de la fin : tout le monde revient, sous un casque.

Mêmes conventions que obstacles.py. Ce qui s'étend dans le sens de la marche (cratère, crevasse) est
aussi long que sa règle le dit, voir `length` dans obstacles.json : 1 unité = 0,35 m.
"""

import math
import random

from cairenes import overtaking, zaffa_drummer
from cairo import arabic
from cariocas import samba_dancer
from moon import CORAL, DUST, DUST_DARK, FOIL, HOLE, HULL, HULL_DARK, MINT, SUIT, astronaut, bottle, heart_points, mesh_wheel, star, together
from mumbaikars import dabbawala
from obstacles import granny, tourist
from palette import *
from parisians import baguette_man, pigeons
from street import across, awning, ring, write
from tokyo import circle
from tokyoites import festival_goer
from toykit import Part, ground_faces, shade

UNIT = 0.35
ALIEN, ALIEN_DARK = 0x8FD16A, 0x6BAA4C


# ---------------------------------------------------------------------------- le sol


def crater():
    """Un cratère. Le bord est joli, le milieu beaucoup moins."""

    def one(seed):
        rng = random.Random(seed)
        p = Part("body")
        n, half, length = 20, 0.99, 7 * UNIT
        wobble = [rng.uniform(0.93, 1.0) for _ in range(n)]
        cy = length / 2

        def loop(k, z, shift=0.0):  # une courbe de niveau, plus petite de `k`, glissée vers nous
            return [(half * k * wobble[i] * a, cy + (cy - 0.02) * k * wobble[i] * b - shift, z) for i, (a, b) in enumerate(circle(n))]

        def band(low, high, color):
            for i in range(n):
                j = (i + 1) % n
                p.poly([low[i], low[j], high[j], high[i]], shade(color, rng.uniform(0.95, 1.05)))

        # Le bourrelet : il monte, puis redescend vers le trou.
        band(loop(1.0, 0.004), loop(0.87, 0.17), shade(DUST, 1.12))
        band(loop(0.87, 0.17), loop(0.76, 0.03, 0.02), shade(DUST, 0.86))
        # Le trou est peint à plat : plus sombre vers le fond, qui glisse vers nous.
        steps = ((0.76, 0.02, DUST_DARK), (0.66, 0.08, 0x6A6784), (0.54, 0.15, 0x47455F), (0.42, 0.2, HOLE))
        for (k0, s0, color), (k1, s1, _) in zip(steps, steps[1:]):
            band(loop(k0, 0.03, s0), loop(k1, 0.024, s1), color)
        p.poly(loop(0.42, 0.024, 0.2), HOLE)
        for _ in range(7):  # ce qu'il a fait voler en arrivant
            a, r = rng.uniform(0, math.tau), rng.uniform(0.05, 0.1)
            x, y = 0.9 * math.cos(a), cy + (cy - 0.1) * math.sin(a)
            p.ball(r, (max(-0.9, min(0.9, x)), y, 0.1 + r * 0.4), shade(DUST, rng.uniform(0.8, 1.1)), scale=(1.1, 1, 0.8), rot=(rng.uniform(0, 90), 0, rng.uniform(0, 90)))
        return [p]

    return [one(3), one(11)]


def crevasse():
    """Une crevasse, d'un mur à l'autre. On ne voit pas le fond, et c'est mieux ainsi."""
    rng = random.Random(5)
    p = Part("body")
    length, n = 11 * UNIT, 13
    xs = [-2.62 + 5.2 * k / (n - 1) for k in range(n)]
    near = [0.12 + (0.34 if k % 2 else 0.0) + rng.uniform(-0.06, 0.08) for k in range(n)]
    far = [length - 0.02 - (0.36 if k % 2 == 0 else 0.0) - rng.uniform(0, 0.08) for k in range(n)]
    near[6], far[5] = 0.02, length
    row = lambda ys, z: list(zip(xs, ys, [z] * n))
    mix = lambda t: [a + (b - a) * t for a, b in zip(near, far)]

    def band(ys0, ys1, z0, z1, color):
        for k in range(n - 1):
            a, b, c, d = row(ys0, z0)[k], row(ys0, z0)[k + 1], row(ys1, z1)[k + 1], row(ys1, z1)[k]
            p.poly([a, b, c, d], shade(color, rng.uniform(0.94, 1.06)))

    out = lambda ys, d: [y + d for y in ys]
    band(out(near, -0.12), near, 0.004, 0.09, shade(DUST, 1.16))  # la lèvre, de notre côté
    band(near, mix(0.12), 0.02, 0.02, 0x3A3852)
    band(mix(0.12), mix(0.62), 0.016, 0.016, HOLE)
    for t0, t1, color in ((0.62, 0.74, 0x3F3D58), (0.74, 0.86, 0x57546F), (0.86, 1.0, 0x747190)):  # la paroi d'en face
        band(mix(t0), mix(t1), 0.018, 0.02, color)
    for k in range(n - 1):  # le bord d'en face, un peu soulevé
        x0, x1, y0, y1 = xs[k], xs[k + 1], far[k], far[k + 1]
        p.poly([(x0, y0 - 0.02, 0.0), (x1, y1 - 0.02, 0.0), (x1, y1 - 0.02, 0.1), (x0, y0 - 0.02, 0.1)], shade(DUST, 1.1))
        p.poly([(x0, y0 - 0.02, 0.1), (x1, y1 - 0.02, 0.1), (x1, min(length, y1 + 0.14), 0.004), (x0, min(length, y0 + 0.14), 0.004)], shade(DUST, 1.02))
    for k in range(9):
        x, r = rng.uniform(-1.5, 1.5), rng.uniform(0.04, 0.09)
        p.ball(r, (x, -0.08 if k % 2 else length - 0.12, r * 0.6), shade(DUST, rng.uniform(0.8, 1.05)), scale=(1.1, 1, 0.8), rot=(k * 20, 0, k * 40))
    sign = Part("sign")  # un panneau, posé une fois qu'il était trop tard
    x = -2.15
    sign.cyl(0.03, 1.3, (x, 0.02, 0), HULL_DARK, sides=5)
    sign.prism([(-0.36, 0), (0.36, 0), (0, 0.62)], 0.04, (x, 0.0, 1.1), RED, side=shade(RED, 0.8))
    sign.poly([(x - 0.24, -0.006, 1.17), (x + 0.24, -0.006, 1.17), (x, -0.006, 1.58)], WHITE)
    write(sign, "!", x, 1.21, 0.24, INK, y=-0.012)
    return [[p, sign]]


def moon_rocks():
    """Des échantillons, numérotés. Le 4 a disparu, tout le monde se regarde."""
    p, tags = Part("body"), Part("tags")
    rng = random.Random(9)
    p.box(1.8, 0.86, 0.05, (0, 0.5, 0), 0xF4D35E)
    p.box(1.62, 0.7, 0.06, (0, 0.5, 0), 0x3A3752)
    for k, (x, y, r, name) in enumerate(((-0.66, 0.42, 0.24, "1"), (-0.12, 0.62, 0.27, "2"), (0.32, 0.36, 0.2, "3"), (0.7, 0.6, 0.22, "5"))):
        tint = (0xCFCBE0, 0xA9A6BE, 0xE3D7C2, 0xB9C6DC)[k]
        p.ball(r, (x, y, 0.06 + r * 0.72), tint, scale=(1.05, 0.95, 0.85), rot=(rng.uniform(0, 80), rng.uniform(0, 80), 0))
        p.cyl(r * 0.26, 0.03, (x + r * 0.2, y - r * 0.86, 0.06 + r * 0.8), shade(tint, 0.76), sides=7, rot=(72, 0, 14))
        tags.cyl(0.012, 0.26, (x - r * 0.9, y - 0.2, 0.05), HULL_DARK, sides=4)
        tags.box(0.17, 0.02, 0.15, (x - r * 0.9, y - 0.21, 0.29), WHITE)
        write(tags, name, x - r * 0.9, 0.315, 0.1, RED, y=y - 0.225)
    return [[p.cull(ground_faces), tags]]


# ---------------------------------------------------------------------------- les gens


def moonwalker():
    """Il recule, et on dirait qu'il avance. C'est le seul endroit où l'expression a un sens."""

    def one(trim, hat):
        hand = (0.22, 0.2, 1.66)
        parts = astronaut(trim=trim, at=(0, 0.2), arms=("swing", hand), turned=True)
        body = parts[0]
        body.cyl(0.36, 0.035, (0.0, 0.18, 1.7), hat, sides=16, rot=(9, 8, 0))  # le chapeau, sur le casque
        body.cyl(0.235, 0.2, (0.0, 0.18, 1.72), hat, r2=0.2, sides=14, rot=(9, 8, 0))
        body.cyl(0.242, 0.06, (0.0, 0.18, 1.735), WHITE, r2=0.236, sides=14, rot=(9, 8, 0))
        return parts

    return [one(0xE8365F, INK), one(0x9A5FB5, 0x2F3A66)]


def flag_planter():
    """Il plante son drapeau. Il y en a déjà eu douze, tous très officiels."""

    def one(trim, kind):
        parts = astronaut(trim=trim, at=(0, 0.36), arms=((-0.05, 0.06, 1.2), (0.06, 0.05, 0.9)))
        flag = Part("flag")
        flag.cyl(0.026, 2.42, (0, 0.03, 0), 0xD5D9E4, sides=6)
        flag.cyl(0.12, 0.08, (0, 0.03, 0), DUST_DARK, r2=0.04, sides=7)
        if kind == "sold":
            flag.box(0.9, 0.05, 0.42, (0, 0.0, 1.98), RED, bevel=0.02)
            flag.box(0.84, 0.05, 0.36, (0, -0.012, 2.01), WHITE)
            write(flag, "VENDU", 0, 2.09, 0.2, RED, y=-0.045)
        else:  # carré, comme il se doit
            flag.box(0.62, 0.03, 0.62, (0.0, 0.02, 1.84), 0xE2231A)
            flag.front(0, 2.09, 0.4, 0.12, WHITE, y=0.0)
            flag.front(0, 1.95, 0.12, 0.4, WHITE, y=-0.002)
        flag.ball(0.045, (0, 0.03, 2.5 if kind != "sold" else 2.44), GOLD)
        return [*parts, flag]

    return [one(0xE2231A, "swiss"), one(MINT, "sold")]


def martian():
    """Un touriste. Il a fait 225 millions de kilomètres, et il ne voit que son écran, lui aussi."""

    def one(skin, shirt, dots, hat):
        p = Part("body")
        p.lathe([(0.0, 0.4), (0.24, 0.38), (0.25, 0.62), (0.19, 0.86), (0.09, 0.98)], (0, 0, 0), [shade(shirt, 0.8), shirt, shirt, shirt], sides=11, scale=(1, 0.8, 1))
        for a, z in ((-100, 0.5), (-60, 0.68), (-130, 0.74), (-80, 0.84), (-35, 0.5), (-150, 0.52)):
            r, t = 0.25 - 0.1 * max(0, z - 0.62), math.radians(a)
            p.ball(0.04, (r * math.cos(t), 0.8 * r * math.sin(t), z), dots)
        p.ball(0.29, (0, 0.0, 1.2), skin, scale=(1.12, 0.95, 0.88), sub=2)  # une grosse tête, trois yeux
        for x, z, r in ((-0.15, 1.24, 0.075), (0.0, 1.31, 0.085), (0.15, 1.24, 0.075)):
            p.ball(r, (x, -0.24, z), WHITE, scale=(1, 0.6, 1), sub=2)
            p.ball(r * 0.5, (x, -0.285, z - 0.01), INK, scale=(1, 0.5, 1))
        p.box(0.16, 0.02, 0.03, (0, -0.27, 1.05), shade(skin, 0.6))
        for side in (-1, 1):
            p.tube([(side * 0.12, 0.0, 1.44), (side * 0.2, -0.02, 1.7)], 0.02, skin, sides=5)
            p.ball(0.055, (side * 0.2, -0.02, 1.72), YELLOW)
        p.cyl(0.24, 0.03, (0, 0.02, 1.43), hat, sides=14)
        p.cyl(0.15, 0.12, (0, 0.02, 1.45), hat, r2=0.13, sides=12)
        p.cyl(0.155, 0.04, (0, 0.02, 1.46), RED, sides=12)
        p.box(0.2, 0.1, 0.14, (0.02, -0.3, 0.72), INK, bevel=0.02)  # l'appareil photo
        p.cyl(0.055, 0.08, (0.02, -0.34, 0.79), STEEL, sides=9, rot=(90, 0, 0))
        for side in (-1, 1):
            p.tube([(side * 0.09, -0.26, 0.84), (side * 0.1, -0.1, 0.98)], 0.012, INK, sides=4)
        parts = [p]
        for side, name in ((-1, "l"), (1, "r")):
            leg = Part(f"leg_{name}", pivot=(side * 0.1, 0, 0.44))
            leg.cyl(0.055, 0.34, (side * 0.1, 0, 0.08), skin, sides=7)
            leg.cyl(0.062, 0.14, (side * 0.1, 0, 0.08), WHITE, sides=7)  # chaussettes et sandales
            leg.box(0.14, 0.25, 0.06, (side * 0.1, -0.04, 0), 0x8A5A3C, bevel=0.02)
            parts.append(leg)
            arm = Part(f"arm_{name}", pivot=(side * 0.2, 0, 0.88))
            arm.tube([(side * 0.2, 0, 0.88), (side * 0.33, -0.06, 0.6)], 0.05, skin, sides=6)
            arm.ball(0.065, (side * 0.34, -0.07, 0.56), skin)
            arm.ball(0.07, (side * 0.2, 0, 0.88), shirt)
            parts.append(arm)
        return parts

    return [one(ALIEN, 0xE86A92, YELLOW, 0xF7DFA0), one(0xB79BE8, 0x2FA6A0, WHITE, 0xF7DFA0), one(0xF2B24A, 0x3B78C4, 0xF39BB0, WHITE)]


def air_seller():
    """L'air des Alpes, en bocal. Il sent un peu la vache, c'est à ça qu'on le reconnaît."""
    p = Part("stand")
    p.box(1.86, 0.62, 0.86, (0, 0.42, 0), 0x4FA3D9, bevel=0.03)
    p.box(1.92, 0.72, 0.07, (0, 0.4, 0.86), WHITE, bevel=0.02)
    for k, (x, h) in enumerate(((-0.62, 0.34), (-0.3, 0.46), (0.02, 0.32), (0.36, 0.42), (0.66, 0.3))):  # les Alpes, sur le comptoir
        y = 0.1 - 0.006 * (k % 2)  # une chaîne devant l'autre, et la neige devant tout le monde
        p.poly([(x - 0.28, y, 0.2), (x + 0.28, y, 0.2), (x, y, 0.2 + h)], (0x2F6FA8, 0x3A7DB8)[k % 2])
        p.poly([(x - 0.28 * 0.34, 0.088, 0.2 + h * 0.66), (x + 0.28 * 0.34, 0.088, 0.2 + h * 0.66), (x, 0.088, 0.2 + h)], WHITE)
    jars = Part("jars")
    for k in range(6):
        x, y = -0.72 + (k % 3) * 0.27, 0.22 + 0.32 * (k // 3)
        jars.cyl(0.105, 0.24, (x, y, 0.93), 0xBDE9F5, sides=9)
        jars.cyl(0.11, 0.05, (x, y, 1.17), (CORAL, YELLOW, MINT)[k % 3], sides=9)
    for k in range(4):
        bottle(jars, 0.5 + (k % 2) * 0.24, 0.22 + 0.3 * (k // 2), 0.93, 1.05, (0xDFF6FB, 0x9BE3B4)[k % 2])
    for side in (-1, 1):
        p.cyl(0.035, 1.5, (side * 0.88, 0.7, 0.9), WHITE, sides=6)
    roof = Part("roof")
    awning(roof, 0, 1.9, 0, (0x4FA3D9, WHITE))
    p.join(roof.moved((0, 0.98, 2.44)))
    p.box(1.3, 0.06, 0.4, (0, -0.02, 2.02), 0x24507A, bevel=0.01)
    write(p, "AIR 12.-", 0, 2.1, 0.24, WARM, y=-0.055)
    seller = Part("seller")
    together(seller, astronaut(trim=0x3F8F4B, at=(0.12, 0.98), arms=((-0.2, 0.7, 0.98), (0.44, 0.7, 0.98)), legs=False))
    seller.cyl(0.33, 0.035, (0.12, 0.98, 1.72), 0x3F6B45, sides=14)  # son chapeau à plume
    seller.cyl(0.2, 0.17, (0.12, 0.98, 1.75), 0x3F6B45, r2=0.13, sides=12)
    seller.cyl(0.206, 0.045, (0.12, 0.98, 1.76), RED, r2=0.196, sides=12)
    seller.prism([(0, 0), (0.05, 0.1), (0.02, 0.3), (-0.04, 0.12)], 0.02, (0.32, 0.92, 1.76), WHITE, rot=(0, 16, 0))
    return [[p.cull(ground_faces), jars, seller]]


# ---------------------------------------------------------------------------- les machines


def rover():
    """Un rover. Il fait un mètre, s'arrête, photographie un caillou, et recommence. Un touriste, en somme."""
    p = Part("body")
    for y in (0.3, 0.86, 1.42):
        for side in (-1, 1):
            p.cyl(0.24, 0.2, (side * 0.86 - side * 0.1 - 0.1 * 0, y, 0.24), 0x9A98B0, sides=12, rot=(0, 90 * side, 0))
            p.cyl(0.15, 0.225, (side * 0.86 - side * 0.115, y, 0.24), 0x55526C, sides=9, rot=(0, 90 * side, 0))
    for side in (-1, 1):
        p.tube([(side * 0.66, 0.3, 0.3), (side * 0.62, 0.6, 0.56), (side * 0.66, 0.86, 0.3)], 0.035, HULL, sides=5)
        p.tube([(side * 0.62, 0.6, 0.56), (side * 0.64, 1.1, 0.6), (side * 0.66, 1.42, 0.3)], 0.035, HULL, sides=5)
    p.box(1.16, 1.3, 0.32, (0, 0.88, 0.48), WHITE, bevel=0.05)
    p.box(1.18, 1.0, 0.14, (0, 0.88, 0.5), FOIL)
    p.box(1.5, 1.2, 0.05, (0, 1.0, 0.82), 0x2E5AA8)  # le panneau solaire
    for k in range(4):
        p.box(0.02, 1.2, 0.012, (-0.45 + 0.3 * k, 1.0, 0.87), 0x9CC3EE)
    for k in range(3):
        p.box(1.5, 0.02, 0.012, (0, 0.7 + 0.3 * k, 0.87), 0x9CC3EE)
    mast = Part("mast")  # deux grands yeux, très curieux
    mast.cyl(0.045, 0.66, (-0.3, 0.42, 0.84), HULL, sides=7)
    mast.box(0.52, 0.22, 0.26, (-0.3, 0.4, 1.46), WHITE, bevel=0.05)
    for side in (-1, 1):
        mast.cyl(0.095, 0.08, (-0.3 + side * 0.12, 0.31, 1.59), INK, sides=10, rot=(90, 0, 0))
        mast.cyl(0.05, 0.1, (-0.3 + side * 0.12, 0.31, 1.59), 0x7FD4EE, sides=9, rot=(90, 0, 0))
    arm = Part("arm")
    arm.tube([(0.36, 0.26, 0.64), (0.5, 0.0, 0.94), (0.5, -0.24, 0.66)], 0.04, ORANGE, sides=6)
    arm.ball(0.06, (0.5, 0.0, 0.94), HULL_DARK)
    arm.ball(0.13, (0.5, -0.28, 0.52), DUST, scale=(1.1, 1, 0.85), rot=(20, 40, 0))
    for side in (-1, 1):
        arm.box(0.03, 0.06, 0.16, (0.5 + side * 0.12, -0.27, 0.52), HULL_DARK)
    p.cyl(0.02, 0.8, (0.62, 1.5, 0.84), HULL_DARK, sides=4)
    p.poly([(0.62, 1.5, 1.64), (0.96, 1.5, 1.54), (0.62, 1.5, 1.42)][::-1], CORAL)
    p.poly([(0.62, 1.5, 1.64), (0.96, 1.5, 1.54), (0.62, 1.5, 1.42)], CORAL)
    return [[p.cull(ground_faces), mast, arm]]


def air_hose():
    """Un tuyau d'air, en travers. Il y a quelqu'un au bout, et il préfère que tu sautes."""
    owner = Part("owner")
    together(owner, astronaut(trim=0x4FA3D9, at=(-2.02, 0.2), arms=((-2.4, 0.0, 0.9), (-1.72, -0.06, 1.0))))
    tank = Part("tank")
    x = 2.02
    tank.box(0.66, 0.56, 0.1, (x, 0.3, 0), HULL_DARK)
    for dx, color in ((-0.16, 0x4FA3D9), (0.16, WHITE)):
        tank.cyl(0.15, 1.0, (x + dx, 0.3, 0.1), color, sides=11)
        tank.cyl(0.15, 0.1, (x + dx, 0.3, 1.1), color, r2=0.05, sides=11)
    tank.cyl(0.16, 0.05, (x, 0.1, 0.86), WHITE, sides=12, rot=(90, 0, 0))
    tank.box(0.02, 0.02, 0.11, (x, 0.05, 0.86), RED, rot=(0, 40, 0))
    hose = Part("hose")
    points = [(-2.02, -0.02, 0.86), (-1.74, 0.0, 0.52), (-1.3, 0.04, 0.34)]
    points += [(-0.8 + 0.4 * k, 0.05 + 0.05 * (-1) ** k, 0.3 + 0.03 * (-1) ** k) for k in range(5)]
    points += [(1.3, 0.05, 0.36), (1.72, 0.08, 0.6), (1.94, 0.1, 0.86)]
    for k, (a, b) in enumerate(zip(points, points[1:])):
        hose.tube([a, b], 0.06, (CORAL, WHITE)[k % 2], sides=8)
    return [[owner.cull(ground_faces), tank.cull(ground_faces), hose]]


def satellite():
    """Un satellite, qui vole bas. Il cherche du réseau, comme tout le monde."""
    p, panels = Part("body"), Part("panels")
    y, z = 0.3, 1.5
    p.box(0.72, 0.6, 0.62, (0, y, z), FOIL, bevel=0.05)
    for k in range(4):
        p.box(0.3, 0.02, 0.2, (-0.17 + 0.34 * (k % 2), y - 0.31, z + 0.08 + 0.26 * (k // 2)), shade(FOIL, (1.16, 0.88)[k % 2]), rot=(0, 6 * (-1) ** k, 0))
    p.lathe([(0.08, 0.0), (0.3, 0.12), (0.42, 0.3), (0.38, 0.3), (0.0, 0.08)], (0, y - 0.1, z + 0.7), [HULL_DARK, WHITE, WHITE, HULL], sides=14, rot=(-34, 0, 0))
    p.tube([(0, y - 0.02, z + 0.62), (0, y - 0.34, z + 1.06)], 0.02, INK, sides=4)
    p.ball(0.05, (0, y - 0.36, z + 1.08), RED)
    for side in (-1, 1):
        panels.cyl(0.035, 0.24, (side * 0.36, y, z + 0.3), HULL_DARK, sides=6, rot=(0, 90 * side, 0))
        panels.box(1.0, 0.05, 0.66, (side * 1.08, y, z - 0.04), 0x2E5AA8)
        for k in range(4):
            panels.box(0.025, 0.06, 0.66, (side * (0.58 + 0.333 * k), y - 0.004, z - 0.04), 0xC9D9F2)
        for k in range(3):
            panels.box(1.0, 0.06, 0.025, (side * 1.08, y - 0.004, z - 0.04 + 0.318 * k), 0xC9D9F2)
        panels.box(0.72, 0.05, 0.5, (side * 1.98, y, z + 0.04), 0x2E5AA8)
        panels.box(0.76, 0.06, 0.03, (side * 1.98, y - 0.004, z + 0.27), 0xC9D9F2)
    lamp = Part("lamp")
    lamp.ball(0.07, (0.24, y - 0.31, z + 0.06), RED)
    p.join(lamp)
    return [[p, panels]]


def space_laundry():
    """La lessive de l'équipage. Il n'y a pas de vent : ce sera sec quand ce sera sec."""
    poles, washing = Part("poles"), Part("washing")
    y, top = 0.14, 2.24
    for side in (-1, 1):
        poles.cyl(0.05, top + 0.1, (side * 1.86, y, 0), HULL, sides=7)
        poles.box(0.1, 0.5, 0.06, (side * 1.86, y, top + 0.04), HULL)
        poles.cyl(0.16, 0.12, (side * 1.86, y, 0), HULL_DARK, r2=0.08, sides=8)
    washing.tube([(-1.86, y, top), (-0.6, y, top - 0.07), (0.6, y, top - 0.07), (1.86, y, top)], 0.014, INK, sides=4)
    for k, (x, trim) in enumerate(((-1.16, ORANGE), (0.0, 0xE86A92), (1.16, MINT))):  # trois scaphandres, tête en bas
        z = 1.34
        washing.box(0.5, 0.2, 0.56, (x, y, z + 0.1), SUIT, bevel=0.06, top=(0.84, 0.9))
        washing.box(0.52, 0.22, 0.06, (x, y, z + 0.52), trim)
        for side in (-1, 1):
            washing.box(0.19, 0.17, 0.3, (x + side * 0.12, y, z + 0.58), shade(SUIT, 0.94), bevel=0.04)
            washing.tube([(x + side * 0.24, y, z + 0.24), (x + side * 0.42, y - 0.02, z + 0.02)], 0.075, shade(SUIT, 0.94), sides=6)
            washing.ball(0.075, (x + side * 0.44, y - 0.02, z - 0.02), trim)
            washing.box(0.05, 0.05, 0.14, (x + side * 0.12, y, top - 0.16), YELLOW)
    for k, x in enumerate((-0.58, 0.58)):  # et une seule chaussette
        if k:
            washing.box(0.16, 0.06, 0.4, (x, y, 1.76), CORAL, bevel=0.02)
            washing.box(0.3, 0.06, 0.15, (x + 0.07, y, 1.7), CORAL, bevel=0.02)
            washing.box(0.17, 0.07, 0.05, (x, y, 2.02), WHITE)
    return [[poles.cull(ground_faces), washing]]


def meteor():
    """Une météorite. Elle rebondit, elle est encore tiède, et elle n'a pas la priorité."""
    p, core = Part("body"), Part("flame")
    core.ball(0.2, (0, 0, 0.225), 0xFFB03A, sub=2)
    rng = random.Random(4)
    for k in range(15):
        z = 1 - 2 * (k + 0.5) / 15
        a, r = k * 2.4, math.sqrt(1 - z * z)
        at = (0.145 * r * math.cos(a), 0.145 * r * math.sin(a), 0.225 + 0.145 * z)
        p.ball(rng.uniform(0.062, 0.08), at, rng.choice((0x4A3F52, 0x5E4B58, 0x3B3444)), scale=(1, 1, 0.9), rot=(k * 24, k * 37, 0))
    return [[p, core]]


def honeymoon_buggy():
    """Les mariés du Caire. Il n'y a pas d'air, donc on n'entend pas le klaxon, ni les casseroles."""
    p = Part("body")
    length = 3.6
    for y in (0.6, length - 0.7):
        for side in (-1, 1):
            mesh_wheel(p, side * 0.94, y, 0.44, 0.28)
            across(p, [(-0.6, 0), (-0.42, 0.22), (0.42, 0.22), (0.6, 0), (0.52, 0), (0.38, 0.15), (-0.38, 0.15), (-0.52, 0)], 0.34, (side * 0.79, y, 0.84), 0xE86A92)
    p.box(1.24, length - 0.3, 0.18, (0, length / 2, 0.52), WHITE, bevel=0.04)
    p.box(1.2, 0.56, 0.42, (0, 0.44, 0.66), 0xE86A92, bevel=0.09)
    for side in (-1, 1):
        p.box(0.52, 0.52, 0.1, (side * 0.34, 1.7, 0.74), WHITE, bevel=0.03)
        p.box(0.52, 0.1, 0.52, (side * 0.34, 1.98, 0.78), WHITE, bevel=0.03)
    bride, groom = Part("rider_l"), Part("rider_r")
    together(bride, astronaut(suit=0xFFF7FA, trim=0xF39BB0, at=(-0.34, 1.66), arms=((-0.62, 1.24, 1.1), (-0.12, 1.5, 0.92)), legs=False))
    bride.lathe([(0.3, 1.5), (0.34, 1.3), (0.44, 0.86), (0.42, 0.84), (0.28, 1.5)], (-0.34, 1.82, 0), 0xFDF2F6, sides=12, scale=(0.9, 0.8, 1))  # le voile
    for k in range(5):
        a = math.radians(200 + k * 35)
        bride.ball(0.055, (-0.34 + 0.24 * math.cos(a), 1.7 + 0.2 * math.sin(a), 1.76), (0xE86A92, WHITE)[k % 2])
    together(groom, astronaut(suit=0x3A3F5C, trim=WHITE, at=(0.34, 1.66), arms=((0.12, 1.2, 1.1), (0.6, 1.2, 1.1)), legs=False))
    groom.cyl(0.3, 0.03, (0.34, 1.66, 1.74), INK, sides=14)  # le haut-de-forme
    groom.cyl(0.19, 0.32, (0.34, 1.66, 1.76), INK, r2=0.21, sides=12)
    groom.cyl(0.196, 0.06, (0.34, 1.66, 1.78), 0xE8365F, sides=12)
    for rider in (bride, groom):
        rider.moved((0, 0, 0.3))
    for x in (-0.36, 0.36):
        ring(p, (x * 1.0, 1.14, 1.2), 0.15, 0.022, INK, (62, 0, 0), 12)
    back = Part("sign")
    back.box(1.3, 0.04, 0.46, (0, 0, 0.74), 0x8E2F5C, bevel=0.01)
    arabic(back, "mabrouk", 0, 0.8, 0.34, WARM, y=-0.035)
    back.prism(heart_points(0.62), 0.05, (0, 0.0, 1.5), 0xE8365F)
    for side in (-1, 1):
        back.box(0.18, 0.03, 0.12, (side * 0.62, -0.03, 0.6), RED)
        back.tube([(side * 0.52, 0.02, 1.2), (side * 0.22, 0.02, 1.36)], 0.012, INK, sides=3)
    p.box(1.3, 0.5, 0.42, (0, length - 0.46, 0.68), HULL, bevel=0.04)
    extras = Part("extras")
    extras.join(back.moved((0, length - 0.14, 0), 180))
    for k, x in enumerate((-0.48, -0.16, 0.2, 0.5)):  # les casseroles flottent
        y, z = length + 0.24 + 0.14 * (k % 2), 0.36 + 0.13 * ((k * 2) % 3)
        extras.tube([(x, length - 0.2, 0.6), (x, y, z)], 0.01, WHITE, sides=3)
        extras.cyl(0.065, 0.16, (x - 0.08, y + 0.05, z), (0xC9D3DC, RED, 0xC9D3DC, YELLOW)[k], sides=8, rot=(0, 90, 12 * k))
    return [overtaking(p.cull(ground_faces), bride, groom, extras)]


# ---------------------------------------------------------------------------- le rappel


def in_space(parts, head, r, trim, pack=None):
    """Le même qu'avant, avec un casque et de l'air. `head` = où est sa tête, `r` = le rayon du casque."""
    x, y, z = head
    bubble = Part("bubble")
    bubble.ball(r, head, 0xCDEFFC, sub=2)
    gear = Part("gear")
    for a, b, w, h in ((-0.52, 0.5, 0.05, 0.13), (-0.68, 0.24, 0.035, 0.06)):  # un reflet
        depth = math.sqrt(max(0, 1 - a * a - b * b)) + 0.02
        gear.box(w, 0.012, h, (x + r * a, y - r * depth, z + r * b), WHITE, rot=(-math.degrees(math.asin(b)), 0, math.degrees(math.asin(a))))
    ring(gear, (x, y, z - r * 0.86), r * 0.6, 0.045, trim, sides=12)
    ring(gear, head, r, 0.009, 0xDDF4FF, (90, 0, 0), sides=22)  # le contour du verre, sinon on ne voit rien
    px, py, pz = pack or (x, y + 0.3, 0.72)
    gear.box(0.34, 0.17, 0.5, (px, py, pz), WHITE, bevel=0.04)
    for side in (-1, 1):
        gear.cyl(0.05, 0.36, (px + side * 0.09, py + 0.1, pz + 0.05), trim, sides=7)
    gear.tube([(px + 0.12, py, pz + 0.46), (x + r * 0.5, y + 0.12, z - r * 0.7)], 0.025, trim, sides=5)
    return [*parts, gear, bubble]


def space_granny():
    """Genève. Elle a vissé son bocal toute seule."""
    return [in_space(granny()[0], (0, 0.27, 1.34), 0.36, 0xE36F8E, pack=(0, 0.72, 0.62))]


def space_selfie():
    """New York. Le fond de la photo est tout noir, il recommence."""
    return [in_space(parts, (0, 0.41, 1.56), 0.41, 0x74D3A8, pack=(0, 0.7, 0.7)) for parts in tourist()]


def space_baguette():
    """Paris. Du pain sous vide, enfin."""
    return [in_space(baguette_man()[0], (0.28, 0.31, 1.53), 0.34, RED, pack=(0.28, 0.6, 0.7))]


def space_yukata():
    """Tokyo. Elle a assorti la ceinture et le casque."""
    return [in_space(parts, (0, 0.04, 1.58), 0.41, trim, pack=(0, 0.34, 0.6)) for parts, trim in zip(festival_goer(), (0xF2B632, 0x9A5FB5, 0x2F4270))]


def space_dabbawala():
    """Mumbai. 384 400 kilomètres, et le déjeuner est encore chaud."""
    return [in_space(parts, (0, 0, 1.45), 0.31, trim) for parts, trim in zip(dabbawala(), (RED, 0xF5A21F))]


def space_samba():
    """Rio. Les plumes n'ont pas voulu rentrer dans le casque."""
    crew = samba_dancer()
    return [in_space(crew[k], (0, -0.02, 1.5), 0.33, trim, pack=(0, 0.3, 0.6)) for k, trim in ((0, GOLD), (1, 0x7B4FB0), (3, 0xF58634))]


def space_drummer():
    """Le Caire. On ne l'entend pas, mais on voit qu'il y met du cœur."""
    return [in_space(parts, (0, 0.17, 1.56), 0.37, trim, pack=(0, 0.46, 0.7)) for parts, trim in zip(zaffa_drummer(), (GOLD, 0xE86A92, MINT))]


def space_banner():
    """La banderole. Pour la lire, il faut faire exactement ce qu'elle dit, et tu te baisses."""
    body = Part("body")
    half, y, low, high = 1.72, 0.12, 1.42, 2.14
    for side, trim in ((-1, MINT), (1, CORAL)):
        hand = (side * 1.7, 0.0, 1.32)
        arms = ("swing", hand) if side < 0 else (hand, "swing")
        together(body, astronaut(trim=trim, at=(side * 2.02, y + 0.1), arms=arms))
        body.cyl(0.024, 1.5, (side * half, y - 0.1, 0.8), HULL_DARK, sides=6)
    banner = Part("banner")
    n = 12
    w = 2 * half / n
    for k in range(n):  # sans vent, elle ne fait pas un pli
        x0, x1 = -half + k * w, -half + (k + 1) * w
        front = [(x0, y - 0.12, low), (x1, y - 0.12, low), (x1, y - 0.12, high), (x0, y - 0.12, high)]
        banner.poly(front, 0x2B3A7A)
        banner.poly(front[::-1], 0x20295A)
    write(banner, "LÈVE LES YEUX", 0, low + 0.14, 0.44, 0xFFE9A8, y=y - 0.135)
    for x, z in ((-1.58, high - 0.12), (1.56, low + 0.14), (1.5, high - 0.16)):
        star(banner, x, y - 0.14, z, 0.08, WHITE, 0.01)
    return [[body, banner]]


MODELS = {
    "obstacles/crater": crater,
    "obstacles/crevasse": crevasse,
    "obstacles/moon-rocks": moon_rocks,
    "obstacles/moonwalker": moonwalker,
    "obstacles/flag-planter": flag_planter,
    "obstacles/martian": martian,
    "obstacles/air-seller": air_seller,
    "obstacles/rover": rover,
    "obstacles/air-hose": air_hose,
    "obstacles/satellite": satellite,
    "obstacles/space-laundry": space_laundry,
    "obstacles/meteor": meteor,
    "obstacles/honeymoon-buggy": honeymoon_buggy,
    "obstacles/space-granny": space_granny,
    "obstacles/space-selfie": space_selfie,
    "obstacles/space-baguette": space_baguette,
    "obstacles/space-yukata": space_yukata,
    "obstacles/space-dabbawala": space_dabbawala,
    "obstacles/space-samba": space_samba,
    "obstacles/space-drummer": space_drummer,
    "obstacles/space-pigeons": lambda: pigeons(helmets=True),
    "obstacles/space-banner": space_banner,
}
