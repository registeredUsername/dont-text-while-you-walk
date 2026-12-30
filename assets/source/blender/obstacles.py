"""Les obstacles et bonus des deux villes. Un modèle par clé `assetKey` (voir assetManifest.ts).

Conventions : l'avant du modèle est vers y = 0, le modèle s'étend vers l'arrière (y > 0). Le jeu
place cet avant exactement là où la simulation calcule la collision. Les nœuds `leg_*` et `arm_*`
sont animés par le jeu, le nœud `glass` est translucide. Une pièce nommée à part (`walker`, `dog`,
`boat`...) peut s'envoler toute seule en cas de choc, voir src/render/street3d/falls.ts.
"""

import math

from palette import *
from street import write
from toykit import Part, ground_faces, shade


def face(body, x, y, z, r, skin, look=0):
    """Une tête : deux yeux, des joues, un petit nez."""
    body.ball(r, (x, y, z), skin, scale=(1, 0.95, 1.02), sub=2)
    front = y - r * 0.93
    for side in (-1, 1):
        body.box(r * 0.2, 0.03, r * 0.3, (x + side * r * 0.38 + look, front, z - r * 0.02), INK)
        body.box(
            r * 0.28, 0.02, r * 0.16, (x + side * r * 0.62, front + r * 0.17, z - r * 0.36), PINK
        )
    body.box(r * 0.2, 0.05, r * 0.16, (x + look, front - 0.01, z - r * 0.26), shade(skin, 0.88))


def person(
    coat,
    trousers,
    hair,
    skin=SKIN,
    at=(0, 0),
    shoes=INK,
    arms=("swing", "swing"),
    skirt=False,
    prefix="",
):
    """Un bonhomme jouet de 1,75 m : corps en cloche, grosse tête, membres sur pivots."""
    x, y = at
    body = Part(prefix + "body")
    body.lathe(
        [(0.0, 0.52), (0.27 if skirt else 0.22, 0.5), (0.235, 0.78), (0.2, 1.08), (0.1, 1.27)],
        (x, y, 0),
        [shade(coat, 0.8), coat, coat, coat],
        sides=10,
        scale=(1, 0.78, 1),
    )
    body.cyl(0.085, 0.08, (x, y, 1.22), skin)
    face(body, x, y - 0.01, 1.47, 0.225, skin)
    if hair is not None:
        body.ball(0.24, (x, y + 0.06, 1.53), hair, scale=(1.02, 1, 0.92), sub=2)
    parts = [body]
    for side, name in ((-1, "l"), (1, "r")):
        leg = Part(f"{prefix}leg_{name}", pivot=(x + side * 0.105, y, 0.6))
        leg.cyl(0.085, 0.52, (x + side * 0.105, y, 0.08), trousers, r2=0.1)
        leg.box(0.17, 0.29, 0.12, (x + side * 0.105, y - 0.05, 0), shoes, bevel=0.03)
        parts.append(leg)
    for side, name, pose in ((-1, "l", arms[0]), (1, "r", arms[1])):
        shoulder = (x + side * 0.215, y, 1.15)
        if pose == "swing":
            arm = Part(f"{prefix}arm_{name}", pivot=shoulder)
            hand = (x + side * 0.29, y - 0.03, 0.72)
        else:  # bras immobile : `pose` est la position de la main
            arm, hand = body, pose
        arm.tube([shoulder, hand], 0.062, coat, sides=7)
        reach = [h + (h - s) * 0.09 for h, s in zip(hand, shoulder)]
        arm.ball(0.074, reach, skin)
        arm.ball(0.075, shoulder, coat)
        if arm is not body:
            parts.append(arm)
    return parts


def pedestrian():
    # Absorbé par son téléphone, comme le joueur.
    phone = person(NAVY, 0x6C7A94, BROWN, arms=((-0.09, -0.3, 1.13), "swing"))
    phone[0].box(0.15, 0.03, 0.24, (-0.03, -0.34, 1.08), INK, bevel=0.01, rot=(-20, 0, 0))
    phone[0].box(0.12, 0.01, 0.2, (-0.03, -0.322, 1.1), SKY, rot=(-20, 0, 0))
    phone[0].cyl(0.155, 0.1, (0, 0, 1.2), ORANGE, sides=9, bevel=0.02)
    phone[0].box(0.1, 0.05, 0.34, (0.1, -0.2, 0.9), ORANGE, bevel=0.015)

    lady = person(RED, INK, 0x3A2A28, skin=SKIN_TAN, skirt=True, shoes=0x7C2230)
    lady[0].ball(0.13, (0, 0.2, 1.7), 0x3A2A28, sub=2)
    for z in (0.72, 0.9, 1.08):
        lady[0].box(0.045, 0.03, 0.045, (0, -0.19, z), CREAM)
    lady[0].box(0.26, 0.13, 0.22, (0.35, 0.02, 0.48), YELLOW, bevel=0.03)
    lady[0].tube([(0.25, 0.02, 0.69), (0.32, 0.0, 0.76), (0.45, 0.02, 0.69)], 0.014, BROWN, sides=4)

    teen = person(YELLOW, BLUE, None, skin=SKIN_DARK, shoes=WHITE)
    teen[0].ball(0.236, (0, 0.03, 1.53), TEAL, scale=(1.02, 1, 0.95), sub=2)
    teen[0].box(0.3, 0.22, 0.04, (0, -0.24, 1.58), shade(TEAL, 0.8), bevel=0.012, rot=(8, 0, 0))
    teen[0].box(0.36, 0.2, 0.46, (0, 0.24, 0.74), PURPLE, bevel=0.05)
    for side in (-1, 1):
        teen[0].box(0.06, 0.03, 0.42, (side * 0.12, -0.175, 0.76), PURPLE, rot=(-6, 0, 0))
        teen[0].cyl(0.075, 0.06, (side * 0.2, 0, 1.47), WHITE, rot=(0, side * 90, 0))
    return [phone, lady, teen]


