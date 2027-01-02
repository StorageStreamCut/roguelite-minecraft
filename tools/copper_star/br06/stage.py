"""Reproduce B-R06 in a fresh dev copy. Never switch branches or write to an A checkout."""
from argparse import ArgumentParser
import hashlib
import io
from pathlib import Path
import subprocess
import zipfile

ROOT = Path(__file__).resolve().parents[3]
A = "a2a228817c4aba51031a6200b2f4deb994f53dde"
B = "8aff0c7cad0497844c117046ee19d8a34dc2be93"
BASE = "3aec3d23f6c339e1c43f4cd310faa9e56c6330de"
GAME = "src/main/java/dev/lastcitadel/"
ASSETS = "src/main/resources/"
DEV = "src/dev/java/dev/lastcitadel/"
PROPOSAL = "docs/handoff/b-r06/station-for-a.diff"
INPUTS = ("src", "gradle", "gradlew", "gradlew.bat", "gradle.properties", "build.gradle",
          "settings.gradle", "tools/verify_jar.py")
STAND = "3ca9b54be6082f035096ba4213a10d9673cda728f65bf82b4535af7049c488e3"
DRIVER = DEV + "gameplay/tavern/HoltChecks.java"


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def require(ok, message):
    if not ok:
        raise SystemExit(message)


def verify(out, checks):
    """Hash only inputs. The separate observer was absent from the accepted build."""
    digests = {}
    for name in INPUTS:
        entry = out / name
        for path in ([entry] if entry.is_file() else entry.rglob("*")):
            if not path.is_file():
                continue
            rel = path.relative_to(out).as_posix()
            data = path.read_bytes()
            if path.suffix.lower() not in {".png", ".nbt", ".jar", ".ttf", ".ogg", ".webp", ".otf", ".zip"} \
                    and b"\0" not in data[:8000]:
                data = data.replace(b"\r\n", b"\n")
            digests[rel] = hashlib.sha256(data).hexdigest()
    if checks:
        driver = Path(__file__).with_name("HoltChecks.java").read_bytes().replace(b"\r\n", b"\n")
        require(digests.pop(DRIVER, None) == hashlib.sha256(driver).hexdigest(), "Check driver differs")
    manifest = "".join(f"{h}  {name}\n" for name, h in sorted(digests.items()))
    digest = hashlib.sha256(manifest.encode("utf-8")).hexdigest()
    print(len(digests), "inputs, SHA-256", digest)
    require(len(digests) == 1979 and digest == STAND, "Not the accept03 source tree")


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--checks", action="store_true", help="Include the opt-in two-client probe in src/dev")
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--preview-contract", action="store_true", help="Apply the proposed station rule only in this copy")
    action.add_argument("--verify-only", action="store_true", help="Read an existing accept03 tree without changing it")
    args = parser.parse_args()
    out = args.out.resolve()
    if args.verify_only:
        verify(out, args.checks)
        return
    require(not out.exists(), "Use a fresh destination")
    b = git("rev-parse", "--verify", B + "^{commit}").decode().strip()
    require(not args.checks or args.preview_contract, "The probe expects --preview-contract")
    require(git("merge-base", b, BASE).decode().strip() == BASE, "Wrong B lineage")
    out.mkdir(parents=True)
    data = git("archive", "--format=zip", A, "--", *INPUTS)
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        archive.extractall(out)
    (out / "gradlew").chmod(0o755)
    paths = [GAME + "gameplay/tavern", GAME + "client/combat/tavern", DEV + "gameplay/tavern",
             DEV + "client/combat/tavern", "src/test/java/dev/lastcitadel/gameplay/tavern"]
    for path in git("ls-tree", "-r", "--name-only", b, "--", *paths).decode().splitlines():
        require(path.endswith(".java") and not (out / path).exists(), "Unexpected source " + path)
        (out / path).parent.mkdir(parents=True, exist_ok=True)
        (out / path).write_bytes(git("show", b + ":" + path))
    # Preserve A's other registrations. The only new type is the approved B-R03.1 resident.
    bootstrap = GAME + "gameplay/GameplayBootstrap.java"
    src = git("show", A + ":" + bootstrap)
    marker = b"        return Optional.of(KingdomGameplay::new);"
    require(src.count(marker) == 1, "Bootstrap changed")
    (out / bootstrap).write_bytes(src.replace(marker, b"        dev.lastcitadel.gameplay.tavern.Patron.TYPES.register(modBus);\n" + marker))
    # A has its own UI for Court, and no island branch in Residents. Transplant the
    # Tidewatch dispatch only. The rest of the two files (including A's HUD) stays on A.
    renderer = GAME + "client/combat/CourtRenderer.java"
    core = git("show", A + ":" + renderer)
    donor = git("show", b + ":" + renderer)
    hook = b"        if (origin == null || !lobby(mc) || mc.screen != null || mc.options.hideGui) return;\n"
    start = donor.index(b"        if (mc.screen != null || mc.options.hideGui) return;")
    dispatch = donor[start:donor.index(b"        RESIDENTS.dialogue", start)]
    require(core.count(hook) == 1 and dispatch.count(b"PatronFocus.draw") == 1, "Unexpected HUD")
    (out / renderer).write_bytes(core.replace(hook, dispatch))
    pins = git("show", BASE + ":docs/handoff/b-r031/runtime.sha256").decode().splitlines()
    require(len(pins) == 12, "Missing B-R03.1 assets")
    for line in pins:
        sha, path = line.split()
        ref = A if path.endswith(("tidewatch.nbt", "gameplay/tidewatch.json")) else b
        data = git("show", ref + ":" + ASSETS + path)
        require(hashlib.sha256(data).hexdigest() == sha, "Changed input " + path)
        target = out / ASSETS / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    if args.preview_contract:
        target = GAME + "core/instance/ArenaObjects.java"
        (out / target).write_bytes(git("show", A + ":" + target))
        patch = (ROOT / PROPOSAL).read_bytes()
        require(patch.count(b"+++ ") == 1 and (b"+++ b/" + target.encode() + b"\n") in patch, "Invalid proposal")
        # No git apply inside a nested worktree. Only one insertion at an exact, unique context.
        lines = patch.splitlines(keepends=True)
        require(lines[2].startswith(b"@@ ") and all(x.startswith((b" ", b"+")) for x in lines[3:]),
                "Only one insertion is allowed")
        old = b"".join(x[1:] for x in lines[3:] if x.startswith(b" "))
        new = b"".join(x[1:] for x in lines[3:])
        core = (out / target).read_bytes()
        require(core.count(old) == 1, "Unexpected station context")
        (out / target).write_bytes(core.replace(old, new))
        require(b"MarkerType.TAVERN &&" in (out / target).read_bytes(), "Station preview was not applied")
    if args.checks:
        probe = Path(__file__).with_name("HoltChecks.java")
        (out / DRIVER).write_bytes(probe.read_bytes())
    with (out / "gradle.properties").open("a", encoding="utf-8", newline="\n") as props:
        props.write(f"\ncoreCommit={A}\ngameplayCommit={b}\n")
    print("A", A, "B", b, "preview-contract", args.preview_contract, "pins", len(pins), "checks", args.checks)
    if args.preview_contract:
        verify(out, args.checks)


if __name__ == "__main__":
    main()
