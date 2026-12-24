"""Le décor de Genève : sol, façades, arbre, lampadaire, tram, horizon.

Profil de la rue, en mètres depuis le milieu du trottoir (les 3 couloirs vont de -1,5 à 1,5) :
  -2,7 façades | trottoir | 2,6 bordure | chaussée et rails | 9,35 bordure | trottoir | 11,6 façades
"""

import math
import random

from obstacles import face
from palette import *
from toykit import Part, ground_faces, shade

CHUNK = 21.0  # longueur d'un tronçon de rue (m), voir src/render/street3d/streetSets.ts
SLAB = 2.1  # une dalle : 6 unités de jeu
ROAD_Z = -0.12
TRACKS = (4.35, 7.75)  # axes des deux voies de tram


# ---------------------------------------------------------------------------- sol


def ground(crosswalk):
    """Sol d'un tronçon. Les nœuds sidewalk, road et line prennent les couleurs de la ville."""
    rng = random.Random(12 + crosswalk)
    names = ("sidewalk", "road", "line", "rails", "detail")
    walk, road, line, rails, detail = (Part(name) for name in names)

    def strip(part, x0, x1, y0, y1, tint, z=0.0):
        part.poly([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], tint)

    def tone(low=0.93, high=1.0):
        return shade(0xFFFFFF, rng.uniform(low, high))

    columns = [(-1.46, -0.52), (-0.48, 0.48), (0.52, 1.46)]
    for i in range(round(CHUNK / SLAB)):
        y0, y1 = i * SLAB, (i + 1) * SLAB
        joint = y0 + 0.05
        for x0, x1 in columns:
            strip(walk, x0, x1, y0, joint, shade(0xFFFFFF, 0.8))
            strip(walk, x0, x1, joint, y1, tone())
        for half in range(2):  # petits pavés le long des façades et des arbres
            a, b = y0 + half * SLAB / 2, y0 + (half + 1) * SLAB / 2
            strip(walk, -2.7, -1.54, a, b, tone(0.82, 0.88))
            strip(walk, 1.54, 2.6, a, b, tone(0.82, 0.88))
            strip(walk, 9.5, 11.6, a, b, tone(0.9, 1.0))
    for x in (-1.5, -0.5, 0.5, 1.5):
        w = 0.04 if abs(x) > 1 else 0.02
        strip(line, x - w, x + w, 0, CHUNK, 0xFFFFFF)

    granite = 0xEFE8DA
    for i in range(round(CHUNK / SLAB)):
        y0, y1 = i * SLAB, (i + 1) * SLAB
        tint = shade(granite, rng.uniform(0.93, 1))
        strip(detail, 2.6, 2.8, y0, y1, tint)
        strip(detail, 9.35, 9.5, y0, y1, tint)
        detail.poly([(9.35, y1, ROAD_Z), (9.35, y0, ROAD_Z), (9.35, y0, 0), (9.35, y1, 0)], STONE)

    x = 2.8
    for axis in TRACKS:  # chaussée, plus claire sous les voies
        strip(road, x, axis - 1.15, 0, CHUNK, 0xFFFFFF, ROAD_Z)
        a = axis - 1.15
        for rail in (axis - 0.5, axis + 0.5):
            strip(road, a, rail - 0.05, 0, CHUNK, 0xDADADA, ROAD_Z)
            strip(rails, rail - 0.05, rail + 0.05, 0, CHUNK, 0xC3CEDA, ROAD_Z)
            a = rail + 0.05
        strip(road, a, axis + 1.15, 0, CHUNK, 0xDADADA, ROAD_Z)
        x = axis + 1.15
    strip(road, x, 9.35, 0, CHUNK, 0xFFFFFF, ROAD_Z)
    if crosswalk:  # en Suisse, les passages piétons sont jaunes
        for k in range(7):
            x0 = 3.0 + k * 0.9
            strip(detail, x0, x0 + 0.5, 8, 11.2, YELLOW, ROAD_Z + 0.012)
    else:
        middle = sum(TRACKS) / 2
        for k in range(5):
            y0 = 0.9 + k * CHUNK / 5
            strip(detail, middle - 0.06, middle + 0.06, y0, y0 + 2, WHITE, ROAD_Z + 0.012)
    return [walk, road, line, rails, detail]


# ---------------------------------------------------------------------------- façades

SHOP, FLOOR = 3.3, 2.6  # hauteur du rez-de-chaussée et d'un étage


def across(part, points, thickness, at, color, **kw):
    """Contour (y, z) dans le plan perpendiculaire à la façade : enseignes, drapeaux, toits."""
    x, y, z = at
    return part.prism(points, thickness, (x + thickness / 2, y, z), color, rot=(0, 0, 90), **kw)


