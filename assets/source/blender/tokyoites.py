"""Les obstacles de Tokyo, et le matsuri de son grand final. Mêmes conventions que obstacles.py."""

import math
import random

from obstacles import face, person
from palette import *
from street import ring, write
from tokyo import circle, lantern
from toykit import Part, ground_faces, shade

HAIR = 0x2A2430
INDIGO = 0x2F4B7C


# ---------------------------------------------------------------------------- la rue


def phone_in_hand(p, x, y, z, color=SKY):
    """Un téléphone tenu devant soi, l'écran vers son propriétaire."""
    p.box(0.13, 0.025, 0.22, (x, y, z), INK, bevel=0.008, rot=(-20, 0, 0))
    p.box(0.1, 0.01, 0.18, (x, y + 0.016, z + 0.02), color, rot=(-20, 0, 0))


def commuter():
    """Ceux qui traversent : ils ne regardent pas non plus."""
    salary = person(0x3B4256, 0x333A4C, HAIR, arms=((-0.05, -0.27, 1.12), "swing"))
    body = salary[0]
    body.prism([(-0.1, 0.24), (0.1, 0.24), (0, 0)], 0.03, (0, -0.19, 0.99), WHITE, rot=(-8, 0, 0))
    body.prism([(-0.025, 0.2), (0.025, 0.2), (0.04, 0.04), (0, 0)], 0.02, (0, -0.215, 0.99), RED, rot=(-8, 0, 0))
    phone_in_hand(body, 0.0, -0.33, 1.08)
    body.box(0.13, 0.42, 0.3, (0.37, 0.0, 0.38), 0x5A3B2A, bevel=0.02)

    lady = person(0xE9E3D6, 0x4A5872, HAIR, skirt=True, shoes=0x4A3226, arms=((-0.24, -0.22, 1.02), "swing"))
    body = lady[0]
    body.ball(0.2, (0, 0.13, 1.36), HAIR, scale=(1.05, 0.7, 1.1), sub=2)
    body.box(0.26, 0.03, 0.08, (0, -0.19, 1.12), 0x7FB4D6, bevel=0.01)
    x, y = -0.24, -0.24  # le parapluie transparent, ouvert quel que soit le temps
    body.cyl(0.016, 1.02, (x, y, 0.95), WHITE, sides=5)
    glass = Part("glass")
    rim = [(x + a, y + 0.1 + b, 1.84) for a, b in circle(8, 0.25)]
    top = (x, y + 0.08, 2.02)
    for k in range(8):
        a, b = rim[k], rim[(k + 1) % 8]
        glass.poly([a, b, top], 0xDDF0F7)
        glass.poly([b, a, top], 0xDDF0F7)
        body.tube([a, top], 0.008, WHITE, sides=4)

    young = person(0xF39BB0, 0x3B3F52, 0x59C6D6, shoes=WHITE, arms=("swing", (0.05, -0.27, 1.12)))
    body = young[0]
    for side in (-1, 1):  # deux couettes, un casque
        body.ball(0.1, (side * 0.26, 0.08, 1.52), 0x59C6D6, scale=(0.9, 0.9, 1.5), sub=2)
        body.cyl(0.085, 0.06, (side * 0.2, -0.01, 1.47), YELLOW, rot=(0, side * 90, 0))
    body.tube([(-0.23, 0, 1.52), (-0.16, 0, 1.78), (0.16, 0, 1.78), (0.23, 0, 1.52)], 0.022, YELLOW, sides=5)
    phone_in_hand(body, 0.0, -0.33, 1.08, 0x7CF29A)
    body.box(0.34, 0.16, 0.4, (0, 0.24, 0.8), 0x9A5FB5, bevel=0.05)
    return [salary, [*lady, glass], young]