def granny():
    coat, shawl, hair = 0xA868B8, 0xE36F8E, 0xE9EDF2
    body = Part("body")
    body.lathe(
        [(0.0, 0.1), (0.29, 0.1), (0.27, 0.45), (0.21, 0.82), (0.12, 1.02)],
        (0, 0.42, 0),
        [shade(coat, 0.75), coat, coat, coat],
        rot=(9, 0, 0),
    )
    body.lathe(
        [(0.255, 0.72), (0.215, 0.92), (0.1, 1.05)], (0, 0.42, 0), shawl, rot=(9, 0, 0), sides=10
    )
    face(body, 0, 0.22, 1.24, 0.205, SKIN)
    body.ball(0.215, (0, 0.28, 1.3), hair, scale=(1.05, 1, 0.92), sub=2)
    body.ball(0.105, (0, 0.38, 1.49), hair, sub=2)
    for side in (-1, 1):  # lunettes
        body.cyl(0.062, 0.02, (side * 0.08, 0.02, 1.235), GOLD, rot=(90, 0, 0), sides=8)
        body.cyl(0.045, 0.03, (side * 0.08, 0.018, 1.235), WHITE, rot=(90, 0, 0), sides=8)
        body.box(0.03, 0.02, 0.045, (side * 0.08, -0.018, 1.212), INK)
        body.tube([(side * 0.2, 0.36, 0.95), (side * 0.27, 0.16, 0.8)], 0.06, coat, sides=7)
        body.ball(0.065, (side * 0.27, 0.14, 0.79), SKIN)
    # Le déambulateur, avec ses balles de tennis et son panier.
    walker = Part("walker")
    for side in (-1, 1):
        x = side * 0.29
        legs = [(x, 0.03, 0.05), (x, 0.08, 0.8), (x, 0.36, 0.8), (x, 0.42, 0.05)]
        walker.tube(legs, 0.024, STEEL, sides=6)
        walker.tube([(x, 0.05, 0.36), (x, 0.39, 0.36)], 0.018, STEEL, sides=5)
        for y in (0.03, 0.42):
            walker.ball(0.055, (x, y, 0.055), 0xD8F04A)
    for z in (0.4, 0.62):
        walker.tube([(-0.29, 0.06, z), (0.29, 0.06, z)], 0.02, STEEL, sides=6)
    walker.box(0.42, 0.16, 0.2, (0, 0.06, 0.4), RED, bevel=0.025, top=(1.1, 1.1))
    walker.box(0.07, 0.07, 0.36, (0.1, 0.07, 0.5), 0xE8B25A, bevel=0.025, rot=(0, 18, 0))
    parts = [body, walker]
    for side, name in ((-1, "l"), (1, "r")):
        foot = Part(f"leg_{name}", pivot=(side * 0.12, 0.42, 0.3))
        foot.box(0.16, 0.28, 0.11, (side * 0.12, 0.36, 0), 0x6B4A7E, bevel=0.03)
        parts.append(foot)
    return [parts]


def jackhammer():
    """Un ouvrier et son marteau-piqueur. À Genève, il y en a un par rue, et la rue change."""
    y, x = 0.42, 0.06
    grip = 1.02
    parts = person(BLUE, NAVY, None, skin=SKIN_TAN, at=(x, y), shoes=0x6B4A2E, arms=((x - 0.17, 0.12, grip), (x + 0.17, 0.12, grip)))
    body = parts[0]
    body.lathe([(0.248, 0.66), (0.225, 1.0), (0.15, 1.2)], (x, y, 0), ORANGE, sides=10, scale=(1, 0.8, 1))
    body.lathe([(0.252, 0.8), (0.246, 0.87)], (x, y, 0), 0xF4FF8A, sides=10, scale=(1, 0.8, 1))
    body.ball(0.25, (x, y + 0.02, 1.56), YELLOW, scale=(1, 1.02, 0.86), sub=2)
    body.cyl(0.285, 0.035, (x, y - 0.03, 1.545), YELLOW, sides=12)
    for side in (-1, 1):  # le casque antibruit
        body.cyl(0.085, 0.07, (x + side * 0.2 - 0.035, y, 1.47), RED, rot=(0, 90, 0), sides=9)
    for part in parts[1:]:  # il ne va nulle part : ses jambes ne marchent pas
        body.join(part)
    drill = Part("drill", pivot=(x, 0.12, 0.3))  # il vibre, voir ObstacleActors.ts
    drill.box(0.44, 0.075, 0.07, (x, 0.12, grip - 0.035), INK, bevel=0.015)
    drill.box(0.17, 0.15, 0.4, (x, 0.12, 0.6), YELLOW, bevel=0.025, top=(0.9, 0.9))
    drill.box(0.175, 0.155, 0.06, (x, 0.12, 0.76), INK)
    drill.cyl(0.062, 0.18, (x, 0.12, 0.44), STEEL, sides=8)
    drill.cyl(0.012, 0.42, (x, 0.12, 0.03), STEEL, r2=0.034, sides=6)
    drill.tube([(x + 0.09, 0.16, 0.66), (0.36, 0.3, 0.42), (0.36, 0.62, 0.05), (0.2, 0.95, 0.03)], 0.022, RED, sides=5)
    rubble = Part("rubble")
    rubble.cyl(0.3, 0.02, (x, 0.13, 0.0), 0x5A5148, sides=9, scale=(1.15, 0.8, 1))
    for k in range(11):
        a = 2.4 * k
        rr = 0.2 + 0.018 * k
        spot = (x + rr * 1.1 * math.cos(a), 0.14 + rr * 0.72 * math.sin(a), 0.03)
        rubble.ball(0.045 + 0.012 * (k % 3), spot, (0x9A8F80, 0xC9BDA9, 0x7D7366)[k % 3], scale=(1.2, 1, 0.7), rot=(0, 0, 40 * k))
    cone = Part("cone")
    cone.box(0.25, 0.25, 0.035, (-0.34, 0.2, 0), ORANGE, bevel=0.01)
    cone.lathe([(0.1, 0.03), (0.075, 0.16), (0.058, 0.25), (0.024, 0.42), (0, 0.43)], (-0.34, 0.2, 0), [ORANGE, WHITE, ORANGE, ORANGE], sides=9)
    dust = []
    for k in range(3):
        at = (x - 0.16 + 0.16 * k, 0.04 + 0.05 * (k % 2), 0.12)
        cloud = Part(f"puff-{k + 1}", pivot=at)
        cloud.ball(0.07, at, (0xE4DACB, 0xD2C7B6, 0xEFE7DB)[k])
        dust.append(cloud)
    return [[body, drill, rubble.cull(ground_faces), cone.cull(ground_faces), *dust]]


