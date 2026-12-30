"""Les obstacles de Paris, et la manif de son grand final. Mêmes conventions que obstacles.py."""

import math
import random

from obstacles import person
from palette import *
from paris import bistro_chair, bistro_table
from street import write
from toykit import Part, ground_faces, shade

BREAD, CRUST = 0xE7B062, 0xC98A3E


def baguette(p, a, b, r=0.05):
    """Une baguette et ses entailles, de `a` à `b`."""
    p.tube([a, b], r, BREAD, sides=8)
    for end in (a, b):
        p.ball(r, end, CRUST)
    for k in range(5):
        t = (k + 0.7) / 5.4
        at = [u + (v - u) * t for u, v in zip(a, b)]
        p.box(r * 1.3, r * 0.5, r * 0.5, (at[0], at[1] - r * 0.86, at[2] - r * 0.1), CREAM, rot=(0, 35, 0))


def beret(p, x, y, z, color=INK):
    p.cyl(0.25, 0.05, (x, y, z), color, r2=0.23, sides=12, rot=(0, 9, 0))
    p.cyl(0.2, 0.05, (x, y, z + 0.05), color, r2=0.08, sides=12, rot=(0, 9, 0))
    p.cyl(0.015, 0.05, (x + 0.02, y, z + 0.09), color, sides=4)


# ---------------------------------------------------------------------------- la rue


def kick_rider():
    """Le trottineur : casque audio sur les oreilles, donc il n'entendra rien."""

    def rider(coat, trousers, hair, skin, frame):
        y, lift = 0.34, 0.13
        parts = person(coat, trousers, hair, skin=skin, at=(0, y), shoes=WHITE, arms=((-0.25, 0.02, 1.0), (0.25, 0.02, 1.0)))
        body = parts[0]
        for part in parts[1:]:
            body.join(part)
        for side in (-1, 1):  # le casque
            body.cyl(0.085, 0.06, (side * 0.2, y, 1.47), INK, rot=(0, side * 90, 0))
        body.tube([(-0.23, y, 1.52), (-0.16, y, 1.76), (0.16, y, 1.76), (0.23, y, 1.52)], 0.022, INK, sides=5)
        body.moved((0, 0, lift))
        # La trottinette, d'un seul tenant avec lui.
        kick = Part("kick")
        kick.box(0.17, 0.78, 0.05, (0, y, 0.1), INK, bevel=0.015)
        for wy in (-0.08, 0.78):
            kick.cyl(0.11, 0.06, (-0.03, wy, 0.11), INK, sides=12, rot=(0, 90, 0))
            kick.cyl(0.05, 0.08, (-0.04, wy, 0.11), STEEL, sides=8, rot=(0, 90, 0))
        kick.tube([(0, -0.06, 0.16), (0, 0.02, 1.13)], 0.03, frame, sides=7)
        kick.tube([(-0.3, 0.02, 1.13), (0.3, 0.02, 1.13)], 0.024, INK, sides=6)
        kick.box(0.08, 0.05, 0.08, (0, -0.03, 0.92), WARM, bevel=0.012)
        return [body, kick]

    return [
        rider(YELLOW, INK, BROWN, SKIN, GREEN),
        rider(0x7F8CA3, NAVY, 0x2E2220, SKIN_DARK, ORANGE),
    ]


def waiter():
    """Le garçon de café, plateau en l'air. Chaud devant."""
    parts = person(INK, INK, 0x2E2220, shoes=INK, arms=("swing", (0.33, -0.12, 1.34)))
    body = parts[0]
    body.box(0.2, 0.03, 0.36, (0, -0.185, 0.76), WHITE, rot=(-6, 0, 0))
    body.box(0.36, 0.05, 0.42, (0, -0.19, 0.34), WHITE, bevel=0.01)
    for side in (-1, 1):
        body.prism([(0, 0), (side * 0.09, 0.045), (side * 0.09, -0.045)], 0.03, (0, -0.2, 1.17), RED)
        body.tube([(0, -0.24, 1.385), (side * 0.12, -0.215, 1.41)], 0.02, 0x2E2220, sides=5)  # la moustache
    body.box(0.07, 0.03, 0.4, (-0.26, -0.12, 0.6), WHITE)
    tray = Part("tray")
    x, y, z = 0.255, -0.14, 1.42
    tray.cyl(0.235, 0.025, (x, y, z), STEEL, sides=14)
    tray.cyl(0.05, 0.17, (x - 0.1, y, z + 0.025), 0x3FA66B, sides=7)
    tray.cyl(0.02, 0.1, (x - 0.1, y, z + 0.195), 0x3FA66B, sides=5)
    for dx, dy, color in ((0.08, -0.08, 0xE2483D), (0.1, 0.08, YELLOW), (-0.01, 0.12, WHITE)):
        tray.cyl(0.036, 0.12, (x + dx, y + dy, z + 0.025), color, r2=0.05, sides=7)
    return [[body, *parts[1:], tray]]