def vending_machine():
    """Un distributeur, au milieu du trottoir. Il ne s'excusera pas."""

    def machine(color, seed):
        p, rng = Part("body"), random.Random(seed)
        p.box(0.94, 0.72, 1.82, (0, 0.37, 0), color, bevel=0.03)
        p.box(0.8, 0.02, 0.86, (0, 0.0, 0.86), 0xEAF6FB)
        for row in range(3):
            for k in range(6):
                x, z = -0.32 + k * 0.128, 0.92 + row * 0.27
                drink = rng.choice((RED, GREEN, 0xF2B632, BLUE, 0x7A4A2A, PURPLE, ORANGE))
                p.cyl(0.042, 0.17, (x, -0.02, z), drink, sides=7)
                p.front(x, z - 0.045, 0.08, 0.022, 0x3BB3E0 if (k + row) % 4 else RED, y=-0.016)
        p.front(-0.12, 0.6, 0.5, 0.2, WHITE, y=0.005)
        p.box(0.16, 0.03, 0.24, (0.31, 0.0, 0.58), INK)
        p.front(0.31, 0.72, 0.1, 0.05, 0x7CF29A, y=-0.02)
        p.box(0.66, 0.03, 0.22, (0, 0.0, 0.2), INK)
        p.front(0, 1.75, 0.8, 0.06, WHITE, y=0.005)
        # Le chat du quartier, qui surveille d'en haut.
        cat = Part("cat")
        fur = (0xE58A3C, 0x5A5560)[seed % 2]
        cat.ball(0.17, (0.12, 0.36, 1.92), fur, scale=(1.5, 1, 0.75))
        cat.ball(0.12, (-0.16, 0.24, 1.99), fur, sub=2)
        for side in (-1, 1):
            cat.cyl(0.045, 0.09, (-0.16 + side * 0.07, 0.25, 2.07), fur, r2=0.004, sides=4)
            cat.box(0.022, 0.02, 0.035, (-0.16 + side * 0.045, 0.125, 1.99), INK)
        cat.tube([(0.34, 0.34, 1.9), (0.42, 0.2, 1.78), (0.4, 0.1, 1.62)], 0.03, fur, sides=6)
        return [p.cull(ground_faces), cat]

    return [machine(0xE2483D, 2), machine(0x3B78C4, 5)]


def frog_barrier():
    """La barrière de chantier à têtes de grenouille. Elle est réglementaire."""
    p, y = Part("body"), 0.22
    for z in (0.2, 0.4):
        for k in range(9):
            x = -1.44 + k * 0.32
            p.tube([(x, y, z), (x + 0.32, y, z)], 0.032, YELLOW if k % 2 else INK, sides=6)
    green = 0x57B85A
    for x in (-0.92, 0.0, 0.92):
        p.box(0.3, 0.34, 0.06, (x, y, 0), shade(green, 0.8), bevel=0.015)
        p.ball(0.17, (x, y - 0.05, 0.25), green, scale=(1.05, 0.7, 1.15), sub=2)
        p.ball(0.11, (x, y - 0.13, 0.22), WHITE, scale=(1, 0.5, 1))
        p.ball(0.165, (x, y - 0.06, 0.42), green, scale=(1.15, 0.85, 0.72), sub=2)
        for side in (-1, 1):
            p.ball(0.058, (x + side * 0.1, y - 0.08, 0.515), green)
            p.ball(0.04, (x + side * 0.1, y - 0.115, 0.52), WHITE)
            p.ball(0.02, (x + side * 0.1, y - 0.15, 0.52), INK)
        p.box(0.16, 0.03, 0.018, (x, y - 0.2, 0.39), shade(green, 0.55))
    return [[p.cull(ground_faces)]]


def noren():
    """Le rideau d'un comptoir à ramen, qui a pris tout le trottoir. On se baisse, comme tout le monde."""
    frame, cloth = Part("body"), Part("cloth")
    y, low, high = 0.2, 1.42, 2.16
    for side in (-1, 1):
        frame.box(0.12, 0.12, 2.42, (side * 1.78, y, 0), 0x6B4330)
        lantern(frame, side * 1.98, y - 0.1, 1.9, 0.2)
    frame.box(3.9, 0.14, 0.12, (0, y, 2.36), 0x6B4330)
    frame.box(4.1, 0.6, 0.06, (0, y, 2.5), 0x4F5866, rot=(10, 0, 0))
    frame.tube([(-1.72, y - 0.06, high + 0.04), (1.72, y - 0.06, high + 0.04)], 0.03, WOOD, sides=6)
    n = 4
    w = 3.4 / n
    for k in range(n):
        x = -1.7 + (k + 0.5) * w
        lean = (0.03, -0.02, 0.025, -0.03)[k]
        points = [(x - w / 2 + 0.03 + lean, y - 0.08, low), (x + w / 2 - 0.03 + lean, y - 0.08, low), (x + w / 2 - 0.02, y - 0.06, high), (x - w / 2 + 0.02, y - 0.06, high)]
        cloth.poly(points, 0xC23B2E)
        cloth.poly(points[::-1], shade(0xC23B2E, 0.75))
        write(cloth, "ラーメン"[k], x + lean / 2, low + 0.16, 0.44, WHITE, y=y - 0.095)
    return [[frame.cull(ground_faces), cloth]]


