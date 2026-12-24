"""Les obstacles et bonus de geneva.json. Un modèle par clé `assetKey` (voir assetManifest.ts).

Conventions : l'avant du modèle est vers y = 0, le modèle s'étend vers l'arrière (y > 0). Le jeu
place cet avant exactement là où la simulation calcule la collision. Les nœuds `leg_*` et `arm_*`
sont animés par le jeu, le nœud `glass` est translucide. Une pièce nommée à part (`walker`, `dog`,
`boat`...) peut s'envoler toute seule en cas de choc, voir src/render/street3d/falls.ts.
"""

import math

from palette import *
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


def lamppost():
    """Lampadaire matelassé, comme ceux posés à Londres pour les piétons qui textotent."""
    body = Part("body")
    y = 0.19
    body.cyl(0.19, 0.16, (0, y, 0), IRON, sides=8, bevel=0.02)
    body.cyl(0.13, 0.22, (0, y, 0.16), IRON, r2=0.08)
    body.cyl(0.055, 3.2, (0, y, 0.3), IRON)
    for i, z in enumerate((0.5, 0.86, 1.22, 1.58)):  # les boudins de mousse
        body.cyl(0.185, 0.33, (0, y, z), YELLOW if i % 2 == 0 else INK, sides=10, bevel=0.05)
    body.cyl(0.09, 0.08, (0, y, 3.42), IRON, r2=0.17)
    body.cyl(0.15, 0.34, (0, y, 3.5), WARM, r2=0.2, sides=6)
    body.cyl(0.25, 0.16, (0, y, 3.84), IRON, r2=0.05, sides=6)
    body.ball(0.05, (0, y, 4.02), GOLD)
    return [[body.cull(ground_faces)]]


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
    "obstacles/lamppost": lamppost,
    "obstacles/trash-bin": trash_bin,
    "obstacles/double-stroller": double_stroller,
    "obstacles/glass-pane": glass_pane,
    "obstacles/scaffolding": scaffolding,
    "obstacles/dog-leash": dog_leash,
    "obstacles/puddle": puddle,
    "obstacles/coffee": coffee,
    "obstacles/free-wifi": free_wifi,
}