def window(b, fine, x, z, w, h, trim, frame, glass, shutter=None, drop=0.0, flowers=None):
    b.front(x, z, w, h, glass, y=-0.02)
    for side in (-1, 1):
        b.box(0.1, 0.1, h, (x + side * (w / 2 + 0.03), -0.05, z), trim)
        if shutter and not drop:  # volets battants
            sx = x + side * (w / 2 + 0.31)
            b.box(0.44, 0.07, h, (sx, -0.045, z), shutter)
            for k in range(4):
                fine.front(sx, z + h * (0.16 + 0.2 * k), 0.32, 0.07, shade(shutter, 1.25), y=-0.085)
    b.box(w + 0.32, 0.16, 0.14, (x, -0.08, z + h), trim)
    b.box(w + 0.32, 0.22, 0.1, (x, -0.11, z - 0.1), trim)
    fine.front(x, z, 0.06, h, frame, y=-0.04)
    fine.front(x, z + h * 0.66, w, 0.05, frame, y=-0.04)
    if drop:  # store roulant à moitié baissé
        low = z + h * (1 - drop)
        b.box(w, 0.05, h * drop, (x, -0.07, low), shutter)
        for k in range(int(h * drop / 0.22)):
            fine.front(x, low + 0.1 + k * 0.22, w, 0.05, shade(shutter, 0.8), y=-0.1)
    if flowers:
        fine.box(w * 0.9, 0.2, 0.15, (x, -0.25, z - 0.02), WOOD)
        for k in range(3):
            fx = x + (k - 1) * w * 0.3
            fine.ball(0.15, (fx, -0.26, z + 0.17), DARK_GREEN if k % 2 else flowers)


def balcony(b, fine, x, z, w, panel):
    b.box(w, 0.86, 0.12, (x, -0.43, z - 0.12), STONE)
    for side in (-1, 1):
        fine.box(0.12, 0.6, 0.3, (x + side * w * 0.36, -0.3, z - 0.4), STONE, top=(1, 1.2))
        b.box(0.05, 0.8, 0.84, (x + side * (w / 2 - 0.05), -0.44, z), panel or IRON)
    if panel:
        n = max(2, round(w / 0.42))
        for k in range(n):
            pw = (w - 0.1) / n
            tint = panel if k % 2 else shade(panel, 0.88)
            b.box(pw - 0.03, 0.05, 0.72, (x + (k - (n - 1) / 2) * pw, -0.83, z + 0.08), tint)
    else:
        for k in range(1, round(w / 0.24)):
            fine.box(0.04, 0.04, 0.84, (x - w / 2 + k * 0.24, -0.83, z), IRON)
    b.box(w + 0.02, 0.09, 0.06, (x, -0.83, z + 0.84), IRON)


def awning(b, x, w, z, colors):
    n = max(4, round(w / 0.42))
    sw = w / n
    for k in range(n):
        color = colors[k % 2]
        x0 = x - w / 2 + k * sw
        slope = [(0, 0), (-1.0, -0.42), (-1.0, -0.47), (0, -0.06)]
        across(b, slope, sw, (x0 + sw / 2, 0, z), color)
        tongue = [(0, 0), (0, -0.16), (sw / 2, -0.26), (sw, -0.16), (sw, 0)]
        b.prism(tongue, 0.03, (x0, -1.01, z - 0.42), color)


def goods(b, kind, x, w):
    """La vitrine : deux étagères garnies selon l'enseigne."""
    y = -0.24
    b.box(w, 0.2, 0.06, (x, y + 0.01, 1.42), CREAM)
    n = max(3, int(w / 0.5))
    for k in range(n * 2):
        px, z = x + ((k % n) - (n - 1) / 2) * w / n, 0.62 if k < n else 1.48
        tint = (RED, TEAL, ORANGE, PURPLE, SKY)[(k * 2 + (k >= n)) % 5]
        if kind == "cheese":
            b.cyl(
                0.17,
                0.14,
                (px, y + 0.1, z + 0.17),
                YELLOW if k % 2 else 0xE9A23B,
                rot=(90, 0, 0),
                sides=10,
            )
        elif kind == "croissant":
            b.box(0.36, 0.14, 0.16, (px, y, z), 0xD98F3E if k % 2 else 0xEDB45F, top=(0.6, 0.6))
        elif kind == "grapes":
            for dx in (-0.1, 0.1):
                b.cyl(0.06, 0.26, (px + dx, y, z), (0x35614A, 0x6A3552)[k % 2], sides=6)
                b.cyl(0.024, 0.14, (px + dx, y, z + 0.26), GOLD, sides=4)
        elif kind == "cross":
            b.box(0.26, 0.12, 0.34, (px, y, z), WHITE)
            b.front(px, z + 0.14, 0.18, 0.06, GREEN, y=y - 0.07)
            b.front(px, z + 0.08, 0.06, 0.18, GREEN, y=y - 0.07)
        elif kind == "clock":
            b.cyl(0.16, 0.08, (px, y + 0.06, z + 0.17), GOLD, rot=(90, 0, 0), sides=10)
            b.cyl(0.12, 0.1, (px, y + 0.06, z + 0.17), WHITE, rot=(90, 0, 0), sides=10)
            b.front(px, z + 0.16, 0.025, 0.1, INK, y=y - 0.05)
        else:
            for j, dx in enumerate((-0.12, -0.03, 0.07)):
                b.box(0.08, 0.14, 0.28 + 0.05 * j, (px + dx, y, z), shade(tint, 0.8 + 0.2 * j))


