"""Validate the closed B-R01 save and export it without placing a structure."""
from collections import Counter
import gzip
import io
import json
from pathlib import Path
import zlib

import nbtlib as n

from streets import indices, plus, state

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / "art/tidewatch"
SOURCE = ART / "world/LastCitadel-BR01"
ORIGIN = (-72, 74, -143)
SIZE = (144, 96, 192)
ENTRY = (0, 83, -24)
SEA = "minecraft:water[level=0]"
VERSION = 3955


def check(ok, detail):
    if not ok:
        raise ValueError(detail)


def xyz(obj):
    return tuple(int(obj[k]) for k in "xyz")


def entities(obj):
    check(not obj.get("Items") and not {"LootTable", "Command"} & obj.keys(), "Unsafe block entity")
    # Keep arrays as NBT. Convert to primitive values for a key-order independent comparison.
    return n.Compound({k: v for k, v in obj.items() if k not in ("x", "y", "z", "keepPacked")}).unpack(json=True)


def chunks(regions):
    for filename, buf in regions.items():
        _, rx, rz, _ = Path(filename).name.split(".")
        used = {0, 1}
        for i in range(1024):
            j = i * 4
            offset = int.from_bytes(buf[j:j+3], "big")
            count = buf[j+3]
            if not offset and not count:
                continue
            sectors = set(range(offset, offset+count))
            check(count and not (used & sectors) and (offset+count)*4096 <= len(buf), (filename, i))
            used.update(sectors)
            start = offset * 4096
            length = int.from_bytes(buf[start:start+4], "big")
            check(1 < length <= count*4096-4 and buf[start+4] == 2, (filename, i, length))
            raw = zlib.decompress(buf[start+5:start+4+length])
            chunk = n.File.parse(io.BytesIO(raw))
            at = int(rx)*32+i%32, int(rz)*32+i//32
            check((chunk["xPos"], chunk["zPos"]) == at and chunk["DataVersion"] == VERSION
                  and chunk["Status"] == "minecraft:full", ("Incomplete chunk", at))
            yield at, chunk


