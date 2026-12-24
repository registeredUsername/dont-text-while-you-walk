"""Les boosts à ramasser, et le guidon de la trottinette. Mêmes conventions que obstacles.py."""

import math

from palette import *
from toykit import Part, shade


def airplane():
    """Mode avion : le pictogramme, en relief."""
    p = Part("body")
    half = [(0, 0.36), (0.055, 0.3), (0.06, 0.12), (0.37, -0.08), (0.37, -0.17), (0.06, -0.07)]
    half += [(0.045, -0.25), (0.15, -0.33), (0.15, -0.4), (0, -0.35)]
    outline = half + [(-x, z) for x, z in half[-2:0:-1]]
    big = [(x * 1.1, z * 1.1) for x, z in outline]
    p.prism(big, 0.13, (0, -0.065, 1.2), ORANGE, side=shade(ORANGE, 0.72))
    return [[p]]


def espresso():
    """Double expresso : deux tasses empilées."""
    p = Part("body")
    cup, coffee = WHITE, 0x5A3422
    p.lathe([(0.0, 0.86), (0.3, 0.9), (0.32, 0.93), (0.0, 0.92)], (0, 0, 0), [cup, cup, shade(cup, 0.9)])
    for z, r in ((0.93, 0.2), (1.2, 0.2)):
        profile = [(r * 0.62, z), (r * 0.95, z + 0.1), (r * 1.06, z + 0.26), (r * 0.92, z + 0.26), (r * 0.9, z + 0.21), (0, z + 0.21)]
        p.lathe(profile, (0, 0, 0), [cup, RED if z < 1 else TEAL, cup, coffee, coffee], sides=12)
        handle = [(r * 0.95, 0, z + 0.2), (r * 1.6, 0, z + 0.2), (r * 1.6, 0, z + 0.07), (r * 0.9, 0, z + 0.06)]
        p.tube(handle, 0.028, cup, sides=5)
    for x, z, r in ((-0.05, 1.58, 0.05), (0.05, 1.7, 0.04), (-0.02, 1.8, 0.028)):
        p.ball(r, (x, 0, z), 0xF2ECE2)
    return [[p]]


def scooter():
    """La trottinette, de trois quarts pour qu'on la reconnaisse de loin."""
    p = Part("body")
    frame, z = TEAL, 0.32
    p.box(0.18, 0.86, 0.06, (0, 0.05, z), INK, bevel=0.02)
    p.box(0.14, 0.7, 0.012, (0, 0.08, z + 0.06), frame)
    for y in (-0.5, 0.52):
        p.cyl(0.13, 0.07, (-0.035, y, z - 0.03), INK, sides=12, rot=(0, 90, 0))
        p.cyl(0.06, 0.09, (-0.045, y, z - 0.03), YELLOW, sides=8, rot=(0, 90, 0))
    p.box(0.12, 0.26, 0.03, (0, 0.52, z + 0.12), frame, rot=(-14, 0, 0))
    p.tube([(0, -0.46, z + 0.02), (0, -0.34, z + 0.95)], 0.035, frame, sides=8)
    p.tube([(-0.27, -0.34, z + 0.95), (0.27, -0.34, z + 0.95)], 0.026, IRON, sides=7)
    for side in (-1, 1):
        p.tube([(side * 0.17, -0.34, z + 0.95), (side * 0.3, -0.34, z + 0.95)], 0.042, RED, sides=8)
    p.box(0.1, 0.05, 0.1, (0, -0.4, z + 0.72), WARM, bevel=0.015)
    return [[p.moved((0, 0, 0), 34)]]


def handlebar():
    """Le guidon vu par celui qui roule. Origine : le milieu de la barre."""
    p = Part("handlebar")
    p.tube([(-0.36, 0.02, 0.02), (-0.2, 0, 0), (0.2, 0, 0), (0.36, 0.02, 0.02)], 0.02, IRON, sides=8)
    for side in (-1, 1):
        p.tube([(side * 0.23, 0, 0.0), (side * 0.37, 0.02, 0.022)], 0.031, RED, sides=9)
        p.ball(0.033, (side * 0.375, 0.021, 0.023), RED)
        p.tube([(side * 0.2, 0.02, -0.01), (side * 0.32, 0.075, -0.012)], 0.009, STEEL, sides=5)
    p.tube([(0, 0, 0), (0, 0.22, -0.7)], 0.034, TEAL, sides=9)
    p.cyl(0.05, 0.08, (0, 0, -0.045), TEAL, sides=9)
    p.box(0.13, 0.03, 0.08, (0, -0.02, 0.015), INK, bevel=0.012, rot=(-40, 0, 0))
    p.box(0.1, 0.012, 0.055, (0, -0.036, 0.034), 0x7CF29A, rot=(-40, 0, 0))
    p.lathe([(0.032, 0), (0.03, 0.02), (0.0, 0.036)], (-0.13, 0, 0.018), GOLD, sides=10)  # la sonnette
    return [[p]]


MODELS = {
    "obstacles/airplane": airplane,
    "obstacles/espresso": espresso,
    "obstacles/scooter": scooter,
    "player/handlebar": handlebar,
}
