"""Les obstacles du Caire, et le cortège de mariage de son grand final. Mêmes conventions que obstacles.py.

Trois d'entre eux arrivent dans le dos du joueur (`moves: behind`). Leur modèle est donc retourné : son
pare-chocs avant est en y = 0, la voiture s'étend vers le joueur, et on en voit l'arrière.
"""

import math
import random

from cairo import BRASS, GLASSES, TEAK, arabic, hanging_lantern
from newyork import car, wheel
from obstacles import face, person
from palette import *
from street import across, ring, write
from tokyo import circle
from toykit import Part, ground_faces, shade

HAIR = 0x2A2027
PETALS = (0xF39BB0, WHITE, 0xF9D3DC, 0xE83E8C)


def together(part, parts):
    for piece in parts:
        part.join(piece)
    return part


def overtaking(*parts):
    """Vu de dos : tout est tourné vers le fond de la rue."""
    return [part.moved((0, 0, 0), 180) for part in parts]


# ---------------------------------------------------------------------------- ce qui arrive de derrière


def tuktuk():
    """Le tuk-tuk. Il passe partout, y compris là où tu es."""

    def one(roof, paint):
        p = Part("body")
        length = 2.5
        p.cyl(0.24, 0.12, (-0.06, 0.34, 0.24), INK, sides=11, rot=(0, 90, 0))
        for side in (-1, 1):
            p.cyl(0.24, 0.12, (side * 0.38 - 0.06, 2.0, 0.24), INK, sides=11, rot=(0, 90, 0))
        p.box(0.5, 0.62, 0.62, (0, 0.34, 0.36), paint, bevel=0.1, top=(0.7, 0.8))
        p.box(0.9, 1.7, 0.42, (0, 1.6, 0.3), paint, bevel=0.07)
        p.box(0.92, 0.14, 0.72, (0, length - 0.16, 0.44), paint, bevel=0.04)
        for side in (-1, 1):
            p.tube([(side * 0.34, 0.5, 0.95), (side * 0.42, 0.74, 1.62)], 0.028, INK, sides=5)
            p.tube([(side * 0.43, length - 0.2, 1.1), (side * 0.43, length - 0.26, 1.62)], 0.028, INK, sides=5)
        cover = [(0.62, 1.58), (0.8, 1.74), (2.2, 1.8), (2.46, 1.66), (2.5, 1.2), (2.42, 1.2), (2.36, 1.58), (2.1, 1.68), (0.84, 1.62)]
        across(p, cover, 0.95, (0, 0, 0), roof)
        p.box(0.76, 0.3, 0.12, (0, 1.9, 0.72), 0x5B3426, bevel=0.03)
        back = Part("back")  # l'arrière, où l'on met toute sa personnalité
        back.box(0.56, 0.02, 0.24, (0, 0, 1.36), GLASS_DARK)
        for side in (-1, 1):
            back.cyl(0.07, 0.03, (side * 0.34, 0, 0.72), RED, sides=9, rot=(90, 0, 0))
            back.cyl(0.05, 0.03, (side * 0.34, 0, 0.56), 0xF58634, sides=8, rot=(90, 0, 0))
            back.ball(0.055, (side * 0.05, -0.01, 0.9), 0xE83E8C, scale=(1, 0.3, 1))
        back.poly([(-0.1, -0.025, 0.88), (0, -0.025, 0.76), (0.1, -0.025, 0.88)], 0xE83E8C)
        back.box(0.3, 0.02, 0.12, (0, -0.01, 0.5), WHITE)
        back.front(0, 0.54, 0.2, 0.05, INK, y=-0.025)
        for k in range(7):
            back.ball(0.03, (-0.4 + k * 0.133, -0.02, 1.16), GLASSES[k % 6])
        p.join(back.moved((0, length + 0.02, 0), 180))
        driver = person(0x3B78C4, INK, HAIR, skin=SKIN_TAN, at=(0, 1.02), arms=((-0.2, 0.62, 1.0), (0.2, 0.62, 1.0)))[0]
        driver.moved((0, 0, -0.06))
        p.tube([(-0.24, 0.56, 0.98), (0.24, 0.56, 0.98)], 0.024, INK, sides=5)
        return overtaking(p.cull(ground_faces), driver)

    return [one(0xF2B632, 0x262A34), one(0xE2483D, 0x1F4F6B)]


