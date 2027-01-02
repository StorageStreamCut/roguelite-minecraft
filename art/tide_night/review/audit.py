"""Verify local capture logs, cameras, profiles, paths and source pixels. Run inside ctx_execute."""
import argparse
import json
from hashlib import sha256
from pathlib import Path
import re
from PIL import Image, ImageChops, ImageStat

from album import DOC, HERE, RUN, PRESETS, catalogue, save
from prepare import A, PACK, blob, digest, inventory, verify

ROUTED = "LastCitadel-GreyNoon-0.2-TideNight-1.0.zip"
# Independently pin the labels on the before/after panels to the captured fixtures.
PROFILES = {
    "e-dusk01": "e-off", "e-cloud01": "e-grey", "e-dim01": "e-off", "e-noon01": "e-grey",
    "night-off": "e-off", "night-iris": "e-grey", "night-stock": "e-grey", "palettes": "plain",
    "control-bare": "bare", "control-packs": "plain", "control-iris": "off", "control-grey": "grey",
}
SHOT = re.compile(r"BR05 SHOT (\S+) \(([^)]+)\) yaw=(\S+) pitch=(\S+) fov=(\d+) tick=(\d+) "
                  r"sections=(\d+) frames=(\d+) people=(\d+) sky=(\d+) block=(\d+)")
GATE = "BR05 GATE wall=49 heart=1 clear=3x2 yes=108 no=74 reverse=false"


def check(ok, label):
    if not ok:
        raise ValueError(label)


def view(session):
    return RUN / ("view-" + session)


def rgb(session, shot):
    with Image.open(view(session) / (shot + ".png")) as im:
        check(im.size == (1600, 900), (session, shot, im.size))
        return im.convert("RGB")


def changed(diff, box):
    region = diff.crop(box)
    red, green, blue = region.split()
    peak = ImageChops.lighter(ImageChops.lighter(red, green), blue)
    return sum(peak.histogram()[21:]) / (region.width * region.height)


def metrics():
    text = ["square.png · RGB median (8 bit) · upper left inclusive, lower right exclusive",
            "session\tsky[1045,8,1115,53]\tpaving[490,705,710,815]"]
    for s in ("e-dusk01", "e-dim01", "night-off", "e-cloud01", "e-noon01", "night-iris"):
        frame = rgb(s, "square")
        values = [ImageStat.Stat(frame.crop(box)).median for box in [(1045,8,1115,53), (490,705,710,815)]]
        text.append(s + "\t" + "\t".join("/".join(map(str, v)) for v in values))
    text += ["", "gate.png vs gate-later.png · any channel changes by >20/255",
             "session\tgate[565,231,1035,663]\twall[20,120,164,580]"]
    for s in ("night-off", "night-iris"):
        diff = ImageChops.difference(rgb(s, "gate"), rgb(s, "gate-later"))
        values = [changed(diff, box) for box in [(565,231,1035,663), (20,120,164,580)]]
        check(values[0] > .1 and values[1] < .02, (s, values))
        text.append(s + "\t" + "\t".join(f"{p:.2%}" for p in values))
    text += ["", "outside.png vs night-iris · any channel changes by >20/255",
             "session\twhole image\tpaving[150,600,1450,900]"]
    for s in ("night-stock", "night-off"):
        diff = ImageChops.difference(rgb(s, "outside"), rgb("night-iris", "outside"))
        values = [changed(diff, box) for box in [(0,0,1600,900), (150,600,1450,900)]]
        text.append(s + "\t" + "\t".join(f"{p:.3%}" for p in values))
    return text


def fixture(s, directory, props):
    fixed = 12600 if s in ("e-dusk01", "e-cloud01") else 18000
    study = s == "palettes"
    night = s.startswith("night-") or study
    paths = s in ("e-dusk01", "night-iris", "night-off")
    check(props == dict(fixed=str(fixed), night=str(night).lower(), study=str(study).lower(),
                        paths=str(paths).lower(), profile=PROFILES[s]), (s, props))
    effect = "minecraft:overworld"
    if night:
        effect = "lastcitadel:night_review" if study else "lastcitadel:tide_night"
    for folder in ("dimension", "dimension_type", "worldgen/biome"):
        name = f"data/lastcitadel/{folder}/tidewatch.json"
        expected = json.loads(blob(A, "src/main/resources/" + name))
        if folder == "dimension_type":
            expected.update(fixed_time=fixed, effects=effect)
        check(json.loads((directory / "dev-resources" / name).read_bytes()) == expected, (s, name))
    return "Study" if study else ("TideNight" if night else "OverworldEffects")