def fondue_pot(p, z):
    """Un caquelon à la craie, et ses fourchettes."""
    p.prism([(-0.13, 0.12), (0.13, 0.12), (0.1, 0.0), (-0.1, 0.0)], 0.012, (0, -0.032, z), RED)
    p.box(0.28, 0.014, 0.025, (0, -0.033, z + 0.115), YELLOW)
    p.box(0.12, 0.012, 0.026, (0.18, -0.032, z + 0.07), RED)
    for x, lean in ((-0.05, -24), (0.04, 20)):
        p.box(0.012, 0.012, 0.15, (x, -0.034, z + 0.13), WHITE, rot=(0, lean, 0))
    p.prism([(-0.05, 0.0), (0.0, 0.07), (0.05, 0.0)], 0.012, (0, -0.032, z - 0.075), ORANGE)


def lake_fish(p, z):
    """Une perche à la craie."""
    p.prism([(-0.17, 0.05), (-0.07, 0.11), (0.06, 0.1), (0.12, 0.06), (0.2, 0.12), (0.2, -0.01), (0.12, 0.045), (0.05, 0.0), (-0.07, 0.0)], 0.012, (0, -0.032, z - 0.01), 0x9FD0E8)
    for x in (-0.05, 0.0, 0.05):
        p.box(0.014, 0.014, 0.075, (x, -0.034, z + 0.012), 0x2F6E8F)
    p.box(0.02, 0.014, 0.02, (-0.115, -0.034, z + 0.05), INK)
    p.box(0.3, 0.012, 0.02, (0, -0.032, z - 0.06), WHITE)


def sausage(p, z):
    """Une longeole à la craie, celle de Genève. Trois heures de cuisson."""
    curve = [(-0.17, 0.08), (-0.1, 0.015), (0.0, -0.005), (0.1, 0.015), (0.17, 0.08)]
    p.tube([(x, -0.025, z + up) for x, up in curve], 0.036, 0xC76A4A, sides=6)
    for x in (-0.06, 0.02, 0.1):
        p.box(0.012, 0.02, 0.05, (x, -0.058, z - 0.015), 0x8F3F2A, rot=(0, 24, 0))
    p.box(0.3, 0.012, 0.02, (0, -0.032, z - 0.06), WHITE)


def menu_board():
    """Le panneau d'un resto, posé en plein milieu. Les prix sont en francs, et ils sont vrais."""
    out = []
    for dish, price, draw, frame in (("FONDUE", "32.-", fondue_pot, WOOD), ("PERCHES", "39.-", lake_fish, 0x3E7FA8), ("LONGEOLE", "28.-", sausage, 0x3D8B5E)):
        board = Part("board")
        for lean, back in ((-11, 0.0), (11, 0.5)):  # deux battants, en V à l'envers
            leaf = Part("leaf")
            leaf.box(0.68, 0.05, 1.12, (0, 0, 0.06), frame, bevel=0.015)
            leaf.box(0.56, 0.056, 0.94, (0, 0, 0.17), 0x2C3A38)
            for side in (-1, 1):
                leaf.box(0.07, 0.05, 0.12, (side * 0.27, 0, 0), frame)
            if back == 0:
                width = {"FONDUE": 0.085, "PERCHES": 0.075, "LONGEOLE": 0.066}[dish]
                write(leaf, dish, 0, 0.95, width, WHITE, y=-0.0295)
                draw(leaf, 0.66)
                write(leaf, price, 0, 0.27, 0.17, YELLOW, y=-0.0295)
            a = math.radians(lean)
            for vert in leaf.bm.verts:
                yy, zz = vert.co.y, vert.co.z
                vert.co.y, vert.co.z = yy * math.cos(a) - zz * math.sin(a) + 0.04 + back, yy * math.sin(a) + zz * math.cos(a)
            board.join(leaf)
        board.box(0.03, 0.4, 0.02, (0.33, 0.29, 0.42), STEEL)
        out.append([board.cull(ground_faces)])
    return out