def fridge_scooter():
    """Une livraison express : un scooter, un frère, un frigo."""
    p = Part("body")
    paint = 0xE2483D
    for y in (0.24, 1.5):
        p.cyl(0.24, 0.1, (-0.05, y, 0.24), INK, sides=12, rot=(0, 90, 0))
        p.cyl(0.12, 0.12, (-0.06, y, 0.24), STEEL, sides=9, rot=(0, 90, 0))
    p.box(0.34, 0.08, 0.76, (0, 0.38, 0.28), paint, bevel=0.03, rot=(-12, 0, 0))
    p.ball(0.18, (0, 0.24, 0.46), paint, scale=(0.7, 1.3, 0.8))
    p.box(0.3, 0.7, 0.07, (0, 0.74, 0.26), shade(paint, 0.85))
    p.ball(0.35, (0, 1.4, 0.54), paint, scale=(0.72, 1.25, 0.72), sub=2)
    p.tube([(-0.3, 0.56, 1.12), (0, 0.48, 1.08), (0.3, 0.56, 1.12)], 0.025, INK, sides=5)
    for side in (-1, 1):
        p.cyl(0.055, 0.02, (side * 0.3, 0.46, 1.32), STEEL, sides=8, rot=(90, 0, 0))
        p.tube([(side * 0.24, 0.5, 1.12), (side * 0.3, 0.46, 1.3)], 0.012, STEEL, sides=4)
    rider = Part("rider")
    together(rider, person(0x2FA6A0, 0x4A4F5E, HAIR, skin=SKIN_TAN, at=(0, 0.98), arms=((-0.28, 0.6, 1.1), (0.28, 0.6, 1.1))))
    rider.moved((0, 0, 0.2))
    fridge = Part("fridge")  # bleu glacier, avec ses aimants
    fridge.box(0.66, 0.56, 1.24, (0, 1.6, 0.86), 0xDCEBF0, bevel=0.04)
    door = Part("door")
    door.box(0.62, 0.03, 0.36, (0, 0, 0.84), 0xF3FAFC, bevel=0.01)
    door.box(0.62, 0.03, 0.78, (0, 0, 0.02), 0xF3FAFC, bevel=0.01)
    door.box(0.04, 0.05, 0.22, (0.24, -0.02, 0.9), STEEL)
    door.box(0.04, 0.05, 0.34, (0.24, -0.02, 0.3), STEEL)
    for k, (x, z) in enumerate(((-0.18, 0.6), (-0.02, 0.44), (-0.2, 0.28), (0.06, 0.66), (-0.08, 1.0))):
        door.box(0.09, 0.02, 0.09, (x, -0.02, z), GLASSES[k], bevel=0.01)
    door.box(0.16, 0.012, 0.2, (-0.06, -0.018, 0.12), YELLOW)
    fridge.join(door.moved((0, 1.9, 0.92), 180))
    for z in (1.06, 1.66):  # les tendeurs, purement symboliques
        fridge.box(0.7, 0.6, 0.035, (0, 1.6, z), 0xF58634)
    return [overtaking(p.cull(ground_faces), rider, fridge)]


