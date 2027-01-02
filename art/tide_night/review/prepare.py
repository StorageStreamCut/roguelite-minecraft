"""Create a disposable camera client, never install or edit an existing save/profile."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = ROOT / "build/QA-B02"
OUT = ROOT / "build/BR05"
A = "f62d3066d036b3899c161942d36c2f1a741d4366"
GATE = "4a2966b34054ce3561e6a5e370bdf799a012616c"
PACK = "LastCitadel-GreyNoon-0.2.zip"


def blob(rev, path):
    return subprocess.check_output(["git", "cat-file", "blob", f"{rev}:{path}"], cwd=ROOT)


def inventory(raw):
    return {path: h for h, path in (line.split("  ", 1) for line in raw.splitlines())}


def digest(file):
    return sha256(file.read_bytes()).hexdigest()


def verify():
    hashes = inventory(blob(GATE, "docs/handoff/qa-b01/delivery.sha256").decode())
    delta = json.loads(blob(GATE, "art/tide_gate/delta.json"))
    for name, part in delta["variants"].items():
        expected = {p: v for p, v in hashes.items() if p.startswith(name + "/")}
        for file, pair in part["regions"].items():
            path = f"{name}/{part['storage']}/{file}"
            if expected[path] != pair["before"]:
                raise ValueError(path)
            expected[path] = pair["after"]
        actual = {f.relative_to(BASE).as_posix(): digest(f)
                  for f in (BASE / name).rglob("*") if f.is_file()}
        if actual != expected:
            raise ValueError(f"{name} must be the closed QA-B02 export")
        print("PASS", name, len(actual), "files, delta", GATE)
    meta = json.loads((BASE / "Tidewatch-A/lastcitadel/tidewatch.json").read_bytes())
    print("Markers", len(meta["template"]["markers"]), meta["dimension"])


def fixtures(view, args):
    # A's immutable blobs are mounted only in dev runs. No time-setting code in the game.
    for folder in ("dimension", "dimension_type", "worldgen/biome"):
        file = f"data/lastcitadel/{folder}/tidewatch.json"
        data = blob(A, "src/main/resources/" + file)
        if folder == "dimension_type":
            dt = json.loads(data)
            if (dt["fixed_time"], dt["effects"], dt["ambient_light"]) != (12600, "minecraft:overworld", 0):
                raise ValueError(dt)
            dt["fixed_time"] = args.time
            if args.night:
                dt["effects"] = "lastcitadel:night_review" if args.study else "lastcitadel:tide_night"
            if args.night or args.time != 12600:
                data = (json.dumps(dt, indent=2) + "\n").encode()
        dest = view / "dev-resources" / file
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
        print(digest(dest), file)


def profile(view, args):
    plain = args.profile in ("bare", "plain")
    full = args.profile.startswith("e-")
    shader = args.profile in ("grey", "e-grey")
    active = ["vanilla", "mod_resources"]
    files = inventory((HERE / "profile.sha256").read_text(encoding="utf-8"))
    for path, want in files.items():
        dest = view / path
        if path.startswith("resourcepacks/"):
            if args.profile == "bare":
                continue
            active.append("file/" + dest.name)
        elif plain:
            continue
        elif not full and not path.startswith(("mods/iris-", "mods/sodium-neoforge-",
                                              "config/iris.", "config/sodium-options.", "shaderpacks/")):
            continue
        f = args.client / path
        if digest(f) != want:
            raise ValueError(f"Unpinned input {f}")
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(f, dest)
    if args.routed:
        if not shader:
            raise ValueError("The Iris route needs a shader profile")
        from_pack = HERE.parent / "iris/pack.py"
        subprocess.run([sys.executable, str(from_pack), str(view / "shaderpacks")], check=True)
        routed, = (view / "shaderpacks").glob("*-TideNight-*.zip")
        iris = view / "config/iris.properties"
        iris.write_bytes(iris.read_bytes().replace(PACK.encode(), routed.name.encode()))
    if not plain and not shader:
        iris = view / "config/iris.properties"
        iris.write_bytes(iris.read_bytes().replace(b"enableShaders=true", b"enableShaders=false"))
    options = """version:3955
onboardAccessibility:false
tutorialStep:none
pauseOnLostFocus:false
renderDistance:8
simulationDistance:6
entityDistanceScaling:1.0
fovEffectScale:0.0
bobView:false
lang:ru_ru
guiScale:2
soundCategory_master:0.0
showAutosaveIndicator:false
maxFps:60
enableVsync:false
autoJump:false
"""
    options += "resourcePacks:" + json.dumps(active, separators=(",", ":")) + "\n"
    (view / "options.txt").write_text(options, encoding="utf-8")
    print(args.profile, len(list((view / "mods").glob("*.jar"))), "mods + B, packs", active)


def prepare(args):
    verify()
    if args.study:
        args.night = True
    if args.night and args.time != 18000:
        raise ValueError("Night studies use the midnight fixture")
    if not re.fullmatch(r"[a-z0-9-]+", args.name):
        raise ValueError(args.name)
    view = OUT / ("view-" + args.name)
    view.mkdir(parents=True, exist_ok=False)
    save = view / "saves/Tidewatch"
    # Same Creative host for every run. Use the approved external copies of the regions/metadata.
    # Packs are selected once in options so the bare control has no automatic world pack.
    shutil.copytree(BASE / "Tidewatch", save, ignore=shutil.ignore_patterns("resources.zip", "lastcitadel"))
    for sub in ("dimensions", "lastcitadel"):
        shutil.copytree(BASE / "Tidewatch-A" / sub, save / sub)
    fixtures(view, args)
    profile(view, args)
    rows = (HERE / "cameras.txt").read_text(encoding="utf-8").splitlines()
    shots = [l for l in rows if l.strip() and not l.startswith("#")]
    if args.only:
        shots = [l for l in shots if l.split()[0] in args.only]
        if len(shots) != len(args.only):
            raise ValueError("Check --only")
    if args.echo:
        at = next(i for i, line in enumerate(shots) if line.startswith("gate "))
        shots.insert(at + 1, shots[at].replace("gate", "gate-later", 1))
    if args.trip:
        square = next(line for line in rows if line.startswith("square "))
        shots.extend(square.replace("square", label, 1) for label in ("outside", "back"))
    (view / "shots.txt").write_text("\n".join(shots) + "\n", encoding="utf-8")
    (view / "test.properties").write_text(
        f"fixed={args.time}\nnight={str(args.night).lower()}\nstudy={str(args.study).lower()}\npaths={str(args.paths).lower()}\nprofile={args.profile}\n", encoding="ascii")
    print(view)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("name")
    cli.add_argument("--client", type=Path, required=True, help="Read-only reference client 0.1.0-coop.1")
    cli.add_argument("--profile", choices=["bare", "plain", "off", "grey", "e-off", "e-grey"], required=True)
    cli.add_argument("--time", type=int, choices=[12600, 18000], required=True)
    cli.add_argument("--night", action="store_true")
    cli.add_argument("--study", action="store_true")
    cli.add_argument("--paths", action="store_true")
    cli.add_argument("--routed", action="store_true")
    cli.add_argument("--echo", action="store_true", help="Repeat the gate camera to check motion")
    cli.add_argument("--trip", action="store_true", help="Visit the local Overworld and return with the same profile")
    cli.add_argument("--only", nargs="+")
    prepare(cli.parse_args())
