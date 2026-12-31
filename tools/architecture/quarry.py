"""One-block workshop shared by the masons, glass cutters and armourers."""

from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parents[1] / "props"))

from workshop import Prop
from stonepaint import paint


class Unit(Prop):
    def __init__(self, key, ru, en, kind="stone", *, tall=False, light=0, particle="basalt"):
        super().__init__(key, ru, en, kind, tall=tall, light=light, particle=particle)

    def bbmodel(self):
        return super().bbmodel(paint, alpha=self.mount == "glass")

    def c(self, name, x, y, z, w, h, d, mat, tilt=0, **kwargs):
        self.centered(name, (x, y, z), (w, h, d), mat, rot=("z", tilt) if tilt else None, **kwargs)

    def tier(self, y, height, size, material, name="Course"):
        self.c(name, 8, y + height / 2, 8, size, height, size, material)

    def octagon(self, y, h, r, mat):
        # The corners are recessed one step further at the edge.
        a, b = r * 0.42, r * 0.75
        self.c("Octagonal drum", 8, y + h / 2, 8, r * 2, h, a * 2, mat)
        for k in (-1, 1):
            self.c("Cheek", 8, y + h / 2, 8 + k * (a + b) / 2, 1.76 * r, h, b - a, mat)
            self.c("Cheek", 8, y + h / 2, 8 + k * (r + b) / 2, 1.15 * r, h, r - b, mat)

    def compass(self, name, x, y, z, w, h, d, mat, **kw):
        """Stamp a feature on all four faces of a post."""
        for n in range(4):
            self.c(name, x, y, z, w, h, d, mat, **kw)
            x, z, w, d = 16 - z, x, d, w

    def two(self, name, x, y, z, w, h, d, mat, t=0, **kw):
        for v in (z, 16 - z):
            self.c(name, x, y, v, w, h, d, mat, t, **kw)

    def gem(self, x, y, z, a, d, m, surround="brass"):
        self.c("Lozenge bezel", x, y, z, a, a, d, surround, 45)
        self.c("Faceted stone", x, y, z - 0.19, a * 0.68, a * 0.68, d + 0.06, m, 45)

    def both_gems(self, x, y, z, a, d, m, surround="brass"):
        self.two("Lozenge bezel", x, y, z, a, a, d, surround, 45)
        self.two("Faceted stone", x, y, z - 0.2, a * 0.68, a * 0.68, d + 0.06, m, 45)