def ramen_queue():
    """Quarante-cinq minutes d'attente, en rangs parfaits. Chacun son écran."""
    group = Part("body")
    looks = ((-0.48, 0.24, 0x3FA66B, HAIR, SKY), (0.46, 0.24, YELLOW, 0x5A3B2A, PINK), (0.0, 0.86, 0x7B6BB0, HAIR, 0x7CF29A))
    for x, y, coat, hair, screen in looks:
        arms = ((x - 0.05, y - 0.27, 1.12), (x + 0.07, y - 0.27, 1.1))
        for part in person(coat, NAVY, hair, at=(x, y), arms=arms, shoes=WHITE):
            group.join(part)
        phone_in_hand(group, x, y - 0.33, 1.08, screen)
    sign = Part("sign")  # le panneau d'attente
    sign.box(0.44, 0.04, 0.62, (0.0, 0.1, 0.0), WHITE, rot=(-12, 0, 0))
    sign.front(0, 0.38, 0.36, 0.16, 0xC23B2E, y=0.06)
    write(sign, "45", 0.0, 0.1, 0.2, INK, y=0.03)
    return [[group.cull(ground_faces), sign.cull(ground_faces)]]


def delivery_robot():
    """Le robot livreur. Il s'arrête pour tout le monde, sauf pour toi."""
    p, y = Part("body"), 0.38
    p.box(0.58, 0.72, 0.3, (0, y, 0.14), WHITE, bevel=0.06)
    p.box(0.5, 0.6, 0.08, (0, y, 0.43), 0x3BB3E0, bevel=0.03)
    p.box(0.44, 0.03, 0.2, (0, y - 0.36, 0.19), INK, bevel=0.02)
    for side in (-1, 1):  # deux yeux qui sourient
        x = side * 0.1
        p.tube([(x - 0.045, y - 0.385, 0.27), (x, y - 0.385, 0.315), (x + 0.045, y - 0.385, 0.27)], 0.013, 0x7CF29A, sides=4)
        for dy in (-0.24, 0, 0.24):
            p.cyl(0.1, 0.07, (side * 0.32 - 0.035, y + dy, 0.1), INK, sides=10, rot=(0, 90, 0))
            p.cyl(0.05, 0.09, (side * 0.32 - 0.045, y + dy, 0.1), STEEL, sides=8, rot=(0, 90, 0))
        p.cyl(0.05, 0.05, (side * 0.17, y - 0.1, 0.5), 0x3BB3E0, r2=0.004, sides=4)
    return [[p.cull(ground_faces)]]


def mamachari():
    """Le vélo à panier. Sonnette, poireau, et priorité absolue."""
    y = 0.62
    parts = person(0xF2B632, 0x4A5872, 0x5A3B2A, at=(0, y), shoes=WHITE, arms=((-0.24, y - 0.42, 1.04), (0.24, y - 0.42, 1.04)))
    rider = parts[0]
    for part in parts[1:]:
        rider.join(part)
    rider.cyl(0.3, 0.02, (0, y - 0.06, 1.62), 0x6B5B8C, sides=12)  # la visière
    rider.moved((0, 0, 0.12))
    bike, frame = Part("bike"), 0xD9534A
    for wy in (0.18, 1.28):
        ring(bike, (0, wy, 0.32), 0.29, 0.03, INK, (0, 90, 0), 14)
        for a in range(0, 180, 45):
            r = math.radians(a)
            bike.tube([(0, wy - 0.28 * math.cos(r), 0.32 - 0.28 * math.sin(r)), (0, wy + 0.28 * math.cos(r), 0.32 + 0.28 * math.sin(r))], 0.008, STEEL, sides=3)
    bike.tube([(0, 0.18, 0.32), (0, 0.26, 0.98), (0, 0.3, 1.1)], 0.028, frame, sides=6)
    bike.tube([(0, 0.27, 0.72), (0, 0.62, 0.36), (0, 0.8, 0.86)], 0.03, frame, sides=6)
    bike.tube([(0, 0.62, 0.36), (0, 1.28, 0.32), (0, 0.78, 0.7)], 0.022, frame, sides=6)
    bike.tube([(-0.28, 0.36, 1.12), (0, 0.27, 1.1), (0.28, 0.36, 1.12)], 0.022, STEEL, sides=6)
    bike.box(0.44, 0.3, 0.26, (0, 0.03, 0.8), 0xB98A5B, top=(1.15, 1.15))
    bike.ball(0.1, (-0.1, 0.04, 1.08), GREEN)
    bike.ball(0.08, (0.05, 0.0, 1.08), RED)
    bike.tube([(0.13, 0.04, 0.9), (0.27, -0.03, 1.26)], 0.028, WHITE, sides=6)  # le poireau
    bike.cyl(0.035, 0.22, (0.27, -0.03, 1.24), GREEN, r2=0.075, sides=6, rot=(0, 24, 0))
    bike.cyl(0.055, 0.03, (0, 0.1, 0.72), 0xFFF6D6, sides=8, rot=(90, 0, 0))
    return [[rider, bike]]


