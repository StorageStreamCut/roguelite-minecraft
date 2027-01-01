"""Read the two approved workshops. No map generation, carving or NBT rewriting."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import re

from noon.verify import check_clip, walk_turns
from streets import ANCHOR, FACES, SIZE, check_joins, chunks, plus, point, read_save, read_template
from tidewatch import check, xyz

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / "art/knell"
DATA = "data/lastcitadel/"
ASSETS = "assets/lastcitadel/"
KINGDOM = DATA + "structure/kingdom/"
CATALOG = DATA + "gameplay/rooms.json"
WORLD = "lastcitadel:cursed_kingdom"
APPROVALS = {
    "noon": ("ab70d4bcd7dc4f8b895bb39c2e89cc813d7fd09f",
             "976f0cf101068acccc3a88ad136509fd058f1a5893c55d03eb8c9ddfda633b64"),
    "approaches": ("d8c332ef0973ebdc952da14f1cdcc66de2806761",
                   "665f22c4ba554c82e0b9bbb2814553b730e58f7d816b285077f4c43e421b10bc")
}
ROLES = {"START", "BATTLE", "CONNECTOR", "OBJECTIVE", "MERCHANT", "CHEST"}
GUARDS = {"mint": 4, "assay": 6, "regalia": 8, "keel": 5}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def encode(obj):
    return (json.dumps(obj, indent=2, ensure_ascii=False) + "\n").encode()


def blueprint(room):
    name = room["structure"].removeprefix("lastcitadel:kingdom/")
    check(re.fullmatch("knell_[a-z]+", name), name)
    return dict(name=name, **{k: v for k, v in room.items() if k != "structure"})


def paths_and_clips(folder, plan, templates, files, blocks):
    # The sheets are saved Creative geometry. The ten individual schematics match
    # their structure files, even where an old Creative placement shed a vine.
    world = folder / "world" / plan["level"]
    low, dims = xyz(plan["origin"]), xyz(plan["size"])
    saved, records = read_save(chunks(world), low, dims)
    check(len(saved) == plan["savedBlocks"], "Creative save changed")
    check_clip(folder / plan["clipboard"], saved, records, dims, low, xyz(plan["spawn"]))
    files[plan["clipboard"]] = (folder / plan["clipboard"]).read_bytes()
    placed, props = {}, {}
    for room, p in zip(templates, plan["placements"], strict=True):
        name = "knell_" + p["key"]
        check(blueprint(room)["name"] == name and p["structure"] == room["structure"], name)
        check(xyz(room["size"]) == SIZE and len(p["markerFacing"]) == len(room["markers"])
              and set(p["markerFacing"]) <= FACES.keys(), ("Invalid template", name))
        src = ROOT / p["nbt"]
        check(sha(src.read_bytes()) == p["sha256"], ("Not the approved NBT", name))
        cells, be = read_template(src)
        check(len(cells) == p["blocks"] and all(not o["CookTime"] and not o["BurnTime"] for o in be.values()), name)
        check_clip(folder / p["clipboard"], cells, be, SIZE, (0, 0, 0), ANCHOR)
        files[p["clipboard"]] = (folder / p["clipboard"]).read_bytes()
        files["src/main/resources/" + KINGDOM + name + ".nbt"] = src.read_bytes()
        for value in cells.values():
            if value.startswith("lastcitadel:"):
                blocks.add(value.removeprefix("lastcitadel:").split("[")[0])
        doors = room["doors"]
        if p["key"] in GUARDS:
            expected = Counter(["SPAWN", "OBJECTIVE", "SOUL", "PORTAL", room["role"]]
                               + ["ENEMY"] * GUARDS[p["key"]])
            check(not doors and Counter(m["type"] for m in room["markers"]) == expected
                  and not any(m["tag"] == "reserve" for m in room["markers"]), ("Station", name))
            # Three internal cross-sections, never external sockets.
            hall = xyz(p["internalHall"]["at"])
            doors = [dict(face="NORTH", socket="hall", at=point(plus(hall, (0, 0, i)))) for i in (-1, 0, 1)]
        walk_turns(dict(room, doors=doors), cells)
        offset = xyz(p["min"])
        for at, value in cells.items():
            pos = plus(offset, at)
            check(pos not in placed, ("Overlapping workshop pieces", pos))
            placed[pos] = value
        props.update({plus(offset, at): obj for at, obj in be.items()})
    check(len(placed) == plan["sourceBlocks"] and records == props, "Unexpected blocks or inventories")
    check(not saved.keys() - placed.keys(), "Unexpected Creative additions")
    missing = Counter(placed[k].split("[")[0] for k in placed.keys() - saved.keys())
    changed = Counter(v.split("[")[0] for k, v in saved.items() if placed[k] != v)
    check(dict(absent=dict(missing), changedStates=dict(changed)) == plan["changesAfterPlacement"], "Creative drift")
    check(sum(v.startswith("lastcitadel:ash_") for v in placed.values()) == plan["propsCR03"], "C-R03 count")
    return len(props)


def dependencies(original, blocks):
    """Keep approved resources, plus all shared block dependencies used by these palettes."""
    result = {}
    root = ART / "noon/resources"
    for src in (root / "assets").rglob("*"):
        if src.is_file():
            key = src.relative_to(root).as_posix()
            data = original[key]
            expected = src.read_bytes()
            if key.endswith(".json"):
                expected = expected.replace(b"\r\n", b"\n")
            check(data == expected, ("Grey Noon drift", key))
            result[key] = data
    check(len(result) == 322, "Incomplete Grey Noon materials")
    todo = [ASSETS + "blockstates/" + name + ".json" for name in sorted(blocks)]
    seen = set()
    while todo:
        key = todo.pop()
        if key in seen:
            continue
        seen.add(key)
        raw = result[key] = original[key]
        if key.endswith(".json"):
            obj = json.loads(raw)
            for path in re.findall(r'"(?:parent|model)"\s*:\s*"lastcitadel:([^"]+)"', raw.decode()):
                todo.append(ASSETS + (path if path.endswith(".obj") else "models/" + path + ".json"))
            for texture in obj.get("textures", {}).values():
                if texture.startswith("lastcitadel:"):
                    todo.append(ASSETS + "textures/" + texture.split(":", 1)[1] + ".png")
        if key.endswith(".obj"):
            for lib in re.findall(r"^mtllib\s+(\S+)", raw.decode(), re.M):
                todo.append(key.rsplit("/", 1)[0] + "/" + lib)
        if key.endswith(".png") and key + ".mcmeta" in original:
            todo.append(key + ".mcmeta")
    return result


def build_maps(original):
    files, blocks, templates, provenance, counters = {}, set(), [], [], {}
    for label, (revision, digest) in APPROVALS.items():
        folder = ART / label
        raw = (folder / "manifest.json").read_bytes().replace(b"\r\n", b"\n")
        check(sha(raw) == digest, "Changed approval " + label)
        m = json.loads(raw)
        plan, rooms = m["workshop"], m["rooms"]
        check(m["schema"] == 1 and m["worldId"] == WORLD and plan["dataVersion"] == 3955, label)
        if label == "noon":
            check(check_joins(rooms) == plan["joins"], "Bad workshop joins")
        else:
            check([blueprint(r) for r in rooms] == json.loads((folder/"blueprints.json").read_bytes()), label)
        be = paths_and_clips(folder, plan, rooms, files, blocks)
        counters[label] = dict(blocks=plan["sourceBlocks"], blockEntities=be, propsCR03=plan["propsCR03"],
                               markers=sum(len(r["markers"]) for r in rooms), doors=sum(len(r["doors"]) for r in rooms))
        templates.extend(rooms)
        placements = []
        for p in plan["placements"]:
            link = "src/main/resources/" + KINGDOM + "knell_" + p["key"] + ".nbt"
            placements.append(dict(p, sourceNbt=p["nbt"], nbt=link, schematicSha256=sha(files[p["clipboard"]])))
        provenance.append(dict(id=label, commit=revision, manifestSha256=digest, level=plan["level"],
                               placements=placements, joins=plan["joins"], sheet=plan["clipboard"],
                               creativeDelta=plan["changesAfterPlacement"]))
    static = dependencies(original, blocks)
    files.update({"src/main/resources/" + k: v for k, v in static.items()})
    files["manifest.json"] = encode(dict(schema=1, worldId=WORLD, rooms=templates, workshops=provenance))
    rows = [blueprint(r) for r in templates]
    check(len(rows) == len({r["name"] for r in rows}) == 10 and {r["role"] for r in rows} == ROLES, "B-R02 set")
    counters.update(blockIds=len(blocks), assets=len(static))
    return files, rows, counters