def trash_bin():
    body = Part("body")
    y = 0.27
    green = 0x3D9A5B
    body.cyl(0.21, 0.06, (0, y, 0), INK, sides=10)
    body.lathe(
        [(0.2, 0.05), (0.225, 0.3), (0.232, 0.38), (0.25, 0.68)],
        (0, y, 0),
        [green, WHITE, green],
        sides=10,
    )
    body.lathe(
        [(0.25, 0.68), (0.285, 0.7), (0.285, 0.76), (0.23, 0.77), (0.2, 0.7), (0, 0.7)],
        (0, y, 0),
        [shade(green, 0.7)] * 4 + [INK],
        sides=10,
    )
    trash = Part("trash")
    trash.ball(0.12, (-0.08, y - 0.05, 0.8), WHITE, scale=(1, 1, 0.85))
    trash.ball(0.09, (0.1, y + 0.1, 0.82), 0xBFD8E8)
    trash.cyl(0.05, 0.17, (0.13, y - 0.08, 0.72), 0xF4EFE6, r2=0.065, rot=(14, 22, 0))
    trash.cyl(0.07, 0.03, (0.187, y - 0.115, 0.875), BROWN, rot=(14, 22, 0))
    trash.box(0.3, 0.3, 0.035, (-0.07, y + 0.1, 0.84), 0xD9A066, rot=(18, -28, 20))
    # La peau de banane, indispensable.
    for angle in (-50, 10, 70):
        a = math.radians(angle - 90)
        tip = (0.02 + 0.17 * math.cos(a), y - 0.12 + 0.15 * math.sin(a), 0.72)
        trash.tube([(0.02, y - 0.13, 0.93), tip], 0.026, YELLOW, sides=5)
    return [[body.cull(ground_faces), trash]]


def double_stroller():
    y = 0.36
    body = Part("body")
    for side, color, hat in ((-1, ORANGE, SKY), (1, TEAL, PINK)):
        x = side * 0.43
        body.box(0.76, 0.66, 0.34, (x, y + 0.1, 0.34), color, bevel=0.07, top=(1.04, 1.05))
        body.box(0.62, 0.42, 0.13, (x, y - 0.1, 0.62), CREAM, bevel=0.05, rot=(10, 0, 0))
        # Capote : un arc relevé vers l'arrière, dont chaque pan alterne deux teintes.
        arc = [
            (0.4 * math.cos(math.radians(a)), 0.42 * math.sin(math.radians(a)))
            for a in range(0, 126, 25)
        ]
        for k, ((a, za), (b, zb)) in enumerate(zip(arc, arc[1:])):
            pan = [(a, za), (b, zb), (b * 0.88, zb * 0.88), (a * 0.88, za * 0.88)]
            tint = shade(color, 0.82) if k % 2 else color
            body.prism(pan, 0.74, (x + 0.37, y + 0.12, 0.72), tint, rot=(0, 0, 90))
        for edge in (-0.35, 0.37):
            at = (x + edge, y + 0.12, 0.72)
            body.prism([(0, 0), *arc], 0.02, at, shade(color, 0.7), rot=(0, 0, 90))
        face(body, x, y - 0.06, 0.86, 0.15, SKIN if side < 0 else SKIN_DARK)
        body.ball(0.16, (x, y - 0.01, 0.905), hat, sub=2)
        body.ball(0.04, (x, y - 0.02, 1.06), WHITE)
        body.ball(0.035, (x, y - 0.21, 0.785), YELLOW)
    for x in (-0.8, 0, 0.8):
        for wy in (0.14, y + 0.42):
            body.cyl(0.14, 0.08, (x - 0.04, wy, 0.14), INK, rot=(0, 90, 0), sides=10)
            body.cyl(0.06, 0.1, (x - 0.05, wy, 0.14), YELLOW, rot=(0, 90, 0), sides=8)
        body.tube([(x, 0.14, 0.14), (x, y + 0.42, 0.42)], 0.022, STEEL, sides=5)
        if x:
            body.tube([(x, y + 0.42, 0.42), (x, y + 0.62, 1.02)], 0.022, STEEL, sides=5)
    body.tube([(-0.8, y + 0.62, 1.02), (0.8, y + 0.62, 1.02)], 0.032, INK, sides=6)
    parent = person(
        0x5B8C5A,
        NAVY,
        0xD98A3D,
        at=(0, y + 0.95),
        arms=((-0.32, y + 0.62, 1.04), (0.32, y + 0.62, 1.04)),
        prefix="parent_",
    )
    parent[0].cyl(0.15, 0.1, (0, y + 0.95, 1.2), CREAM, sides=9, bevel=0.02)
    # Les jambes gardent leur nom court : le jeu les anime.
    for part in parent[1:]:
        part.name = part.name.removeprefix("parent_")
    return [[body.cull(ground_faces), *parent]]


def worker(side):
    """Un porteur, casque et gilet, un bras levé vers la vitre."""
    x = side * 1.82
    up = (side * 1.47, 0.1, 1.5)
    far = (side * 1.5, 0.12, 1.86)
    arms = (far, up) if side > 0 else (up, far)
    parts = person(BLUE, NAVY, None, at=(x, 0.12), arms=arms, prefix="worker_")
    body = parts[0]
    body.lathe(
        [(0.248, 0.68), (0.225, 1.0), (0.15, 1.2)],
        (x, 0.12, 0),
        ORANGE,
        sides=10,
        scale=(1, 0.8, 1),
    )
    body.lathe([(0.25, 0.8), (0.246, 0.86)], (x, 0.12, 0), 0xF4FF8A, sides=10, scale=(1, 0.8, 1))
    body.ball(0.25, (x, 0.14, 1.56), YELLOW, scale=(1, 1.02, 0.86), sub=2)
    body.cyl(0.29, 0.035, (x, 0.09, 1.545), YELLOW, sides=12)
    for part in parts[1:]:  # immobile : pas de nœud animé
        body.join(part)
    body.name = "worker_l" if side < 0 else "worker_r"
    return body