def baguette_man():
    """Il rapporte le pain. Tout le trottoir est au courant."""
    parts = person(WHITE, NAVY, None, at=(0.28, 0.3), arms=((0.12, 0.08, 0.95), "swing"), shoes=0x4A3226)
    body = parts[0]
    girth = lambda z: 0.226 + 0.054 * (z - 0.5) if z < 0.78 else 0.241 - 0.117 * (z - 0.78)
    for k in range(5):  # la marinière
        z = 0.58 + k * 0.105
        body.cyl(girth(z), 0.045, (0.28, 0.3, z), BLUE, r2=girth(z + 0.045), sides=10, scale=(1, 0.79, 1))
    beret(body, 0.28, 0.32, 1.63, RED)
    for side in (-1, 1):
        body.tube([(0.28, 0.06, 1.385), (0.28 + side * 0.11, 0.085, 1.42)], 0.018, 0x4A3226, sides=5)
    body.box(0.24, 0.035, 0.1, (0.28, 0.11, 1.17), RED, bevel=0.012)  # le foulard
    bread = Part("bread")
    baguette(bread, (-0.92, 0.1, 0.94), (0.9, 0.02, 0.99), 0.068)
    baguette(bread, (-0.88, 0.17, 1.07), (0.82, 0.1, 1.11), 0.062)
    return [[body, *parts[1:], bread]]


def terrace():
    """La terrasse a encore gagné un mètre."""
    p = Part("body")
    y = 0.62
    for x, color in ((-0.42, RED), (0.42, 0x3FA66B)):
        bistro_table(p, x, y, color)
        bistro_chair(p, x, y + 0.56, 0, color)
    p.box(1.86, 0.04, 0.44, (0, 0.04, 0.05), 0x7C2B2B)  # la jardinière du premier rang
    p.box(1.86, 0.22, 0.42, (0, 0.18, 0), WOOD, bevel=0.015)
    write(p, "BISTRO", 0, 0.15, 0.24, 0xFFE08A, y=0.012)
    rng = random.Random(3)
    for k in range(9):
        p.ball(rng.uniform(0.1, 0.14), (-0.8 + k * 0.2, 0.14, 0.5), GREEN if k % 3 else DARK_GREEN)
        p.ball(0.045, (-0.78 + k * 0.2, 0.05, 0.6), RED if k % 2 else WHITE)
    reader = person(TEAL, INK, 0xE9EDF2, at=(-0.42, y + 0.5), arms=((-0.62, y + 0.12, 1.02), (-0.2, y + 0.12, 1.02)))
    for part in reader[1:]:
        if part.name.startswith("arm"):
            p.join(part)
    p.join(reader[0].moved((0, 0, -0.18)))
    p.box(0.56, 0.02, 0.38, (-0.42, y + 0.08, 0.82), WHITE, rot=(-12, 0, 0))
    p.front(-0.42, 1.1, 0.44, 0.05, INK, y=y + 0.03)
    for k in range(3):
        p.front(-0.42, 0.9 + k * 0.06, 0.44, 0.02, 0x9AA3B2, y=y + 0.045 - k * 0.0)
    umbrella = Part("umbrella")
    pole = (0.42, y + 0.34)
    umbrella.cyl(0.026, 2.1, (*pole, 0), WHITE, sides=6)
    rim, sides = 0.56, 8
    ring = [(pole[0] + rim * math.cos(math.tau * k / sides), pole[1] + rim * math.sin(math.tau * k / sides), 1.92) for k in range(sides)]
    top = (*pole, 2.24)
    for k in range(sides):
        a, b = ring[k], ring[(k + 1) % sides]
        color = RED if k % 2 else WHITE
        umbrella.poly([a, b, top], color)
        umbrella.poly([b, a, top], shade(color, 0.75))
    umbrella.ball(0.045, (*pole, 2.26), GOLD)
    return [[p.cull(ground_faces), umbrella]]


