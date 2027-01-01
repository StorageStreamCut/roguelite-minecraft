"""Export an isolated A-R06 review tree from two Git objects. Never patch the checkout."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import subprocess
import zipfile

ROOT = Path(__file__).resolve().parents[2]
DELIVERY = "d8c332ef0973ebdc952da14f1cdcc66de2806761"
MANIFEST = "665f22c4ba554c82e0b9bbb2814553b730e58f7d816b285077f4c43e421b10bc"
JAVA = "src/main/java/dev/lastcitadel/"
RES = "src/main/resources/"
CATALOG = RES + "data/lastcitadel/gameplay/rooms.json"
ASSETS = RES + "assets/lastcitadel/"
NOON = "art/knell/noon/"
COURTS = "art/knell/approaches/"
ROLES = {"CHEST", "MERCHANT"}
GUARDS = {"knell_mint": 4, "knell_assay": 6, "knell_regalia": 8, "knell_keel": 5}


def git(*args):
    return subprocess.check_output(["git", "-c", "core.autocrlf=input", *args], cwd=ROOT)


def archive(rev, *paths):
    return zipfile.ZipFile(io.BytesIO(git("archive", "--format=zip", rev, "--", *paths)))


def require(ok, message):
    if not ok:
        raise ValueError(message)


def export(core, out):
    with archive(core, "src", "gradle", "gradle.properties", "build.gradle", "settings.gradle",
                 "gradlew", "gradlew.bat", "tools/verify_jar.py") as base:
        base.extractall(out)
    (out / "gradlew").chmod(0o755)
    with archive(DELIVERY, ASSETS, JAVA + "gameplay", NOON + "java", NOON + "resources/assets",
                 COURTS + "blueprints.json", COURTS + "manifest.json", COURTS + "resources") as b:
        def save(path, data):
            file = out / path
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_bytes(data)

        def save_json(path, obj):
            save(path, (json.dumps(obj, ensure_ascii=False, indent=2) + "\n").encode())

        # B's shared C-R03 blocks, registration and the single Grey Noon material implementation.
        for name in ("GameplayBootstrap", "CitadelArchitecture", "KingdomRuins"):
            path = JAVA + "gameplay/" + name + ".java"
            if name == "GameplayBootstrap":
                require(b.read(path).replace(b"        KnellMaterials.register(modBus);\n", b"")
                        == (out / path).read_bytes(), "Unexpected bootstrap delta")
            save(path, b.read(path))
        save(JAVA + "gameplay/KnellMaterials.java", b.read(NOON + "java/KnellMaterials.java"))
        save(JAVA + "client/combat/KnellSky.java", b.read(NOON + "java/KnellSky.java"))
        for path in b.namelist():
            if path.endswith("/"):
                continue
            if path.startswith(ASSETS + "lang/"):
                entries = json.loads(b.read(path))
                entries.update(json.loads((out / path).read_bytes()))
                save_json(path, entries)
            elif path.startswith(ASSETS) and not (out / path).exists():
                save(path, b.read(path))
            elif path.startswith(NOON + "resources/assets/"):
                save(RES + path.removeprefix(NOON + "resources/"), b.read(path))

        raw = b.read(COURTS + "manifest.json")
        require(hashlib.sha256(raw).hexdigest() == MANIFEST, "Unexpected B manifest")
        manifest = json.loads(raw)
        require(manifest["schema"] == 1 and manifest["worldId"] == "lastcitadel:cursed_kingdom",
                "Expected cursed_kingdom v1")
        rooms = json.loads(b.read(COURTS + "blueprints.json"))
        placements = {p["structure"]: p for p in manifest["workshop"]["placements"]}
        require([r["name"] for r in rooms] == list(GUARDS), "Expected four courtyards")
        for blueprint, template in zip(rooms, manifest["rooms"], strict=True):
            fields = blueprint.copy()
            name = fields.pop("name")
            key = "lastcitadel:kingdom/" + name
            require(template == dict(fields, structure=key), "Blueprint mismatch: " + name)
            placement = placements[key]
            markers = [m["type"] for m in fields["markers"]]
            require(fields["role"] in ROLES and markers.count(fields["role"]) == 1
                    and markers.count("ENEMY") == GUARDS[name], "Invalid stations or guards: " + name)
            nbt = "data/lastcitadel/structure/kingdom/" + name + ".nbt"
            data = b.read(COURTS + "resources/" + nbt)
            require(hashlib.sha256(data).hexdigest() == placement["sha256"], "NBT mismatch: " + name)
            save(RES + nbt, data)
        keep = [r for r in json.loads((out / CATALOG).read_bytes()) if r["role"] not in ROLES]
        save_json(CATALOG, keep + rooms)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, help="New directory under .tools/")
    parser.add_argument("--core", default="HEAD")
    args = parser.parse_args()
    target = args.destination.resolve()
    require(target.is_relative_to((ROOT / ".tools").resolve()), "Use a fresh directory under .tools/")
    sha = git("rev-parse", "--verify", args.core + "^{commit}").decode().strip()
    target.mkdir(parents=True, exist_ok=False)
    export(sha, target)
    print(f"Review tree {target}\nA {sha}\nB {DELIVERY}")
