"""Blender, background. Read the actual resource library and bind nine default outfits."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rig

directory = rig.RES / "figures/npc"
catalog = json.loads((directory / "catalog.json").read_text(encoding="utf-8"))
library = json.loads((directory / "quay.json").read_text(encoding="utf-8"))
rows = {row["id"].split("/")[-1]: row for row in catalog["figures"] if "variants" in row}


def load(name):
    row = rows[name]
    recipe = next(v for v in row["variants"] if v["key"] == "default")
    nodes = library["nodes"].copy()
    for part in recipe["parts"].values():
        nodes.update(library["modules"][part])

    def scaled(v):
        return [round(x * recipe["scale"], 5) for x in v]

    output = {}
    for key, n in nodes.items():
        boxes = [dict(b, size=scaled(b["size"]), center=scaled(b["center"])) for b in n["boxes"]]
        output[key] = dict(n, offset=scaled(n["offset"]), boxes=boxes)
    return dict(id=row["id"], nodes=output, atlas=library["atlas"], poses=dict(presentation=recipe["presentation"]))


rig.studio(list(rows), "quay.png", "quay.blend", 12.5, load)