def wedding_car():
    """La voiture des mariés : des rubans, des casseroles, et la main sur le klaxon."""
    p = car(0xFBF8F1, False)
    p.name = "body"
    length = 4.4
    for vert in p.bm.verts:  # rétroviseurs compris, elle doit tenir dans deux couloirs
        vert.co.x *= 0.92
    flowers = Part("flowers")
    for k in range(11):  # sur le capot et le coffre
        t = k / 10
        flowers.ball(0.1, (-0.7 + 1.4 * t, 0.75 - 0.4 * math.sin(math.pi * t), 0.95), PETALS[k % 4])
        flowers.ball(0.1, (-0.7 + 1.4 * t, length - 0.36, 0.95), PETALS[(k + 1) % 4])
    for side in (-1, 1):
        flowers.tube([(side * 0.1, 0.4, 0.96), (side * 0.7, 1.4, 1.02)], 0.03, 0xE83E8C, sides=4)
        flowers.tube([(side * 0.6, 3.3, 1.44), (side * 0.12, length - 0.3, 0.98)], 0.03, 0xE83E8C, sides=4)
    ring(flowers, (0, 2.5, 1.62), 0.26, 0.05, 0xF2C94C, (90, 0, 12), 14)
    ring(flowers, (0.26, 2.5, 1.62), 0.26, 0.05, 0xF2C94C, (90, 0, -12), 14)
    back = Part("sign")
    back.box(1.2, 0.03, 0.42, (0, 0, 0.94), 0x8E2F5C, bevel=0.01)
    arabic(back, "mabrouk", 0, 0.97, 0.34, WARM, y=-0.03)
    back.ball(0.12, (0, -0.02, 1.42), 0xE83E8C, scale=(1, 0.5, 0.8))  # un gros nœud
    for side in (-1, 1):
        back.ball(0.16, (side * 0.2, -0.02, 1.46), 0xE83E8C, scale=(1.1, 0.4, 0.7), rot=(0, side * -20, 0))
    flowers.join(back.moved((0, length + 0.06, 0), 180))
    cans = Part("cans")
    for k, x in enumerate((-0.5, -0.18, 0.2, 0.52)):
        y = length + 0.34 + 0.16 * (k % 2)
        cans.tube([(x, length, 0.36), (x, y, 0.08)], 0.01, INK, sides=3)
        cans.cyl(0.06, 0.15, (x - 0.07, y + 0.04, 0.065), (0xC9D3DC, 0xE2483D, 0xC9D3DC, 0xF2B632)[k], sides=8, rot=(0, 90, 0))
    return [overtaking(p, flowers, cans)]


# ---------------------------------------------------------------------------- la rue


def bread(p, x, y, z, k=1.0):
    """Une galette de pain baladi, gonflée."""
    p.ball(0.13 * k, (x, y, z), 0xD9A564, scale=(1, 1, 0.42))


def bread_rider():
    """Deux cents pains sur la tête, une main au guidon. Il siffle."""
    y = 0.62
    rider = Part("rider")
    together(rider, person(0xF1E9D8, 0x5C6A7E, HAIR, skin=SKIN_TAN, at=(0, y), arms=((-0.24, y - 0.4, 1.06), (0.3, y - 0.02, 1.76))))
    rider.moved((0, 0, 0.1))
    bike = Part("bike")
    for wy in (0.18, 1.28):
        ring(bike, (0, wy, 0.32), 0.29, 0.03, INK, (0, 90, 0), 14)
        for a in range(0, 180, 60):
            r = math.radians(a)
            bike.tube([(0, wy - 0.28 * math.cos(r), 0.32 - 0.28 * math.sin(r)), (0, wy + 0.28 * math.cos(r), 0.32 + 0.28 * math.sin(r))], 0.008, STEEL, sides=3)
    bike.tube([(0, 0.18, 0.32), (0, 0.27, 1.06)], 0.028, 0x2F6B57, sides=6)
    bike.tube([(0, 0.27, 0.82), (0, 0.66, 0.36), (0, 0.82, 0.86)], 0.03, 0x2F6B57, sides=6)
    bike.tube([(0, 0.3, 0.88), (0, 0.8, 0.86)], 0.026, 0x2F6B57, sides=6)
    bike.tube([(0, 0.66, 0.36), (0, 1.28, 0.32), (0, 0.8, 0.72)], 0.022, 0x2F6B57, sides=6)
    bike.tube([(-0.26, 0.34, 1.1), (0, 0.27, 1.08), (0.26, 0.34, 1.1)], 0.022, STEEL, sides=6)
    tray = Part("tray")  # le plateau de bois, deux mètres de large
    top = 1.98
    for dy in (-0.3, 0, 0.3):
        tray.box(1.92, 0.07, 0.05, (0, y + dy, top), WOOD)
    for k in range(9):
        tray.box(0.05, 0.74, 0.04, (-0.92 + k * 0.23, y, top + 0.04), shade(WOOD, 0.86))
    for layer in range(3):
        nx = 7 - layer
        for i in range(nx):
            for j in range(3 - (layer > 1)):
                bread(tray, (i - (nx - 1) / 2) * 0.26 + 0.02 * ((i * 3 + j) % 3), y - 0.24 + j * 0.25, top + 0.13 + layer * 0.1)
    return [[rider, bike, tray]]


