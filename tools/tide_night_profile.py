"""Reproduce the R-LOBBY-NIGHT review profile without touching the source pack or any save."""
import argparse
from hashlib import sha256
from pathlib import Path
import subprocess

APPROVAL = "3aec3d23f6c339e1c43f4cd310faa9e56c6330de"
IMPLEMENTATION = "ea51607ef2109c0a9516e455dfb487504734400f"
OLD = "LastCitadel-GreyNoon-0.2.zip"
NIGHT = "LastCitadel-GreyNoon-0.2-TideNight-1.0.zip"
PACK_HASH = "b87ff5bee47cb493ff41fe399306ad6cb83e705fc367090ac868a5921ce11ac6"
JAR_HASH = "83c12973d5f7d00cc137767d22c23448b930fa70e76ebc27edd22cbc89d4039e"
OPTIONS_HASH = "1a39603b6447846bb0baa9906864212b8cbd0beea12e5f19e6682642a3ac0756"
SERVER = ("ferritecore-", "lithium-", "modernfix-", "lithium.properties")


def blob(rev, path):
    return subprocess.check_output(["git", "cat-file", "blob", f"{rev}:{path}"],
                                   cwd=Path(__file__).resolve().parents[1])


def checked(label, data, expected):
    if sha256(data).hexdigest() != expected:
        raise ValueError(f"Unexpected SHA-256 for {label}")
    return data


def prepare(source, jar, output):
    if output.exists() or output.is_relative_to(source):
        raise ValueError("Choose a new directory outside the reference profile")
    # Use B's exact, closed version of E's 13-mod client. Ignore archives, old mod and installers.
    listing = blob(APPROVAL, "art/tide_night/review/profile.sha256").decode().splitlines()
    files = {}
    for entry in listing:
        expected, name = entry.split("  ", 1)
        for side in ("client", "server"):
            if side == "server" and not Path(name).name.startswith(SERVER):
                continue
            path = f"{side}/{name}"
            files[path] = checked(path, (source / path).read_bytes(), expected)
    if len(files) != 36:
        raise ValueError("Expected 30 client and 6 server files")
    options = "client/options.txt"
    files[options] = checked(options, (source / options).read_bytes(), OPTIONS_HASH)
    for side in ("client", "server"):
        files[f"{side}/mods/lastcitadel-0.1.0.jar"] = checked(jar, jar.read_bytes(), JAR_HASH)
    pack = "shaderpacks/" + NIGHT
    files["client/" + pack] = checked(pack, blob(IMPLEMENTATION, "art/tide_night/" + pack), PACK_HASH)

    # Preserve enableShaders, BOM, line endings and the original Grey Noon archive.
    config = "client/config/iris.properties"
    selection = ("shaderPack=" + OLD).encode()
    if files[config].count(selection) != 1:
        raise ValueError("Missing or ambiguous Grey Noon selection")
    files[config] = files[config].replace(selection, ("shaderPack=" + NIGHT).encode())

    output.mkdir(parents=True, exist_ok=False)
    for name, data in sorted(files.items()):
        path = output / name
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as f:
            f.write(data)
        if path.read_bytes() != data:
            raise OSError(f"Copy mismatch for {path}")
        print(f"{sha256(data).hexdigest()}  {name}")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("reference", type=Path, help="LastCitadel-Coop-Ready-0.1.0-coop.1")
    cli.add_argument("jar", type=Path, help="release JAR built from A 3c7bf926")
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    prepare(args.reference.resolve(strict=True), args.jar.resolve(strict=True), args.output.resolve())