def glass_pane():
    low, high = 1.42, 2.16
    frame = Part("body")
    for z in (low, high - 0.06):
        frame.box(2.94, 0.09, 0.07, (0, 0.1, z), ORANGE, bevel=0.012)
    for x in (-1.44, 0, 1.44):
        frame.box(0.07, 0.09, high - low, (x, 0.1, low), ORANGE, bevel=0.012)
    shine = Part("shine")
    for x in (-1.12, -0.86, 0.34, 0.6):  # reflets
        w = 0.12 if x in (-1.12, 0.34) else 0.05
        pts = [
            (x, low + 0.1),
            (x + w, low + 0.1),
            (x + w + 0.32, high - 0.1),
            (x + 0.32, high - 0.1),
        ]
        shine.poly([(px, 0.07, pz) for px, pz in pts], WHITE)
    glass = Part("glass")
    glass.box(2.9, 0.03, high - low - 0.06, (0, 0.1, low + 0.03), 0x9FE0F7)
    return [[frame, shine, glass, worker(-1), worker(1)]]


def scaffolding():
    body = Part("body")
    half, depth, deck = 1.66, 1.1, 1.52
    for x in (-half, half):
        for y in (0.06, depth):
            body.cyl(0.11, 0.05, (x, y, 0), IRON)
            body.tube([(x, y, 0.03), (x, y, 3.5)], 0.042, STEEL, sides=6)
        for z in (0.45, 1.0, 2.3, 3.3):
            body.tube([(x, 0.06, z), (x, depth, z)], 0.032, STEEL, sides=6)
        body.box(0.13, 0.05, 1.2, (x, 0.0, 0.2), RED, bevel=0.01)
        for z in (0.42, 0.82, 1.22):
            body.box(0.14, 0.055, 0.18, (x, 0.0, z), WHITE)
    for i in range(4):  # les planches
        tint = WOOD if i % 2 else shade(WOOD, 0.88)
        body.box(2 * half + 0.16, 0.26, 0.07, (0, 0.2 + i * 0.27, deck + 0.02), tint)
    # Bandeau jaune et noir, à hauteur de front : baisse-toi !
    n, w = 11, (2 * half + 0.1) / 11
    for i in range(n):
        x = -half - 0.05 + i * w
        pts = [(0, 0), (w, 0), (w, 0.26), (0, 0.26)]
        body.prism(pts, 0.05, (x, 0.0, deck - 0.06), YELLOW if i % 2 == 0 else INK)
    for z in (2.3, 3.3):
        body.tube([(-half, 0.06, z), (half, 0.06, z)], 0.036, STEEL, sides=6)
        body.tube([(-half, depth, z), (half, depth, z)], 0.036, STEEL, sides=6)
    body.tube([(-half, depth, 1.65), (0, depth, 3.3), (half, depth, 1.65)], 0.028, STEEL, sides=5)
    body.box(3.2, 0.03, 0.95, (0, depth + 0.04, 2.3), 0x5FB3D9)  # la bâche
    bucket = Part("bucket")
    bucket.cyl(0.13, 0.24, (-0.85, 0.5, deck + 0.09), WHITE, r2=0.16, sides=9)
    bucket.cyl(0.14, 0.03, (-0.85, 0.5, deck + 0.31), PINK, sides=9)
    # Panneau « travaux ».
    tri = lambda k: [(-0.3 * k, 0.17 - 0.17 * k), (0.3 * k, 0.17 - 0.17 * k), (0, 0.17 + 0.35 * k)]
    body.prism(tri(1), 0.04, (0.62, 0.0, 1.86), RED, bevel=0.01)
    body.prism(tri(0.7), 0.02, (0.62, -0.012, 1.86), WHITE)
    body.box(0.05, 0.02, 0.15, (0.62, -0.02, 1.98), INK)
    body.box(0.05, 0.02, 0.045, (0.62, -0.02, 1.91), INK)
    return [[body.cull(ground_faces), bucket]]


