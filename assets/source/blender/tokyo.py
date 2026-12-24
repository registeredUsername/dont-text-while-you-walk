"""Le décor de Tokyo : immeubles étroits couverts d'enseignes, cerisiers, câbles, et le mont Fuji.

Même profil de rue que les autres villes (voir street.py). Les commerces sont inventés. On roule à
gauche : la file la plus proche va dans le sens du joueur.
"""

import math
import random

from arrivals import BEAM_Z, PILLAR, board, clock, frame, mat
from newyork import bus, wheel
from obstacles import face
from palette import *
from street import CHUNK, ROAD_Z, across, blade, crossing, goods, pavement, ridge, ring, strip, write
from toykit import Part, ground_faces, shade

LANTERN = 0xE8442E
TILE = 0xF1EFEA
WOOD_DARK = 0x6B4330
SAKURA = (0xF9C3D3, 0xF6AEC4, 0xFBD6E0)


def circle(n, r=1.0, start=0.0):
    return [(r * math.cos(2 * math.pi * k / n + start), r * math.sin(2 * math.pi * k / n + start)) for k in range(n)]


# ---------------------------------------------------------------------------- sol


def ground(crosswalk):
    """Bitume clair, bordure blanche, et la bande jaune en relief qui guide les aveugles."""
    walk, line, detail = pavement(90 + crosswalk, paving=(0.88, 0.96), kerb=0xE3E1DC)
    road = Part("road")
    strip(road, 2.8, 9.35, 0, CHUNK, 0xFFFFFF, ROAD_Z)
    paint = ROAD_Z + 0.012
    strip(detail, 1.62, 1.98, 0, CHUNK, 0xE9C23C, 0.008)
    for k in range(42):
        strip(detail, 1.66, 1.94, k * 0.5 + 0.06, k * 0.5 + 0.18, 0xD3A92C, 0.014)
    if crosswalk:
        crossing(detail, WHITE)
    for k in range(6):
        y0 = 0.6 + k * CHUNK / 6
        if not crosswalk or not 6.2 < y0 < 11.6:
            strip(detail, 6.98, 7.1, y0, y0 + 1.9, WHITE, paint)
    strip(detail, 3.05, 3.15, 0, CHUNK, WHITE, paint)
    # Une plaque d'égout décorée : une fleur de cerisier.
    y = 15.6 if crosswalk else 5.2
    disc = lambda r, color, z, n=14: detail.poly([(5.0 + a, y + b, z) for a, b in circle(n, r)], color)
    disc(0.5, 0x5B6A86, paint)
    disc(0.42, 0x7FB4D6, paint + 0.004)
    for a, b in circle(5, 0.2, 0.3):
        detail.poly([(5.0 + a + c, y + b + d, paint + 0.008) for c, d in circle(7, 0.15)], 0xF6AEC4)
    disc(0.08, YELLOW, paint + 0.012, 8)
    return [walk, road, line, detail]


# ---------------------------------------------------------------------------- façades

SHOP, FLOOR = 3.2, 2.7


def panes(b, x, z, w, h, n, rng, frame_color, lit=0.35):
    """Une fenêtre en bandeau, à montants fins."""
    b.box(w + 0.16, 0.08, h + 0.16, (x, -0.02, z - 0.08), frame_color)
    pw = w / n
    for k in range(n):
        glass = WARM if rng.random() < lit else rng.choice((GLASS, GLASS, GLASS_DARK, 0xB5DCEF))
        b.front(x + (k - (n - 1) / 2) * pw, z, pw - 0.07, h, glass, y=-0.07)


def cooler(fine, x, z):
    """Le climatiseur, son grillage et son tuyau."""
    fine.box(0.72, 0.3, 0.5, (x, -0.17, z), 0xDDE1E3)
    fine.cyl(0.17, 0.02, (x - 0.12, -0.32, z + 0.25), 0x8D979E, sides=8, rot=(90, 0, 0))


def scribble(p, x, z, w, h, color, y, rng):
    """Des caractères qu'on n'a pas le temps de lire."""
    n = max(2, round(w / (h * 1.25)))
    for k in range(n):
        cx = x + (k - (n - 1) / 2) * w / n
        for j in range(3):
            p.front(cx + rng.uniform(-0.05, 0.05) * h, z + h * (0.1 + 0.32 * j), h * rng.uniform(0.4, 0.85), h * 0.13, color, y=y)
        p.front(cx + rng.choice((-0.2, 0, 0.2)) * h, z + h * 0.08, h * 0.13, h * 0.84, color, y=y)


def building(seed, width, floors, wall, trim, bands, lit=0.35, coolers=0.3):
    """Un immeuble de rapport d'aujourd'hui : un commerce par étage, une enseigne par commerce."""
    rng = random.Random(seed)
    b, fine = Part("facade"), Part("fine")
    top = SHOP + floors * FLOOR
    b.box(width, 4, top, (0, 2, 0), wall)
    b.box(width, 0.24, 0.3, (0, -0.1, top - 0.1), trim)
    n = max(3, int(width / 1.15))
    for floor in range(floors):
        z = SHOP + floor * FLOOR
        panes(b, 0.12, z + 0.95, width - 1.3, 1.45, n, rng, trim, lit)
        if floor < len(bands) and bands[floor]:
            color, ink = bands[floor]
            b.box(width - 0.9, 0.16, 0.62, (0.12, -0.08, z + 0.14), color)
            scribble(fine, 0.12, z + 0.22, width - 2.0, 0.44, ink, -0.17, rng)
        elif rng.random() < 0.8:
            b.box(width, 0.1, 0.12, (0, -0.05, z + 0.3), trim)
        if rng.random() < coolers:
            cooler(fine, width / 2 - 0.62, z + 0.3)
    for k in range(2):  # sur le toit : citerne et antennes
        x = (-1, 1)[k] * width * 0.24
        b.box(1.4, 1.3, 0.8 + 0.5 * k, (x, 2, top), shade(wall, 0.86))
    return b, fine, top, rng


def finish(b, fine):
    hidden = lambda c, n, area: n.y > 0.9 or ground_faces(c, n) or (abs(n.z) > 0.9 and area < 0.004)
    return [[b.cull(hidden), fine.cull(hidden)]]