def tawla():
    """Deux messieurs, un plateau de tawla, une chaise de trop. Ne parle à personne, c'est serré."""
    p = Part("table")
    p.box(0.74, 0.56, 0.05, (0, 0.46, 0.62), TEAK, bevel=0.01)
    for sx in (-0.3, 0.3):
        for sy in (0.24, 0.68):
            p.box(0.05, 0.05, 0.62, (sx, sy, 0), TEAK)
    p.box(0.62, 0.42, 0.04, (0, 0.46, 0.67), 0xE0B676)
    for k in range(6):
        x = -0.25 + k * 0.1
        for s, color in ((-1, 0x8E2F2B), (1, INK)):
            base, tip = 0.46 + s * 0.2, 0.46 + s * 0.05
            tri = [(x - 0.04, base, 0.713), (x + 0.04, base, 0.713), (x, tip, 0.713)]
            p.poly(tri if s < 0 else tri[::-1], color)
        p.cyl(0.035, 0.03, (x, 0.32 + 0.28 * (k % 2), 0.713), (WHITE, INK)[k % 2], sides=8)
    players = []
    for side, coat, hair, skin in ((-1, 0x7FB2C9, 0xC9CED4, SKIN_TAN), (1, 0xF1E0BC, HAIR, SKIN_DARK)):
        x, name = side * 0.68, ("player_l", "player_r")[side > 0]
        man = Part(name)
        s = Part("sitter")
        s.lathe([(0.0, 0.5), (0.24, 0.48), (0.235, 0.78), (0.2, 1.04), (0.1, 1.2)], (0, 0, 0), [shade(coat, 0.8), coat, coat, coat], sides=10, scale=(1, 0.8, 1))
        face(s, 0, -0.02, 1.4, 0.21, skin)
        s.ball(0.222, (0, 0.05, 1.47), hair, scale=(1.02, 1, 0.88), sub=2)
        s.box(0.14, 0.03, 0.045, (0, -0.225, 1.33), hair, bevel=0.01)  # une moustache
        for leg in (-1, 1):
            s.tube([(leg * 0.11, 0, 0.56), (leg * 0.12, -0.34, 0.54), (leg * 0.12, -0.36, 0.06)], 0.075, 0x4A4F5E, sides=7)
            s.box(0.13, 0.24, 0.09, (leg * 0.12, -0.42, 0), INK, bevel=0.02)
        s.tube([(-0.2, 0, 1.06), (-0.26, -0.22, 0.82), (-0.08, -0.4, 0.8)], 0.055, coat, sides=6)
        s.tube([(0.2, 0, 1.06), (0.27, -0.2, 0.84), (0.1, -0.44, 0.86 + 0.06 * (side > 0))], 0.055, coat, sides=6)
        s.ball(0.06, (-0.07, -0.42, 0.8), skin)
        s.ball(0.06, (0.09, -0.46, 0.87), skin)
        s.box(0.4, 0.38, 0.05, (0, 0.02, 0.42), 0xE0B676)
        s.box(0.4, 0.04, 0.5, (0, 0.2, 0.46), 0xE0B676)
        for sx in (-0.17, 0.17):
            for sy in (-0.14, 0.18):
                s.box(0.04, 0.04, 0.42, (sx, sy, 0), TEAK)
        man.join(s.moved((x, 0.62, 0), side * -58 + 180 + 180))
        players.append(man)
    glasses = Part("tea")
    for x, gy in ((-0.31, 0.26), (0.31, 0.68)):
        glasses.cyl(0.036, 0.1, (x, gy, 0.67), 0x9E3F1F, r2=0.044, sides=7)
    return [[p.cull(ground_faces), *players, glasses]]


