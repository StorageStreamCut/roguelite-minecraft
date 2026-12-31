"""Bundle the existing Copper Star workshop for a separate client. Does not launch Minecraft."""
import argparse
import io
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
RES = PROJECT / "src/main/resources"
WORLD = HERE / "world/Copper-Star-BR01"
NBT = "data/lastcitadel/structure/citadel/copper_star.nbt"
JAR = PROJECT / "build/libs/lastcitadel-0.1.0.jar"


def package(jar, output):
    # Reject the older build with the same filename but without the board or the current NBT.
    with ZipFile(jar) as mod:
        if mod.read(NBT) != (RES / NBT).read_bytes():
            raise ValueError("Build the jar with the current copper_star.nbt first.")
        for path in ("blockstates/inn_oaths.json", "models/block/inn/oaths.obj",
                     "textures/block/inn/oaths.png"):
            mod.getinfo("assets/lastcitadel/" + path)
        for hero in ("warrior", "ranger", "mage", "priest"):
            path = f"assets/lastcitadel/textures/entity/classes/{hero}.png"
            if mod.read(path) != (RES / path).read_bytes():
                raise ValueError(f"Different atlas in the jar: {hero}")

    # Never include the contents of a running profile, logs or playerdata.
    world_files = ["level.dat", "icon.png"] + [
        f"region/r.{x}.{z}.mca" for x in (-1, 0) for z in (-1, 0)
    ]
    content = io.BytesIO()
    with ZipFile(content, "w", compression=ZIP_DEFLATED) as bundle:
        bundle.write(HERE / "INSTALL.txt", "INSTALL.txt")
        bundle.write(jar, "mods/" + JAR.name)
        for path in world_files:
            bundle.write(WORLD / path, f"saves/{WORLD.name}/{path}")
        bundle.write(RES / NBT, "editor/copper_star.nbt")
        for path in ("copper_star.schem", "manifest.json"):
            bundle.write(HERE / path, "editor/" + path)
    output.parent.mkdir(exist_ok=True, parents=True)
    with output.open("xb") as f:
        f.write(content.getbuffer())
    print(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jar", type=Path, default=JAR)
    parser.add_argument("--out", type=Path, default=PROJECT / "build/Copper-Star-BR01-review.zip")
    args = parser.parse_args()
    package(args.jar, args.out)
