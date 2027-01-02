"""Assemble a new, offline GameTest tree from pinned B + local BR05 inputs. Does not launch Minecraft."""
import argparse
from io import BytesIO
from pathlib import Path
import json
import re
import shutil
import subprocess
import sys
import zipfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from prepare import BASE, OUT, ROOT, blob, verify

BEFORE = "205473d13144f0f0ec2835ae7056ddfae28bfd9c"
CODE = "ea51607ef2109c0a9516e455dfb487504734400f"
CORE = "116ae8c04a0ffb67c36ebedcb870a945583ca209"


def stage(name, before):
    if not re.fullmatch(r"[a-z0-9-]+", name):
        raise ValueError(name)
    verify()
    meta = json.loads((BASE / "Tidewatch-A/lastcitadel/tidewatch.json").read_bytes())
    for tag, expected in (("training", (-37,83,-30)), ("kingdom", (0,90,-104))):
        marker, = [m for m in meta["template"]["markers"] if m["tag"] == tag]
        pos = tuple(meta["workshop"]["origin"][axis] + marker["at"][axis] for axis in "xyz")
        if pos != expected:
            raise ValueError(pos)
    tree = ROOT / ".tools/br05" / name
    tree.mkdir(parents=True, exist_ok=False)
    revision = BEFORE if before else CODE
    capture = "view-e-dusk01" if before else "view-night-iris"
    archive = subprocess.check_output(["git", "archive", "--format=zip", revision, "src", "gradle",
                                       "gradle.properties", "build.gradle", "settings.gradle",
                                       "gradlew", "gradlew.bat"], cwd=ROOT)
    with zipfile.ZipFile(BytesIO(archive)) as z:
        z.extractall(tree)
    shutil.copyfile(HERE / "NightServer.java", tree / "src/dev/java/dev/lastcitadel/gameplay/NightServer.java")
    game = tree / "run-gametest"
    shutil.copytree(BASE / "Tidewatch-A", game / "world")
    (game / "server.properties").write_text("server-ip=127.0.0.1\n", encoding="utf-8")
    dev = tree / "src/dev/resources"
    for path in ("dimension/tidewatch", "dimension_type/tidewatch", "worldgen/biome/tidewatch",
                 "dimension/arena", "dimension_type/twilight"):
        rel = "data/lastcitadel/" + path + ".json"
        data = blob(CORE, "src/main/resources/" + rel)
        if path.endswith("/tidewatch"):
            expected = json.loads(data)
            if path == "dimension_type/tidewatch" and not before:
                expected.update(fixed_time=18000, effects="lastcitadel:tide_night")
            data = (OUT / capture / "dev-resources" / rel).read_bytes()
            if json.loads(data) != expected:
                raise ValueError(rel)
        dest = dev / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        with dest.open("xb") as file:
            file.write(data)
    # GameTestServer creates its dimensions exclusively from the built-in FLAT preset.
    # Extend it only in this throwaway dev resource directory, not in the mod.
    flat = "data/minecraft/worldgen/world_preset/flat.json"
    jar = OUT / "out/moddev/artifacts/neoforge-21.1.269-client-extra-aka-minecraft-resources.jar"
    with zipfile.ZipFile(jar) as z:
        preset = json.loads(z.read(flat))
    for key in ("tidewatch", "arena"):
        data = (dev / f"data/lastcitadel/dimension/{key}.json").read_bytes()
        preset["dimensions"]["lastcitadel:" + key] = json.loads(data)
    (dev / flat).parent.mkdir(parents=True, exist_ok=True)
    with (dev / flat).open("x", encoding="utf-8") as file:
        json.dump(preset, file)
    print("Staged", tree)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("name")
    cli.add_argument("--before", action="store_true", help="Use B-R04, the dusk fixture and -Pprobe=br05-before")
    args = cli.parse_args()
    stage(args.name, args.before)
