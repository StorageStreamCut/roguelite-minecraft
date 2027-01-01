"""Assemble the B-R03.1 review in a separate directory. Never checkout or edit branch A."""
import argparse
import hashlib
import io
import os
from pathlib import Path
import subprocess
import zipfile

CORE = "332ad64d8eeb845fa62f815e7c89253410d36016"
BASE = "f2da51cbcd53343361a4912e557ceb0cc5694953"
ART = "cc58b7ecc8ca0c1adb4b39b1f3095011ad882b8b"
DIALOGUE = "76d1418c44911769420789584ba291f414fe47d7"
MAP = "4941b540f05b6a282775808e392d04c1a16eec25"
ROOT = Path(__file__).resolve().parents[2]
JAVA = "src/main/java/dev/lastcitadel/"
ASSETS = "src/main/resources/assets/lastcitadel/"
DATA = "src/main/resources/data/lastcitadel/"
SHARED = {JAVA + path + ".java" for path in (
    "gameplay/GameplayBootstrap", "gameplay/KingdomGameplay",
    "client/combat/CourtRenderer", "client/combat/Residents"
)}
F_FILE = DATA + "gameplay/copper-star-catalog.json"
D_FILES = {ASSETS + "figures/npc/" + name + ".json" for name in (
    "catalog", "manifest", "guard", "innkeeper", "weaver", "quay", "motion/household"
)} | {ASSETS + "textures/entity/npc/" + name + ".png" for name in ("quay", "tidewatch")}
ISLAND = DATA + "structure/citadel/tidewatch.nbt"


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def require(ok, message):
    if not ok:
        raise SystemExit(message)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path, help="New directory for the combined build")
    parser.add_argument("--rev", default="HEAD", help="B-R03.1 commit")
    parser.add_argument("--worktree", action="store_true", help="Use uncommitted B files, omit build IDs")
    args = parser.parse_args()
    out = args.out.resolve()
    rev = git("rev-parse", "--verify", args.rev + "^{commit}").decode().strip()
    require(git("merge-base", rev, BASE).decode().strip() == BASE, "Wrong B lineage")
    require(not out.exists(), "Use a fresh destination")
    changed = set(git("diff", "--name-only", BASE, rev, "--", "src").decode().splitlines())
    if args.worktree:
        changed.update(git("diff", "--name-only", rev, "--", "src").decode().splitlines())
        changed.update(git("ls-files", "--others", "--exclude-standard", "src").decode().splitlines())
    require(D_FILES | {F_FILE} <= changed, "Missing approved resources")
    for path in changed - SHARED - D_FILES - {F_FILE}:
        require(path.startswith((JAVA + "gameplay/tavern/", JAVA + "client/combat/tavern/",
                                 "src/test/java/dev/lastcitadel/gameplay/tavern/",
                                 "src/dev/java/dev/lastcitadel/client/combat/tavern/")),
                "Out of scope for B-R03.1: " + path)
    out.mkdir(parents=True)
    with zipfile.ZipFile(io.BytesIO(git("archive", "--format=zip", CORE, "--", "src", "gradle",
            "build.gradle", "settings.gradle", "gradle.properties", "gradlew", "gradlew.bat",
            "tools/verify_jar.py"))) as archive:
        archive.extractall(out)
    (out / "gradlew").chmod(0o755)
    require((out / ISLAND).read_bytes() == git("show", MAP + ":" + ISLAND), "Unexpected island")
    # Apply only B's delta to shared seams. Abort on a conflict rather than replacing A's UI.
    for path in sorted(changed):
        data = (ROOT / path).read_bytes() if args.worktree else git("show", rev + ":" + path)
        dst = out / path
        if not path.endswith(".png"):
            data = data.replace(b"\r\n", b"\n")
        if path in D_FILES:
            require(data == git("show", ART + ":" + path), "Unapproved artwork: " + path)
        if path == F_FILE:
            require(data == git("show", DIALOGUE + ":docs/npc-narrative/copper-star-catalog.json"),
                    "Unexpected dialogue")
        if path in SHARED:
            common, change = out / ".base.java", out / ".change.java"
            # git archive honors '* text=auto' with native CRLF on Windows.
            # Use canonical blobs on both sides of the three-way merge.
            dst.write_bytes(git("show", CORE + ":" + path))
            common.write_bytes(git("show", BASE + ":" + path))
            change.write_bytes(data)
            data = git("merge-file", "-p", str(dst), str(common), str(change))
            common.unlink()
            change.unlink()
        else:
            require(not dst.exists(), "Would overwrite " + path)
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(data)
    if not args.worktree:
        with (out / "gradle.properties").open("a", encoding="utf-8", newline="\n") as props:
            props.write(f"\ncoreCommit={CORE}\ngameplayCommit={rev}\n")
    print("A", CORE, "B", "working copy" if args.worktree else rev)
    print("B-R01 SHA-256", hashlib.sha256((out / ISLAND).read_bytes()).hexdigest())
    print(len(changed), "B files applied in", out)


if __name__ == "__main__":
    main()