def dog_mess():
    """La spécialité locale. On la voit de loin, exprès."""
    p, y = Part("body"), 0.3
    brown = 0x7A4A2A
    p.poly([(0.36 * math.cos(a), y + 0.3 * math.sin(a), 0.012) for a in [math.tau * k / 12 for k in range(12)]], 0x5E3A22)
    z = 0.02
    for r, t in ((0.21, 0.1), (0.155, 0.09), (0.1, 0.075), (0.055, 0.06)):
        loop = [(r + t * 0.62 * math.cos(a), t * 0.62 * math.sin(a)) for a in [math.radians(d) for d in range(-90, 271, 60)]]
        p.lathe(loop, (0, y, z + t * 0.55), [brown, brown, shade(brown, 1.25), shade(brown, 1.25), brown, brown], sides=10)
        z += t * 0.95
    p.cyl(0.05, 0.12, (0, y, z - 0.02), shade(brown, 1.15), r2=0.005, sides=7, rot=(0, 14, 0))
    for side in (-1, 1):  # deux yeux, sinon c'est triste
        p.ball(0.045, (side * 0.07, y - 0.2, 0.19), WHITE)
        p.ball(0.022, (side * 0.07, y - 0.24, 0.19), INK)
    parts = [p]
    for k in range(4):
        a = 1.7 * k
        at = (0.2 * math.cos(a), y + 0.14 * math.sin(a), 0.3)
        fly = Part(f"puff-{k + 1}", pivot=at)
        fly.ball(0.028, at, INK)
        for s in (-1, 1):
            fly.box(0.05, 0.02, 0.008, (at[0] + s * 0.035, at[1], at[2] + 0.02), 0xD6E4EE, rot=(0, s * -25, 0))
        parts.append(fly)
    return [parts]


def pigeons(helmets=False):
    """Un conseil de pigeons autour d'une demi-baguette. Sur la Lune, ils ont pensé au casque."""
    crumbs = Part("body")
    y = 0.5
    baguette(crumbs, (-0.2, y, 0.06), (0.26, y + 0.1, 0.06), 0.05)
    rng = random.Random(8)
    for _ in range(12):
        x, dy = rng.uniform(-0.8, 0.8), rng.uniform(-0.3, 0.4)
        crumbs.box(0.05, 0.04, 0.02, (x, y + dy, 0), BREAD, rot=(0, 0, rng.uniform(0, 90)))
    birds, glass = Part("birds"), Part("bubble")
    places = ((-0.72, 0.02, 60), (-0.4, 0.36, -30), (-0.32, -0.26, 20), (0.08, -0.32, -12), (0.44, 0.3, 40), (0.52, -0.16, -50), (0.8, 0.1, -80))
    for k, (x, dy, heading) in enumerate(places):
        b = Part("bird")
        grey = (0x8C97AB, 0x77839A, 0xA3ADBE)[k % 3]
        b.ball(0.12, (0, 0, 0.17), grey, scale=(0.85, 1.35, 0.9))
        b.ball(0.068, (0, -0.14, 0.33 if k % 3 else 0.2), shade(grey, 0.72))
        z = 0.33 if k % 3 else 0.2
        b.cyl(0.05, 0.13, (0, -0.1, 0.2), 0x5BA58C, r2=0.045, sides=7, rot=(18, 0, 0))
        b.cyl(0.02, 0.06, (0, -0.19, z - 0.01), ORANGE, r2=0.004, sides=5, rot=(80, 0, 0))
        for s in (-1, 1):
            b.ball(0.014, (s * 0.045, -0.18, z + 0.02), RED)
            b.box(0.03, 0.2, 0.1, (s * 0.1, 0.03, 0.13), shade(grey, 0.84), bevel=0.01)
            b.cyl(0.012, 0.09, (s * 0.04, 0, 0), ORANGE, sides=4)
        b.box(0.1, 0.13, 0.03, (0, 0.2, 0.17), shade(grey, 0.62))
        birds.join(b.moved((x, y + dy, 0), heading))
        if helmets:
            bowl = Part("bowl")
            bowl.ball(0.125, (0, -0.15, z), 0xCDEFFC, sub=2)
            glass.join(bowl.moved((x, y + dy, 0), heading))
    return [[crumbs, birds, glass] if helmets else [crumbs, birds]]


