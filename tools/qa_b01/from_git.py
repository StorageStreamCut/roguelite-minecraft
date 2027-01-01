"""Rebuild or check the complete QA-B01 map input from a clean B checkout.

Only the Python 3.10+ standard library is required. No local A workspace or old
co-op distribution is needed. The output is a subset of src/main/resources.
"""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[2]
DOC = ROOT / "docs/handoff/qa-b01"
SRC = "src/main/resources/"
CATALOG = "data/lastcitadel/gameplay/rooms.json"
KINGDOM = "data/lastcitadel/structure/kingdom/"


def sums(name):
    result = {}
    for line in (DOC/name).read_text("utf-8").splitlines():
        digest, key = line.split("  ", 1)
        if key in result or key.startswith("/") or ".." in key.split("/") or "\\" in key or ":" in key:
            raise ValueError("Invalid path: " + key)
        result[key] = digest
    return result


def sources():
    expected = sums("runtime.sha256")
    catalog = (DOC/"rooms.json").read_bytes()
    rows = json.loads(catalog)
    nbt = {KINGDOM + r["name"] + ".nbt" for r in rows if r["role"] != "LOBBY"}
    assets = {k for k in expected if k.startswith("assets/lastcitadel/")}
    if len(assets) != 976 or len(nbt) != 19 or expected.keys() != assets | nbt | {CATALOG}:
        raise ValueError("Wrong QA-B01 inventory")
    paths = {k: ROOT/SRC/k for k in expected}
    paths[CATALOG] = DOC/"rooms.json"
    overrides = ROOT/"art/knell/noon/resources"
    for key in assets:
        if (overrides/key).is_file():
            paths[key] = overrides/key
    manifest = json.loads((DOC/"manifest.json").read_bytes())
    for workshop in manifest["workshops"]:
        for placement in workshop["placements"]:
            key = placement["nbt"].removeprefix(SRC)
            if key not in nbt or expected[key] != placement["sha256"]:
                raise ValueError("Unexpected NBT: " + key)
            paths[key] = ROOT/placement["sourceNbt"]
    files = {}
    for key, path in paths.items():
        data = path.read_bytes()
        if path.suffix in (".json", ".mcmeta", ".obj", ".mtl"):
            data = data.replace(b"\r\n", b"\n")
        if sha256(data).hexdigest() != expected[key]:
            raise ValueError("Source differs from QA-B01: " + str(path))
        files[key] = data
    return files


def check_jar(jar, files):
    retired = {k.removeprefix(SRC) for k in sums("retired.sha256")}
    with zipfile.ZipFile(jar) as z:
        names = set(z.namelist())
        if len(names) != len(z.infolist()) or z.testzip():
            raise ValueError("Duplicate or corrupt member in " + str(jar))
        obsolete = names & retired
        extra = {k for k in names if k.startswith(KINGDOM) and k.endswith(".nbt")} - files.keys()
        if obsolete or extra:
            raise ValueError("Retired or extra templates: " + str(sorted(obsolete | extra)))
        for key, data in files.items():
            if key not in names or z.read(key) != data:
                raise ValueError("Missing or different JAR resource: " + key)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("--out", type=Path, help="new directory containing the map subset of src/main/resources")
    target.add_argument("--jar", type=Path, help="check the exact map inventory in an assembled JAR")
    args = parser.parse_args()
    files = sources()
    if args.jar:
        check_jar(args.jar, files)
    else:
        dest = args.out.resolve()
        dest.mkdir(exist_ok=False, parents=True)
        for key, data in files.items():
            path = dest/key
            path.parent.mkdir(exist_ok=True, parents=True)
            path.write_bytes(data)
    print("PASS", args.jar or args.out, len(files), "files: rooms.json, 19 kingdom NBT, 976 assets")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, OSError, zipfile.BadZipFile) as e:
        raise SystemExit(str(e))