def orange_crates():
    """Des cageots d'oranges, en travers. Il en manque déjà."""
    p, fruit = Part("body"), Part("fruit")
    for k, (x, y, turn) in enumerate(((-0.56, 0.34, 8), (0.02, 0.3, -5), (0.6, 0.38, 12))):
        s = Part("crate")
        for z in (0.03, 0.15, 0.27):
            for sy in (-0.24, 0.24):
                s.box(0.54, 0.03, 0.09, (0, sy, z), WOOD)
            for sx in (-0.26, 0.26):
                s.box(0.03, 0.48, 0.09, (sx, 0, z), shade(WOOD, 0.88))
        for sx in (-0.24, 0.24):
            for sy in (-0.22, 0.22):
                s.box(0.05, 0.05, 0.38, (sx, sy, 0), shade(WOOD, 0.75))
        s.box(0.5, 0.44, 0.02, (0, 0, 0.26), shade(ORANGE, 0.7))
        p.join(s.moved((x, y, 0), turn))
        for i in range(3):
            for j in range(3):
                fruit.ball(0.088, (x - 0.16 + i * 0.16, y - 0.14 + j * 0.14, 0.36 + 0.03 * ((i + j + k) % 2)), (ORANGE, 0xF79A45, 0xF2A21E)[(i + j * 2 + k) % 3])
    for x, y in ((-0.2, -0.02), (0.3, 0.0), (0.92, 0.02)):
        fruit.ball(0.088, (x, y + 0.06, 0.088), ORANGE)
    return [[p.cull(ground_faces), fruit]]


def carpet_line():
    """Les tapis de tout l'immeuble, qui prennent l'air. À hauteur de front."""
    p, rugs, y = Part("body"), Part("rugs"), 0.14
    for side in (-1, 1):
        p.cyl(0.05, 2.5, (side * 1.88, y, 0), TEAK, sides=7)
        p.box(0.36, 0.36, 0.1, (side * 1.88, y, 0), 0x8D979E)
        p.ball(0.08, (side * 1.88, y, 2.52), BRASS)
    p.tube([(-1.88, y, 2.4), (0, y, 2.36), (1.88, y, 2.4)], 0.02, INK, sides=4)
    looks = ((0xB5322A, 0xF1E0BC, 0x1F4F6B), (0x2F6B57, 0xF2B632, 0xB5322A), (0x1F4F6B, 0xF1E0BC, 0xC4613A), (0xC4613A, 0x2FA6A0, 0xF1E0BC))
    for k, (ground_color, light, dark) in enumerate(looks):
        x, w, low = -1.32 + k * 0.88, 0.8, (1.46, 1.52, 1.44, 1.5)[k]
        h = 2.37 - low
        rugs.box(w, 0.03, h, (x, y - 0.03, low), ground_color)
        front = y - 0.05
        rugs.front(x, low + 0.06, w - 0.1, 0.04, light, y=front)
        rugs.front(x, low + h - 0.12, w - 0.1, 0.04, light, y=front)
        for j in range(3):  # des losanges emboîtés
            cz = low + h * (0.25 + 0.25 * j)
            for r, color in ((0.17, light), (0.115, dark), (0.055, light)):
                rugs.poly([(x + r * 1.5 * a, front - 0.002 * (0.2 - r) * 10, cz + r * b) for a, b in circle(4)], color)
        for j in range(8):  # les franges
            rugs.box(0.03, 0.02, 0.06, (x - w / 2 + 0.05 + j * 0.1, y - 0.03, low - 0.055), light)
    return [[p.cull(ground_faces), rugs]]


