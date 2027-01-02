"""Prepare a fresh dev client. Input is a closed workshop copy created by apply_gate.py."""
import argparse
from hashlib import sha256
from pathlib import Path
import re
import shutil

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "build/QA-B02"
NOON = ROOT / "art/knell/noon"


def prepare(name, shader, mods):
    if not re.fullmatch(r"[a-z0-9-]+",name):
        raise ValueError(name)
    home = OUT / ("view-" + name)
    world = OUT / "Tidewatch"
    if (world / "session.lock").exists() or not (world / "level.dat").exists():
        raise ValueError("Start from the closed QA-B02 copy")
    home.mkdir(exist_ok=False)
    shutil.copytree(world,home / "saves/Tidewatch")
    if shader:
        if not mods:
            raise ValueError("Pass --mods with an isolated Iris/Sodium directory")
        for glob in ("iris-neoforge-*.jar","sodium-neoforge-*.jar"):
            file, = mods.glob(glob)
            (home/"mods").mkdir(exist_ok=True)
            print(file.name,sha256(file.read_bytes()).hexdigest())
            shutil.copyfile(file,home/"mods"/file.name)
        pack = NOON / "shaderpacks/LastCitadel-GreyNoon-0.2.zip"
        (home/"shaderpacks").mkdir()
        shutil.copyfile(pack,home/"shaderpacks"/pack.name)
        print(pack.name,sha256(pack.read_bytes()).hexdigest())
        (home/"config").mkdir()
        for f in ["iris.properties","sodium-options.json"]:
            shutil.copyfile(NOON/f,home/"config"/f)
    (home / "options.txt").write_text("""version:3955
onboardAccessibility:false
pauseOnLostFocus:false
renderDistance:9
simulationDistance:5
entityDistanceScaling:1.0
gamma:0.48
fovEffectScale:0.0
bobView:false
lang:ru_ru
guiScale:2
soundCategory_master:0.0
showAutosaveIndicator:false
maxFps:100
enableVsync:false
resourcePacks:["vanilla","mod_resources"]
""",encoding="utf-8")
    print(home)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("name")
    cli.add_argument("--shader",action="store_true")
    cli.add_argument("--mods",type=Path)
    args = cli.parse_args()
    prepare(args.name, args.shader, args.mods)
