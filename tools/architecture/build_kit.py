"""Export Java 1.21.1 geometry, states, items and NBT from the editable Blockbench projects."""

from argparse import ArgumentParser
from copy import deepcopy
from math import cos, sin, radians
import json

import masonry
import ironmongery
import tracery
import bearings
from plans import assemblies
from stonepaint import paint
from workshop import tidy
from export import ASSETS, ROOT, RES, DIRECTIONS, bake, bounds, moved, write_json

ART = ROOT / "art/architecture"
PNG = ASSETS / "textures/block/architecture"
MODELS = ASSETS / "models/block/architecture"
NBT = RES / "data/lastcitadel/structure/architecture"


def other_hinge(element):
    e = deepcopy(element)
    e["from"][0], e["to"][0] = tidy(16 - e["to"][0]), tidy(16 - e["from"][0])
    faces = e["faces"]
    e["faces"] = [("west" if k == "east" else "east" if k == "west" else k, v) for k, v in faces.items()]
    e["faces"] = dict(e["faces"])
    for k, f in e["faces"].items():
        if k not in ("east", "west"):
            f["uv"][0], f["uv"][2] = f["uv"][2], f["uv"][0]
    if "rotation" in e:
        r = e["rotation"]
        r["origin"][0] = tidy(16 - r["origin"][0])
        if r["axis"] != "x":
            r["angle"] = -r["angle"]
    return e


def open_leaf(element):
    # The vanilla rotation is around (8,8). Move the closed 13..16 slab to
    # 0..3 so the quarter turn leaves the hinge in its original corner.
    e = deepcopy(element)
    for p in (e["from"], e["to"]):
        p[2] = tidy(p[2] - 13)
    if "rotation" in e:
        r = e["rotation"]
        r["origin"][2] = tidy(r["origin"][2] - 13)
    return e


def emit(u, rebuild, *, folder="architecture", painter=paint):
    """Bake a single Java-block project. Keep each kit's output in its own folder."""
    source = ROOT / "art" / folder / (u.key + ".bbmodel")
    textures = ASSETS / "textures/block" / folder
    models = ASSETS / "models/block" / folder
    if rebuild:
        write_json(source, u.bbmodel())
    bb = json.loads(source.read_text("utf-8"))
    png, elements = bake(bb)
    (textures / (u.key + ".png")).write_bytes(png)
    painter(u.particle, 16, 16).save(textures / ("chip_" + u.particle + ".png"))
    prefix = f"lastcitadel:block/{folder}/"
    base = prefix + u.key
    variants = {}

    def write_model(suffix, cubes, *, states="", turn=0, item_only=False):
        assert cubes
        obj = dict(
            parent="minecraft:block/block",
            textures=dict(surface=base, particle=prefix + "chip_" + u.particle),
            elements=cubes,
        )
        if u.mount == "glass":
            obj["render_type"] = "minecraft:translucent"
        write_json(models / (u.key + suffix + ".json"), obj)
        if not item_only:
            for i, facing in enumerate(DIRECTIONS):
                variants[f"facing={facing}" + states] = dict(model=base + suffix, y=(i * 90 + turn) % 360)

    write_model("", elements, item_only=u.tall)
    if u.tall:
        for i, half in enumerate(("lower", "upper")):
            section = [moved(e, -i * 16) for e in elements if (e["from"][1] + e["to"][1] >= 32) == bool(i)]
            if u.mount != "door":
                write_model("_" + half, section, states=",half=" + half)
                continue
            for hinge in ("left", "right"):
                for op in ("false", "true"):
                    cubes = section if hinge == "left" else [other_hinge(e) for e in section]
                    turn = 0
                    if op == "true":
                        turn = 270 if hinge == "left" else 90
                        cubes = [open_leaf(e) for e in cubes]
                    write_model(
                        f"_{half}_{hinge}" + ("_open" if turn else ""),
                        cubes,
                        states=f",half={half},hinge={hinge},open={op}",
                        turn=turn,
                    )
    write_json(ASSETS / "blockstates" / (u.key + ".json"), dict(variants=variants))
    lo, hi = bounds(elements)
    scale = min(0.72, 0.825 / max(b - a for a, b in zip(lo, hi)))
    angle = 204 if u.mount in ("door", "glass", "wall") else 221
    theta = radians(angle)
    cx, cy, cz = [(a + b - 1) * 8 for a, b in zip(lo, hi)]
    x = cx * cos(theta) + cz * sin(theta)
    y = cy * cos(radians(18)) - (cz * cos(theta) - cx * sin(theta)) * sin(radians(18))
    display = dict(
        gui=dict(rotation=[18, angle, 0], translation=[tidy(-x * scale), tidy(-y * scale), 0], scale=[tidy(scale)] * 3)
    )
    if u.tall:
        for side, turn in (("righthand", 45), ("lefthand", 225)):
            display["firstperson_" + side] = dict(rotation=[0, turn, 0], translation=[0, -2, 0], scale=[0.25] * 3)
            display["thirdperson_" + side] = dict(rotation=[75, turn, 0], translation=[0, 1, 0], scale=[0.25] * 3)
    write_json(ASSETS / "models/item" / (u.key + ".json"), dict(parent=base, display=display))
    return dict(
        id="lastcitadel:" + u.key,
        name=u.ru,
        kind=u.mount,
        cells_y=2 if u.tall else 1,
        bounds_north_blocks=[lo, hi],
        light=u.light,
        texture_px=bb["resolution"]["width"],
        quads=sum(len(e["faces"]) for e in elements),
    )


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument(
        "--rebuild-sources", action="store_true", help="Replace .bbmodel sources from the procedural designs"
    )
    parser.add_argument("--only", metavar="ID", help="Short block ID")
    opt = parser.parse_args()
    for path in (ART, PNG, MODELS, NBT):
        path.mkdir(parents=True, exist_ok=True)
    units = {p.key: p for part in (masonry, ironmongery, tracery, bearings) for p in part.designs()}
    if opt.only and opt.only not in units:
        parser.error("Unknown block ID")
    meta = ART / "catalog.json"
    old = {m["id"].split(":")[-1]: m for m in json.loads(meta.read_text("utf-8"))["blocks"]} if opt.only else {}
    for key, u in units.items():
        if opt.only and opt.only != key:
            continue
        old[key] = emit(u, opt.rebuild_sources)
    plans = [a.save(NBT, units) for a in assemblies(units)]
    assert set(units) == {p["id"] for a in plans for p in a["parts"]}
    write_json(meta, dict(facing="north", part_namespace="lastcitadel", blocks=list(old.values()), assemblies=plans))
    for loc, lang in (("ru_ru", "ru"), ("en_us", "en")):
        path = ASSETS / "lang" / (loc + ".json")
        names = json.loads(path.read_text("utf-8"))
        for key, u in units.items():
            names["block.lastcitadel." + key] = getattr(u, lang)
        write_json(path, names)
    print(f"{len(units)} parts · {len(plans)} assemblies · {sum(v['quads'] for v in old.values())} quads")


if __name__ == "__main__":
    main()