def juice_seller():
    """Le marchand de jus de tamarin : une fontaine de cuivre sur le ventre, et deux cymbales pour prévenir."""
    parts = person(0xB5322A, 0xF1E9D8, HAIR, skin=SKIN_TAN, shoes=TEAK, arms=("swing", (0.36, -0.24, 1.02)))
    body = parts[0]
    body.lathe([(0.21, 1.6), (0.22, 1.66), (0.18, 1.84), (0.0, 1.86)], (0, 0.03, 0), [0xF2B632, 0xB5322A, 0xB5322A], sides=12)
    body.box(0.3, 0.05, 0.5, (0, -0.17, 0.62), 0x2FA6A0, rot=(-6, 0, 0))
    for k in range(4):
        body.front(0, 0.66 + k * 0.11, 0.26, 0.04, 0xF2B632, y=-0.215 + 0.012 * k)
    jug = Part("jug")
    y = -0.2
    jug.lathe([(0.12, 0.66), (0.22, 0.84), (0.2, 1.04), (0.08, 1.16), (0.1, 1.3), (0.05, 1.36), (0.0, 1.5)], (-0.13, y - 0.06, 0), [BRASS, shade(BRASS, 1.1), BRASS, shade(BRASS, 1.1), BRASS, BRASS], sides=12)
    jug.tube([(-0.32, y - 0.1, 0.94), (-0.4, y - 0.14, 1.1), (-0.42, y - 0.18, 1.2)], 0.024, BRASS, sides=6)
    for k in range(6):
        a = math.radians(-150 + 24 * k)
        jug.ball(0.026, (-0.13 + 0.225 * math.cos(a), y - 0.06 + 0.225 * math.sin(a), 0.86), GLASSES[k])
    for k in range(3):  # les verres à la ceinture
        jug.cyl(0.04, 0.1, (0.1 + 0.09 * k, y - 0.05 + 0.03 * k, 0.78), 0xBFE3EA, r2=0.05, sides=7)
    for dx in (0, 0.05):
        jug.cyl(0.08, 0.012, (0.37 + dx, -0.26, 1.05), 0xF2C94C, sides=10, rot=(0, 78, 0))
    return [[*parts, jug]]


def tea_waiter():
    """Le garçon du café, son plateau suspendu qui se balance. Pas une goutte."""

    def waiter(shirt, skin):
        hand = (0.33, -0.12, 1.42)
        parts = person(shirt, INK, HAIR, skin=skin, arms=("swing", hand))
        body = parts[0]
        body.box(0.34, 0.03, 0.4, (0, -0.19, 0.52), WHITE)
        body.box(0.2, 0.05, 0.34, (-0.28, -0.03, 0.78), WHITE)
        tray = Part("tray")
        x, y, z = 0.32, -0.2, 0.96
        tray.cyl(0.165, 0.025, (x, y, z), BRASS, sides=12)
        for k in range(3):
            a = math.tau * k / 3 + 0.5
            tray.tube([(x + 0.15 * math.cos(a), y + 0.15 * math.sin(a), z + 0.02), (x, y + 0.02, 1.4)], 0.01, BRASS, sides=4)
            tray.cyl(0.035, 0.1, (x + 0.08 * math.cos(a + 1), y + 0.08 * math.sin(a + 1), z + 0.025), (0xB5432A, 0x5B2A1E, 0x7FA84F)[k], r2=0.045, sides=7)
        return [*parts, tray]

    return [waiter(0x3B78C4, SKIN_TAN), waiter(0x8E2F2B, SKIN_DARK)]


def street_kerb():
    """Une bordure de quarante centimètres. Personne n'a jamais su pourquoi."""
    p = Part("body")
    for k in range(6):
        x = -1.25 + k * 0.5
        p.box(0.49, 0.42, 0.4 + 0.02 * (k % 3), (x, 0.26, 0), INK if k % 2 else WHITE, bevel=0.03, rot=(0, 0, (2, -3, 0, 4, -2, 3)[k]))
    rng = random.Random(3)
    for _ in range(12):  # des gravats, au pied
        x, s = rng.uniform(-1.4, 1.4), rng.uniform(0.05, 0.12)
        p.box(s, s, s * 0.7, (x, rng.uniform(-0.04, 0.04) + 0.02, 0), rng.choice((0xD9C9A8, 0xBFAE8C, WHITE)), rot=(0, 0, rng.uniform(0, 90)))
    bloom = Part("flower")  # et une fleur, qui n'a rien demandé
    bloom.tube([(0.5, 0.06, 0), (0.52, 0.03, 0.17)], 0.012, 0x5FA76E, sides=4)
    for a, b in circle(5, 0.042):
        bloom.ball(0.03, (0.52 + a, 0.02, 0.2 + b), 0xF2B632)
    bloom.ball(0.025, (0.52, 0.0, 0.2), 0xC4613A)
    return [[p.cull(ground_faces), bloom]]