# ---------------------------------------------------------------------------- le matsuri


def happi(p, x, y, color=INDIGO):
    """La veste de fête, son col blanc et son bandeau."""
    p.lathe([(0.265, 0.58), (0.24, 0.92), (0.15, 1.2)], (x, y - 0.005, 0), color, sides=10, scale=(1, 0.84, 1))
    for side in (-1, 1):
        p.box(0.045, 0.03, 0.5, (x + side * 0.06, y - 0.215, 0.62), WHITE, rot=(-6, 0, 0))
    p.cyl(0.258, 0.06, (x, y - 0.005, 0.76), WHITE, sides=10, scale=(1, 0.84, 1))
    p.cyl(0.236, 0.06, (x, y + 0.0, 1.54), WHITE, sides=12)
    p.box(0.1, 0.05, 0.06, (x + 0.14, y - 0.2, 1.54), WHITE)


def mikoshi():
    """Le petit sanctuaire portatif, une demi-tonne d'or sur des épaules."""
    crew = Part("body")
    for x, y, skin, hair in ((-0.58, 0.24, SKIN, HAIR), (0.58, 0.24, SKIN_TAN, 0x4A3A34), (-0.58, 1.36, SKIN, HAIR), (0.58, 1.36, SKIN, HAIR)):
        inner = 1 if x < 0 else -1
        hands = ((x - 0.2, y - 0.05, 1.5), (x + 0.2, y - 0.05, 1.5))
        for part in person(INDIGO, WHITE, hair, skin=skin, at=(x, y), shoes=WHITE, arms=hands):
            crew.join(part)
        happi(crew, x, y)
    shrine, gold, red = Part("shrine"), 0xF0B92E, 0xC23B2E
    cy = 0.82
    for x in (-0.36, 0.36):
        shrine.tube([(x, -0.14, 1.5), (x, 1.8, 1.5)], 0.055, 0x6B4330, sides=7)
    for y in (0.05, 1.55):
        shrine.tube([(-0.9, y, 1.44), (0.9, y, 1.44)], 0.045, 0x6B4330, sides=6)
    shrine.box(0.92, 0.92, 0.14, (0, cy, 1.54), INK, bevel=0.02)
    shrine.box(0.84, 0.84, 0.05, (0, cy, 1.68), gold)
    shrine.box(0.56, 0.56, 0.5, (0, cy, 1.73), red)
    for sx in (-1, 1):
        for sy in (-1, 1):
            shrine.box(0.07, 0.07, 0.52, (sx * 0.28, cy + sy * 0.28, 1.73), gold)
    shrine.box(0.3, 0.02, 0.36, (0, cy - 0.29, 1.77), gold)
    shrine.box(0.02, 0.03, 0.34, (0, cy - 0.3, 1.78), INK)
    shrine.lathe([(0.66, 0), (0.62, 0.05), (0.34, 0.18), (0.12, 0.32), (0.0, 0.34)], (0, cy, 2.22), [gold, INK, INK, gold], sides=4)
    for k in range(4):  # les coins relevés du toit
        a = math.radians(45 + 90 * k)
        shrine.ball(0.07, (0.62 * math.cos(a), cy + 0.62 * math.sin(a), 2.32), gold)
        shrine.tube([(0.6 * math.cos(a), cy + 0.6 * math.sin(a), 2.22), (0.5 * math.cos(a), cy + 0.5 * math.sin(a), 1.8)], 0.022, red, sides=5)
    shrine.ball(0.09, (0, cy, 2.62), gold)  # l'oiseau du sommet
    for side in (-1, 1):
        shrine.prism([(0, 0), (side * 0.28, 0.2), (side * 0.2, 0.0)], 0.05, (0, cy, 2.6), gold)
    shrine.cyl(0.035, 0.18, (0, cy - 0.04, 2.66), gold, r2=0.01, sides=5, rot=(24, 0, 0))
    return [[crew, shrine]]


