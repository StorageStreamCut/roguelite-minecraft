"""Export the approved footprint of C-R03. The default input is the artist's .bbmodel."""

import argparse
import json
from itertools import chain

import abbey
import armoury
import caravan
import gaol
import houses
import sanctuary
import vigil
from build_kit import ASSETS, RES, ROOT, emit, write_json
from patina import paint
from stamps import collections

ART = ROOT / "art/ruins"
PNG = ASSETS / "textures/block/ruins"
MODELS = ASSETS / "models/block/ruins"
NBT = RES / "data/lastcitadel/structure/ruins"
WORKSHOPS = (vigil, abbey, sanctuary, gaol, armoury, caravan, houses)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--rebuild-sources", action="store_true", help="Replace .bbmodel sources from the designs"
    )
    parser.add_argument("--only", metavar="ash_ID", help="Export just one source inside an existing kit")
    opt = parser.parse_args()
    for folder in (ART, PNG, MODELS, NBT):
        folder.mkdir(parents=True, exist_ok=True)
    parts = list(chain.from_iterable(module.designs() for module in WORKSHOPS))
    units = {u.key: u for u in parts}
    assert len(parts) == len(units) == 52
    if opt.only and opt.only not in units:
        parser.error("Unknown part")
    catalog = ART / "catalog.json"
    old = {}
    if opt.only:
        for record in json.loads(catalog.read_text("utf-8"))["blocks"]:
            old[record["id"].split(":")[1]] = record
    for u in parts:
        if opt.only and u.key != opt.only:
            continue
        entry = emit(u, opt.rebuild_sources, folder="ruins", painter=paint)
        lo, hi = entry["bounds_north_blocks"]
        assert min(lo) >= 0 and hi[0] <= 1 and hi[2] <= 1 and hi[1] <= entry["cells_y"], (u.key, lo, hi)
        old[u.key] = entry
    plans = [plan.save(NBT, units, folder="ruins") for plan in collections(units)]
    assert len({p["template"] for p in plans}) == 36
    assert set(units) == {part["id"] for plan in plans for part in plan["parts"]}
    write_json(
        catalog,
        {"facing": "north", "part_namespace": "lastcitadel", "blocks": list(old.values()), "assemblies": plans},
    )
    for loc, lang in (("ru_ru", "ru"), ("en_us", "en")):
        path = ASSETS / "lang" / (loc + ".json")
        names = json.loads(path.read_text("utf-8"))
        for u in parts:
            names["block.lastcitadel." + u.key] = getattr(u, lang)
        write_json(path, names)
    print(f"{len(units)} parts · {len(plans)} assemblies · {sum(v['quads'] for v in old.values())} quads")


if __name__ == "__main__":
    main()