# ---------------------------------------------------------------------------- la zaffa


def zaffa_drummer():
    """Un tambourin sur cadre, une veste brodée, et le sourire de quelqu'un payé pour en faire trop."""

    def drummer(vest, skin, tall):
        y = 0.16
        parts = person(WHITE, vest, HAIR, skin=skin, at=(0, y), shoes=INK)
        body = parts[0]
        body.lathe([(0.262, 0.6), (0.24, 0.92), (0.17, 1.18)], (0, y + 0.012, 0), vest, sides=10, scale=(1, 0.8, 1))
        for side in (-1, 1):
            body.box(0.035, 0.03, 0.5, (side * 0.09, y - 0.205, 0.62), BRASS, rot=(-6, 0, 0))
        body.cyl(0.24, 0.09, (0, y, 0.74), 0xE2483D, sides=10, scale=(1, 0.82, 1))
        body.lathe([(0.17, 1.66), (0.14, 1.66 + tall), (0.0, 1.67 + tall)], (0, y + 0.03, 0), 0xB5322A, sides=11)
        drum = Part("drum")
        at = (0.04, -0.12, 1.06)
        drum.cyl(0.27, 0.09, (at[0], at[1] + 0.09, at[2]), WOOD, sides=16, rot=(90, 0, 0))
        drum.cyl(0.255, 0.1, (at[0], at[1] + 0.09, at[2]), CREAM, sides=16, rot=(90, 0, 0))
        for a, b in circle(6, 0.27):
            drum.cyl(0.035, 0.11, (at[0] + a, at[1] + 0.095, at[2] + b), BRASS, sides=7, rot=(90, 0, 0))
        drum.poly([(at[0] + (0.13 if k % 2 else 0.06) * a, at[1] - 0.015, at[2] + (0.13 if k % 2 else 0.06) * b) for k, (a, b) in enumerate(circle(16))], 0x2FA6A0)
        arms = []
        for side, name, hand in ((-1, "l", (-0.2, -0.06, 0.94)), (1, "r", (0.3, -0.18, 1.12))):
            shoulder = (side * 0.215, y, 1.15)
            arm = Part(f"arm_{name}", pivot=shoulder)
            arm.tube([shoulder, (side * 0.37, y - 0.06, 0.96), hand], 0.055, WHITE, sides=7)
            arm.ball(0.07, hand, skin)
            arm.ball(0.072, shoulder, WHITE)
            arms.append(arm)
        legs = [part for part in parts[1:] if part.name.startswith("leg")]
        return [body, *legs, *arms, drum]

    return [drummer(0x1F4F6B, SKIN_TAN, 0.16), drummer(0x8E2F5C, SKIN_DARK, 0.16), drummer(0x2F6B57, SKIN_TAN, 0.16)]


def horn_player():
    """La grande trompette du cortège. Il vise les balcons du quatrième."""
    y = 0.3
    horn_hand = (0.05, y - 0.32, 1.42)
    parts = person(0xF2B632, 0x1F4F6B, HAIR, skin=SKIN_TAN, at=(0, y), shoes=INK, arms=((-0.06, y - 0.3, 1.36), horn_hand))
    body = parts[0]
    body.cyl(0.25, 0.09, (0, y, 0.72), 0xB5322A, sides=10, scale=(1, 0.82, 1))
    body.lathe([(0.17, 1.66), (0.14, 1.82), (0.0, 1.83)], (0, y + 0.03, 0), 0x1F4F6B, sides=11)
    for side in (-1, 1):  # des joues bien gonflées
        body.ball(0.07, (side * 0.13, y - 0.17, 1.41), shade(SKIN_TAN, 1.04))
    horn = Part("horn")
    a, b, c = (0, y - 0.23, 1.4), (0, y - 0.66, 1.56), (0, y - 0.92, 1.68)
    horn.tube([a, b], 0.026, BRASS, sides=7)
    direction = [q - w for q, w in zip(c, b)]
    tilt = math.degrees(math.atan2(math.hypot(direction[0], direction[1]), direction[2]))
    horn.cyl(0.03, 0.3, b, BRASS, r2=0.16, sides=12, rot=(tilt, 0, 0))
    horn.cyl(0.165, 0.02, c, 0xF2C94C, sides=12, rot=(tilt, 0, 0))
    for k in range(4):  # un ruban noué au milieu
        horn.ball(0.045, (0.05 * (-1) ** k, y - 0.46, 1.46 - 0.05 * k), GLASSES[k])
    return [[*parts, horn]]