def taiko():
    """Le gros tambour, sur roulettes. On l'entend depuis Shinjuku."""
    y = 0.72
    parts = person(INDIGO, WHITE, HAIR, at=(0, y), shoes=WHITE)
    body = parts[0]
    happi(body, 0, y, 0xC23B2E)
    drum = Part("drum")
    drum.lathe([(0.36, 0), (0.43, 0.24), (0.36, 0.48)], (0, 0.5, 0.72), 0x9E3B2F, sides=16, rot=(90, 0, 0))
    drum.cyl(0.36, 0.02, (0, 0.03, 0.72), CREAM, sides=16, rot=(90, 0, 0))
    for r, n in ((0.34, 14),):
        for a, b in circle(n, r):
            drum.ball(0.024, (a, 0.0, 0.72 + b), INK)
    for tilt in (0, 120, 240):  # l'emblème aux trois virgules
        a = math.radians(tilt)
        drum.poly([(0.1 * math.sin(a) + 0.08 * math.cos(t), -0.0, 0.72 + 0.1 * math.cos(a) + 0.08 * math.sin(t)) for t in [math.tau * k / 9 for k in range(9)]], 0xC23B2E)
    for side in (-1, 1):
        drum.box(0.08, 0.6, 0.36, (side * 0.3, 0.3, 0.12), 0x6B4330)
        for dy in (0.08, 0.52):
            drum.cyl(0.09, 0.06, (side * 0.38 - 0.03, dy, 0.09), INK, sides=10, rot=(0, 90, 0))
    drum.box(0.68, 0.6, 0.07, (0, 0.3, 0.14), 0x6B4330)
    arms = []
    for side, name in ((-1, "l"), (1, "r")):
        shoulder = (side * 0.215, y, 1.15)
        hand = (side * 0.3, y - 0.3, 1.3)
        arm = Part(f"arm_{name}", pivot=shoulder)
        arm.tube([shoulder, (side * 0.36, y - 0.12, 1.12), hand], 0.06, SKIN, sides=7)
        arm.ball(0.075, shoulder, 0xC23B2E)
        arm.ball(0.07, hand, SKIN)
        arm.tube([hand, (side * 0.12, y - 0.6, 1.36)], 0.022, WOOD, sides=6)
        arms.append(arm)
    legs = [part for part in parts[1:] if part.name.startswith("leg")]
    return [[body, *legs, *arms, drum]]


def lantern_string():
    """Une guirlande de lanternes, trop basse. Elles sont allumées, même le jour."""
    poles, row = Part("body"), Part("lanterns")
    y = 0.15
    for side in (-1, 1):
        poles.cyl(0.05, 2.62, (side * 1.9, y, 0), 0x6B4330, sides=7)
        poles.ball(0.08, (side * 1.9, y, 2.66), GOLD)
        poles.box(0.36, 0.36, 0.1, (side * 1.9, y, 0), 0x8D979E)
    points = [(-1.9 + 3.8 * k / 8, y, 2.42 - 0.26 * math.sin(math.pi * k / 8)) for k in range(9)]
    poles.tube(points, 0.014, INK, sides=4)
    for k in range(7):
        x, _, z = points[k + 1]
        color = (0xE8442E, WHITE, 0xF2B632)[k % 3]
        lantern(row, x, y, z - 0.42, 0.225, color)
        row.front(x, z - 0.52, 0.12, 0.05, INK if color != 0xE8442E else WHITE, y=y - 0.235)
        row.front(x, z - 0.44, 0.05, 0.14, INK if color != 0xE8442E else WHITE, y=y - 0.235)
    return [[poles.cull(ground_faces), row]]