def lantern(p, x, y, z, r=0.2, color=LANTERN):
    """Une lanterne en papier : des côtes, deux bagues noires."""
    p.lathe([(r * 0.55, -r * 1.25), (r * 0.94, -r * 0.7), (r, 0), (r * 0.94, r * 0.7), (r * 0.55, r * 1.25)], (x, y, z), [color, shade(color, 1.12), shade(color, 1.12), color], sides=9)
    for dz in (-1.42, 1.22):
        p.cyl(r * 0.6, r * 0.2, (x, y, z + dz * r), INK, sides=9)


def noren(b, x, z, w, color, flaps=4, text=None, y=-0.2):
    """Le rideau fendu, au-dessus de la porte."""
    b.tube([(x - w / 2 - 0.1, y, z), (x + w / 2 + 0.1, y, z)], 0.03, WOOD, sides=5)
    fw = w / flaps
    for k in range(flaps):
        fx = x + (k - (flaps - 1) / 2) * fw
        b.box(fw - 0.05, 0.03, 0.72, (fx, y, z - 0.74), color)
        if text and k < len(text):
            write(b, text[k], fx, z - 0.58, min(0.4, fw * 0.62), WHITE, y=y - 0.02)
        else:
            b.front(fx, z - 0.52, fw * 0.4, 0.3, WHITE, y=y - 0.02)


def ramen():
    """Le comptoir à ramen : bois sombre, rideau rouge, et un bol géant au-dessus de la porte."""
    w = 6.3
    b, fine, top, rng = building(3, w, 3, 0xD8CFC0, 0x8B8178, [(0xB8392F, WHITE), (WHITE, 0x2E5E8C)])
    b.box(w, 0.2, SHOP, (0, -0.1, 0), WOOD_DARK)
    b.front(-0.9, 0.9, 3.4, 1.5, WARM, y=-0.215)
    for k in range(9):  # le treillis
        fine.box(0.05, 0.04, 1.5, (-2.5 + k * 0.4, -0.22, 0.9), WOOD)
    b.box(1.3, 0.04, 2.2, (1.9, -0.22, 0.05), shade(WOOD_DARK, 0.7))
    b.box(1.1, 0.03, 1.5, (1.9, -0.24, 0.55), WARM)
    noren(b, 0.1, 2.62, 5.0, 0xC23B2E, 4, "ラーメン", -0.32)
    for x in (-2.85, 2.95):
        lantern(b, x, -0.4, 2.1, 0.24)
    # Le bol : nouilles, œuf, narutomaki, et des baguettes en l'air.
    x, y, z = 0, -0.95, 3.2
    b.lathe([(0.4, 0), (0.46, 0.1), (0.92, 0.56), (1.06, 0.86), (1.0, 0.86), (0.0, 0.74)], (x, y, z), [0xB8392F, 0xE2483D, WHITE, 0xB8392F, 0xE9A23B], sides=16)
    for k in range(5):
        ring(b, (x - 0.3 + 0.16 * k, y - 0.1 + 0.08 * k, z + 0.82), 0.22, 0.035, 0xF7D774, sides=8)
    b.cyl(0.26, 0.08, (x + 0.48, y - 0.36, z + 0.82), WHITE, sides=10, rot=(18, 0, 0))
    b.cyl(0.13, 0.1, (x + 0.48, y - 0.36, z + 0.82), 0xF5A623, sides=8, rot=(18, 0, 0))
    b.cyl(0.24, 0.07, (x - 0.5, y - 0.3, z + 0.84), WHITE, sides=10, rot=(24, 0, 0))
    b.cyl(0.1, 0.09, (x - 0.5, y - 0.3, z + 0.84), PINK, sides=6, rot=(24, 0, 0))
    for d in (0, 0.14):
        b.tube([(x + 0.1 + d, y + 0.2, z + 0.7), (x + 0.75 + d, y - 0.15, z + 2.2)], 0.035, 0x7A3B2A, sides=5)
    blade(b, "ラ|メン", 2.7, 9.2, 0xC23B2E, 0xFFF3C9, GOLD, 0.66)
    return finish(b, fine)


