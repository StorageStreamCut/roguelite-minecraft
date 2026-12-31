"""Four Oaths: shared export paths. Run masters.py to build all four models."""

import json, base64, uuid, random, math
from pathlib import Path
from PIL import Image, ImageDraw

A = Path("src/main/resources/assets/lastcitadel")
art = Path("art/classes")
geo = A / "figures/classes"
tex = A / "textures/entity/classes"
ui = A / "textures/gui/classes"
for d in (art, geo, tex, ui):
    d.mkdir(parents=True, exist_ok=True)


def sub(a, b):
    return [round(x - y, 4) for x, y in zip(a, b)]
