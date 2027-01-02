"""D-R01. Bind-space geometry, x right on the contact sheet, y up, -z front."""

import base64
import json
import uuid
from pathlib import Path

from paint import pigment
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / "art/npc"
RES = ROOT / "src/main/resources/assets/lastcitadel"
GEO = RES / "figures/npc"
TEX = RES / "textures/entity/npc"
ATLAS = "tidewatch.png"
SIDES = ("north", "south", "east", "west", "up", "down")
PAIR = ((-1, "r"), (1, "l"))
ZERO = (0, 0, 0)


def sub(a, b):
    return [round(x - y, 6) for x, y in zip(a, b, strict=True)]


def write(path, data, pretty=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    opt = dict(indent=2) if pretty else dict(separators=(",", ":"))
    path.write_text(json.dumps(data, ensure_ascii=False, **opt) + "\n", encoding="utf-8")


class Figure:
    def __init__(self, name, shoulder, hip, head, waist, forearm, hand):
        self.name = name
        self.nodes, self.origins, self.show, self.parts = {}, {}, {}, []
        self.node("root", None, ZERO)
        self.node("torso", "root", (0, waist, 0))
        self.node("head", "torso", (0, head, 0))
        self.node("belt", "torso", (0, waist + 1.3, 0))
        self.node("back", "torso", (0, head - 4, 3.55))
        for t, s in PAIR:
            self.node("thigh_" + s, "root", (t * hip, waist, 0))
            self.node("shin_" + s, "thigh_" + s, (t * (hip + 0.22), waist * 0.49, 0))
            self.node("upper_" + s, "torso", (t * shoulder, head - 1.6, 0))
            self.node("lower_" + s, "upper_" + s, (t * shoulder, forearm, 0))
            self.node("grip_" + s, "lower_" + s, (t * shoulder, hand, -0.4))

    def node(self, name, parent, origin=None):
        assert name not in self.nodes
        p = self.origins[parent] if parent else ZERO
        self.origins[name] = origin = origin or p
        self.nodes[name] = dict(parent=parent, offset=sub(origin, p), boxes=[])
        self.show[name] = ZERO
        return self.at(name)

    def at(self, name):
        def cube(label, x, y, z, w, h, depth, color, rz=0, rx=0, ry=0, **motifs):
            center = (x, y, z)
            size = w, h, depth
            assert min(size) > 0
            uv = {}
            box = dict(center=sub(center, self.origins[name]), size=size, rotation=(rx, ry, rz), uv=uv)
            self.nodes[name]["boxes"].append(box)
            self.parts.append((name, label, center, color, motifs, box))

        return cube

    def fit(self, k):
        """Bake the stature into both the bind hierarchy and the editable boxes."""

        def scale(v):
            return [round(x * k, 5) for x in v]

        self.origins = {name: scale(origin) for name, origin in self.origins.items()}
        for name, node in self.nodes.items():
            parent = self.origins.get(node["parent"], ZERO)
            node["offset"] = sub(self.origins[name], parent)
        for i, (name, label, center, color, motifs, box) in enumerate(self.parts):
            center = scale(center)
            box["center"] = sub(center, self.origins[name])
            box["size"] = scale(box["size"])
            self.parts[i] = name, label, center, color, motifs, box
        return self

    def export(self, atlas, texture=ATLAS, hidden=("watch_spear", "tankard")):
        write(
            GEO / (self.name + ".json"),
            dict(
                id="lastcitadel:npc/" + self.name,
                units=16,
                atlas=atlas.size,
                texture="lastcitadel:textures/entity/npc/" + texture,
                nodes=self.nodes,
                poses=dict(neutral=dict.fromkeys(self.nodes, ZERO), presentation=self.show),
            ),
        )

        self.blockbench(atlas, texture, hidden)

    def blockbench(self, atlas, texture, hidden):
        def uid(key):
            return str(uuid.uuid5(uuid.NAMESPACE_URL, "lastcitadel/npc/" + self.name + "/" + key))

        tree = {}
        for name, node in self.nodes.items():
            group = dict(
                name=name,
                origin=self.origins[name],
                uuid=uid(name),
                children=[],
                rotation=ZERO,
                export=True,
                isOpen=False,
                visibility=name not in hidden,
            )
            tree[name] = group
            if node["parent"]:
                tree[node["parent"]]["children"].append(group)
        elements = []
        for i, (name, label, center, _, _, box) in enumerate(self.parts):
            key = uid(label + str(i))
            tree[name]["children"].append(key)
            half = [a / 2 for a in box["size"]]
            faces = {}
            for side, (u, v, r, b) in box["uv"].items():
                # BB front view looks down -Z. Match the exported north face
                # from the other side of the viewport, including top/bottom.
                faces[side] = dict(uv=[r, v, u, b], texture=0)
            elements.append(
                {
                    "name": label,
                    "uuid": key,
                    "type": "cube",
                    "box_uv": False,
                    "origin": center,
                    "rotation": box["rotation"],
                    "visibility": name not in hidden,
                    "from": sub(center, half),
                    "to": sub(center, [-a for a in half]),
                    "faces": faces,
                }
            )
        encoded = base64.b64encode((TEX / texture).read_bytes()).decode()
        write(
            ART / (self.name + ".bbmodel"),
            dict(
                meta=dict(format_version="4.10", model_format="free", box_uv=False),
                name=self.name,
                resolution=dict(width=atlas.width, height=atlas.height),
                outliner=[tree["root"]],
                elements=elements,
                textures=[
                    dict(
                        name=texture,
                        id="0",
                        uuid=uid("cloth"),
                        mode="bitmap",
                        source="data:image/png;base64," + encoded,
                    )
                ],
            ),
        )
        print(self.name, len(elements), "boxes")


def paint(figures, texture=ATLAS, size=(512, 512), painter=pigment):
    patches = {}
    for model in figures:
        for _, _, _, color, motifs, box in model.parts:
            x, y, z = box["size"]
            for side, a, b in zip(SIDES, (x, x, z, z, x, x), (y, y, y, y, z, z), strict=True):
                motif = motifs.get(side, motifs.get("around") if side not in ("up", "down") else None)
                w, h = [max(1, round(d * 2.7)) for d in (a, b)]
                if motif and motif.startswith("face_"):
                    w = h = 32
                key = (w, h, color, side if side in ("down", "up") else "wall", motif)
                patches.setdefault(key, []).append((box["uv"], side))
    atlas = Image.new("RGB", size, "#29232a")
    x = y = row = 0
    for key in sorted(patches, key=lambda a: (-a[1], -a[0])):
        w, h, color, side, motif = key
        if x + w + 2 > atlas.width:
            x, y, row = 0, y + row, 0
        row = max(row, h + 2)
        assert y + row <= atlas.height, ("atlas overflow", y, row)
        tile = painter(color, w, h, side, str(key), motif)
        # One pixel of bleed to avoid sampling the background at grazing angles.
        for dx, dy in [(i, j) for i in range(3) for j in range(3) if (i, j) != (1, 1)] + [(1, 1)]:
            atlas.paste(tile, (x + dx, y + dy))
        for uv, face in patches[key]:
            uv[face] = (x + 1, y + 1, x + w + 1, y + h + 1)
        x += w + 2
    print(len(patches), "UV islands,", y + row, "rows")
    TEX.mkdir(parents=True, exist_ok=True)
    atlas.save(TEX / texture)
    return atlas