def dog_leash():
    owner = person(
        TEAL,
        0x5A4A6A,
        0xF2D16B,
        at=(1.96, 0.14),
        arms=((1.68, 0.02, 0.86), (2.26, 0.06, 0.8)),
        skirt=True,
        prefix="owner_",
    )
    body = owner[0]
    for part in owner[1:]:
        body.join(part)
    body.cyl(0.25, 0.03, (1.96, 0.14, 1.62), RED, sides=12)
    body.cyl(0.17, 0.13, (1.96, 0.16, 1.64), RED, r2=0.14, sides=10)
    # Le teckel, de profil, qui tire de l'autre côté du trottoir.
    dog = Part("dog")
    fur, x, y = 0xA9623A, -1.86, 0.16
    dog.box(0.62, 0.25, 0.25, (x, y, 0.2), fur, bevel=0.07)
    dog.box(0.2, 0.27, 0.27, (x + 0.02, y, 0.19), YELLOW, bevel=0.06)
    dog.box(0.26, 0.24, 0.25, (x - 0.4, y, 0.38), fur, bevel=0.06)
    dog.box(0.2, 0.14, 0.12, (x - 0.58, y, 0.4), shade(fur, 1.25), bevel=0.03)
    dog.box(0.06, 0.08, 0.06, (x - 0.69, y, 0.46), INK, bevel=0.015)
    for side in (-1, 1):
        dog.box(0.13, 0.05, 0.24, (x - 0.34, y + side * 0.14, 0.33), shade(fur, 0.7), bevel=0.02)
        dog.box(0.04, 0.03, 0.05, (x - 0.48, y + side * 0.115, 0.52), INK)
        for dx in (-0.22, 0.22):
            dog.box(0.09, 0.09, 0.22, (x + dx, y + side * 0.07, 0), shade(fur, 0.85), bevel=0.02)
    dog.tube([(x + 0.28, y, 0.4), (x + 0.33, y, 0.66)], 0.03, fur, sides=6)
    dog.cyl(0.15, 0.06, (x - 0.25, y, 0.36), RED, rot=(0, -55, 0), sides=8)
    leash = [(1.68, 0.02, 0.84), (1.54, 0.03, 0.5), (1.15, 0.04, 0.35), (0.4, 0.06, 0.29)]
    leash += [(-0.6, 0.08, 0.3), (-1.4, 0.12, 0.38), (x - 0.18, y, 0.46)]
    cord = Part("leash")
    cord.tube(leash, 0.042, RED, sides=6)
    return [[body.cull(ground_faces), dog.cull(ground_faces), cord]]


def puddle():
    body = Part("body")
    outline = [(-0.88, 0.5), (-0.7, 0.2), (-0.32, 0.08), (0.05, 0.16), (0.42, 0.04), (0.8, 0.22)]
    outline += [(0.92, 0.52), (0.68, 0.82), (0.3, 0.84), (-0.02, 0.98), (-0.45, 0.9), (-0.8, 0.8)]
    flat = lambda k, z, dy=0: [(x * k, 0.5 + (y - 0.5) * k + dy, z) for x, y in outline]
    body.poly(flat(1, 0.012), 0x3E97CF)
    body.poly(flat(0.86, 0.02), SKY)
    body.poly([(-0.55, 0.42, 0.03), (-0.2, 0.36, 0.03), (0, 0.44, 0.03), (-0.3, 0.5, 0.03)], WHITE)
    body.poly(
        [(-0.2, 0.66, 0.03), (0.02, 0.62, 0.03), (0.12, 0.67, 0.03), (-0.08, 0.72, 0.03)], WHITE
    )
    # Un bateau en papier : une flaque à plat ne se voit pas de loin.
    boat = Part("boat")
    x, y = 0.4, 0.5
    hull = [(-0.12, 0), (0.12, 0), (0.27, 0.15), (-0.27, 0.15)]
    boat.prism(hull, 0.16, (x, y - 0.08, 0.02), WHITE, side=shade(WHITE, 0.86))
    boat.prism([(-0.13, 0), (0.13, 0), (0, 0.27)], 0.03, (x, y - 0.015, 0.12), RED)
    return [[body, boat]]


def tourist():
    """Le touriste au selfie : chemise à fleurs, couronne en mousse, perche tendue vers le joueur."""

    def stick(hand, end, turn):
        part = Part("stick")
        part.tube([hand, end], 0.016, INK, sides=5)
        part.ball(0.05, hand, INK)
        x, y, z = end
        part.box(0.34, 0.035, 0.19, (x, y, z), INK, bevel=0.012, rot=(-14, 0, turn))
        part.box(0.29, 0.012, 0.15, (x, y + 0.024, z + 0.02), SKY, rot=(-14, 0, turn))
        part.cyl(0.03, 0.02, (x - 0.1, y - 0.015, z + 0.13), WARM, sides=6, rot=(90, 0, 0))
        return part

    def shades(body, y):
        for side in (-1, 1):
            body.box(0.13, 0.03, 0.1, (side * 0.085, y - 0.235, 1.435), INK, bevel=0.015)
        body.box(0.1, 0.025, 0.02, (0, y - 0.235, 1.5), INK)
        body.box(0.13, 0.02, 0.045, (0, y - 0.222, 1.33), WHITE)

    y = 0.4
    man = person(
        0xF26B5E, 0xE9D3A4, None, at=(0, y), shoes=WHITE, arms=("swing", (0.35, 0.08, 1.5))
    )
    body = man[0]
    for a, z, color in ((-100, 0.7, YELLOW), (-60, 0.92, WHITE), (-125, 1.02, WHITE), (-75, 0.62, SKY), (-95, 1.12, YELLOW), (-40, 0.72, YELLOW), (-145, 0.8, SKY)):  # fmt: skip
        r, angle = 0.255 - 0.1 * max(0, z - 0.78), math.radians(a)
        body.ball(0.045, (r * math.cos(angle), y + 0.8 * r * math.sin(angle), z), color)
    shades(body, y)
    foam = 0x74D3A8
    body.cyl(0.25, 0.1, (0, y + 0.02, 1.56), foam, r2=0.235, sides=12)
    for k in range(7):
        a = math.radians(-90 + (k - 3) * 30)
        base = (0.2 * math.cos(a), y + 0.02 + 0.2 * math.sin(a), 1.62)
        tilt = (-38 * math.sin(a), 38 * math.cos(a), 0)
        body.cyl(0.05, 0.24, base, foam, r2=0.008, sides=5, rot=tilt)
    body.box(0.2, 0.1, 0.14, (0, y - 0.25, 0.84), INK, bevel=0.02)
    body.cyl(0.055, 0.07, (0, y - 0.29, 0.91), STEEL, rot=(90, 0, 0), sides=8)
    for side in (-1, 1):
        body.tube([(side * 0.08, y - 0.22, 0.96), (side * 0.12, y - 0.1, 1.2)], 0.012, INK, sides=4)

    lady = person(0x5BC0BE, 0x3F5D8C, 0xE8B64C, at=(0, y), skirt=True, shoes=RED, arms=((-0.33, 0.3, 1.62), (0.34, 0.08, 1.46)))  # fmt: skip
    body = lady[0]
    shades(body, y)
    body.cyl(0.36, 0.03, (0, y + 0.03, 1.64), 0xF7DFA0, sides=14)
    body.cyl(0.21, 0.15, (0, y + 0.05, 1.66), 0xF7DFA0, r2=0.17, sides=10)
    body.cyl(0.215, 0.05, (0, y + 0.05, 1.67), RED, sides=10)
    for dx in (-0.035, 0.035):  # le V de la victoire
        body.tube([(-0.36, 0.28, 1.72), (-0.36 + dx, 0.27, 1.83)], 0.017, SKIN, sides=4)
    body.box(0.26, 0.1, 0.28, (-0.24, y - 0.12, 0.6), WHITE, bevel=0.02)
    heart = [(0, -0.07), (0.08, 0.02), (0.075, 0.06), (0.04, 0.08), (0, 0.05)]
    heart += [(-x, z) for x, z in heart[3:0:-1]]
    body.prism(heart, 0.02, (-0.24, y - 0.185, 0.73), RED)
    return [
        [*man, stick((0.36, 0.05, 1.55), (0.24, -0.3, 1.98), -14)],
        [*lady, stick((0.35, 0.05, 1.5), (0.2, -0.3, 1.92), -12)],
    ]


