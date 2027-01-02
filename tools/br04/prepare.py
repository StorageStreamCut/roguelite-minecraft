"""Prepare one isolated dev camera profile. Never open or write to a source save."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[2]
A = "f62d3066d036b3899c161942d36c2f1a741d4366"
BASE = ROOT / "build/QA-B02"
OUT = ROOT / "build/BR04"


def verify():
    hashes = (ROOT / "docs/handoff/qa-b02/tidewatch-a.sha256").read_text(encoding="utf-8")
    expected = {p: v for v, p in (l.split("  ", 1) for l in hashes.splitlines())
                if p.startswith("Tidewatch-A/")}
    actual = {f.relative_to(BASE).as_posix(): sha256(f.read_bytes()).hexdigest()
              for f in (BASE / "Tidewatch-A").rglob("*") if f.is_file()}
    if expected != actual or len(actual) != 6:
        raise ValueError("A pristine QA-B02 Tidewatch-A export is required")
    meta = json.loads((BASE / "Tidewatch-A/lastcitadel/tidewatch.json").read_bytes())
    marker, = [m for m in meta["template"]["markers"] if m["type"] == "TRAINING"]
    origin = meta["workshop"]["origin"]
    point = tuple(origin[key] + marker["at"][key] for key in "xyz")
    if marker["tag"] != "training" or point != (-37, 83, -30) or meta["dimension"] != "lastcitadel:tidewatch":
        raise ValueError("Unexpected station", marker, point)
    print("PASS six input files and TRAINING/training", point)


def prepare(name, mods):
    if not re.fullmatch(r"[a-z0-9-]+", name):
        raise ValueError(name)
    verify()
    view = OUT / ("view-" + name)
    view.mkdir(parents=True, exist_ok=False)
    save = view / "saves/Tidewatch"
    workshop = BASE / "Tidewatch"
    if (workshop / "session.lock").exists():
        raise ValueError("Workshop in use")
    shutil.copytree(workshop, save)
    for folder in ("dimensions", "lastcitadel"):
        shutil.copytree(BASE / "Tidewatch-A" / folder, save / folder, dirs_exist_ok=True)
    for folder in ("dimension", "dimension_type", "worldgen/biome"):
        file = f"data/lastcitadel/{folder}/tidewatch.json"
        data = subprocess.check_output(["git", "cat-file", "blob", A + ":src/main/resources/" + file], cwd=ROOT)
        dest = view / "dev-resources" / file
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
        print(sha256(data).hexdigest(), file)
    if mods:
        noon = ROOT / "art/knell/noon"
        for directory in ("config", "mods", "shaderpacks"):
            (view / directory).mkdir()
        for jar in ("iris-neoforge-1.8.12+mc1.21.1.jar", "sodium-neoforge-0.6.13+mc1.21.1.jar"):
            shutil.copyfile(mods / jar, view / "mods" / jar)
            print(sha256((view / "mods" / jar).read_bytes()).hexdigest(), jar)
        shader = "shaderpacks/LastCitadel-GreyNoon-0.2.zip"
        shutil.copyfile(noon / shader, view / shader)
        for file in ("iris.properties", "sodium-options.json"):
            shutil.copyfile(noon / file, view / "config" / file)
    (view / "options.txt").write_text("""version:3955
onboardAccessibility:false
tutorialStep:none
pauseOnLostFocus:false
renderDistance:8
simulationDistance:5
entityDistanceScaling:1.0
gamma:0.48
fovEffectScale:0.0
bobView:false
lang:ru_ru
guiScale:2
soundCategory_master:0.0
showAutosaveIndicator:false
maxFps:60
enableVsync:false
resourcePacks:["vanilla","mod_resources"]
""", encoding="utf-8")
    print(view)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("name")
    cli.add_argument("--mods", type=Path)
    args = cli.parse_args()
    prepare(args.name, args.mods)
