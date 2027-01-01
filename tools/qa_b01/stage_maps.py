"""Materialize a fresh resources directory after A's co-op combine() step."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil

PREFIX = "src/main/resources/"
CATALOG = "data/lastcitadel/gameplay/rooms.json"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def stage(package, src, dest):
    src, dest, package = src.resolve(), dest.resolve(), package.resolve()
    if dest.exists() or dest.is_relative_to(src) or dest.is_relative_to(package):
        raise ValueError("Choose a new directory outside the inputs")
    with (package/"changes.json").open(encoding="utf-8") as f:
        delta = json.load(f)
    if digest(src/CATALOG) != delta["oldCatalogSha256"]:
        raise ValueError("Not the co-op.1 combined catalog. Review the newer roles before integration.")
    for name, old in delta["delete"].items():
        if digest(src/name.removeprefix(PREFIX)) != old:
            raise ValueError("Refusing to omit a modified template: " + name)
    for line in (package/"SHA256SUMS").read_text("utf-8").splitlines():
        expected, name = line.split("  ", 1)
        if not (package/name).resolve().is_relative_to(package) or digest(package/name) != expected:
            raise ValueError("Damaged export: " + name)
        if name in delta["unchanged"] and digest(src/name.removeprefix(PREFIX)) != expected:
            raise ValueError("Asset or court differs: " + name)
    add = {p.removeprefix(PREFIX) for p in delta["add"]}
    omit = {p.removeprefix(PREFIX) for p in delta["delete"]} | {CATALOG}
    if len(add) != 6 or any((src/key).exists() for key in add):
        raise ValueError("Unexpected street template in the input")
    if any(not (package/PREFIX/key).resolve().is_relative_to(package/PREFIX) for key in add):
        raise ValueError("Invalid source path")
    dest.mkdir(parents=True, exist_ok=False)
    for path in src.rglob("*"):
        if not path.is_file():
            continue
        rel = path.relative_to(src)
        if rel.as_posix() not in omit:
            (dest/rel).parent.mkdir(exist_ok=True, parents=True)
            shutil.copyfile(path, dest/rel)
    for key in add | {CATALOG}:
        (dest/key).parent.mkdir(exist_ok=True, parents=True)
        shutil.copyfile(package/PREFIX/key, dest/key)
    print("New resources directory:", dest)
    print("rooms.json", digest(dest/CATALOG))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("resources", type=Path)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--package", type=Path, default=Path(__file__).parent)
    args = parser.parse_args()
    stage(args.package, args.resources, args.destination)