def lights_garland():
    """Des ampoules et des lanternes, tendues à hauteur de mariée. Tu es plus grand que la mariée."""
    p, row, y = Part("body"), Part("lights"), 0.14
    for side in (-1, 1):
        p.cyl(0.05, 2.5, (side * 1.88, y, 0), WHITE, sides=7)
        p.box(0.36, 0.36, 0.1, (side * 1.88, y, 0), BRASS)
        for k in range(8):
            a = k * 1.3
            p.ball(0.085, (side * 1.88 + 0.08 * math.cos(a), y + 0.08 * math.sin(a), 0.4 + k * 0.28), PETALS[k % 4])
        p.ball(0.1, (side * 1.88, y, 2.56), 0xE83E8C)
    p.tube([(-1.88, y, 2.42), (1.88, y, 2.42)], 0.018, INK, sides=4)
    for k in range(7):
        x = -1.5 + k * 0.5
        long = 6 + 2 * (k % 2)
        for j in range(long):
            row.ball(0.04, (x, y - 0.02, 2.36 - j * 0.115), (WARM, 0xF39BB0, WARM, 0x9CE8D4)[j % 4])
    for k in range(6):
        x = -1.25 + k * 0.5
        hanging_lantern(row, x, y - 0.03, 2.4, 1.15, GLASSES[k], chain=0.16)
    return [[p.cull(ground_faces), row]]


def gift_pile():
    """Les cadeaux. Il y a sept services à thé."""
    p, bows = Part("body"), Part("bows")
    boxes = ((-0.62, 0.32, 0.0, 0.52, 0.32, 0xE83E8C, WHITE), (0.02, 0.28, 0.0, 0.56, 0.26, 0x2FA6A0, 0xF2B632), (0.64, 0.34, 0.0, 0.48, 0.36, 0xF2B632, 0xB5322A), (-0.3, 0.4, 0.3, 0.32, 0.18, 0x7B4FB0, WHITE), (0.3, 0.38, 0.26, 0.28, 0.2, WHITE, 0xE83E8C))
    for k, (x, y, z, w, h, color, ribbon) in enumerate(boxes):
        s, b = Part("gift"), Part("bow")
        s.box(w, w * 0.78, h, (0, 0, 0), color, bevel=0.012)
        s.box(w * 0.16, w * 0.8, h + 0.012, (0, 0, 0), ribbon)
        s.box(w + 0.012, w * 0.14, h + 0.012, (0, 0, 0), ribbon)
        for side in (-1, 1):
            b.ball(0.055, (side * 0.055, 0, h + 0.025), ribbon, scale=(1.3, 0.6, 0.6), rot=(0, side * -24, 0))
        turn = (10, -7, 14, 24, -18)[k]
        p.join(s.moved((x, y, z), turn))
        bows.join(b.moved((x, y, z), turn))
    return [[p.cull(ground_faces), bows]]


MODELS = {
    "obstacles/tuktuk": tuktuk,
    "obstacles/fridge-scooter": fridge_scooter,
    "obstacles/wedding-car": wedding_car,
    "obstacles/bread-rider": bread_rider,
    "obstacles/tawla": tawla,
    "obstacles/orange-crates": orange_crates,
    "obstacles/carpet-line": carpet_line,
    "obstacles/juice-seller": juice_seller,
    "obstacles/tea-waiter": tea_waiter,
    "obstacles/street-kerb": street_kerb,
    "obstacles/zaffa-drummer": zaffa_drummer,
    "obstacles/horn-player": horn_player,
    "obstacles/lights-garland": lights_garland,
    "obstacles/gift-pile": gift_pile,
}