def run(doc, sessions, check_album):
    verify()
    files = inventory((HERE / "profile.sha256").read_text(encoding="utf-8"))
    data, routes = {}, {}
    groups, source = catalogue()
    check(set(PROFILES) == set(PRESETS.values()) and len(sessions) == len(set(sessions)), "sessions")
    cameras = {row.split()[0]: list(map(float, row.split()[1:]))
               for row in (HERE / "cameras.txt").read_text().splitlines() if row and row[0] != "#"}
    lines = []
    for s in sessions:
        directory = view(s)
        log = (RUN / (s + ".log")).read_text(encoding="utf-8", errors="replace")
        check(all(log.count(key) == 1 for key in
                  ("BUILD SUCCESSFUL", "BR05 PASS", "BR05 READY ticking=130", "BR05 RELEASE 130")), s)
        check(GATE in log, s)
        check(not any(bad in log for bad in ["BR05 FAIL", "/ERROR]", "UUID of added", "UUID already exists"]), s)
        props = dict(line.split("=", 1) for line in (directory / "test.properties").read_text().splitlines())
        effect = fixture(s, directory, props)
        profile = props["profile"]
        active_iris = profile.endswith("grey")
        full = profile.startswith("e-")
        program = ROUTED if s == "night-iris" else PACK
        iris = full or profile in ("off", "grey")
        selected = re.findall(r"Using shaderpack: ([^\r\n]+)", log)
        check(selected == ([program] if active_iris else []), (s, selected))
        if iris:
            check(digest(directory / "shaderpacks" / PACK) == files["shaderpacks/" + PACK], (s, PACK))
            settings = (directory / "config/iris.properties").read_text(encoding="utf-8").splitlines()
            check("shaderPack=" + program in settings and
                  "enableShaders=" + str(active_iris).lower() in settings, (s, "iris.properties"))
        if program == ROUTED:
            check(digest(directory / "shaderpacks" / program) == digest(RUN / "shader" / program) ==
                  digest(HERE.parent / "shaderpacks" / program), "pack hash")
        packs = {p.name: digest(p) for p in (directory / "resourcepacks").glob("*.zip")}
        expected_packs = {Path(p).name: h for p, h in files.items() if p.startswith("resourcepacks/")}
        check(packs == ({} if profile == "bare" else expected_packs), (s, "resourcepacks"))
        mods = {path.relative_to(directory).as_posix(): digest(path) for path in (directory / "mods").glob("*.jar")}
        expected = {p: h for p, h in files.items() if p.startswith("mods/") and
                    (full or profile in ("off","grey") and p.startswith(("mods/iris-", "mods/sodium-neoforge-")))}
        check(mods == expected, (s, sorted(mods)))
        summary = [l[l.index("BR05 "):] for l in log.splitlines() if "BR05 " in l]
        profiles = [l for l in summary if l.startswith("BR05 PROFILE")]
        check(profiles and all("gamma=0.5 " in p and "day=12600 " in p for p in profiles), s)
        for p in profiles:
            check(f"{effect} iris={str(iris).lower()} shader={str(active_iris).lower()} " in p, (s, p))
            check(("angle=0.5 " in p) == (props["fixed"] == "18000"), (s, p))
            check(("packs=[]" in p) == (profile == "bare"), (s, p))
            if profile != "bare":
                check("BR01-1.0.zip, file/LastCitadel-BR02-Streets-1.1.zip]" in p, (s, p))
        if s in ("night-iris", "night-off", "night-stock"):
            check(len(profiles) == 2 and profiles[0] == profiles[1] and log.count(GATE) == 2, s)
            check("BR05 OUTSIDE minecraft:overworld effects=minecraft:overworld" in log, s)
            flow = re.findall(r"Creating pipeline for dimension (\S+)", log)
            check(flow[-3:] == ["lastcitadel:tidewatch", "minecraft:overworld", "lastcitadel:tidewatch"], (s, flow))
        if props["paths"] == "true":
            routes[s] = [l for l in summary if l.startswith("BR05 PATH ")]
            check(len(routes[s]) == 8, s)
        expected = [l.split()[0] for l in (directory / "shots.txt").read_text().splitlines()]
        if s == "palettes":
            expected = [prefix + k for prefix in ("a-", "b-", "c-") for k in expected]
        captured = [m[1] for m in SHOT.finditer(log)]
        check(captured == expected, (s, "camera sequence"))
        count = 0
        for match in SHOT.finditer(log):
            shot, xyz, yaw, pitch, fov, tick, sections, frames, people, sky, block = match.groups()
            key = shot[2:] if s == "palettes" else shot
            key = {"outside":"square", "back":"square", "gate-later":"gate"}.get(key, key)
            actual = [*map(float, xyz.split(", ")), float(yaw), float(pitch), float(fov)]
            check(all(abs(a-b) < .0001 for a, b in zip(actual, cameras[key], strict=True)), (s, shot, actual))
            check(int(sections) > 0 and int(frames) >= 50, (s, shot))
            if key in ("hearth","patrons"):
                check(people == "6", (s, shot))
            check((directory / (shot + ".png")).is_file() and (s, shot) not in data, (s, shot))
            data[s, shot] = actual
            count += 1
        passed = f"BR05 PASS frames={count}"
        check(count == len(list(directory.glob("*.png"))) and passed in summary, s)
        check((directory / "BR05.pass").read_text().strip() == passed, (s, "BR05.pass"))
        lines.append(f"[{s}] {len(mods)} mods + B, " + (program if active_iris else "shaders off"))
        if s.startswith("night-"):
            lines.append("SHA256 log " + digest(RUN / (s + ".log")))
            for line in log.splitlines():
                for key in ("Using shaderpack: ", "Creating pipeline for dimension ", "Shaders are disabled because "):
                    if key in line:
                        lines.append(line[line.index(key):])
        for l in summary:
            if l.startswith(("BR05 PROFILE", "BR05 OUTSIDE", "BR05 PASS", "BR05 GATE", "BR05 READY", "BR05 RELEASE")):
                lines.append(l)
            if l.startswith("BR05 PATH"):
                lines.append(l)
            if l.startswith("BR05 SHOT") and (s, l.split()[2]) in source.values():
                lines.append(l)
        lines.append("")
        print("PASS", s, count, "frames")
    if len(sessions) != len(set(PRESETS.values())):
        return
    check(routes["e-dusk01"] == routes["night-iris"] == routes["night-off"], "walkable routes changed")
    for group in groups:
        for *_, pairs in group["items"]:
            for a, b, _, _ in pairs:
                check(data[source[a]] == data[source[b]], (a, b))
    if check_album:
        rows = (doc / "captures.tsv").read_text().splitlines()
        check(rows[0] == "webp\tsession\tcamera\tsha256_source_png", "manifest header")
        check([line.split("\t")[0] for line in rows[1:]] == [k + ".webp" for k in sorted(source)], "manifest")
        check((doc / "frames.js").read_text(encoding="utf-8") ==
              "const album = " + json.dumps(groups, ensure_ascii=False, indent=2) + ";\n", "frames.js")
        check({p.stem for p in (doc / "frames").glob("*.webp")} == set(source), "frame set")
        for line in rows[1:]:
            name, s, camera, expected = line.split("\t")
            check(source[Path(name).stem] == (s, camera), name)
            check(sha256((view(s) / (camera + ".png")).read_bytes()).hexdigest() == expected, name)
            with Image.open(doc / "frames" / name) as frame:
                frame.load()
                check(frame.format == "WEBP" and frame.size == (1120, 630), name)
    summary = metrics()
    save(doc / "evidence.txt", "\n".join(summary + [""] + lines))
    print("PASS", len(data), "screenshots,", len(source), "selected")
    print("\n".join(summary))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--doc", type=Path, default=DOC)
    cli.add_argument("--check-album", action="store_true")
    cli.add_argument("sessions", nargs="*")
    args = cli.parse_args()
    run(args.doc, args.sessions or sorted(set(PRESETS.values())), args.check_album)
