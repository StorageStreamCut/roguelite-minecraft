"""Prepare a fresh, isolated client for the QA-B01 camera. Never start the installed client."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import zipfile

from from_git import DOC, ROOT, sums

BASE = ROOT / "build/QA-B01-view"
OUT = ROOT / "build/QA-B01"
JAR = "mods/lastcitadel-0.1.0.jar"
PACK = "datapacks/QA-B01-test-only.zip"
BR01 = "LastCitadel-BR01-1.0.zip"
STREETS = "LastCitadel-BR02-Streets-1.1.zip"


def check(path, expected):
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError("Unexpected input: " + str(path))


def prepare(mode, index, client):
    if index < 1:
        raise ValueError("Use a positive session number")
    delivery = sums("delivery.sha256")
    audit = json.loads((DOC / "audit.json").read_bytes())
    jar = client / JAR if mode == "Tidewatch" else OUT / "Run" / JAR
    check(jar, audit["baseline" if mode == "Tidewatch" else "test"]["sha256"])
    check(OUT / "Tidewatch.zip", delivery["Tidewatch.zip"])
    packs = client / "resourcepacks"
    check(packs / BR01, delivery["Tidewatch/resources.zip"])
    check(packs / STREETS, delivery["Combat/resourcepacks/" + STREETS])
    if mode != "Tidewatch":
        import nbtlib as nb
        check(OUT / "Run" / PACK, delivery["Run/" + PACK])

    if not BASE.exists():
        BASE.mkdir(parents=True)
        for f in ("gradlew.bat", "gradlew", "settings.gradle", "build.gradle", "gradle.properties"):
            shutil.copy(ROOT / f, BASE / f)
        shutil.copytree(ROOT / "gradle/wrapper", BASE / "gradle/wrapper")
    if (BASE / "src").exists():
        raise ValueError("Expected an isolated Gradle project without src")
    root = BASE / f"view-{mode}{index}"
    root.mkdir(exist_ok=False)
    save = root / "saves" / mode
    save.mkdir(parents=True)
    with zipfile.ZipFile(OUT / "Tidewatch.zip") as z:
        if mode == "Tidewatch":
            z.extractall(root / "saves")
        else:
            # Empty flat world: retain only generation settings, no island region or player.
            with z.open("Tidewatch/level.dat") as source, (save / "level.dat").open("xb") as dest:
                shutil.copyfileobj(source, dest)
            level = nb.load(save / "level.dat")
            data = level["Data"]
            data["LevelName"] = nb.String(mode)
            data.pop("Player", None)
            data["Difficulty"] = nb.Byte(2)
            data["GameType"] = nb.Int(1)
            data["DataPacks"]["Enabled"].append(nb.String("file/QA-B01-test-only.zip"))
            (save / "datapacks").mkdir()
            shutil.copyfile(OUT / "Run" / PACK, save / PACK)
            level.save(save / "level.dat")
    (root / "resourcepacks").mkdir()
    for name in (BR01, STREETS):
        shutil.copyfile(packs / name, root / "resourcepacks" / name)
    (root / "options.txt").write_text(f"""version:3955
onboardAccessibility:false
pauseOnLostFocus:false
renderDistance:12
simulationDistance:5
entityDistanceScaling:1.0
gamma:0.6
fovEffectScale:0.0
bobView:false
lang:ru_ru
guiScale:2
soundCategory_master:0.0
showAutosaveIndicator:false
maxFps:60
enableVsync:false
resourcePacks:["vanilla","mod_resources","file/{BR01}","file/{STREETS}"]
""", encoding="utf-8")
    print("Prepared", root, "with", jar)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["Tidewatch", "Run", "Survey"])
    parser.add_argument("index", type=int)
    parser.add_argument("client", type=Path, help="Original coop.1 client directory (read only)")
    args = parser.parse_args()
    prepare(args.mode, args.index, args.client)