def shop(b, fine, x, w, color, awnings, door=1, kind="book"):
    """Vitrine, porte, bandeau à fausses lettres et store."""
    b.box(w, 0.12, 2.75, (x, -0.06, 0), shade(color, 0.7))
    dx = x + door * (w / 2 - 0.62)
    vx, vw = x - door * 0.56, w - 1.42
    b.box(vw, 0.03, 1.72, (vx, -0.135, 0.62), WARM)
    b.box(0.86, 0.04, 2.25, (dx, -0.135, 0.08), color)
    b.box(0.6, 0.03, 1.2, (dx, -0.165, 0.86), GLASS)
    fine.box(0.06, 0.08, 0.3, (dx - door * 0.34, -0.17, 0.95), GOLD)
    goods(fine, kind, vx, vw)
    b.box(w, 0.16, 0.46, (x, -0.08, 2.75), color)
    letters = round(w / 0.42)
    for k in range(letters):
        lx = x + (k - (letters - 1) / 2) * 0.27
        fine.front(lx, 2.87, 0.17, 0.2 if k % 3 else 0.26, CREAM, y=-0.17)
    if awnings:
        awning(b, x, w, 2.78, awnings)


def hanging_sign(b, x, kind):
    """Enseigne en drapeau : c'est ce qu'on voit le mieux en marchant le long du mur."""
    y, z = -0.72, 3.62
    b.box(0.05, 1.1, 0.05, (x, -0.55, z + 0.44), IRON)
    b.tube([(x, 0, z + 0.05), (x, -0.55, z + 0.44)], 0.02, IRON, sides=4)
    axis = (0, 90, 0)
    disc = lambda r, t, c: b.cyl(r, t, (x - t / 2, y, z), c, sides=14, rot=axis)
    if kind == "clock":
        disc(0.42, 0.16, GOLD)
        disc(0.35, 0.2, WHITE)
        for s in (-1, 1):
            b.box(0.02, 0.05, 0.27, (x + s * 0.105, y, z - 0.02), INK)
            b.box(0.02, 0.2, 0.05, (x + s * 0.105, y - s * 0.09, z - 0.02), INK)
    elif kind == "cross":
        for w, h in ((0.8, 0.28), (0.28, 0.8)):
            b.box(0.16, w, h, (x, y, z - h / 2), 0x2FB56A, bevel=0.02)
    elif kind == "croissant":
        disc(0.42, 0.08, BROWN)
        out = [
            (0.34 * math.cos(math.radians(a)), 0.3 * math.sin(math.radians(a)) - 0.08)
            for a in range(0, 181, 30)
        ]
        inn = [
            (0.17 * math.cos(math.radians(a)), 0.1 * math.sin(math.radians(a)) - 0.1)
            for a in range(180, -1, -45)
        ]
        across(b, out + inn, 0.16, (x, y, z), 0xF0B04C, bevel=0.02)
    elif kind == "cheese":
        across(
            b, [(-0.42, -0.22), (0.42, -0.22), (0.42, 0.08), (-0.42, 0.3)], 0.2, (x, y, z), YELLOW
        )
        for dy, dz, r in ((-0.2, 0.02, 0.07), (0.1, -0.08, 0.055), (0.27, 0.0, 0.04)):
            b.cyl(r, 0.22, (x - 0.11, y + dy, z + dz), 0xD99A2B, sides=8, rot=axis)
    elif kind == "grapes":
        for dy, dz in (
            (-0.17, 0.1),
            (0, 0.1),
            (0.17, 0.1),
            (-0.09, -0.05),
            (0.09, -0.05),
            (0, -0.2),
        ):
            b.ball(0.115, (x, y + dy, z + dz), 0x8E5BB5)
        b.ball(0.12, (x, y + 0.02, z + 0.27), GREEN, scale=(0.6, 1.4, 0.7))
    elif kind == "book":
        for s in (-1, 1):
            across(
                b,
                [(0, -0.22), (s * 0.4, -0.12), (s * 0.4, 0.3), (0, 0.2)],
                0.12,
                (x, y, z),
                WHITE,
                side=RED,
            )


