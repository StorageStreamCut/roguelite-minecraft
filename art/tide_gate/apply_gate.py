"""QA-B02. Apply the 49-cell gate delta to a NEW copy of a closed QA-B01 workshop."""
import argparse
import copy
from hashlib import sha256
import io
import json
from pathlib import Path
import shutil
import sys
import zlib

import nbtlib as n

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "tools/qa_b01"), str(ROOT / "art/knell")]
from tidewatch import chunks, indices, state
from from_git import sums

ANCHOR = (0, 93, -107)
HEART = "lastcitadel:tide_gate"
BACK = "lastcitadel:tide_gate_back"
OLD = "lastcitadel:tide_kingdom"
BE = n.Compound(id=n.String(HEART), x=n.Int(0), y=n.Int(93), z=n.Int(-107), keepPacked=n.Byte(0))
CELLS = {(x, y, -107): f"{OLD}[facing=south,tile={(96-y)*7+x+3}]" for x in range(-3,4) for y in range(90,97)}


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def digest(data):
    return sha256(data).hexdigest()


def palette_and_index(chunk, point):
    x, y, z = point
    section = next(s for s in chunk["sections"] if s["Y"] == y // 16)
    return section["block_states"], (x & 15) + 16*(z & 15) + 256*(y & 15)


def repack(pal, values):
    width = max(4, (len(pal)-1).bit_length())
    step = 64 // width
    data = []
    for base in range(0, 4096, step):
        word = sum(int(v) << (width*i) for i,v in enumerate(values[base:base+step]))
        data.append(word if word < 2**63 else word - 2**64)
    return n.Compound(palette=n.List[n.Compound](pal), data=n.LongArray(data))


def patch_chunk(chunk, points):
    for section in chunk["sections"]:
        sy = int(section["Y"])
        group = [p for p in points if p[1] // 16 == sy]
        if not group:
            continue
        b = section["block_states"]
        pal = b["palette"]
        ids = indices(b)
        for p in group:
            _, i = palette_and_index(chunk, p)
            require(state(pal[ids[i]]) == CELLS[p], ("Unexpected mural tile", p))
            ids[i] = -2 if p == ANCHOR else -1
        used = sorted(set(ids))
        lookup = {v: i for i,v in enumerate(used)}
        keys = [pal[i] if i >= 0 else n.Compound(Name=n.String(HEART if i == -2 else BACK)) for i in used]
        section["block_states"] = repack(keys, [lookup[i] for i in ids])
    if ANCHOR in points:
        chunk["block_entities"] = n.List[n.Compound]([*chunk["block_entities"], copy.deepcopy(BE)])


def verify(before, after):
    """Check all saved states and all other tags, not just the visible surface."""
    left = chunks(before)
    right = chunks(after)
    changed = {}
    count = 0
    for (pos, old), (pos2, new) in zip(left, right, strict=True):
        count += 1
        require(pos == pos2, pos)
        if pos not in ((0,-7),(-1,-7)):
            require(old.unpack(json=True) == new.unpack(json=True), pos)
            continue
        cx, cz = pos
        if cx == 0:
            require(new["block_entities"].pop() == BE, "Missing heart")
        for a,b in zip(old["sections"], new["sections"], strict=True):
            y = int(a["Y"])
            if y not in (5,6):
                continue
            def decode(section):
                blocks = section.pop("block_states")
                names = [state(block) for block in blocks["palette"]]
                return [names[i] for i in indices(blocks)]
            for i,(l,r) in enumerate(zip(decode(a),decode(b),strict=True)):
                if l == r:
                    continue
                here = cx*16+i%16, 16*y+i//256, cz*16+(i//16)%16
                require(r == (HEART if here == ANCHOR else BACK), ("Changed block", here, l, r))
                changed[here] = l
        require(old.unpack(json=True) == new.unpack(json=True), ("Unexpected NBT", pos))
    require(changed == CELLS and count == 180, ("Delta", len(changed), count))


def changed_regions(before):
    after = {key: bytearray(data) for key,data in before.items()}
    for (cx,cz), chunk in chunks(before):
        targets = [p for p in CELLS if (p[0]//16, p[2]//16) == (cx,cz)]
        if not targets:
            continue
        patch_chunk(chunk, targets)
        buf = io.BytesIO()
        chunk.write(buf)
        payload = b"\x02" + zlib.compress(buf.getvalue(), 6)
        body = len(payload).to_bytes(4,"big") + payload
        region = after[f"r.{cx//32}.{cz//32}.mca"]
        i = 4*((cx & 31)+32*(cz & 31))
        start = 4096 * int.from_bytes(region[i:i+3],"big")
        size = 4096 * region[i+3]
        require(len(body) <= size, "Edited chunk exceeds its original allocation")
        region[start:start+size] = body.ljust(size,b"\x00")
    verify(before, after)
    return after


def apply(source, output):
    source, output = source.resolve(), output.resolve()
    require(not output.exists() and not output.is_relative_to(source), "Choose a new, separate output folder")
    meta = json.loads((source / "lastcitadel/tidewatch.json").read_bytes())
    version = "Tidewatch" if meta["dimension"] == "minecraft:overworld" else "Tidewatch-A"
    expected = {k[len(version)+1:]:h for k,h in sums("delivery.sha256").items() if k.startswith(version+"/")}
    actual = {f.relative_to(source).as_posix():digest(f.read_bytes()) for f in source.rglob("*") if f.is_file()}
    require(expected == actual, "Use a pristine QA-B01 export, not an installed world")
    require(meta["workshop"]["markerFacing"]["PORTAL/kingdom"] == "NORTH", "Wrong marker")
    markers = [m for m in meta["template"]["markers"] if m["type"] == "PORTAL"]
    require(markers == [{"type": "PORTAL", "tag": "kingdom", "at": {"x": 72, "y": 16, "z": 39}}],
            "Wrong portal station")
    require(meta["workshop"]["origin"] == {"x": -72, "y": 74, "z": -143}, "Wrong origin")
    reference = json.loads((HERE / "delta.json").read_bytes())["variants"][version]
    require(all(meta[k] == reference[k] for k in ("storage","dimension")), "Wrong region storage")
    path = Path(meta["storage"])
    old = {f.name:f.read_bytes() for f in sorted((source/path).glob("*.mca"))}
    new = changed_regions(old)
    hashes = {k: {"before": digest(old[k]), "after": digest(v)} for k,v in new.items()}
    require(reference["regions"] == hashes, "Regional checksums differ from delta.json")
    shutil.copytree(source, output)
    for k,data in new.items():
        if old[k] != data:
            (output/path/k).write_bytes(data)
            expected[(path / k).as_posix()] = digest(data)
            print(k, digest(old[k]), "->", digest(data))
    written = {f.relative_to(output).as_posix():digest(f.read_bytes()) for f in output.rglob("*") if f.is_file()}
    require(written == expected, "Unexpected output files or hashes")
    print("PASS", version, "180 chunks, 2 edited, 49 cells, 1 new block entity", output)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("source",type=Path)
    cli.add_argument("output",type=Path)
    args = cli.parse_args()
    apply(args.source, args.output)