# ---------------------------------------------------------------------------- la manif


def protester():
    """Un manifestant et sa pancarte. La cause est juste."""

    def marcher(vest, coat, hair, skin, text, board, ink, bun=False):
        parts = person(coat, INK, hair, skin=skin, arms=("swing", (0.2, -0.2, 1.3)))
        body = parts[0]
        body.lathe([(0.25, 0.6), (0.232, 0.95), (0.15, 1.2)], (0, -0.005, 0), vest, sides=10, scale=(1, 0.82, 1))
        body.box(0.05, 0.02, 0.46, (0, -0.222, 0.62), 0xF4FF8A, rot=(-4, 0, 0))
        body.cyl(0.252, 0.05, (0, -0.005, 0.74), 0xF4FF8A, sides=10, scale=(1, 0.82, 1))
        body.box(0.15, 0.04, 0.05, (0, -0.215, 1.33), 0x5A2230, bevel=0.015)  # il crie
        if bun:
            body.ball(0.1, (0, 0.1, 1.78), hair)
        sign = Part("sign")
        x, y = 0.2, -0.22
        sign.cyl(0.018, 0.86, (x, y, 1.05), WOOD, sides=5)
        sign.box(0.74, 0.04, 0.5, (0.08, y - 0.02, 1.86), board, rot=(0, -4, 0))
        s = Part("text")
        write(s, text, 0, 0, 0.25, ink, y=0)
        sign.join(s.moved((0.08, y - 0.046, 1.98)))
        return [body, *parts[1:], sign]

    return [
        marcher(ORANGE, NAVY, BROWN, SKIN, "WIFI", WHITE, RED),
        marcher(0xF0D43A, 0x6A5A8C, 0x2E2220, SKIN_DARK, "5G", RED, WHITE),
        marcher(RED, 0x4A5872, 0xD98A3D, SKIN_TAN, "NON", YELLOW, INK, bun=True),
    ]


def flare():
    """Le meneur : mégaphone d'une main, fumigène de l'autre."""
    parts = person(RED, INK, 0x2E2220, arms=((-0.3, -0.14, 1.46), (0.14, -0.3, 1.36)))
    body = parts[0]
    body.lathe([(0.25, 0.6), (0.232, 0.95), (0.15, 1.2)], (0, -0.005, 0), 0xF0D43A, sides=10, scale=(1, 0.82, 1))
    beret(body, 0, 0.03, 1.66, RED)
    body.lathe([(0.03, 0), (0.05, 0.12), (0.15, 0.32), (0.13, 0.32), (0.0, 0.2)], (0.1, -0.24, 1.36), [WHITE, WHITE, RED, INK], sides=10, rot=(96, 0, 0))
    body.cyl(0.032, 0.24, (-0.31, -0.15, 1.48), RED, sides=7)
    flame = Part("flame", pivot=(-0.31, -0.15, 1.72))
    flame.ball(0.07, (-0.31, -0.15, 1.78), WARM, scale=(1, 1, 1.4))
    flame.ball(0.045, (-0.31, -0.19, 1.78), WHITE, scale=(1, 1, 1.4))
    out = [body, *parts[1:], flame]
    for k in range(5):
        at = (-0.31, -0.12, 1.86)
        puff = Part(f"puff-{k + 1}", pivot=at)
        puff.ball(0.18, at, (0xF08A7E, 0xE96C63, 0xF5A79C)[k % 3], rot=(k * 40, k * 70, 0))
        out.append(puff)
    return [out]


