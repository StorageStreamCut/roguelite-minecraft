"""Verify the assembled JAR against an extracted QA-B01-Combat.zip. Standard Python 3.10+."""
import argparse
import hashlib
import json
from pathlib import Path
import zipfile

PREFIX = "src/main/resources/"
CATALOG = "data/lastcitadel/gameplay/rooms.json"
KINGDOM = "data/lastcitadel/structure/kingdom/"


def verify(package, jar):
    manifest = json.loads((package / "manifest.json").read_bytes())
    changes = json.loads((package / "changes.json").read_bytes())
    rooms = {t["structure"].split("/")[1]: t for t in manifest["rooms"]}
    roles = {r["role"] for r in rooms.values()}
    if len(rooms) != 10 or len(manifest["rooms"]) != 10:
        raise ValueError("Expected the two approved workshops")
    wrong = []
    with zipfile.ZipFile(jar) as z:
        members = set(z.namelist())
        if len(members) != len(z.infolist()) or z.testzip():
            raise ValueError("Duplicate or corrupt member in " + str(jar))
        rows = json.loads(z.read(CATALOG))
        names = {r["name"] for r in rows}
        if len(names) != len(rows):
            wrong.append("duplicate blueprint name")
        found = {r["name"] for r in rows if r["role"] in roles}
        if found != rooms.keys():
            wrong.append(f"missing={sorted(rooms.keys()-found)} unexpected={sorted(found-rooms.keys())}")
        for r in rows:
            name = r["name"]
            if name in rooms:
                actual = dict(r)
                actual["structure"] = "lastcitadel:kingdom/" + actual.pop("name")
                if actual != rooms[name]:
                    wrong.append("role, tags, doors or markers: " + name)
        files = {f[len(KINGDOM):-4] for f in members if f.startswith(KINGDOM) and f.endswith(".nbt")}
        expected = {r["name"] for r in rows if r["role"] != "LOBBY"}
        if files != expected:
            wrong.append(f"missing NBT={sorted(expected-files)} orphan NBT={sorted(files-expected)}")
        for path in changes["delete"]:
            if path.removeprefix(PREFIX) in members:
                wrong.append("retired file: " + path)
        assets = 0
        for line in (package / "SHA256SUMS").read_text("utf-8").splitlines():
            digest, path = line.split("  ", 1)
            if not path.startswith(PREFIX):
                continue
            key = path.removeprefix(PREFIX)
            if key == CATALOG:  # Different formatting or unrelated roles may change.
                continue
            if key not in members or hashlib.sha256(z.read(key)).hexdigest() != digest:
                wrong.append("missing or changed: " + key)
            assets += int(key.startswith("assets/"))
        if assets != 976:
            wrong.append("incomplete dependency list")
        for name in ("gameplay/KnellMaterials", "gameplay/KingdomRuins", "gameplay/CitadelArchitecture"):
            if "dev/lastcitadel/" + name + ".class" not in members:
                wrong.append("class: " + name)
    if wrong:
        raise ValueError("\n".join(wrong[:16]) + f"\nRejected ({len(wrong)} differences)")
    return f"PASS {jar.name}: 10 approved templates, {assets} assets, {len(files)} kingdom NBT, no legacy duplicates"


def commands(slot):
    # A-R06 AreaLedger.origin(slot) and Plans.rotate(local, (55,48,55), turns).
    # Run on the server console while node 0 is active. Only the matching turn passes.
    for turn in range(4):
        tests = ["execute in lastcitadel:arena"]
        for x, y, z, block in ((27, 7, 27, "knell_sett"), (27, 6, 27, "knell_stone"),
                               (19, 8, 42, "ash_tumbril"), (19, 8, 43, "ash_shafts")):
            for _ in range(turn):
                x, z = 54-z, x
            tests.append(f"if block {1024*slot+x} {80+y} {z} lastcitadel:{block}")
        yield " ".join(tests)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("jar", type=Path)
    parser.add_argument("--package", type=Path, default=Path(__file__).parent)
    parser.add_argument("--slot", type=int, choices=range(1, 33), help="slot= from an active node=0 server log")
    args = parser.parse_args()
    try:
        print(verify(args.package, args.jar))
        if args.slot:
            print(*commands(args.slot), sep="\n")
    except (ValueError, KeyError, OSError, zipfile.BadZipFile) as e:
        raise SystemExit(str(e))
