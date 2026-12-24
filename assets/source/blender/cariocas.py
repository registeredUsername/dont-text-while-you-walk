"""Les obstacles de Rio, et le carnaval de son grand final. Mêmes conventions que obstacles.py."""

import math
import random

from obstacles import face, person
from palette import *
from rio import FEATHERS, SAND, feather_fan, surfboard
from street import across, write
from tokyo import circle
from toykit import Part, ground_faces, shade

HAIR = 0x2A2027


def together(part, parts):
    for piece in parts:
        part.join(piece)
    return part


# ---------------------------------------------------------------------------- la rue


def ball(p, at, r, panels=INK, skin=WHITE):
    """Un ballon de foot, ses pentagones là où il faut."""
    x, y, z = at
    p.ball(r, at, skin, sub=2)
    golden = (1 + math.sqrt(5)) / 2
    norm = math.hypot(1, golden)
    corners = [(0, a, b * golden) for a in (-1, 1) for b in (-1, 1)]
    corners += [(a, b * golden, 0) for a in (-1, 1) for b in (-1, 1)]
    corners += [(b * golden, 0, a) for a in (-1, 1) for b in (-1, 1)]
    for c in corners:
        d = [v / norm for v in c]
        p.ball(r * 0.36, (x + d[0] * r * 0.7, y + d[1] * r * 0.7, z + d[2] * r * 0.7), panels)


def football():
    """Le ballon qui descend la rue en rebondissant. Trois plages le réclament."""

    def one(paint):
        p = Part("body")
        paint(p)
        return [p]

    def beach_ball(p):
        r, z = 0.24, 0.24
        colors = (RED, WHITE, YELLOW, WHITE, BLUE, WHITE)
        for k in range(6):  # des quartiers, d'un pôle à l'autre
            for j in range(5):
                lat = lambda i: math.pi * (i / 5 - 0.5)
                lon = lambda i: math.tau * i / 12
                at = lambda a, b: (r * math.cos(b) * math.cos(a), r * math.cos(b) * math.sin(a), z + r * math.sin(b))
                for half in range(2):
                    a0, a1 = lon(2 * k + half), lon(2 * k + half + 1)
                    quad = [at(a0, lat(j)), at(a1, lat(j)), at(a1, lat(j + 1)), at(a0, lat(j + 1))]
                    unique = [q for i, q in enumerate(quad) if all(math.dist(q, o) > 1e-5 for o in quad[:i])]
                    p.poly(unique, colors[k])

    return [
        one(lambda p: ball(p, (0, 0, 0.2), 0.2)),
        one(beach_ball),
        one(lambda p: ball(p, (0, 0, 0.2), 0.2, 0x3B78C4, YELLOW)),
    ]