def goldfish_pool():
    """La pêche aux poissons rouges, avec une épuisette en papier. Personne n'en attrape."""
    pool, fish, y = Part("body"), Part("fish"), 0.5
    ring(pool, (0, y, 0.1), 0.8, 0.11, 0x3BB3E0, sides=18)
    ring(pool, (0, y, 0.24), 0.8, 0.09, WHITE, sides=18)
    pool.poly([(0.78 * a, y + 0.78 * b, 0.18) for a, b in circle(18)], 0x7FD3EC)
    for vert in pool.bm.verts:  # ovale, et toute dans ses deux couloirs
        vert.co.y = y + (vert.co.y - y) * 0.56
    rng = random.Random(6)
    for k in range(9):
        f = Part("f")
        color = (0xF0582E, 0xF0582E, 0xF7A23B, INK)[k % 4]
        f.ball(0.06, (0, 0, 0), color, scale=(0.7, 1.4, 0.5))
        f.poly([(0, 0.06, 0.012), (0.05, 0.15, 0.012), (-0.05, 0.15, 0.012)], color)
        a = 2.4 * k
        fish.join(f.moved((0.58 * math.cos(a) * rng.uniform(0.4, 1), y + 0.26 * math.sin(a), 0.2), rng.uniform(0, 360)))
    for x, turn in ((-0.62, 30), (0.5, -50)):
        s = Part("scoop")
        ring(s, (0, 0, 0.36), 0.09, 0.012, 0xE83E8C, sides=10)
        s.tube([(0.1, 0, 0.36), (0.3, 0, 0.42)], 0.014, 0xE83E8C, sides=5)
        fish.join(s.moved((x, y, 0), turn))
    return [[pool.cull(ground_faces), fish]]


def festival_goer():
    """En yukata, un éventail à la main. Ils traversent pour les photos."""

    def dressed(cloth, flowers, belt, hair, bun=True):
        parts = person(cloth, cloth, hair, skirt=True, shoes=0x8A5A3C, arms=("swing", (0.3, -0.24, 1.08)))
        body = parts[0]
        body.lathe([(0.24, 0.16), (0.27, 0.5)], (0, 0, 0), cloth, sides=10, scale=(1, 0.78, 1))
        body.cyl(0.236, 0.2, (0, 0, 0.8), belt, sides=10, scale=(1, 0.8, 1))
        body.box(0.26, 0.1, 0.2, (0, 0.2, 0.84), belt, bevel=0.03)
        for k in range(8):
            a, z = math.radians(-150 + k * 17), 0.3 + 0.13 * (k % 3)
            body.ball(0.034, (0.25 * math.cos(a), 0.2 * math.sin(a), z), flowers)
        if bun:
            body.ball(0.12, (0, 0.14, 1.74), hair, sub=2)
            body.ball(0.05, (0.13, 0.06, 1.74), PINK)
        fan = Part("fan")
        disc = [(0.16 * a, 0.16 * b) for a, b in circle(12)]
        fan.prism(disc, 0.02, (0.31, -0.29, 1.32), WHITE, side=belt)
        fan.poly([(0.31 + 0.07 * a, -0.293, 1.32 + 0.07 * b) for a, b in circle(10)], 0xE8442E)
        fan.tube([(0.31, -0.28, 1.18), (0.3, -0.27, 1.0)], 0.015, WOOD, sides=5)
        return [*parts, fan]

    return [dressed(INDIGO, WHITE, 0xF2B632, HAIR), dressed(0xF7D7E2, 0xE83E8C, 0x9A5FB5, 0x5A3B2A), dressed(0x4E8A6B, 0xCFE8C4, NAVY, HAIR, False)]


MODELS = {
    "obstacles/commuter": commuter,
    "obstacles/vending-machine": vending_machine,
    "obstacles/frog-barrier": frog_barrier,
    "obstacles/noren": noren,
    "obstacles/ramen-queue": ramen_queue,
    "obstacles/delivery-robot": delivery_robot,
    "obstacles/mamachari": mamachari,
    "obstacles/mikoshi": mikoshi,
    "obstacles/taiko": taiko,
    "obstacles/lantern-string": lantern_string,
    "obstacles/goldfish-pool": goldfish_pool,
    "obstacles/festival-goer": festival_goer,
}