def konbini():
    """La supérette ouverte jour et nuit. Tout le monde finit là."""
    w = 8.4
    b, fine, top, rng = building(8, w, 4, TILE, 0xB9C2C8, [], lit=0.4, coolers=0.8)
    b.box(w, 0.14, SHOP, (0, -0.07, 0), 0xE9EDEE)
    b.front(-1.0, 0.45, 5.6, 1.95, WARM, y=-0.15)
    for k in range(4):
        b.box(0.07, 0.05, 1.95, (-3.8 + k * 1.87, -0.16, 0.45), 0xC9D1D4)
    goods(fine, "deli", -1.0, 5.2)
    for side in (-1, 1):
        b.box(0.92, 0.04, 2.3, (2.95 + side * 0.48, -0.15, 0.05), 0xBFE3F0)
        b.box(0.04, 0.05, 2.3, (2.95 + side * 0.94, -0.17, 0.05), 0xC9D1D4)
    for z, h, color in ((2.42, 0.2, 0x1F8A70), (2.62, 0.62, WHITE), (3.24, 0.2, 0xF2B632)):
        b.box(w, 0.5, h, (0, -0.25, z), color)
    write(b, "コンビニ 24", -0.3, 2.7, 0.46, 0x1F8A70, y=-0.51)
    for floor in range(4):  # des balcons, une couette qui prend l'air
        z = SHOP + 0.2 + floor * FLOOR + (0.12 if floor == 0 else 0)
        b.box(w - 0.5, 0.75, 0.1, (0, -0.4, z), 0xD5DADC)
        b.box(w - 0.5, 0.05, 0.75, (0, -0.76, z + 0.06), (0xE4E9EA, 0xCBE3EA)[floor % 2])
        if floor % 2:
            fine.box(1.3, 0.12, 0.85, ((-2.2, 1.4)[floor // 2], -0.8, z + 0.02), (0xF3A6B8, 0x9CC8E4)[floor // 2], bevel=0.03)
    blade(b, "24", -3.95, 5.4, 0x1F8A70, WHITE, 0xF2B632, 0.62)
    return finish(b, fine)


PIXEL_CAT = ("01000000010", "01100000110", "01111111110", "11111111111", "11011111011", "11111011111", "01101010110", "00111111100", "00011111000")


def pixel_picture(b, rows, x, z, k, color, y):
    """Un dessin en carrés, comme sur les vieilles bornes."""
    for r, row in enumerate(rows):
        run = 0
        for c, bit in enumerate(row + "0"):
            if bit == "1":
                run += 1
            elif run:
                b.front(x + (c - run / 2 - len(row) / 2) * k, z + (len(rows) - 1 - r) * k, run * k, k, color, y=y)
                run = 0


def claw(b, x, color):
    """Une machine à pince, pleine de peluches qu'on ne gagne jamais."""
    b.box(1.0, 0.7, 0.85, (x, -0.42, 0), color)
    b.box(0.9, 0.6, 1.05, (x, -0.42, 0.85), 0xCDEBF5)
    b.box(1.04, 0.74, 0.34, (x, -0.42, 1.9), color)
    b.front(x, 1.96, 0.7, 0.2, WHITE, y=-0.8)
    for k in range(4):
        b.ball(0.15, (x - 0.3 + k * 0.2, -0.72, 0.98), (PINK, YELLOW, SKY, WHITE)[k])
    b.box(0.34, 0.12, 0.05, (x + 0.1, -0.82, 0.7), INK)
    b.ball(0.05, (x + 0.1, -0.84, 0.8), RED)


def arcade():
    """La salle de jeux, cinq étages de bruit."""
    w = 8.4
    neon = [(0xE8408F, WHITE), None, (0x3BB3E0, WHITE), None]
    b, fine, top, rng = building(15, w, 5, 0x5B4694, 0x8C75CF, neon, lit=0.7, coolers=0.1)
    b.box(w, 0.1, SHOP, (0, -0.05, 0), 0x2B2150)
    b.front(0, 0.1, w - 0.8, 2.3, 0xFFE9F3, y=-0.11)
    for x, color in ((-3.1, 0xE8408F), (-1.75, 0xF2B632), (-0.4, 0x3BB3E0), (0.95, 0x7ACB5B)):
        claw(b, x, color)
    for k in range(3):  # la porte et ses néons
        b.box(1.7 - 0.24 * k, 0.05, 2.5 - 0.16 * k, (2.9, -0.13 - 0.02 * k, 0), (0xE8408F, 0x3BB3E0, 0x2B2150)[k])
    b.box(w, 0.6, 0.75, (0, -0.3, 2.55), 0xE8408F)
    write(b, "GAME CENTER", 0, 2.68, 0.46, 0xFFF3C9, y=-0.61)
    for k in range(17):
        fine.ball(0.055, (-4.0 + k * 0.5, -0.62, 2.55), WARM)
    b.box(3.7, 0.2, 3.1, (0.4, -0.12, SHOP + FLOOR * 3 + 0.55), INK)
    pixel_picture(b, PIXEL_CAT, 0.4, SHOP + FLOOR * 3 + 0.8, 0.29, 0x7CF29A, -0.23)
    blade(b, "ゲ|ム", -3.6, 13.2, 0xF2B632, 0x5B2A86, 0xE8408F, 1.05)
    return finish(b, fine)


def karaoke():
    """Une tour fine : une chanson par étage, toutes en même temps."""
    w = 6.3
    neon = [(0xF2B632, 0x7A2E1E), (0x3FA66B, WHITE), (0x3B78C4, WHITE), (0xE2483D, WHITE), None, (0x9A5FB5, WHITE)]
    b, fine, top, rng = building(23, w, 6, 0xE8E3DA, 0x5E6470, neon, lit=0.75)
    b.box(w, 0.12, SHOP, (0, -0.06, 0), 0xE2483D)
    for side in (-1, 1):
        b.box(0.95, 0.04, 2.3, (side * 0.5, -0.13, 0.05), 0x2B2F3A)
        b.front(side * 0.5, 0.35, 0.7, 1.7, WARM, y=-0.155)
    for x in (-2.2, 2.2):  # les prix, affichés à l'heure
        b.box(1.2, 0.06, 1.8, (x, -0.13, 0.5), 0xFFF3C9)
        write(fine, "390", x, 1.62, 0.36, RED, y=-0.17)
        scribble(fine, x, 1.0, 0.9, 0.3, INK, -0.17, rng)
    b.box(w, 0.7, 0.7, (0, -0.35, 2.5), 0xF2B632)
    write(b, "カラオケ", 0.1, 2.62, 0.48, 0xC2281C, y=-0.71)
    blade(b, "カラオケ", 2.75, 15.6, 0xE2483D, 0xFFE08A, 0xF2B632, 1.0)
    x, z = -1.2, top + 0.1  # le micro du toit
    b.tube([(x + 1.1, 0.6, z), (x, 0.5, z + 1.5)], 0.18, INK, sides=8)
    b.ball(0.62, (x - 0.2, 0.5, z + 1.95), 0xC9D5DF, sub=2)
    b.cyl(0.42, 0.16, (x + 0.02, 0.5, z + 1.42), GOLD, sides=10, rot=(0, -36, 0))
    return finish(b, fine)


def sushi():
    """La maison à sushis : claustra, rideau bleu, et l'enseigne se mangerait presque."""
    w = 6.3
    b, fine, top, rng = building(31, w, 3, 0xF4F0E6, 0x7A5A44, [None, (0x2F4270, WHITE)], coolers=0.5)
    b.box(w, 0.16, SHOP, (0, -0.08, 0), 0xF4F0E6)
    b.box(w, 0.2, 0.5, (0, -0.1, 0), 0x5E6470)
    b.front(-0.9, 0.7, 3.6, 1.7, WARM, y=-0.17)
    for k in range(13):
        fine.box(0.07, 0.06, 1.8, (-2.65 + k * 0.29, -0.2, 0.62), WOOD)
    b.box(1.3, 0.05, 2.2, (2.0, -0.18, 0.05), WOOD_DARK)
    noren(b, 2.0, 2.5, 1.7, NAVY, 2, "スシ", -0.3)
    roof = [(0.1, 0.52), (-1.0, 0.1), (-1.0, 0.0), (0.1, 0.36)]
    across(b, roof, w, (0, 0, 2.7), 0x4F5866)
    for k in range(12):
        fine.box(0.09, 1.1, 0.07, (-2.9 + k * 0.53, -0.45, 2.95), 0x3E4654, rot=(20.9, 0, 0))
    z = 3.45  # un nigiri de trois mètres
    b.box(3.2, 0.9, 0.62, (-0.6, -0.55, z), WHITE, bevel=0.2)
    b.box(3.5, 1.06, 0.42, (-0.6, -0.55, z + 0.56), 0xF58B5B, bevel=0.16)
    for k in range(4):
        b.box(0.12, 1.08, 0.05, (-1.7 + k * 0.72, -0.55, z + 0.95), 0xFBD0B4, rot=(0, 0, 18))
    b.box(0.6, 1.1, 1.0, (0.25, -0.55, z + 0.02), 0x2C4A3A)
    lantern(b, -2.85, -0.45, 2.1, 0.22, WHITE)
    blade(b, "スシ", 2.75, 8.0, NAVY, WHITE, RED, 0.8)
    return finish(b, fine)


def camera():
    """Le magasin d'électronique, et son chat géant qui sort de l'écran."""
    w = 8.4
    b, fine, top, rng = building(44, w, 5, 0xE9ECEF, 0xA4AEB8, [(RED, WHITE), None, None, None, (RED, WHITE)], coolers=0.0)
    b.box(w, 0.12, SHOP, (0, -0.06, 0), 0xC9281E)
    b.front(-0.9, 0.5, 5.6, 1.9, WARM, y=-0.13)
    for k in range(10):  # des téléphones, évidemment
        x, z = -3.4 + (k % 5) * 1.2, 0.72 + 0.86 * (k // 5)
        fine.box(0.36, 0.06, 0.66, (x, -0.18, z), INK, bevel=0.02)
        fine.front(x, z + 0.07, 0.28, 0.5, (SKY, PINK, YELLOW, 0x7CF29A, PURPLE)[k % 5], y=-0.225)
    b.box(1.6, 0.05, 2.3, (3.1, -0.13, 0.05), 0xBFE3F0)
    b.box(w, 0.55, 0.72, (0, -0.28, 2.5), WHITE)
    write(b, "カメラ CAMERA", 0, 2.63, 0.46, 0xC9281E, y=-0.56)
    # L'écran : un chat tricolore, les pattes hors du cadre.
    z0 = SHOP + FLOOR * 1.35
    b.box(5.6, 0.35, 5.0, (-0.8, -0.18, z0), INK)
    b.box(5.3, 0.06, 4.7, (-0.8, -0.38, z0 + 0.15), 0x8FD3F0)
    x, y, z = -0.8, -0.55, z0 + 1.7
    b.ball(1.35, (x, y, z), WHITE, scale=(1.12, 0.5, 0.92), sub=2)
    for side, tint in ((-1, 0xE58A3C), (1, 0x4A3A34)):
        b.prism([(-0.5, 0), (0.5, 0), (0.12 * side, 0.95)], 0.24, (x + side * 0.88, y - 0.1, z + 0.72), tint)
        b.ball(0.72, (x + side * 0.72, y - 0.12, z + 0.55), tint, scale=(1, 0.42, 0.7))
        b.ball(0.23, (x + side * 0.5, y - 0.62, z + 0.1), 0x9ED65B, scale=(1, 0.4, 1.1))
        b.ball(0.13, (x + side * 0.5, y - 0.72, z + 0.1), INK, scale=(0.7, 0.4, 1.4))
        b.ball(0.42, (x + side * 1.3, y - 0.5, z - 1.35), WHITE, scale=(1, 1.3, 0.7))
        for k in range(3):
            fine.box(0.05, 0.1, 0.24, (x + side * 1.3 + (k - 1) * 0.2, y - 1.04, z - 1.5), 0xD8D2CC)
    b.ball(0.13, (x, y - 0.68, z - 0.18), PINK)
    blade(b, "カメラ", 3.55, 13.4, 0xC9281E, WHITE, 0xF2B632, 1.0)
    return finish(b, fine)


def books():
    """La librairie du rez-de-chaussée, et des plantes à tous les balcons."""
    w = 6.3
    b, fine, top, rng = building(52, w, 4, 0xC9D6C3, 0x6B7A68, [], coolers=0.6)
    b.box(w, 0.12, SHOP, (0, -0.06, 0), 0x3F6B57)
    b.front(-0.7, 0.55, 4.2, 1.8, WARM, y=-0.13)
    goods(fine, "book", -0.7, 4.0)
    b.box(0.95, 0.05, 2.25, (2.4, -0.13, 0.05), WOOD)
    b.front(2.4, 0.8, 0.65, 1.2, GLASS, y=-0.165)
    b.box(w, 0.4, 0.62, (0, -0.2, 2.5), CREAM)
    write(b, "本 BOOKS 本", 0, 2.6, 0.4, 0x3F6B57, y=-0.41)
    for floor in range(4):
        z = SHOP + 0.35 + floor * FLOOR
        b.box(w - 0.9, 0.7, 0.1, (0.1, -0.38, z), 0xB7C2B2)
        for k in range(12):
            fine.box(0.05, 0.04, 0.72, (-2.6 + k * 0.49, -0.7, z), 0x6B7A68)
        b.box(w - 0.9, 0.05, 0.06, (0.1, -0.7, z + 0.72), 0x6B7A68)
        for k in range(5):
            if rng.random() < 0.7:
                at = (-2.3 + k * 1.15, -0.5, z + 0.34)
                fine.ball(rng.uniform(0.2, 0.32), at, rng.choice((GREEN, DARK_GREEN, 0x7DB36A)))
    blade(b, "本", -2.75, 6.4, 0x3F6B57, WHITE, GOLD, 0.95)
    return finish(b, fine)


# ---------------------------------------------------------------------------- mobilier


def sakura(seed, height):
    """Un cerisier en fleurs, penché comme sur les cartes postales, et ses pétales par terre."""
    rng = random.Random(seed)
    t, bark = Part("tree"), 0x5E4236
    t.box(1.0, 1.0, 0.03, (0, 0, 0), 0x8C7560)
    t.cyl(0.17, height * 0.55, (0, 0, 0), bark, r2=0.13, sides=7)
    fork = (0, 0, height * 0.52)
    for x, y, z in ((0.55, 0.2, height + 0.2), (-0.6, -0.1, height), (0.05, 0.5, height + 0.5)):
        t.tube([fork, (x * 0.5, y * 0.5, height * 0.8), (x, y, z)], 0.075, bark, sides=5)
    blobs = [(0, 0, 0.95, 0.86), (0.72, 0.2, 0.5, 0.66), (-0.74, 0.1, 0.42, 0.68), (-0.3, -0.5, 0.55, 0.6)]
    blobs += [(0.4, -0.45, 0.8, 0.56), (0.05, 0.4, 1.45, 0.6), (-0.4, 0.4, 1.05, 0.5)]
    for k, (x, y, z, r) in enumerate(blobs):
        spin = [rng.uniform(0, 90) for _ in range(3)]
        t.ball(r, (x, y, height + z - 0.35), SAKURA[k % 3], scale=(1, 1, 0.78), rot=spin)
    for _ in range(26):
        x, y, s = rng.uniform(-1.1, 0.5), rng.uniform(-1.6, 1.6), rng.uniform(0.04, 0.08)
        t.poly([(x - s, y, 0.02), (x, y - s, 0.02), (x + s, y, 0.02), (x, y + s, 0.02)], rng.choice(SAKURA))
    return [t.cull(ground_faces)]


def utility_pole():
    """Le poteau en béton et son plat de câbles. Il se pose une fois par tronçon, câbles compris."""
    p = Part("pole")
    grey = 0xA9ADAE
    p.cyl(0.16, 8.2, (0, 0, 0), grey, r2=0.11, sides=8)
    for k in range(4):  # la bande jaune et noire, au pied
        p.cyl(0.172, 0.2, (0, 0, 0.4 + k * 0.2), YELLOW if k % 2 else INK, sides=8)
    for z in (6.5, 7.2, 7.8):
        p.box(1.5, 0.09, 0.09, (0.1, 0, z), 0x7D8486)
        for x in (-0.5, 0.1, 0.7):
            p.cyl(0.05, 0.14, (x, 0, z + 0.09), WHITE, sides=6)
    for x in (-0.36, 0.42):
        p.cyl(0.26, 0.75, (x, -0.02, 5.5), 0x8C9496, sides=9)
        p.cyl(0.2, 0.1, (x, -0.02, 6.25), 0x7D8486, sides=9)
    half = CHUNK / 2
    sag = lambda y, dip: -dip * (1 - (abs(y) / half - 0.5) ** 2 * 4)
    for x, z, dip in ((-0.5, 6.7, 0.35), (0.7, 6.7, 0.42), (-0.5, 7.4, 0.3), (0.1, 7.4, 0.5), (0.7, 7.4, 0.36), (0.1, 8.0, 0.3), (0.1, 5.2, 0.55)):
        ys = [-half, -half / 2, 0, half / 2, half]
        for a, c in zip(ys, ys[1:]):
            za, zc = z + sag(a, dip), z + sag(c, dip)
            for (x0, z0), (x1, z1) in (((x - 0.02, 0.02), (x + 0.02, -0.02)), ((x - 0.02, -0.02), (x + 0.02, 0.02))):
                quad = [(x0, a, za + z0), (x1, a, za + z1), (x1, c, zc + z1), (x0, c, zc + z0)]
                p.poly(quad, INK)
                p.poly(quad[::-1], INK)
    p.box(0.5, 0.05, 0.9, (0, -0.16, 2.0), 0x2F63A8)  # l'adresse, que personne ne comprend
    write(p, "3-14-7", 0, 2.3, 0.12, WHITE, y=-0.19)
    return [[p.cull(ground_faces)]]


def vending_side(p, y, color, rng):
    """Un distributeur vu de côté : la façade est tournée vers le trottoir (+x)."""
    p.box(0.7, 1.0, 1.85, (0, y, 0), color, bevel=0.03)
    x = 0.356
    quad = lambda y0, y1, z0, z1, tint, lift=0.0: p.poly([(x + lift, y0, z0), (x + lift, y1, z0), (x + lift, y1, z1), (x + lift, y0, z1)], tint)
    quad(y - 0.42, y + 0.42, 0.95, 1.72, 0xEAF6FB)
    for row in range(3):
        for k in range(6):
            cy, cz = y - 0.35 + k * 0.14, 1.0 + row * 0.24
            quad(cy - 0.04, cy + 0.04, cz, cz + 0.17, rng.choice((RED, GREEN, 0xF2B632, BLUE, 0x7A4A2A, PURPLE)), 0.006)
    quad(y - 0.42, y + 0.2, 0.62, 0.86, WHITE)
    quad(y - 0.36, y + 0.36, 0.2, 0.44, INK)


def vending():
    """Deux distributeurs contre le mur : il y en a tous les cinquante mètres."""
    rng = random.Random(4)
    p = Part("machines")
    vending_side(p, 0, 0xE2483D, rng)
    vending_side(p, 1.08, WHITE, rng)
    vending_side(p, 2.16, 0x3B78C4, rng)
    p.box(0.42, 0.42, 0.85, (0.05, 2.98, 0), 0x6B7A85)  # la poubelle à canettes
    for dy in (-0.09, 0.09):
        p.cyl(0.07, 0.02, (0.255, 2.98 + dy, 0.62), INK, sides=8, rot=(0, 90, 0))
    return [[p.cull(ground_faces)]]


def guard_rail():
    """La barrière blanche qui sépare le trottoir de la rue."""
    p = Part("rail")
    for y in (0, 2.4, 4.8):
        p.cyl(0.05, 0.82, (0, y, 0), WHITE, sides=6)
    for z in (0.42, 0.8):
        p.box(0.07, 4.9, 0.07, (0, 2.4, z), WHITE)
    return [[p.cull(ground_faces)]]


def post_box():
    p = Part("box")
    p.cyl(0.06, 0.7, (0, 0.25, 0), 0x8D979E, sides=6)
    p.box(0.52, 0.42, 0.75, (0, 0.25, 0.7), 0xD8392B, bevel=0.03)
    p.box(0.58, 0.48, 0.08, (0, 0.25, 1.43), 0xB52C20, bevel=0.02)
    p.front(0, 1.22, 0.34, 0.06, INK, y=0.03)
    p.front(0, 0.82, 0.3, 0.24, WHITE, y=0.03)
    return [[p.cull(ground_faces)]]


def lamp():
    """Un réverbère, et une guirlande de lanternes qui court le long du trottoir."""
    p = Part("lamp")
    iron = 0x4A5563
    p.cyl(0.11, 0.3, (0, 0, 0), iron, r2=0.08, sides=8)
    p.cyl(0.05, 3.9, (0, 0, 0.3), iron, sides=6)
    p.cyl(0.17, 0.4, (0, 0, 4.15), WARM, r2=0.13, sides=8)
    p.cyl(0.24, 0.14, (0, 0, 4.55), iron, r2=0.05, sides=8)
    for k in range(5):
        y = -2.4 + k * 1.2
        lantern(p, 0, y, 3.66 - 0.05 * abs(k - 2), 0.17, LANTERN if k % 2 else WHITE)
    p.box(0.02, 5.6, 0.02, (0, 0, 3.96), INK)
    return [[p.cull(ground_faces)]]


# ---------------------------------------------------------------------------- véhicules


def both_ways(make, length):
    """Une voiture vue de face, puis garée dans l'autre sens : on en voit l'arrière."""
    return [[make().cull(ground_faces)], [make().moved((0, length, 0), 180).cull(ground_faces)]]


def kei_truck():
    """La camionnette de poche, chargée de cagettes."""
    p = Part("truck")
    for y in (0.55, 2.6):
        for side in (-1, 1):
            wheel(p, side * 0.62, y, 0.28)
    p.box(1.4, 1.25, 1.42, (0, 0.64, 0.36), WHITE, bevel=0.1, top=(0.92, 0.8))
    p.front(0, 1.08, 1.1, 0.5, GLASS_DARK, y=0.06)
    p.box(1.42, 0.08, 0.16, (0, 0.0, 0.36), 0x9AA3AB)
    for side in (-1, 1):
        p.cyl(0.11, 0.05, (side * 0.48, 0.03, 0.72), 0xFFF6D6, sides=10, rot=(90, 0, 0))
    p.box(1.42, 2.1, 0.12, (0, 2.3, 0.56), 0xB9C2C8)
    for side in (-1, 1):
        p.box(0.05, 2.1, 0.32, (side * 0.7, 2.3, 0.66), WHITE)
    p.box(1.42, 0.05, 0.32, (0, 3.33, 0.66), WHITE)
    for k in range(4):
        x, y = -0.33 + 0.66 * (k % 2), 1.75 + 0.95 * (k // 2)
        p.box(0.6, 0.85, 0.34, (x, y, 0.7), WOOD)
        for j in range(4):
            p.ball(0.14, (x - 0.15 + 0.3 * (j % 2), y - 0.2 + 0.4 * (j // 2), 1.06), (GREEN, ORANGE, RED, 0xF1E38A)[k])
    face(p, 0.3, 0.42, 1.3, 0.15, SKIN)
    return p


def tokyo_taxi(paint):
    """Le taxi, haut et carré."""
    p = Part("taxi")
    length, half = 4.3, 0.84
    for y in (0.78, length - 0.8):
        for side in (-1, 1):
            wheel(p, side * 0.78, y, 0.32)
    p.box(half * 2, length, 0.62, (0, length / 2, 0.3), paint, bevel=0.1)
    cabin = [(0.95, 0), (1.5, 0.66), (3.85, 0.7), (4.2, 0.0)]
    across(p, cabin, 1.52, (0, 0, 0.9), GLASS_DARK)
    across(p, [(1.45, 0.62), (3.88, 0.66), (3.85, 0.76), (1.52, 0.72)], 1.58, (0, 0, 0.9), paint)
    for side in (-1, 1):
        for y in (1.24, 2.45, 3.5):
            p.box(0.05, 0.1, 0.62, (side * 0.76, y, 0.92), paint)
        p.box(0.34, 0.06, 0.14, (side * 0.56, 0.0, 0.66), 0xFFF6D6)
        p.box(0.12, 0.06, 0.4, (side * 0.76, length, 0.55), RED)
        p.poly([(side * (half + 0.004), y, z) for y, z in ((0.9, 0.62), (3.6, 0.62), (3.6, 0.7), (0.9, 0.7))][:: side], GOLD)
    p.box(half * 2 - 0.3, 0.06, 0.14, (0, -0.01, 0.44), 0xC7D0D8)
    p.box(0.5, 0.26, 0.2, (0, 2.0, 1.66), 0xFFF3C9, bevel=0.04)
    write(p, "TAXI", 0, 1.71, 0.11, INK, y=1.86)
    face(p, 0.34, 1.75, 1.22, 0.14, SKIN)
    return p


# ---------------------------------------------------------------------------- horizon


def backdrop():
    """Le bout de la rue : le Fuji et sa neige, une forêt de tours, et un train suspendu."""
    p = Part("backdrop")
    far = 300
    rng = random.Random(9)
    x = 16
    # Le volcan : un cône doux, sa neige en dents, son ombre d'un côté.
    slope = [(-150, -8), (-104, 14), (-66, 42), (-38, 76), (-20, 106), (-13, 114)]
    peak = [(x + a, z) for a, z in slope] + [(x - a, z) for a, z in slope[::-1]]
    ridge(p, peak, far + 40, 0x7F93BF)
    ridge(p, [(x + 13, 114), (x + 20, 106), (x + 38, 76), (x + 66, 42), (x + 104, 14), (x + 150, -8), (x + 40, -8), (x + 26, 40), (x + 8, 84)], far + 39, 0x6F83B0)
    snow = [(x - 13, 114), (x + 13, 114), (x + 20, 106), (x + 34, 82), (x + 25, 88), (x + 19, 70), (x + 10, 86), (x + 2, 66), (x - 6, 84), (x - 15, 68), (x - 22, 88), (x - 33, 81), (x - 20, 106)]
    ridge(p, snow, far + 38, WHITE)
    ridge(p, [(x + 13, 114), (x + 20, 106), (x + 34, 82), (x + 25, 88), (x + 19, 70), (x + 10, 86), (x + 5, 100)], far + 37, 0xDCE6F4)
    for cx, cz, half in ((x - 70, 62, 34), (x + 82, 52, 40), (x - 4, 38, 30)):  # des écharpes de brume
        ridge(p, [(cx - half, cz), (cx + half, cz + 1), (cx + half * 0.7, cz + 5), (cx - half * 0.6, cz + 6)], far + 30, 0xF3F0F2)
    # Les tours, en deux rangs. Au milieu, on laisse voir la montagne.
    for row, (tones, low, high) in enumerate((((0xB9C6DC, 0xC6CFE0, 0xAFBDD6), 26, 74), ((0x93A7C8, 0xA3B4D0, 0x8A9DC0), 12, 44))):
        left = -210
        while left < 230:
            w, h = rng.uniform(11, 22), rng.uniform(low, high)
            y = far + 24 - row * 10
            if left + w < x - 34 + row * 8 or left > x + 34 - row * 8:
                tone = rng.choice(tones)
                ridge(p, [(left, -8), (left + w, -8), (left + w, h), (left, h)], y, tone)
                if rng.random() < 0.4:
                    ridge(p, [(left + w * 0.44, h), (left + w * 0.56, h), (left + w * 0.52, h + 14), (left + w * 0.48, h + 14)], y, tone)
                for k in range(int(h // 9)):
                    ridge(p, [(left + 2, k * 9 + 3), (left + w - 2, k * 9 + 3), (left + w - 2, k * 9 + 6), (left + 2, k * 9 + 6)], y - 0.6, shade(tone, 1.1))
            left += w + rng.uniform(0, 3)
    # La voie suspendue au travers de la rue, et son train vert.
    ridge(p, [(-160, 15), (170, 15), (170, 20), (-160, 20)], far - 8, 0x8E9AA8)
    for k in range(9):
        cx = -140 + k * 36
        ridge(p, [(cx, -8), (cx + 5, -8), (cx + 5, 15), (cx, 15)], far - 7.5, 0x7D8998)
    ridge(p, [(-66, 20), (74, 20), (74, 30), (-66, 30)], far - 9, 0xE4E9EA)
    ridge(p, [(-66, 21.5), (74, 21.5), (74, 24), (-66, 24)], far - 9.6, 0x6FB53F)
    for k in range(17):
        cx = -62 + k * 8
        ridge(p, [(cx, 25), (cx + 5, 25), (cx + 5, 28.6), (cx, 28.6)], far - 9.6, 0x5C7690)
    for cx, cz, size in ((-92, 132, 13), (102, 146, 12), (160, 112, 14), (-168, 118, 13)):
        for k in range(4):
            r = size * (1 - 0.22 * abs(k - 1.5)) * rng.uniform(0.85, 1.1)
            p.ball(r, (cx + (k - 1.5) * size * 1.05, far + 20, cz + rng.uniform(-1, 2)), WHITE, scale=(1.3, 0.5, 0.45))
    beacon = Part("beacon")  # le soir : les bureaux encore allumés, et les feux rouges des tours
    for _ in range(150):
        cx, cz = rng.uniform(-200, 220), rng.uniform(2, 50)
        if x - 32 < cx < x + 32 and cz > 14:
            continue
        beacon.poly([(cx - 0.9, far - 1, cz - 0.7), (cx + 0.9, far - 1, cz - 0.7), (cx + 0.9, far - 1, cz + 0.7), (cx - 0.9, far - 1, cz + 0.7)], rng.choice((0xFFE9A8, 0xFFD36B, 0xBFE8FF)))
    for k in range(17):
        cx = -62 + k * 8
        beacon.poly([(cx, far - 10, 25), (cx + 5, far - 10, 25), (cx + 5, far - 10, 28.6), (cx, far - 10, 28.6)], 0xFFE08A)
    for k in range(12):
        cx, cz = -190 + k * 35, rng.uniform(56, 78)
        if abs(cx - x) > 40:
            beacon.poly([(cx + 1.3 * a, far - 1, cz + 1.3 * b) for a, b in circle(6)], 0xFF4A3D)
    return [[p, beacon]]


# ---------------------------------------------------------------------------- arrivées


def capsule():
    """L'hôtel-capsule : des hublots allumés, empilés de chaque côté."""
    p = Part("gate")
    shell, teal = 0xEEF1F2, 0x2FA6A0
    for side in (-1, 1):
        p.box(0.9, 1.6, BEAM_Z + 0.1, (side * (PILLAR + 0.22), 0.8, 0), shell, bevel=0.04)
        for row in range(3):
            z = 0.5 + row * 0.86
            p.cyl(0.38, 0.06, (side * (PILLAR + 0.22), 0.02, z), teal, sides=16, rot=(90, 0, 0))
            p.cyl(0.3, 0.08, (side * (PILLAR + 0.22), 0.02, z), WARM if (row + side) % 3 else 0x24304A, sides=16, rot=(90, 0, 0))
            p.box(0.5, 0.03, 0.05, (side * (PILLAR + 0.22), -0.04, z - 0.43), STEEL)
    p.box(2 * PILLAR + 1.4, 1.7, 0.26, (0, 0.8, BEAM_Z), shell)
    board(p, "CAPSULE", teal, WHITE, w=3.7, trim=WHITE)
    for k in range(3):  # sur le toit : trois capsules, dont une occupée
        x = (k - 1) * 1.3
        p.cyl(0.55, 1.5, (x, 1.55, BEAM_Z + 1.75), shell, sides=14, rot=(90, 0, 0))
        p.cyl(0.42, 0.06, (x, 0.05, BEAM_Z + 1.75), WARM if k != 1 else 0x24304A, sides=14, rot=(90, 0, 0))
        if k == 1:
            for i, s in enumerate((0.1, 0.15, 0.2)):  # quelqu'un dort
                write(p, "Z", x + 0.2 + 0.32 * i, BEAM_Z + 2.35 + 0.28 * i, s * 1.8, teal, y=0.0)
        else:
            face(p, x, -0.02, BEAM_Z + 1.68, 0.2, SKIN)
    mat(p, teal, 2.4)
    return p


def station():
    """La gare : 8 h 14 pile, et le nez du train qui attend."""
    p = Part("gate")
    green = 0x2E9C5C
    frame(p, 0x8E9AA8, 0x5E6A78, base=IRON)
    p.box(3.86, 0.16, 1.02, (0, 0.2, BEAM_Z + 0.22), 0x5E6A78)
    p.box(3.7, 0.16, 0.86, (0, 0.12, BEAM_Z + 0.3), WHITE)
    p.box(3.7, 0.17, 0.16, (0, 0.115, BEAM_Z + 0.36), green)
    p.box(0.3, 0.18, 0.16, (0, 0.11, BEAM_Z + 0.36), 0xF58634)
    write(p, "TOKYO", 0, BEAM_Z + 0.6, 0.46, INK, y=0.03)
    # Le train à grande vitesse, au-dessus.
    z = BEAM_Z + 1.42
    nose = [(-2.0, 0.1), (-1.9, 0.42), (-1.0, 0.8), (0.2, 1.02), (2.1, 1.05), (2.1, 0.0), (-1.6, 0.0)]
    p.prism(nose, 0.9, (0, 0.05, z), 0x2F9E8E, side=0x2F9E8E)
    p.prism([(-1.98, 0.08), (-1.6, 0.0), (2.1, 0.0), (2.1, 0.34), (-1.6, 0.34)], 0.96, (0, 0.02, z), WHITE)
    p.prism([(-1.92, 0.34), (2.1, 0.34), (2.1, 0.43), (-1.86, 0.43)], 0.98, (0, 0.01, z), 0xE8408F)
    p.prism([(-0.95, 0.56), (-0.2, 0.82), (0.05, 0.82), (0.05, 0.56)], 0.98, (0, 0.01, z), 0x24304A)
    for k in range(5):
        p.front(0.45 + k * 0.36, z + 0.58, 0.22, 0.22, WARM, y=0.03)
    clock(p, 0, z + 1.6, 0.44, 8, 14)
    p.box(0.1, 0.1, 0.3, (0, 0.2, z + 1.02), IRON)
    for side in (-1, 1):
        p.front(side * PILLAR, 0.5, 0.2, 1.9, green, y=-0.01)
    p.box(3, 0.4, 0.02, (0, -0.3, 0), 0xE9C23C)  # la ligne jaune à ne pas dépasser
    for k in range(14):
        p.cyl(0.05, 0.03, (-1.36 + k * 0.21, -0.3, 0.02), 0xD3A92C, sides=6)
    return p


def karaoke_gate():
    """Le karaoké : un micro géant, des néons, des notes qui s'échappent."""
    p = Part("gate")
    pink, night = 0xE8408F, 0x3A2A6B
    frame(p, night, night, w=0.4, base=INK)
    for side in (-1, 1):
        for k in range(8):
            p.front(side * PILLAR, 0.3 + k * 0.32, 0.26, 0.09, (pink, YELLOW, 0x3BB3E0)[k % 3], y=-0.01)
    p.box(4.1, 0.2, 1.1, (0, 0.18, BEAM_Z + 0.24), YELLOW)
    p.box(3.9, 0.2, 0.92, (0, 0.1, BEAM_Z + 0.33), 0xC2281C)
    write(p, "カラオケ", 0, BEAM_Z + 0.47, 0.64, 0xFFF3C9, y=-0.01)
    for k in range(15):
        for z in (BEAM_Z + 0.27, BEAM_Z + 1.3):
            p.ball(0.05, (-1.96 + k * 0.28, 0.06, z), WARM)
    z = BEAM_Z + 1.5  # le micro
    p.tube([(0.9, 0.2, z), (-0.3, 0.2, z + 1.05)], 0.2, INK, sides=10)
    p.cyl(0.33, 0.16, (-0.28, 0.2, z + 1.0), GOLD, sides=12, rot=(0, -49, 0))
    p.ball(0.46, (-0.62, 0.2, z + 1.32), 0xC9D5DF, sub=2)
    for x, dz, color in ((-1.6, 0.7, pink), (1.5, 1.2, 0x3BB3E0), (1.9, 0.5, YELLOW)):
        p.ball(0.14, (x, 0.15, z + dz), color, scale=(1.2, 0.6, 0.9))
        p.box(0.05, 0.05, 0.5, (x + 0.13, 0.15, z + dz), color)
        p.box(0.26, 0.05, 0.12, (x + 0.24, 0.15, z + dz + 0.42), color, rot=(0, 24, 0))
    mat(p, 0xC2281C, 2.6)
    return p


gate = lambda make: lambda: [[make().cull(ground_faces)]]

MODELS = {
    "tokyo/ground": lambda: [ground(False), ground(True)],
    "tokyo/sakura": lambda: [sakura(5, 2.7), sakura(12, 2.95)],
    "tokyo/pole": utility_pole,
    "tokyo/vending": vending,
    "tokyo/rail": guard_rail,
    "tokyo/post-box": post_box,
    "tokyo/lamp": lamp,
    "tokyo/kei-truck": lambda: both_ways(kei_truck, 3.4),
    "tokyo/taxi": lambda: [
        *both_ways(lambda: tokyo_taxi(0x2C3350), 4.3),
        *both_ways(lambda: tokyo_taxi(0xF2B632), 4.3),
    ],
    "tokyo/bus": lambda: bus(0x3E8E5A, "01"),
    "tokyo/backdrop": backdrop,
    "tokyo/facade-ramen": ramen,
    "tokyo/facade-konbini": konbini,
    "tokyo/facade-arcade": arcade,
    "tokyo/facade-karaoke": karaoke,
    "tokyo/facade-sushi": sushi,
    "tokyo/facade-camera": camera,
    "tokyo/facade-books": books,
    "arrivals/capsule": gate(capsule),
    "arrivals/station": gate(station),
    "arrivals/karaoke": gate(karaoke_gate),
}
