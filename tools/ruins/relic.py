"""Small sculpting tools for Ash of the Crown. X increases to the observer's left."""

import sys
from math import cos, radians, sin, tan
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS / "architecture"))
sys.path.insert(0, str(TOOLS / "props"))

from patina import paint
from quarry import Unit
from workshop import Prop


class Relic(Unit):
    def __init__(self, key, ru, en, kind="standing", *, tall=False, light=0, particle="grey"):
        super().__init__("ash_" + key, ru, en, kind, tall=tall, light=light, particle=particle)

    def bbmodel(self):
        self.islands = {island for c in self.cubes for island in c["faces"].values()}
        project = Prop.bbmodel(self, paint)
        # A reader stands to the north. Turn the book and slab painting towards them.
        for src, dst in zip(self.cubes, project["elements"]):
            if src["faces"].get("up", ("",))[0].endswith((".verso", ".recto", ".crown")):
                dst["faces"]["up"]["rotation"] = 180
        return project

    def box(self, *args, **opts):
        super().box(*args, **opts)
        # Give small figurative paintings a finer grid than the surrounding stone.
        faces = self.cubes[-1]["faces"]
        for side, (key, w, h, v) in faces.items():
            if key.partition(".")[2] in {"skull", "recto", "verso", "seal", "crown", "stag"}:
                faces[side] = (key, w * 2, h * 2, v)

    def c(self, name, x, y, z, w, h, d, mat, tilt=0, **opts):
        if tilt:
            assert "rot" not in opts
            opts["rot"] = ("z", tilt)
        self.centered(name, (x, y, z), (w, h, d), mat, **opts)

    def band(self, label, y, h, w, d, mat, *, x=8, z=8, **opts):
        self.c(label, x, y + h / 2, z, w, h, d, mat, **opts)

    def ring(self, label, centre, radius, width, depth, mat, *, axis="z", count=8, start=0, stop=None, **opts):
        """Segmented hollow rim. Alternate depths avoid coincident faces at the joints."""
        i = "xyz".index(axis)
        a, b = (i + 1) % 3, (i + 2) % 3
        assert count in (8, 16)
        step = 360 / count
        length = (radius + width * 0.39) * 2 * tan(radians(step / 2))
        for j in range(start, count if stop is None else stop):
            angle = j * step
            theta = radians(angle)
            xyz, size = list(centre), [0, 0, 0]
            xyz[a] += radius * cos(theta)
            xyz[b] += radius * sin(theta)
            size[i] = depth + 0.035 * (j % 2)
            size[a], size[b] = width, length
            folded = (angle + 45) % 90 - 45
            if (angle - folded) % 180:
                size[a], size[b] = size[b], size[a]
            self.centered(label, xyz, size, mat, rot=(axis, folded), **opts)

    def rose(self, x, y, z, r, mat="gilt", jewel="aqua"):
        """Four points in relief around a cut stone."""
        self.c("Long point", x, y, z, 0.42 * r, 2 * r, 0.38, mat)
        self.c("Short point", x, y, z, 1.65 * r, 0.4 * r, 0.44, mat)
        self.c("Bevel", x, y, z - 0.18, r, r, 0.4, mat, 45)
        self.c("Cabochon", x, y, z - 0.37, 0.63 * r, 0.63 * r, 0.44, jewel, 45)

    def stud(self, x, y, z, mat="gilt", size=0.56):
        self.c("Square nail", x, y, z, size, size, size * 0.6, mat, 45)

    def bars(self, y, h, w, mat, z=8, depth=1):
        for s in (-1, 1):
            self.c("Inset", 8 + s * w / 2, y, z, 0.38, h, depth, mat)