def protest_banner():
    """La banderole de tête, tenue à bout de bras d'un bord à l'autre du trottoir."""
    body = Part("body")
    half, y, low, high = 1.72, 0.12, 1.42, 2.12
    for side, coat, hair, skin in ((-1, TEAL, BROWN, SKIN), (1, ORANGE, 0x2E2220, SKIN_DARK)):
        x = side * 1.98
        hand = (side * 1.7, 0.02, 1.36)
        arms = ("swing", hand) if side < 0 else (hand, "swing")
        for part in person(coat, INK, hair, skin=skin, at=(x, y + 0.1), arms=arms):
            body.join(part)
        body.cyl(0.024, 1.5, (side * half, y - 0.1, 0.8), WOOD, sides=6)
    banner = Part("banner")
    n = 14
    w = 2 * half / n
    wave = lambda k: 0.05 * math.sin(k * 1.1)
    for k in range(n):
        x0, x1 = -half + k * w, -half + (k + 1) * w
        d0, d1 = wave(k), wave(k + 1)
        front = [(x0, y - 0.12 + d0, low), (x1, y - 0.12 + d1, low), (x1, y - 0.12 + d1, high), (x0, y - 0.12 + d0, high)]
        banner.poly(front, WHITE)
        banner.poly(front[::-1], shade(WHITE, 0.8))
        for z in (low, high - 0.08):
            band = [(x0, y - 0.125 + d0, z), (x1, y - 0.125 + d1, z), (x1, y - 0.125 + d1, z + 0.08), (x0, y - 0.125 + d0, z + 0.08)]
            banner.poly(band, RED)
    write(banner, "PLUS DE 5G !", 0, low + 0.16, 0.38, RED, y=y - 0.19)
    return [[body, banner]]


def pallets():
    """La barricade : deux palettes et trois cônes. On enjambe."""
    p, y = Part("body"), 0.34
    rng = random.Random(5)
    for x, tilt in ((-0.98, 3), (0.0, -2), (0.98, 4)):
        s = Part("pallet")
        for k in range(5):
            s.box(0.92, 0.13, 0.035, (0, -0.3 + k * 0.15, 0.13), shade(WOOD, rng.uniform(0.85, 1.05)))
        for dx in (-0.4, 0, 0.4):
            s.box(0.1, 0.72, 0.09, (dx, 0, 0.035), shade(WOOD, 0.75))
        for k in range(4):
            s.box(0.92, 0.13, 0.035, (0, -0.24 + k * 0.16, 0.32), shade(WOOD, rng.uniform(0.85, 1.05)))
        for dx in (-0.4, 0, 0.4):
            s.box(0.1, 0.72, 0.13, (dx, 0, 0.19), shade(WOOD, 0.7))
        p.join(s.moved((x, y, 0), tilt))
    write(p, "RESEAU", 0, 0.05, 0.24, WHITE, y=y - 0.42)
    p.box(1.5, 0.03, 0.32, (0, y - 0.385, 0.02), RED)
    cones = Part("cones")
    for x in (-1.2, -0.45, 0.52, 1.18):
        z = 0.355
        cones.box(0.2, 0.2, 0.02, (x, y, z), ORANGE)
        cones.cyl(0.075, 0.09, (x, y, z + 0.02), ORANGE, r2=0.052, sides=8)
        cones.cyl(0.053, 0.045, (x, y, z + 0.11), WHITE, r2=0.042, sides=8)
        cones.cyl(0.042, 0.06, (x, y, z + 0.155), ORANGE, r2=0.018, sides=8)
    return [[p.cull(ground_faces), cones]]


MODELS = {
    "obstacles/kick-rider": kick_rider,
    "obstacles/waiter": waiter,
    "obstacles/baguette-man": baguette_man,
    "obstacles/terrace": terrace,
    "obstacles/dog-mess": dog_mess,
    "obstacles/pigeons": pigeons,
    "obstacles/protester": protester,
    "obstacles/flare": flare,
    "obstacles/protest-banner": protest_banner,
    "obstacles/pallets": pallets,
}