def steam_vent():
    """La cheminée orange et blanche posée sur une conduite qui fuit. Les nœuds `puff` montent."""
    body, y = Part("body"), 0.34
    body.cyl(0.42, 0.03, (0, y, 0), INK, sides=12)
    body.cyl(0.33, 0.12, (0, y, 0.03), IRON, sides=10)
    for k in range(5):
        r = 0.25 - 0.012 * k
        body.cyl(
            r, 0.24, (0, y, 0.15 + k * 0.24), WHITE if k % 2 else ORANGE, r2=r - 0.012, sides=10
        )
    body.cyl(0.215, 0.05, (0, y, 1.35), ORANGE, sides=10)
    body.cyl(0.16, 0.01, (0, y, 1.4), INK, sides=10)
    parts = [body.cull(ground_faces)]
    for k in range(5):
        puff = Part(f"puff-{k}", pivot=(0, y, 1.4))
        puff.ball(0.27, (0, y, 1.4), 0xFFFBF2 if k % 2 else 0xEDE6DA, rot=(k * 40, k * 70, 0))
        parts.append(puff)
    return [parts]


def food_cart():
    """Le chariot à hot-dogs, son parasol et son vendeur moustachu."""
    body, y = Part("body"), 0.42
    body.box(1.4, 0.72, 0.6, (0, y, 0.34), STEEL, bevel=0.03)
    body.box(1.5, 0.82, 0.06, (0, y, 0.94), WHITE)
    body.box(1.3, 0.03, 0.42, (0, y - 0.37, 0.44), RED)
    write(body, "HOT DOG", 0, 0.54, 0.22, YELLOW, y=y - 0.39)
    for x in (-0.46, 0.46):
        for wy in (y - 0.28, y + 0.28):
            body.cyl(0.19, 0.09, (x - 0.045, wy, 0.19), INK, rot=(0, 90, 0), sides=12)
            body.cyl(0.09, 0.11, (x - 0.055, wy, 0.19), YELLOW, rot=(0, 90, 0), sides=8)
    body.box(0.5, 0.5, 0.18, (-0.42, y + 0.05, 1.0), STEEL, top=(0.94, 0.9))
    for k, (color, cap) in enumerate(((RED, WHITE), (YELLOW, WHITE))):
        body.cyl(0.06, 0.2, (0.5 + k * 0.14, y - 0.24, 1.0), color, sides=8)
        body.cyl(0.05, 0.1, (0.5 + k * 0.14, y - 0.24, 1.2), cap, r2=0.01, sides=6)
    # Le hot-dog géant, en équilibre sur le comptoir.
    bun, x0, z = 0xE8A95B, 0.1, 1.09
    for dy in (-0.085, 0.085):
        body.tube([(x0 - 0.24, y - 0.1 + dy, z), (x0 + 0.24, y - 0.1 + dy, z)], 0.085, bun, sides=8)
        for end in (-0.24, 0.24):
            body.ball(0.085, (x0 + end, y - 0.1 + dy, z), bun)
    body.tube(
        [(x0 - 0.33, y - 0.1, z + 0.06), (x0 + 0.33, y - 0.1, z + 0.06)], 0.07, 0xB9452F, sides=8
    )
    for end in (-0.33, 0.33):
        body.ball(0.07, (x0 + end, y - 0.1, z + 0.06), 0xB9452F)
    wave = [(x0 - 0.28 + k * 0.08, y - 0.1 + 0.03 * (-1) ** k, z + 0.135) for k in range(8)]
    body.tube(wave, 0.018, YELLOW, sides=4)

    umbrella = Part("umbrella")
    pole, rim, sides = (0.05, y + 0.12), 0.84, 8
    umbrella.cyl(0.025, 1.4, (*pole, 1.0), WHITE, sides=6)
    ring = [
        (
            0.0 + rim * math.cos(math.tau * k / sides),
            pole[1] + rim * math.sin(math.tau * k / sides),
            2.1,
        )
        for k in range(sides)
    ]
    top = (0.0, pole[1], 2.5)
    for k in range(sides):
        a, b = ring[k], ring[(k + 1) % sides]
        color = YELLOW if k % 2 else BLUE
        umbrella.poly([a, b, top], color)
        umbrella.poly([b, a, top], shade(color, 0.72))
        low = [(px, py, 1.98) for px, py, _ in (b, a)]
        umbrella.poly([a, *low[::-1], b], color)
        umbrella.poly([b, *low, a], shade(color, 0.72))
    umbrella.ball(0.05, (0.0, pole[1], 2.53), RED)

    vendor = person(WHITE, 0x4A5872, 0x4A3227, at=(0.42, y + 0.72), skin=SKIN_TAN, arms=((0.2, y + 0.36, 1.06), (0.66, y + 0.36, 1.06)), prefix="vendor_")  # fmt: skip
    man = vendor[0]
    man.box(0.3, 0.02, 0.44, (0.42, y + 0.55, 0.62), RED, bevel=0.005)
    man.box(0.18, 0.05, 0.045, (0.42, y + 0.475, 1.36), 0x4A3227, bevel=0.015)
    man.prism(
        [(-0.17, 0), (0.17, 0), (0.13, 0.17), (-0.13, 0.17)], 0.16, (0.42, y + 0.68, 1.68), WHITE
    )
    for part in vendor:  # il ne lâche pas son chariot
        body.join(part)
    return [[body.cull(ground_faces), umbrella]]


