"""Blockbench Java-block authoring helpers. North is -Z, 16 units = one metre."""
from base64 import b64encode
from io import BytesIO
from math import ceil
from uuid import NAMESPACE_URL, uuid5

from PIL import Image, ImageOps

from pigments import paint, SPECIAL

SIDES = {"north": (0, 1), "south": (0, 1), "west": (2, 1), "east": (2, 1),
         "up": (0, 2), "down": (0, 2)}


def uid(key):
    return str(uuid5(NAMESPACE_URL, "lastcitadel:props/" + key))


def tidy(n):
    return int(n) if n == int(n) else round(n, 5)


def padded(image, p):
    """Extrude edge pixels into gutters to keep mipmaps out of neighbouring UVs."""
    w, h = image.size
    out = ImageOps.expand(image, p)
    for x, u in ((0, 0), (p+w, w-1)):
        out.paste(image.crop((u, 0, u+1, h)).resize((p, h)), (x, p))
    for y, v in ((0, p), (h+p, h+p-1)):
        out.paste(out.crop((0, v, w+2*p, v+1)).resize((w+2*p, p)), (0, y))
    return out


def pack(keys, painter=paint, *, alpha=False):
    pad = 4
    for side in (128, 256, 512, 1024):
        x = y = row = 0
        rect = {}
        for key in sorted(keys, key=lambda a: (-a[2], -a[1], a[0], a[3])):
            _, w, h, _ = key
            if x + w + 2*pad > side:
                y += row
                x = row = 0
            if y + h + 2*pad > side:
                break
            rect[key] = [x+pad, y+pad, x+pad+w, y+pad+h]
            x += w+pad*2
            row = max(row, h+pad*2)
        else:
            image = Image.new("RGBA" if alpha else "RGB", (side, side), "#38252a")
            for key, (x, y, _, _) in rect.items():
                image.paste(padded(painter(*key), pad), (x-pad, y-pad))
            png = BytesIO()
            image.save(png, "PNG", optimize=True)
            return side, rect, b64encode(png.getvalue()).decode()
    raise ValueError("atlas overflow")


class Prop:
    def __init__(self, key, ru, en, mount="floor", *, tall=False, light=0, gui=1, particle="walnut"):
        self.key = key
        self.ru, self.en = ru, en
        self.mount, self.tall, self.light = mount, tall, light
        self.gui = gui
        self.particle = particle
        self.cubes = []
        self.groups = {}
        self.islands = set()
        self.group("Frame")

    def group(self, name):
        self.current = name
        self.groups.setdefault(name, [])

    def box(self, name, start, end, mat, *, rot=None, origin=None, faces=None, omit=(), lit=False, v=0):
        """One solid cuboid. rot = (axis, degrees) in Minecraft's signed rotation system."""
        a, b = [list(map(tidy, p)) for p in (start, end)]
        dims = [j-i for i, j in zip(a, b)]
        assert all(s > 0 for s in dims), (name, a, b)
        assert all(-16 <= s <= 32 for s in a+b), (self.key, name, a, b)
        pivot = list(map(tidy, origin or [(i+j)*.5 for i,j in zip(a,b)]))
        rotation = [0, 0, 0]
        if rot:
            assert rot[1] in (0, 22.5, 45, -22.5, -45)
            rotation["xyz".index(rot[0])] = rot[1]
        cut = {}
        for direction, (i,j) in SIDES.items():
            if direction in omit:
                continue
            material = (faces or {}).get(direction, mat)
            density = 4 if material in SPECIAL else 3
            width, height = (max(3, ceil(round(dims[k]*density, 4))) for k in (i, j))
            variant = v % 4 if material in ("oak", "pine", "walnut", "bog", "inlay") else 0
            island = (material, width, height, variant)
            self.islands.add(island)
            cut[direction] = island
        identifier = uid(f"{self.key}/{self.current}/{len(self.cubes)}/{name}")
        self.groups[self.current].append(identifier)
        self.cubes.append(dict(type="cube", uuid=identifier, name=name, origin=pivot,
                               rotation=rotation, shade=not lit, box_uv=False, faces=cut,
                               **{"from": a, "to": b}))

    def centered(self, name, xyz, size, mat, **kwargs):
        self.box(name, [x-s/2 for x, s in zip(xyz, size)], [x+s/2 for x, s in zip(xyz, size)], mat, **kwargs)

    def disc(self, name, x, y, z, diameter, height, mat, **kwargs):
        """Stepped round rim from a central plank and narrower cheeks."""
        # Clip the four corners in steps; the edge reads clearly even at a distance.
        r = diameter * .5
        a = round(r*.46, 4)
        b = round(r*.78, 4)
        self.box(name, (x-r,y,z-a), (x+r,y+height,z+a), mat, **kwargs)
        for k in (-1, 1):
            for d0,d1,hw in ((a,b,b), (b,r,a)):
                z1,z2 = sorted((z + d0*k, z + d1*k))
                self.box(name+" lip", (x-hw, y, z1), (x+hw, y+height, z2), mat,
                         omit=("north" if k > 0 else "south",), **kwargs)

    def pin(self, x, y, z, mat="gold", size=.52, **kwargs):
        self.centered("Rivet", (x,y,z), (size,size,size), mat, **kwargs)

    def bbmodel(self, painter=paint, *, alpha=False):
        side, rects, data = pack(self.islands, painter, alpha=alpha)
        tex = dict(name=self.key + ".png", id="0", uuid=uid(self.key+"/texture"), mode="bitmap",
                   width=side, height=side, uv_width=side, uv_height=side,
                   source="data:image/png;base64,"+data)
        outliner = [dict(name=g, origin=[8, 0, 8], uuid=uid(self.key+"/group/"+g), children=ids)
                    for g, ids in self.groups.items() if ids]
        elements = []
        for cube in self.cubes:
            faces = {k: dict(uv=rects[island], texture=0) for k, island in cube["faces"].items()}
            for side_name in SIDES:
                faces.setdefault(side_name, dict(uv=[0, 0, 0, 0], texture=None))
            elements.append({**cube, "faces": faces})
        return dict(meta=dict(format_version="4.10", model_format="java_block", box_uv=False),
                    name=self.key, java_block_version="1.21.1", resolution=dict(width=side,height=side), elements=elements,
                    outliner=outliner, textures=[tex])
