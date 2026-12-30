"""Génère les modèles 3D du jeu : `python build.py` (tout) ou `python build.py granny tram`."""

import logging
import sys
from pathlib import Path

from toykit import export  # avant les modèles : charge Blender

import arrivals
import boosts
import cairenes
import cairo
import cariocas
import cheese
import ending
import finals
import geneva
import hands
import lake
import lunarians
import moon
import mumbai
import mumbaikars
import newyork
import obstacles
import paris
import parisians
import passages
import pixels
import rio
import stadium
import studio
import tokyo
import tokyoites
import tomb
import treasures

OUT = Path(__file__).resolve().parents[3] / "public" / "assets" / "models"
CITIES = (geneva, newyork, paris, tokyo, mumbai, rio, cairo, moon)
CROWDS = (obstacles, parisians, tokyoites, mumbaikars, cariocas, cairenes, lunarians, finals)
SECRETS = (passages, lake, pixels, studio, stadium, tomb, cheese, treasures)
MODULES = (*CROWDS, boosts, *SECRETS, arrivals, hands, *CITIES, ending)
MODELS = {name: make for module in MODULES for name, make in module.MODELS.items()}


def main(filters):
    logging.disable(logging.INFO)  # l'exporteur glTF est bavard
    for name, make in MODELS.items():
        if filters and not any(f in name for f in filters):
            continue
        path = OUT / f"{name}.glb"
        path.parent.mkdir(parents=True, exist_ok=True)
        export(path, make())
        print(f"{name}.glb  {path.stat().st_size / 1024:.0f} Ko")


if __name__ == "__main__":
    main(sys.argv[1:])