def read_island(regions):
    cells, objects, seen = {}, {}, set()
    for (cx, cz), c in chunks(regions):
        check((cx, cz) not in seen, ("Duplicate chunk", cx, cz))
        seen.add((cx, cz))
        for be in c["block_entities"]:
            p = xyz(be)
            check(p not in objects and (p[0]//16, p[2]//16) == (cx, cz), ("Block entity", p))
            objects[p] = entities(be)
        for s in c["sections"]:
            y0 = int(s["Y"]) * 16
            if y0+15 < 74 or y0 > 169 or "block_states" not in s:
                continue
            b = s["block_states"]
            names = list(map(state, b["palette"]))
            if names == ["minecraft:air"]:
                continue
            for i, index in enumerate(indices(b)):
                entry = names[index]
                if entry == "minecraft:air":
                    continue
                x, y, z = cx*16+i%16, y0+i//256, cz*16+(i//16)%16
                if -72 <= x <= 71 and 74 <= y <= 169 and -143 <= z <= 48:
                    cells[x, y, z] = entry
    check(seen == {(x, z) for x in range(-6, 6) for z in range(-10, 5)}, "Missing sea margin or island")
    return cells, objects, len(seen)


def validate_geometry(regions, reference, manifest):
    cells, objects, count = read_island(regions)
    tag = n.File.parse(io.BytesIO(gzip.decompress(reference)))
    check(tag["DataVersion"] == VERSION and tuple(tag["size"]) == SIZE
          and not tag["entities"] and len(tag["blocks"]) == 220877, "Wrong B-R01 structure")
    palette = list(map(state, tag["palette"]))
    expected, records = {}, {}
    for block in tag["blocks"]:
        p = plus(ORIGIN, tuple(map(int, block["pos"])))
        check(p not in expected, ("Duplicate structure block", p))
        expected[p] = palette[block["state"]]
        if "nbt" in block:
            records[p] = entities(block["nbt"])
    del tag
    check(objects == records and len(objects) == 39, "B-R01 block entities differ")
    changed = [p for p, v in expected.items() if cells.get(p) != v]
    extra = [p for p, v in cells.items() if p not in expected and not (p[1] <= 76 and v == SEA)]
    check(not changed and not extra, ("Geometry drift", len(changed), changed[:4], len(extra), extra[:4]))
    for x in range(-72, 72):
        for z in range(-143, 49):
            for y in range(74, 77):
                p = (x, y, z)
                check(p in expected or cells.get(p) == SEA, ("Sea gap", p))
    w, t = manifest["workshop"], manifest["template"]
    check(xyz(w["origin"]) == ORIGIN and xyz(w["spawn"]) == ENTRY and xyz(t["size"]) == SIZE
          and xyz(w["maxInclusive"]) == (71, 169, 48) and w["seaLayers"] == [74, 75, 76]
          and t["role"] == "LOBBY" and t["structure"] == "lastcitadel:citadel/tidewatch", "Wrong lobby")
    points = {}
    floors = Counter()
    for marker in t["markers"]:
        key = marker["type"] + ("/" + marker["tag"] if marker["tag"] else "")
        p = plus(ORIGIN, xyz(marker["at"]))
        floor = cells.get(plus(p, (0, -1, 0)))
        check(key not in points and p not in points.values() and floor and p not in cells
              and plus(p, (0, 1, 0)) not in cells and not floor.startswith("minecraft:water"), ("Marker", key, p, floor))
        points[key] = p
        floors[floor] += 1
    check(len(points) == 21 and points["SPAWN"] == ENTRY and points["EXIT/home"] == (0, 83, -17)
          and points["PORTAL/kingdom"] == (0, 90, -104) and points.keys() == w["markerFacing"].keys(), "Bad markers")
    return dict(chunks=count, islandChunks=130, blocks=len(expected), states=len(palette), blockEntities=len(objects),
                decor=sum(v.startswith("lastcitadel:") for v in expected.values()),
                waterlogged=sum("waterlogged=true" in v for v in expected.values()),
                seaCells=len(cells)-len(expected), markers=len(points), floors=dict(sorted(floors.items())))


def level_dat():
    level = n.load(SOURCE / "level.dat")
    data = level["Data"]
    player = data["Player"]
    check(data["DataVersion"] == VERSION and data["GameType"] == 1 and data["allowCommands"]
          and tuple(data["Spawn"+k] for k in "XYZ") == ENTRY and data["GameRules"]["spawnRadius"] == "0"
          and tuple(player["Pos"]) == (0.5, 83, -23.5) and tuple(player["Rotation"]) == (180, -9)
          and player["Dimension"] == "minecraft:overworld" and "UUID" not in player
          and not player["Inventory"] and not player["EnderItems"], "Workshop profile or spawn changed")
    data["LevelName"] = n.String("Tidewatch")
    buf = io.BytesIO()
    level.write(buf)
    return gzip.compress(buf.getvalue(), compresslevel=9, mtime=0)


def export_world(reference, manifest, pack):
    regions = {"region/" + p.name: p.read_bytes() for p in sorted((SOURCE / "region").glob("*.mca"))}
    stats = validate_geometry(regions, reference, manifest)
    # No stale clipboard, tile or JAR paths in the server contract.
    w = {k: v for k, v in manifest["workshop"].items()
         if k not in ("parts", "tileSize", "structureNbt", "clipboard")}
    w["level"] = "Tidewatch"
    sidecar = dict(manifest, workshop=w, dimension="minecraft:overworld",
                   spawnView=dict(yaw=180, pitch=-9), storage="region")
    files = {**regions, "level.dat": level_dat(), "icon.png": (SOURCE/"icon.png").read_bytes(),
             "resources.zip": pack,
             "lastcitadel/tidewatch.json": (json.dumps(sidecar, ensure_ascii=False, indent=2)+"\n").encode()}
    return files, stats


def isolated_dimension(files):
    """Alternative for A's dedicated dimension. Never install on top of a live world.

    Both dimensions have the same -64..319 height and layers. Keep every block
    and section, using the existing A biome in place of the Creative plains.
    """
    storage = "dimensions/lastcitadel/tidewatch/region"
    key = "lastcitadel/tidewatch.json"
    contract = dict(json.loads(files[key]), dimension="lastcitadel:tidewatch", storage=storage)
    result = {key: (json.dumps(contract, ensure_ascii=False, indent=2)+"\n").encode()}
    for name, old in files.items():
        if not name.startswith("region/"):
            continue
        new = bytearray(old[:8192])
        for (x, z), c in chunks({name: old}):
            i = 4*((x & 31) + 32*(z & 31))
            for s in c["sections"]:
                palette = s["biomes"]["palette"]
                check(list(palette) == ["minecraft:plains"], ("Workshop biome", x, z))
                palette[0] = n.String("lastcitadel:tidewatch")
            raw = io.BytesIO()
            c.write(raw)
            body = b"\x02" + zlib.compress(raw.getvalue(), 6)
            data = len(body).to_bytes(4, "big") + body
            count = (len(data)+4095)//4096
            new[i:i+4] = (len(new)//4096).to_bytes(3, "big") + count.to_bytes(1, "big")
            new += data.ljust(count*4096, b"\0")
        # A re-read must be identical once the one intentional biome field is normalized.
        src = chunks({name: old})
        dst = chunks({name: new})
        for (p, before), (q, after) in zip(src, dst, strict=True):
            for section in before["sections"]:
                section["biomes"]["palette"][0] = n.String("lastcitadel:tidewatch")
            check(p == q and before.unpack(json=True) == after.unpack(json=True), ("Dimension drift", p))
        result[storage + "/" + Path(name).name] = bytes(new)
    return result