def flag(b, x, z, kind):
    """Drapeau carré, suisse ou genevois (très simplifié), sur une hampe inclinée."""
    b.tube([(x, 0, z), (x, -1.35, z + 0.75)], 0.03, WOOD, sides=5)
    y0, top, size = -1.28, z + 0.62, 0.92
    square = lambda y, zz, w, h, c, t=0.04: b.box(t, w, h, (x, y, zz), c)
    if kind == "swiss":
        square(y0 + size / 2, top - size, size, size, RED)
        square(y0 + size / 2, top - size / 2 - 0.09, 0.56, 0.18, WHITE, 0.06)
        square(y0 + size / 2, top - size / 2 - 0.28, 0.18, 0.56, WHITE, 0.06)
    else:
        square(y0 + size / 4, top - size, size / 2, size, YELLOW)
        square(y0 + size * 3 / 4, top - size, size / 2, size, RED)
        eagle = [
            (0, -0.33),
            (0, 0.33),
            (-0.12, 0.24),
            (-0.33, 0.28),
            (-0.24, 0.05),
            (-0.3, -0.12),
            (-0.12, -0.16),
        ]
        across(b, eagle, 0.06, (x, y0 + size / 2, top - size / 2), INK)
        square(y0 + size * 0.75, top - 0.78, 0.07, 0.5, GOLD, 0.06)
        square(y0 + size * 0.75, top - 0.3, 0.22, 0.2, GOLD, 0.06)
        square(y0 + size * 0.82, top - 0.76, 0.12, 0.14, GOLD, 0.06)


def mansard(b, width, z, slate, bays):
    """Toit d'ardoise à lucarnes."""
    steps = [(-0.16, 0), (0.06, 0.5), (0.28, 1.0), (0.5, 1.5), (1.5, 1.95)]
    for k, ((y0, z0), (y1, z1)) in enumerate(zip(steps, steps[1:])):
        band = [(y0, z0), (y1, z1), (4, z1), (4, z0)]
        across(b, band, width, (0, 0, z), slate if k % 2 else shade(slate, 0.9))
    for x in bays:
        b.box(0.92, 0.9, 1.05, (x, 0.4, z + 0.22), CREAM)
        b.box(0.62, 0.03, 0.72, (x, -0.06, z + 0.38), GLASS)
        b.box(0.05, 0.03, 0.72, (x, -0.08, z + 0.38), CREAM)
        b.prism([(-0.58, 0), (0.58, 0), (0, 0.4)], 1.0, (x, -0.16, z + 1.27), shade(slate, 0.75))


def tiled(b, width, z, tile, bays):
    """Toit de tuiles à pente douce."""
    for k in range(5):
        y0, y1 = -0.4 + k * 0.55, -0.4 + (k + 1) * 0.55
        band = [(y0, k * 0.36), (y1, (k + 1) * 0.36), (4, (k + 1) * 0.36), (4, k * 0.36)]
        across(b, band, width, (0, 0, z), tile if k % 2 else shade(tile, 0.88))
    for x in bays:
        b.box(0.8, 1.1, 0.8, (x, 0.75, z + 0.35), CREAM)
        b.box(0.52, 0.03, 0.5, (x, 0.19, z + 0.5), GLASS)
        b.prism([(-0.54, 0), (0.54, 0), (0, 0.36)], 1.2, (x, 0.08, z + 1.15), shade(tile, 0.75))