def beach_vendor():
    """Le vendeur de maté glacé : deux tonneaux, un sac de beignets, et une voix qui porte."""
    parts = person(0xF58634, 0xF2C024, HAIR, skin=SKIN_DARK, shoes=0x8A5A3C, arms=("swing", (0.33, -0.2, 0.98)))
    body = parts[0]
    body.cyl(0.32, 0.03, (0, 0.02, 1.66), 0xE9D3A0, sides=12)  # le grand chapeau de paille
    body.cyl(0.19, 0.15, (0, 0.03, 1.68), 0xE9D3A0, r2=0.15, sides=10)
    body.cyl(0.195, 0.04, (0, 0.03, 1.69), RED, sides=10)
    kit = Part("kit")
    for side, color in ((-1, 0xC9D3DC), (1, 0xC9D3DC)):  # les tonneaux en inox
        x = side * 0.36
        kit.cyl(0.125, 0.46, (x, 0.05, 0.42), color, sides=11)
        for z in (0.44, 0.62, 0.82):
            kit.cyl(0.132, 0.03, (x, 0.05, z), 0x8E9BA8, sides=11)
        kit.cyl(0.07, 0.07, (x, 0.05, 0.88), RED, sides=8)
        kit.tube([(x, 0.05, 0.92), (side * 0.2, 0.04, 1.24)], 0.02, INK, sides=4)
        kit.box(0.04, 0.08, 0.05, (x, -0.1, 0.5), YELLOW)
    for k in range(6):  # les sachets de beignets, en bouquet
        at = (0.31 + 0.1 * (k % 2), -0.27 - 0.04 * (k % 2), 0.98 + 0.13 * (k // 2))
        kit.box(0.12, 0.08, 0.16, at, (0x3FA66B, 0xE2483D, 0xF2C024)[k % 3], bevel=0.02)
    return [[*parts, kit]]


def longboard():
    """Deux surfeurs, une planche de trois mètres soixante. Ils tournent sans prévenir."""
    crew = {}
    for side, shirt, hair, skin in ((-1, 0x2FA6A0, 0xE9C46A, SKIN), (1, 0xE83E8C, HAIR, SKIN_TAN)):
        x, name = side * 1.84, ("surfer_l", "surfer_r")[side > 0]
        part = Part(name)
        hands = ((x - 0.2, 0.18, 1.7), (x + 0.2, 0.18, 1.7))
        together(part, person(shirt, 0x3B78C4, hair, skin=skin, at=(x, 0.26), shoes=skin, arms=hands))
        crew[name] = part
    board = Part("board")
    outline = [(-2.15, 0.0), (-1.7, -0.2), (-0.7, -0.29), (0.8, -0.29), (1.7, -0.2), (2.15, 0.0), (1.7, 0.2), (0.8, 0.29), (-0.7, 0.29), (-1.7, 0.2)]
    board.slab([(x, 0.24 + y) for x, y in outline], 0.07, (0, 0, 1.72), 0xF2C024)
    board.box(3.9, 0.07, 0.02, (0, 0.24, 1.785), RED)
    for x in (-0.9, 0.9):
        board.poly([(x + 0.17 * a, 0.24 + 0.17 * b, 1.715) for a, b in circle(8)][::-1], RED)
    board.prism([(-0.12, 0), (0.12, 0), (0.05, -0.24)], 0.03, (1.55, 0.22, 1.72), WHITE)
    board.prism([(-0.26, 0), (0.26, 0), (0.22, -0.13), (-0.22, -0.13)], 0.02, (0, -0.07, 1.72), RED)  # la leash qui pend
    towel = Part("towel")
    for k in range(4):
        towel.box(0.2, 0.03, 0.26, (-0.3 + k * 0.2, 0.02, 1.47), (WHITE, 0x3BB3E0)[k % 2])
    return [[*crew.values(), board, towel]]


def coco_cart():
    """La charrette de noix de coco glacées, un parasol dessus et une paille dans chacune."""
    p = Part("body")
    p.box(1.62, 0.66, 0.62, (0, 0.38, 0.26), 0x3FA66B, bevel=0.03)
    p.box(1.7, 0.74, 0.08, (0, 0.38, 0.88), WHITE)
    write(p, "COCO", 0, 0.42, 0.32, YELLOW, y=0.045)
    for side in (-1, 1):
        for y in (0.16, 0.6):
            p.cyl(0.17, 0.07, (side * 0.64 - 0.035, y, 0.17), INK, sides=10, rot=(0, 90, 0))
    nuts = Part("nuts")
    for i in range(5):
        for j in range(2):
            x, y = -0.56 + i * 0.24, 0.22 + j * 0.26
            nuts.ball(0.125, (x, y, 1.08), (0x7FB347, 0x93C25A)[(i + j) % 2], scale=(1, 1, 1.1))
            if j == 0:
                nuts.cyl(0.05, 0.02, (x, y, 1.21), WHITE, sides=7)
                nuts.tube([(x, y, 1.2), (x + 0.05, y - 0.03, 1.4)], 0.013, (RED, 0xE83E8C, 0x3B78C4, YELLOW, RED)[i], sides=4)
    shade_top = Part("parasol")
    shade_top.cyl(0.025, 1.5, (0.66, 0.5, 0.9), WHITE, sides=5)
    rim = [(0.18 + 0.78 * a, 0.42 + 0.6 * b, 2.02) for a, b in circle(8, 1, 0.39)]
    for k in range(8):
        a, b, top = rim[k], rim[(k + 1) % 8], (0.18, 0.42, 2.42)
        shade_top.poly([a, b, top], (YELLOW, 0x3FA66B)[k % 2])
        shade_top.poly([b, a, top], shade((YELLOW, 0x3FA66B)[k % 2], 0.75))
    seller = together(Part("seller"), person(YELLOW, 0x3B78C4, HAIR, skin=SKIN_TAN, at=(0.1, 0.94), arms=((-0.2, 0.66, 1.02), (0.4, 0.66, 1.02))))
    return [[p.cull(ground_faces), nuts, seller, shade_top]]


def skater():
    """Le skateur de l'avenue. Il freinera au prochain quartier."""

    def rider(shirt, cap, skin):
        lift = 0.13
        parts = person(shirt, 0x5C6A7E, HAIR, skin=skin, shoes=WHITE, arms=((-0.4, 0.0, 1.0), (0.4, -0.14, 0.94)))
        body = parts[0]
        body.ball(0.246, (0, 0.03, 1.55), cap, scale=(1.02, 1, 0.82), sub=2)
        body.box(0.3, 0.2, 0.035, (0, 0.27, 1.55), cap, bevel=0.01, rot=(-6, 0, 0))  # la casquette à l'envers
        for part in parts[1:]:
            body.join(part)
        body.moved((0, 0.02, lift), -14)
        board = Part("board")
        board.box(0.24, 0.86, 0.03, (0, 0, 0.11), 0xE2483D, bevel=0.01)
        for side, tilt in ((-1, 24), (1, -24)):
            board.box(0.24, 0.16, 0.03, (0, side * 0.47, 0.135), 0xE2483D, rot=(tilt, 0, 0))
            for x in (-0.09, 0.09):
                board.cyl(0.045, 0.05, (x - 0.025, side * 0.3, 0.045), YELLOW, sides=8, rot=(0, 90, 0))
        return [body, board]

    return [rider(0x7B4FB0, 0xF2C024, SKIN_TAN), rider(0x3FA66B, 0xE2483D, SKIN_DARK)]


def sandcastle():
    """Un château de sable, à trente mètres du sable. Son architecte est très fier."""
    p, flags, y = Part("body"), Part("flags"), 0.42
    p.cyl(0.95, 0.09, (0, y, 0), shade(SAND, 0.92), r2=0.82, sides=14, scale=(1, 0.46, 1))
    p.box(1.0, 0.44, 0.22, (0, y, 0.06), SAND)
    for k in range(6):
        p.box(0.1, 0.46, 0.05, (-0.42 + k * 0.168, y, 0.28), SAND)
    for x, dy in ((-0.52, -0.2), (0.52, -0.2), (-0.52, 0.2), (0.52, 0.2)):
        p.cyl(0.15, 0.3, (x, y + dy, 0.05), shade(SAND, 1.02), r2=0.125, sides=9)
        p.cyl(0.14, 0.1, (x, y + dy, 0.35), SAND, r2=0.02, sides=9)
    p.cyl(0.19, 0.36, (0, y, 0.1), SAND, r2=0.16, sides=9)
    p.front(0, 0.06, 0.2, 0.17, 0x8A6A3C, y=y - 0.225)
    for x, color in ((-0.52, RED), (0.52, 0x3B78C4)):
        flags.box(0.012, 0.012, 0.13, (x, y - 0.2, 0.43), WOOD)
        flags.prism([(0, 0), (0.13, 0.035), (0, 0.07)], 0.01, (x, y - 0.2, 0.48), color)
    flags.cyl(0.11, 0.17, (0.82, y - 0.14, 0), 0xE83E8C, r2=0.14, sides=9)  # le seau et la pelle
    flags.box(0.09, 0.03, 0.14, (-0.84, y - 0.2, 0.0), 0x3FA66B, rot=(-20, 0, 0))
    flags.tube([(-0.84, y - 0.17, 0.12), (-0.84, y - 0.06, 0.36)], 0.016, 0x3FA66B, sides=5)
    return [[p.cull(ground_faces), flags]]


def caramel_dog():
    """Le chien caramel. Il dort là depuis mardi, et c'est toi qui déranges."""
    p, fur, dark, y = Part("body"), 0xD9984F, 0xB5743A, 0.34
    p.ball(0.23, (0.02, y, 0.18), fur, scale=(1.45, 0.92, 0.72), sub=2)
    p.ball(0.155, (-0.32, y - 0.06, 0.17), fur, scale=(1.05, 1, 0.92), sub=2)
    p.box(0.13, 0.12, 0.09, (-0.42, y - 0.13, 0.08), shade(fur, 1.12), bevel=0.02)
    p.ball(0.032, (-0.47, y - 0.18, 0.15), INK)
    for dx, dy in ((-0.27, 0.06), (-0.29, -0.17)):
        p.ball(0.075, (dx, y + dy, 0.25), dark, scale=(0.8, 0.5, 1.2), rot=(0, 30, 0))
    p.box(0.07, 0.02, 0.014, (-0.36, y - 0.2, 0.2), INK)  # l'œil bien fermé
    for dx, dy in ((-0.2, -0.24), (-0.08, -0.27), (0.24, -0.22), (0.36, -0.15)):
        p.tube([(dx, y + dy + 0.14, 0.08), (dx - 0.1, y + dy, 0.045)], 0.045, fur, sides=6)
        p.ball(0.05, (dx - 0.11, y + dy - 0.01, 0.045), WHITE)
    p.tube([(0.3, y + 0.06, 0.16), (0.42, y + 0.0, 0.08), (0.42, y - 0.14, 0.05)], 0.032, dark, sides=6)
    dreams = []
    for k, (dx, dz) in enumerate(((-0.32, 0.42), (-0.26, 0.5), (-0.2, 0.56))):  # il rêve
        pivot = (dx, y - 0.14, dz)
        z = Part(f"puff-{k + 1}", pivot=pivot)
        write(z, "Z", dx, dz - 0.05, 0.11, WHITE, y=y - 0.14)
        dreams.append(z)
    return [[p, *dreams[:1]]]


def jogger():
    """Dix kilomètres avant le petit déjeuner. Il ne s'arrête pas, il est en pleine série."""

    def runner(shirt, shorts, skin, hair, band):
        parts = person(shirt, skin, hair, skin=skin, shoes=0xE2483D)
        body = parts[0]
        body.lathe([(0.24, 0.46), (0.245, 0.7)], (0, 0, 0), shorts, sides=10, scale=(1, 0.8, 1))
        body.cyl(0.236, 0.06, (0, 0.0, 1.55), band, sides=12)
        for side in (-1, 1):
            body.cyl(0.05, 0.05, (side * 0.205, 0, 1.46), WHITE, sides=8, rot=(0, side * 90, 0))
        body.box(0.05, 0.12, 0.17, (-0.275, -0.01, 0.98), INK, bevel=0.01)
        return parts

    return [
        runner(0x3BB3E0, INK, SKIN_TAN, HAIR, WHITE),
        runner(0xF2C024, 0x7B4FB0, SKIN_DARK, HAIR, 0xE83E8C),
    ]


# ---------------------------------------------------------------------------- le carnaval


def sequins(body, colors, seed, y=0.0):
    rng = random.Random(seed)
    for k in range(14):
        a, z = math.radians(rng.uniform(-165, -15)), rng.uniform(0.6, 1.14)
        r = 0.235 - 0.09 * max(0, z - 0.9)
        body.ball(0.032, (r * math.cos(a), y + r * 0.76 * math.sin(a), z), colors[k % len(colors)])


def samba_dancer():
    """Des plumes dans le dos, des plumes sur la tête. Elle défile, toi tu passes."""

    def queen(main, second, skin, plumes):
        parts = person(main, second, HAIR, skin=skin, shoes=GOLD, arms=((-0.4, -0.12, 1.36), (0.4, -0.12, 1.36)), skirt=True)
        body = parts[0]
        sequins(body, (GOLD, WHITE, second), 4)
        body.cyl(0.245, 0.09, (0, 0, 1.6), GOLD, sides=12)
        body.ball(0.05, (0, -0.24, 1.66), 0xE2483D)
        for side in (-1, 1):
            body.ball(0.06, (side * 0.38, -0.11, 1.34), GOLD)
        head = Part("plumes")
        feather_fan(head, 0, 0.05, 1.66, 0.5, 7, plumes, 130)
        feather_fan(head, 0, 0.24, 1.0, 0.47, 9, plumes, 200, k0=2)
        for vert in head.bm.verts:  # rien ne dépasse du couloir
            vert.co.x = max(-0.49, min(0.49, vert.co.x))
        return [*parts, head]

    def dandy(skin):  # le dandy : costume blanc, chapeau de paille, et toujours une pirouette d'avance
        parts = person(WHITE, WHITE, HAIR, skin=skin, shoes=WHITE, arms=((-0.38, -0.2, 0.98), (0.26, -0.18, 1.52)))
        body = parts[0]
        body.prism([(-0.09, 0.26), (0.09, 0.26), (0, 0)], 0.03, (0, -0.19, 0.97), RED, rot=(-8, 0, 0))
        for z in (0.68, 0.8):
            body.ball(0.02, (0, -0.21, z), RED)
        body.cyl(0.31, 0.03, (0, 0, 1.63), 0xF1E3B8, sides=14)
        body.cyl(0.21, 0.12, (0, 0, 1.65), 0xF1E3B8, r2=0.2, sides=12)
        body.cyl(0.216, 0.05, (0, 0, 1.66), RED, sides=12)
        plumes = Part("plumes")
        for k in range(5):
            plumes.ball(0.03, (0.3 - 0.13 * k, -0.24, 1.7 + 0.16 * math.sin(k)), GOLD)
        return [*parts, plumes]

    return [
        queen(0x3FA66B, 0xF2C024, SKIN_DARK, (0x3FA66B, 0xF2C024, 0x5FC48A)),
        queen(0xE83E8C, 0x7B4FB0, SKIN_TAN, (0xE83E8C, 0xF39BB0, 0x7B4FB0)),
        dandy(SKIN_DARK),
        queen(0x3BB3E0, 0xF58634, SKIN_DARK, (0x3BB3E0, WHITE, 0xF58634)),
    ]


def surdo_player():
    """Le gros tambour : c'est lui qui marche, les autres suivent."""
    y = 0.42
    parts = person(0x7B4FB0, WHITE, HAIR, skin=SKIN_DARK, at=(0, y), shoes=WHITE)
    body = parts[0]
    body.cyl(0.24, 0.12, (0, y, 1.6), 0xF2C024, r2=0.22, sides=12)
    body.cyl(0.25, 0.03, (0, y, 1.6), WHITE, sides=12)
    feather_fan(body, 0, y - 0.05, 1.68, 0.34, 5, (0xE83E8C, 0xF2C024, 0x3BB3E0), 90)
    for side in (-1, 1):
        body.tube([(side * 0.17, y - 0.05, 1.2), (side * 0.24, 0.12, 0.98)], 0.024, GOLD, sides=5)
    drum = Part("drum")
    drum.cyl(0.36, 0.44, (0, 0.1, 0.52), 0xE2483D, sides=16)
    for z in (0.52, 0.92):
        drum.cyl(0.375, 0.05, (0, 0.1, z), 0xC9D3DC, sides=16)
    drum.cyl(0.35, 0.02, (0, 0.1, 0.96), CREAM, sides=16)
    for a, b in circle(8, 0.372):
        drum.cyl(0.014, 0.42, (a, 0.1 + b, 0.54), 0xC9D3DC, sides=4)
    for k in range(5):  # une étoile
        a0, a1 = math.tau * (k / 5) + 0.31, math.tau * ((k + 0.5) / 5) + 0.31
        a2 = math.tau * ((k - 0.5) / 5) + 0.31
        pts = [(0, 0), (0.05 * math.cos(a2), 0.05 * math.sin(a2)), (0.13 * math.cos(a0), 0.13 * math.sin(a0)), (0.05 * math.cos(a1), 0.05 * math.sin(a1))]
        drum.poly([(u, -0.27, 0.74 + v) for u, v in pts], 0xF2C024)
    arms = []
    for side, name in ((-1, "l"), (1, "r")):
        shoulder, hand = (side * 0.215, y, 1.15), (side * 0.32, 0.14, 1.22)
        arm = Part(f"arm_{name}", pivot=shoulder)
        arm.tube([shoulder, (side * 0.38, y - 0.08, 1.06), hand], 0.055, 0x7B4FB0, sides=7)
        arm.ball(0.068, hand, SKIN_DARK)
        arm.ball(0.072, shoulder, 0x7B4FB0)
        arm.tube([hand, (side * 0.14, -0.02, 1.1)], 0.018, WOOD, sides=5)
        arm.ball(0.06, (side * 0.13, -0.03, 1.09), WHITE)
        arms.append(arm)
    legs = [part for part in parts[1:] if part.name.startswith("leg")]
    return [[body, *legs, *arms, drum]]


def parade_float():
    """Le char : un toucan de deux mètres, qui salue. Il ne fait pas marche arrière."""
    p, bird = Part("body"), Part("bird")
    p.box(1.8, 1.5, 0.5, (0, 0.8, 0.1), 0x7B4FB0, bevel=0.06)
    p.box(1.86, 1.56, 0.1, (0, 0.8, 0.6), GOLD)
    p.box(1.4, 1.2, 0.22, (0, 0.86, 0.7), 0xE83E8C, bevel=0.05)
    for k in range(9):
        p.ball(0.075, (-0.8 + k * 0.2, 0.02, 0.36), FEATHERS[k % 6], scale=(1, 0.5, 1))
        p.ball(0.045, (-0.84 + k * 0.21, -0.0, 0.65), WARM)
    for side in (-1, 1):
        for k in range(4):
            p.ball(0.075, (side * 0.92, 0.3 + k * 0.34, 0.36), FEATHERS[(k + 2) % 6], scale=(0.5, 1, 1))
    toucan = Part("toucan")  # de trois quarts, pour qu'on voie son bec
    toucan.ball(0.4, (0, 0, 0.5), INK, scale=(0.9, 1.05, 1.3), sub=2)
    toucan.ball(0.3, (0, -0.2, 0.82), 0xFFF3C9, scale=(0.9, 0.8, 1.1), sub=2)
    toucan.ball(0.3, (0, -0.1, 1.16), INK, sub=2)
    upper = [(-0.2, 0.2), (-0.5, 0.26), (-0.86, 0.16), (-1.04, -0.08), (-0.98, -0.14), (-0.76, -0.02), (-0.2, -0.02)]
    across(toucan, upper, 0.2, (0, 0, 1.14), 0xF58634, side=0xF2C024)
    across(toucan, [(-0.2, -0.04), (-0.74, -0.04), (-0.9, -0.12), (-0.6, -0.18), (-0.2, -0.16)], 0.16, (0, 0, 1.14), 0xE2483D)
    across(toucan, [(-0.84, 0.18), (-1.05, -0.08), (-0.98, -0.15), (-0.8, 0.0)], 0.215, (0, 0, 1.14), INK)
    for side in (-1, 1):
        toucan.ball(0.1, (side * 0.23, -0.26, 1.24), 0x3BB3E0, scale=(0.5, 1, 1))
        toucan.ball(0.055, (side * 0.27, -0.28, 1.25), INK)
        toucan.ball(0.3, (side * 0.36, 0.08, 0.52), 0x23262F, scale=(0.34, 0.9, 1.25), rot=(0, side * -18, 0))
    toucan.box(0.26, 0.5, 0.06, (0, 0.5, 0.18), 0xE2483D, rot=(-30, 0, 0))
    bird.join(toucan.moved((0.18, 0.86, 0.92), -52))
    feather_fan(bird, 0, 1.3, 1.25, 1.0, 9, FEATHERS, 160)
    for vert in bird.bm.verts:
        vert.co.x = max(-0.97, min(0.97, vert.co.x))
    return [[p.cull(ground_faces), bird]]


def carnival_banner():
    """La bannière de l'école, portée par deux sergents qui regardent la reine."""
    crew = {}
    for side in (-1, 1):
        x, name = side * 1.86, ("bearer_l", "bearer_r")[side > 0]
        part = Part(name)
        together(part, person((0x3FA66B, 0x3FA66B)[side > 0], WHITE, HAIR, skin=(SKIN_TAN, SKIN_DARK)[side > 0], at=(x, 0.24), shoes=GOLD, arms=((x - 0.16, 0.0, 1.3), (x + 0.16, 0.0, 1.5))))
        part.cyl(0.3, 0.03, (x, 0.24, 1.63), 0xF1E3B8, sides=12)
        part.cyl(0.2, 0.12, (x, 0.24, 1.65), 0xF1E3B8, sides=10)
        part.cyl(0.03, 2.5, (x, -0.02, 0.16), GOLD, sides=6)
        part.ball(0.08, (x, -0.02, 2.7), GOLD)
        crew[name] = part
    cloth = Part("banner")
    low, high, n = 1.44, 2.42, 12
    dip = lambda t: 0.06 * math.sin(math.pi * t * 3)
    for k in range(n):
        x0, x1 = -1.8 + 3.6 * k / n, -1.8 + 3.6 * (k + 1) / n
        quad = [(x0, -0.02 + dip(k / n), low), (x1, -0.02 + dip((k + 1) / n), low), (x1, -0.02, high), (x0, -0.02, high)]
        cloth.poly(quad, (0x3FA66B, 0x37965F)[k % 2])
        cloth.poly(quad[::-1], 0x2A7A4C)
        cloth.poly([(x0, dip(k / n) - 0.035, low), (x1, dip((k + 1) / n) - 0.035, low), (x1, dip((k + 1) / n) - 0.03, low + 0.1), (x0, dip(k / n) - 0.03, low + 0.1)], GOLD)
    write(cloth, "ALEGRIA", 0, 1.74, 0.42, 0xFFF3C9, y=-0.1)
    for side in (-1, 1):
        cloth.poly([(side * 1.5 + 0.14 * a, -0.1, 1.95 + 0.14 * b) for a, b in circle(5, 1, math.pi / 2)], 0xF2C024)
    return [[*crew.values(), cloth]]


def confetti_heap():
    """Ce qu'il reste du char précédent : trente kilos de confettis et un serpentin."""
    rng = random.Random(12)
    p, bits = Part("body"), Part("bits")
    paper = 0xF6EFE2
    profile = [(1.42, 0.0), (1.24, 0.17), (0.84, 0.36), (0.36, 0.47), (0.0, 0.5)]
    p.lathe(profile, (0, 0.42, 0), [0xF39BB0, 0xFFE08A, 0x9ADFD4, 0xF6EFE2], sides=18, scale=(1, 0.32, 1))

    def height(r):
        for (r0, z0), (r1, z1) in zip(profile, profile[1:]):
            if r * 1.42 >= r1:
                return z0 + (z1 - z0) * (r0 - r * 1.42) / (r0 - r1)

    for _ in range(230):  # chacun posé sur la pente, tourné n'importe comment
        a, r = rng.uniform(0, math.tau), math.sqrt(rng.uniform(0, 1)) * 0.97
        x, y, z = 1.42 * r * math.cos(a), 0.42 + 0.455 * r * math.sin(a), height(r) + 0.02
        spin, size = rng.uniform(0, math.tau), rng.uniform(0.04, 0.066)
        tilt = -0.75 * r * math.sin(a)
        corners = []
        for k in range(4):
            u, v = size * math.cos(spin + k * math.pi / 2), size * math.sin(spin + k * math.pi / 2)
            corners.append((x + u, y + v, z + tilt * v * 1.3 - 0.45 * r * math.cos(a) * u + 0.012))
        bits.poly(corners, rng.choice(FEATHERS))
    for x0, color in ((-0.9, 0xE83E8C), (0.35, 0x3BB3E0)):  # les serpentins
        loop = [(x0 + 0.09 * k, 0.1 + 0.05 * math.sin(k * 1.9), 0.2 + 0.1 * math.cos(k * 1.9)) for k in range(9)]
        bits.tube(loop, 0.022, color, sides=4)
    return [[p.cull(ground_faces), bits]]


MODELS = {
    "obstacles/football": football,
    "obstacles/beach-vendor": beach_vendor,
    "obstacles/longboard": longboard,
    "obstacles/coco-cart": coco_cart,
    "obstacles/skater": skater,
    "obstacles/sandcastle": sandcastle,
    "obstacles/caramel-dog": caramel_dog,
    "obstacles/jogger": jogger,
    "obstacles/samba-dancer": samba_dancer,
    "obstacles/surdo-player": surdo_player,
    "obstacles/parade-float": parade_float,
    "obstacles/carnival-banner": carnival_banner,
    "obstacles/confetti-heap": confetti_heap,
}
