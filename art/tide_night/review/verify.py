"""Read-only handoff check. No Minecraft install, raw logs, third-party Python modules or Git required."""
import csv
from hashlib import sha256
import json
import re
from zipfile import ZipFile

from album import DOC, PROJECT, catalogue

GREY = "art/knell/noon/shaderpacks/LastCitadel-GreyNoon-0.2.zip"
NIGHT = "art/tide_night/shaderpacks/LastCitadel-GreyNoon-0.2-TideNight-1.0.zip"


def check(ok, label):
    if not ok:
        raise ValueError(label)


def verify_hashes(manifest, base):
    names = set()
    for line in (DOC / manifest).read_text(encoding="utf-8").splitlines():
        want, name = line.split("  ", 1)
        path = (base / name).resolve()
        check(path.is_relative_to(base) and name not in names, name)
        data = path.read_bytes()
        if path.suffix == ".java":
            data = data.replace(b"\r\n", b"\n")  # core.autocrlf on Windows
        check(sha256(data).hexdigest() == want, name)
        names.add(name)
    check(names, manifest)
    print("PASS", manifest, len(names))
    return names


def verify_pack():
    check(verify_hashes("shader.sha256", PROJECT) == {GREY, NIGHT}, "pack paths")
    table = "shaders/dimension.properties"
    with ZipFile(PROJECT / GREY) as base, ZipFile(PROJECT / NIGHT) as night:
        check(night.testzip() is None, NIGHT)
        old, new = set(base.namelist()), set(night.namelist())
        check(old < new and len(new) == len(night.namelist()), "missing or duplicate entry")
        for entry in old - {table}:
            check(base.read(entry) == night.read(entry), entry)
        check(night.read(table) == base.read(table) +
              b"\n# LastCitadel B, 2027-01-02\ndimension.tidewatch = lastcitadel:tidewatch\n", table)
        for entry in new - old:
            check(entry == "TIDEWATCH.md" or entry.startswith("shaders/tidewatch/"), entry)
        print("PASS", len(old) - 1, "unchanged entries, only Tidewatch added to Iris routing")


def verify_gallery():
    hashes = verify_hashes("SHA256SUMS", DOC)
    groups, source = catalogue()
    index = (DOC / "frames.js").read_text(encoding="utf-8")
    check(index == "const album = " + json.dumps(groups, ensure_ascii=False, indent=2) + ";\n", "frames.js")
    required = {f"frames/{key}.webp" for key in source}
    check(required == {p for p in hashes if p.startswith("frames/")}, "frame hashes")
    check(required == {"frames/" + p.name for p in (DOC / "frames").glob("*.webp")}, "frame files")
    check({"index.html", "frames.js", "README.md", "integration.md", "checks.md", "evidence.txt",
           "captures.tsv", "sources.sha256", "shader.sha256"} <= hashes, "handoff files")
    with (DOC / "captures.tsv").open(encoding="utf-8", newline="") as stream:
        rows = list(csv.reader(stream, delimiter="\t"))
    check(rows.pop(0) == ["webp", "session", "camera", "sha256_source_png"], "capture header")
    check(len(rows) == len(source), "capture count")
    entries = set()
    for key, (name, session, camera, digest) in zip(sorted(source), rows, strict=True):
        check((name, session, camera) == (key + ".webp", *source[key]), key)
        check(re.fullmatch("[0-9a-f]{64}", digest), name)
        entries.add((session, camera))
    session = None
    recorded = set()
    for line in (DOC / "evidence.txt").read_text(encoding="utf-8").splitlines():
        if line.startswith("["):
            session = line[1:].split("]", 1)[0]
        if line.startswith("BR05 SHOT "):
            recorded.add((session, line.split()[2]))
    check(entries == recorded, "capture log")
    print("PASS", len(entries), "captured views,", sum(len(row[-1]) for g in groups for row in g["items"]), "pairs")


if __name__ == "__main__":
    verify_gallery()
    verify_hashes("sources.sha256", PROJECT)
    verify_pack()