def facade(
    seed,
    width,
    floors,
    wall,
    trim,
    shutter,
    shops,
    sign,
    roof="slate",
    frame=CREAM,
    stone=STONE,
    rolling=False,
    quoins=False,
    balconies=(),
    flags=(),
    flowers=RED,
):
    rng = random.Random(seed)
    b, fine = Part("facade"), Part("fine")  # `fine` : détails que le jeu ne dessine que de près
    top = SHOP + floors * FLOOR
    b.box(width, 4, top + 0.16, (0, 2, 0), wall)
    b.box(width, 0.1, SHOP, (0, -0.05, 0), stone)
    b.box(width, 0.3, 0.2, (0, -0.15, SHOP), trim)
    n = int(width // 2.05)
    bays = [(k - (n - 1) / 2) * width / n for k in range(n)]
    for floor in range(floors):
        z = SHOP + floor * FLOOR + 0.62
        if floor:
            b.box(width, 0.1, 0.09, (0, -0.05, SHOP + floor * FLOOR), shade(trim, 0.94))
        for k, x in enumerate(bays):
            panel = next((p for f, bay, p in balconies if (f, bay) == (floor, k)), None)
            tall = panel is not None
            drop = rng.choice((0.2, 0.45, 0.8, 0.45)) if rolling else 0
            glass = rng.choice((GLASS, GLASS, GLASS_DARK, WARM if rng.random() < 0.4 else GLASS))
            window(
                b, fine, x, z - (0.42 if tall else 0), 0.98, 1.5 + (0.42 if tall else 0), trim, frame, glass,
                shutter, drop, flowers if not tall and not rolling and rng.random() < 0.45 else None,
            )  # fmt: skip
            if tall:
                balcony(b, fine, x, z - 0.46, min(1.95, width / n - 0.1), panel or None)
    if quoins:
        for k in range(int(floors * FLOOR / 0.46)):
            for side in (-1, 1):
                w = 0.5 if k % 2 else 0.32
                b.box(
                    w, 0.07, 0.4, (side * (width / 2 - w / 2), -0.035, SHOP + 0.24 + k * 0.46), trim
                )
    b.box(width, 0.26, 0.16, (0, -0.13, top - 0.16), trim)
    b.box(width, 0.46, 0.16, (0, -0.23, top), trim)
    attic = bays[::2] if len(bays) > 2 else bays[:1]
    if roof == "slate":
        mansard(b, width, top + 0.16, 0x6D7F9B, attic)
    else:
        tiled(b, width, top + 0.16, 0xD9724E, attic)
    for x in (-width * 0.32, width * 0.36):
        b.box(0.62, 0.5, 1.0, (x, 2.0, top + 1.5), shade(wall, 0.82))
        b.box(0.74, 0.62, 0.12, (x, 2.0, top + 2.5), trim)
        for dx in (-0.15, 0.15):
            b.cyl(0.09, 0.26, (x + dx, 2.0, top + 2.62), 0xC4603F, sides=6)
    x = -width / 2
    for w, color, awnings, door in shops:
        shop(b, fine, x + w / 2, w - 0.5, color, awnings, door, sign)
        x += w
    hanging_sign(b, -width / 2 + shops[0][0], sign)
    for x, z, kind in flags:
        flag(b, x, z, kind)
    # Jamais visibles : l'arrière des pièces, le dessous posé au sol, les bouts des barreaux.
    hidden = lambda c, n, area: n.y > 0.9 or ground_faces(c, n) or (abs(n.z) > 0.9 and area < 0.004)
    return [[b.cull(hidden), fine.cull(hidden)]]


# L'immeuble rose à chaînes crème, stores roulants rouges et balcons dépareillés s'inspire de « Genève
# à vélo », une autre balade 3D de Christophe. Les autres sont inventés.
FACADES = {
    "pink": dict(
        seed=3, width=8.4, floors=4, wall=0xF4B5C0, trim=CREAM, shutter=0xC2423F, frame=0x7A4A38,
        rolling=True, quoins=True, sign="cheese",
        shops=[(4.2, 0xA85A3A, (ORANGE, CREAM), 1), (4.2, 0xA85A3A, (ORANGE, CREAM), -1)],
        balconies=[
            (0, 0, WHITE), (0, 3, 0), (1, 0, 0), (1, 2, RED),
            (2, 1, WOOD), (2, 3, GREEN), (3, 0, 0xE3BE78), (3, 2, WOOD),
        ],
    ),
    "yellow": dict(
        seed=5, width=6.3, floors=3, wall=0xF8CC73, trim=WHITE, shutter=0x3F7FB5, roof="tile",
        sign="croissant", shops=[(6.3, 0x8A4B38, (RED, WHITE), 1)], balconies=[(0, 1, 0)],
    ),
    "cream": dict(
        seed=8, width=8.4, floors=3, wall=0xF9E7C2, trim=0xE3CDA4, shutter=0x3E9468, quoins=True,
        sign="grapes", shops=[(4.2, 0x5B3E73, (0x8E5BB5, CREAM), 1), (4.2, 0x2F6B5A, None, -1)],
        balconies=[(0, 1, 0), (0, 2, 0), (1, 0, 0), (1, 3, 0)], flags=[(-0.1, 5.2, "geneva")],
    ),
    "blue": dict(
        seed=13, width=6.3, floors=4, wall=0xB5D0E8, trim=WHITE, shutter=0xF2F5F8, sign="cross",
        shops=[(6.3, 0x2F8F6B, (0x3FB57F, WHITE), -1)], balconies=[(1, 0, 0), (1, 2, 0), (2, 1, 0)],
        flowers=PINK,
    ),
    "salmon": dict(
        seed=21, width=6.3, floors=3, wall=0xF19C82, trim=CREAM, shutter=0x5C7F8F, sign="clock",
        shops=[(6.3, NAVY, None, 1)], balconies=[(0, 0, 0), (0, 1, 0), (0, 2, 0)],
    ),
    "green": dict(
        seed=34, width=8.4, floors=3, wall=0xBFDDB9, trim=WHITE, shutter=0xE06A4F, roof="tile",
        sign="book", shops=[(4.2, 0xC2483B, (RED, CREAM), 1), (4.2, 0x3A6EA5, (0x5B95CF, WHITE), -1)],
        balconies=[(1, 1, 0), (1, 2, 0)], flags=[(-0.1, 5.2, "swiss")], flowers=YELLOW,
    ),
}  # fmt: skip


# ---------------------------------------------------------------------------- mobilier


def tree(seed, greens, height):
    """Un platane : tronc tacheté, houppier en grosses boules."""
    rng = random.Random(seed)
    t = Part("tree")
    t.box(1.0, 1.0, 0.03, (0, 0, 0), 0x9C8468)
    for a in (0, 90, 180, 270):
        r = math.radians(a)
        t.box(1.1, 0.09, 0.05, (0.5 * math.sin(r), 0.5 * math.cos(r), 0), 0xE4DCCB, rot=(0, 0, a))
    bark = 0xBCAE93
    t.cyl(0.15, height, (0, 0, 0), bark, r2=0.1, sides=7)
    for z, a in ((0.5, 20), (1.0, 200), (1.5, 110), (1.9, 300)):
        r = math.radians(a)
        t.ball(0.1, (0.07 * math.cos(r), 0.07 * math.sin(r), z), 0xE3DAC4, scale=(1, 1, 1.5))
    t.tube([(0, 0, height - 0.45), (0.4, 0.1, height + 0.25)], 0.06, bark, sides=5)
    t.tube([(0, 0, height - 0.6), (-0.36, -0.12, height + 0.2)], 0.06, bark, sides=5)
    blobs = [(0, 0, 0.95, 0.82), (0.5, 0.22, 0.6, 0.62), (-0.48, 0.28, 0.66, 0.62)]
    blobs += [(-0.28, -0.42, 0.52, 0.56), (0.32, -0.4, 0.78, 0.54), (0.04, 0.08, 1.5, 0.56)]
    for k, (x, y, z, r) in enumerate(blobs):
        spin = [rng.uniform(0, 90) for _ in range(3)]
        t.ball(r, (x, y, height + z - 0.35), greens[k % len(greens)], scale=(1, 1, 0.86), rot=spin)
    return [t.cull(ground_faces)]


def street_lamp():
    """Candélabre à deux globes, fleuri. Vert sombre et fin : rien à voir avec l'obstacle matelassé."""
    p = Part("lamp")
    green = 0x3C5B55
    p.cyl(0.14, 0.12, (0, 0, 0), green, sides=8)
    p.cyl(0.1, 0.5, (0, 0, 0.12), green, r2=0.055)
    p.cyl(0.045, 3.3, (0, 0, 0.6), green, sides=6)
    p.box(1.0, 0.05, 0.05, (0, 0, 3.72), green)
    p.ball(0.07, (0, 0, 3.95), GOLD)
    for side in (-1, 1):
        p.cyl(0.05, 0.12, (side * 0.46, 0, 3.75), green, r2=0.1, sides=6)
        p.ball(0.19, (side * 0.46, 0, 4.03), 0xFFF3C9)
        p.box(0.36, 0.04, 0.04, (side * 0.18, 0, 2.62), green)
        p.cyl(0.08, 0.16, (side * 0.3, 0, 2.42), WOOD, r2=0.15, sides=7)
        for k in range(5):
            a = math.radians(72 * k)
            at = (side * 0.3 + 0.11 * math.cos(a), 0.11 * math.sin(a), 2.62 + 0.03 * (k % 2))
            p.ball(0.085, at, (PINK, RED, GREEN)[k % 3])
    return [[p.cull(ground_faces)]]


# ---------------------------------------------------------------------------- tram


def plan(w, length, cut, y=0.0):
    """Caisse de tram vue de dessus : un rectangle aux bouts taillés en biseau."""
    a, b, c = w / 2, w / 2 - cut, cut * 1.3
    return [
        (-b, y),
        (b, y),
        (a, y + c),
        (a, y + length - c),
        (b, y + length),
        (-b, y + length),
        (-a, y + length - c),
        (-a, y + c),
    ]


def digits(p, text, x, y, z, color):
    """Chiffres à sept segments, pour le numéro de ligne."""
    segments = {"1": "bc", "2": "abged"}
    spots = dict(
        a=(0, 0.2, 1),
        g=(0, 0.1, 1),
        d=(0, 0, 1),
        b=(0.05, 0.1, 0),
        c=(0.05, 0, 0),
        e=(-0.05, 0, 0),
        f=(-0.05, 0.1, 0),
    )
    for k, char in enumerate(text):
        for s in segments[char]:
            dx, dz, flat = spots[s]
            w, h = (0.14, 0.04) if flat else (0.04, 0.14)
            p.box(w, 0.03, h, (x + k * 0.2 + dx, y, z + dz), color)


def wheels(p, y0, y1):
    for y in (y0, y0 + 1.1, y1 - 1.1, y1):
        for side in (-1, 1):
            p.cyl(0.36, 0.14, (side * 0.86 - 0.07, y, 0.36), INK, sides=10, rot=(0, 90, 0))
            p.cyl(0.14, 0.18, (side * 0.86 - 0.09, y, 0.36), STEEL, sides=8, rot=(0, 90, 0))


def rider(p, x, y, z, coat, hair, skin):
    """Un voyageur assis : juste un buste et une tête."""
    p.cyl(0.2, 0.5, (x, y, z), coat, r2=0.12, sides=8)
    face(p, x, y, z + 0.66, 0.17, skin)
    p.ball(0.18, (x, y + 0.05, z + 0.71), hair, scale=(1.02, 1, 0.92))


def tram():
    """Le vieux tram vert et crème de « Genève à vélo », remorque ouverte comprise. Ligne 12."""
    p = Part("tram")
    body, length, w, cut = 0x2C7A57, 8.0, 2.2, 0.42
    wheels(p, 1.5, length - 1.5)
    p.slab(plan(1.9, length - 0.3, cut, 0.15), 0.3, (0, 0, 0.42), IRON)
    p.slab(plan(w, length, cut), 0.84, (0, 0, 0.68), body)
    p.slab(plan(w + 0.05, length + 0.05, cut, -0.025), 0.07, (0, 0, 1.52), GOLD)
    p.slab(plan(w + 0.02, length + 0.02, cut, -0.01), 0.14, (0, 0, 1.59), CREAM)
    p.slab(plan(w - 0.12, length - 0.12, cut, 0.06), 0.86, (0, 0, 1.73), GLASS)
    front = w / 2 - cut
    for y in (0.05, length - 0.05):
        for x in (-front, -front / 3, front / 3, front):
            p.box(0.1, 0.12, 0.86, (x, y, 1.73), CREAM)
    for side in (-1, 1):
        for k in range(8):
            p.box(
                0.1, 0.12, 0.86, (side * (w / 2 - 0.05), 0.6 + k * (length - 1.2) / 7, 1.73), CREAM
            )
    p.slab(plan(w + 0.02, length + 0.02, cut, -0.01), 0.3, (0, 0, 2.59), CREAM)
    p.slab(plan(w + 0.24, length + 0.3, cut, -0.15), 0.1, (0, 0, 2.89), 0xAEBBC4)
    p.slab(plan(1.6, length - 1.2, 0.35, 0.6), 0.2, (0, 0, 2.99), 0xDDE5EA)
    # Avant : phare, tampon, girouette et son numéro, deux petits drapeaux.
    p.cyl(0.24, 0.08, (0, 0.02, 1.12), GOLD, sides=12, rot=(90, 0, 0))
    p.cyl(0.18, 0.12, (0, 0.02, 1.12), 0xFFF3C9, sides=12, rot=(90, 0, 0))
    p.box(1.5, 0.22, 0.16, (0, -0.06, 0.5), IRON, bevel=0.03)
    p.box(1.22, 0.08, 0.34, (0, -0.03, 2.57), INK)
    digits(p, "12", -0.42, -0.08, 2.62, YELLOW)
    for k in range(4):
        p.box(0.09, 0.02, 0.1 + 0.04 * (k % 2), (0.12 + k * 0.13, -0.075, 2.67), WHITE)
    for side, colors in ((-1, (RED, RED)), (1, (YELLOW, RED))):
        x = side * 0.8
        p.tube([(x, 0.1, 2.95), (x, 0.1, 3.6)], 0.02, WOOD, sides=4)
        for k in range(2):
            p.box(0.17, 0.02, 0.32, (x + 0.1 + k * 0.17, 0.1, 3.26), colors[k])
    p.box(0.2, 0.03, 0.06, (-0.615, 0.095, 3.39), WHITE)
    p.box(0.06, 0.03, 0.2, (-0.615, 0.095, 3.32), WHITE)
    for a, b in (((-0.4, 3.2, 3.2), (-0.3, 4.4, 3.85)), ((-0.3, 4.4, 3.85), (-0.3, 3.4, 4.55))):
        p.tube([a, b], 0.03, INK, sides=5)
        p.tube([(-a[0], a[1], a[2]), (-b[0], b[1], b[2])], 0.03, INK, sides=5)
    p.box(1.3, 0.12, 0.05, (0, 3.4, 4.53), INK)
    # La remorque ouverte et ses voyageurs.
    y0, l2 = length + 0.55, 6.0
    p.box(0.16, 0.7, 0.14, (0, length + 0.27, 0.5), IRON)
    wheels(p, y0 + 1.0, y0 + l2 - 1.0)
    p.box(1.9, l2 - 0.2, 0.26, (0, y0 + l2 / 2, 0.42), IRON)
    p.box(2.1, l2, 0.1, (0, y0 + l2 / 2, 0.68), WOOD)
    for side in (-1, 1):
        x = side * 1.04
        p.box(0.08, l2 - 0.3, 0.55, (x, y0 + l2 / 2, 0.78), body)
        p.box(0.1, l2 - 0.3, 0.06, (x, y0 + l2 / 2, 1.33), GOLD)
        for k in range(6):
            p.box(0.09, 0.09, 1.52, (x, y0 + 0.2 + k * (l2 - 0.4) / 5, 1.35), CREAM)
    for y in (y0 + 0.12, y0 + l2 - 0.12):
        p.box(2.1, 0.08, 0.6, (0, y, 0.78), body)
    p.box(2.4, l2 + 0.4, 0.1, (0, y0 + l2 / 2, 2.87), 0xAEBBC4)
    p.box(1.7, l2 - 0.5, 0.14, (0, y0 + l2 / 2, 2.97), 0xDDE5EA, top=(0.85, 0.95))
    crowd = [
        (RED, BROWN, SKIN),
        (SKY, INK, SKIN_TAN),
        (YELLOW, 0xE9EDF2, SKIN),
        (PURPLE, INK, SKIN_DARK),
    ]
    for k in range(4):
        y = y0 + 1.0 + k * 1.3
        p.box(1.9, 0.42, 0.08, (0, y + 0.15, 1.16), WOOD)
        p.box(1.9, 0.07, 0.5, (0, y + 0.36, 1.24), WOOD)
        for side in (-1, 1):
            if (k, side) != (2, -1):
                rider(p, side * 0.5, y + 0.1, 1.24, *crowd[(k * 2 + (side > 0)) % 4])
    return [[p.cull(ground_faces)]]


# ---------------------------------------------------------------------------- horizon


def backdrop():
    """Le bout de la rue, vu de très loin : le Salève, le Jet d'eau et des nuages."""
    p = Part("backdrop")
    far = 300

    def ridge(points, y, color):
        area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(points, points[1:] + points[:1]))
        p.poly([(x, y, z) for x, z in (points if area > 0 else points[::-1])], color)

    back = [(-330, -8), (330, -8), (330, 26), (250, 34), (170, 47), (105, 50), (60, 44), (18, 49)]
    back += [(-30, 46), (-62, 36), (-100, 30), (-160, 33), (-230, 22), (-330, 18)]
    ridge(back, far + 30, 0x8FB3CE)
    front = [(-330, -8), (330, -8), (330, 14), (220, 21), (150, 15), (70, 24), (0, 17), (-70, 23)]
    front += [(-150, 14), (-240, 20), (-330, 10)]
    ridge(front, far + 20, 0x86B79A)
    for x0, x1 in ((62, 74), (80, 86), (92, 104), (20, 27)):  # les falaises du Salève
        p.poly(
            [
                (x0, far + 29, 33),
                (x1, far + 29, 32),
                (x1 - 2, far + 29, 43),
                (x0 + 3, far + 29, 42),
            ],
            0xDDE3DF,
        )
    # Le Jet d'eau : la colonne, et le voile de gouttes que la bise rabat sur le côté.
    x = 15
    veil = [
        (0, 60),
        (3, 92),
        (7, 90),
        (12, 78),
        (17, 58),
        (21, 32),
        (22, 12),
        (18, 3),
        (9, 0),
        (1, 0),
    ]
    ridge([(x + dx, z) for dx, z in veil], far + 2, 0xC3DDEF)
    mist = [(0, 60), (2, 94), (5, 92), (9, 78), (12, 56), (13.5, 34), (12, 15), (7, 6), (1, 6)]
    ridge([(x + dx, z) for dx, z in mist], far + 1, 0xE2F0F9)
    column = [
        (-1.2, -2),
        (1.2, -2),
        (2, 40),
        (3.4, 74),
        (4.6, 95),
        (3, 101),
        (0, 99),
        (-1.8, 84),
        (-1.6, 45),
    ]
    ridge([(x + dx, z) for dx, z in column], far, WHITE)
    rng = random.Random(4)
    for cx, cz, size in (
        (-62, 96, 11),
        (38, 122, 9),
        (96, 88, 13),
        (-20, 142, 8),
        (170, 118, 14),
        (-150, 120, 14),
    ):
        for k in range(4):
            dx, r = (
                (k - 1.5) * size * 1.05,
                size * (1 - 0.22 * abs(k - 1.5)) * rng.uniform(0.85, 1.1),
            )
            p.ball(r, (cx + dx, far + 10, cz + rng.uniform(-1, 2)), WHITE, scale=(1.25, 0.5, 0.62))
    return [[p]]


MODELS = {
    "street/ground": lambda: [ground(False), ground(True)],
    "geneva/tree": lambda: [
        tree(1, (0x58B368, 0x6CC174, 0x4AA25C), 2.95),
        tree(2, (0x7CC46A, 0x8FD07A, 0x69B45C), 2.8),
    ],
    "geneva/street-lamp": street_lamp,
    "geneva/tram": tram,
    "geneva/backdrop": backdrop,
    **{
        f"geneva/facade-{name}": (lambda spec=spec: facade(**spec))
        for name, spec in FACADES.items()
    },
}