def low_barrier():
    """La barrière de chantier à rayures, à sauter."""
    body, y = Part("body"), 0.14
    half, low, high = 1.47, 0.27, 0.48
    n = 13
    step = 2 * half / n
    for k in range(n):  # rayures en biais
        x0, lean = -half + k * step, 0.09
        a, b = max(-half, x0 - lean), min(half, x0 + step + lean)
        points = [
            (a, low),
            (min(half, x0 + step - lean), low),
            (b, high),
            (min(half, max(-half, x0 + lean)), high),
        ]
        body.prism(points, 0.06, (0, y - 0.03, 0), WHITE if k % 2 else ORANGE)
    body.box(2 * half, 0.075, 0.03, (0, y, high - 0.01), 0xD96A1E)
    for x in (-1.1, 0, 1.1):
        for dy in (-0.13, 0.13):
            body.tube([(x, y + dy, 0.0), (x, y, low + 0.06)], 0.026, IRON, sides=5)
        body.box(0.08, 0.34, 0.03, (x, y, 0), IRON)
    for x in (-1.25, 1.25):
        body.cyl(0.055, 0.035, (x, y, high + 0.01), INK, sides=8)
        body.ball(0.055, (x, y, high + 0.055), WARM, scale=(1, 1, 0.8))
    return [[body.cull(ground_faces)]]


def coffee():
    body = Part("body")
    z = 0.8
    body.lathe(
        [(0.0, 0), (0.14, 0), (0.157, 0.15), (0.188, 0.38), (0.2, 0.48)],
        (0, 0, z),
        [WHITE, WHITE, 0xB4713F, WHITE],
        sides=12,
    )
    body.lathe(
        [(0.2, 0.48), (0.225, 0.48), (0.225, 0.53), (0.185, 0.545), (0.172, 0.6), (0, 0.6)],
        (0, 0, z),
        [0x5B3A29],
        sides=12,
    )
    heart = [(0, -0.095), (0.1, 0.015), (0.092, 0.068), (0.046, 0.08), (0, 0.04)]
    heart += [(-x, h) for x, h in heart[-2:0:-1]]
    for turn in (0, 180):  # un cœur : ce café rend une vie
        r = math.radians(turn)
        at = (0.193 * math.sin(r), -0.193 * math.cos(r), z + 0.265)
        body.prism(heart, 0.04, at, RED, rot=(-7, 0, turn))
    for x, dz, r in ((-0.05, 0.73, 0.06), (0.04, 0.88, 0.046)):
        body.ball(r, (x, 0, z + dz), WHITE)
    return [[body]]


def free_wifi():
    body = Part("body")
    green, z = 0x35C76F, 1.0
    body.cyl(0.075, 0.14, (0, 0.07, z), green, rot=(90, 0, 0), sides=10)
    for r in (0.2, 0.34, 0.48):
        n = 8
        angles = [math.radians(45 + 90 * k / n) for k in range(n + 1)]
        arc = [((r + 0.04) * math.cos(a), (r + 0.04) * math.sin(a)) for a in angles]
        arc += [((r - 0.045) * math.cos(a), (r - 0.045) * math.sin(a)) for a in angles[::-1]]
        body.prism(arc, 0.14, (0, -0.07, z), green, side=shade(green, 0.72))
    return [[body]]


MODELS = {
    "obstacles/pedestrian": pedestrian,
    "obstacles/granny": granny,
    "obstacles/jackhammer": jackhammer,
    "obstacles/menu-board": menu_board,
    "obstacles/trash-bin": trash_bin,
    "obstacles/double-stroller": double_stroller,
    "obstacles/glass-pane": glass_pane,
    "obstacles/scaffolding": scaffolding,
    "obstacles/dog-leash": dog_leash,
    "obstacles/puddle": puddle,
    "obstacles/tourist-selfie": tourist,
    "obstacles/steam-vent": steam_vent,
    "obstacles/food-cart": food_cart,
    "obstacles/low-barrier": low_barrier,
    "obstacles/coffee": coffee,
    "obstacles/free-wifi": free_wifi,
}
