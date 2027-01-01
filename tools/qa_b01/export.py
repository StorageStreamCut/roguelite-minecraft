"""Assemble QA-B01 from the pinned co-op build and two real Knell exports.

Usage from B: python tools/qa_b01/export.py READY NEW_OUTPUT
The checkout, READY and any installed saves are inputs only. Python 3.12, nbtlib 2.0.4.
"""
import argparse
from collections import Counter
import io
import json
from pathlib import Path
import sys
import zipfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "art/knell"))
from battle import APPROVALS, ART, CATALOG, DATA, KINGDOM, ROLES, build_maps, encode, sha
from tidewatch import check, export_world, isolated_dimension
from verify_maps import verify

JAR = "lastcitadel-0.1.0.jar"
BASE = "3abe99f1cdb5951eeb775de803c13bc1cfb233d8f24dfa6989ac570453f6ad1a"
BR01 = "4941b540f05b6a282775808e392d04c1a16eec25"
TIDE = DATA + "structure/citadel/tidewatch.nbt"
LOBBY = DATA + "gameplay/tidewatch.json"
EXTERNAL = {TIDE, DATA + "structure/citadel/copper_star.nbt", KINGDOM + "court.nbt"}
SRC = "src/main/resources/"
STREETS = "LastCitadel-BR02-Streets-1.1.zip"
MATERIALS = "LastCitadel-BR01-1.0.zip"
MF = "META-INF/MANIFEST.MF"
DISPLACED = {"gate", "vestry", "hall", "cistern", "prison", "barracks", "street", "chapel",
             "bridge", "elbow", "cloister", "altar", "choir", "crypt", "seal"}
UNUSED = {"bronze", "silver", "gold", "market", "caravan"}


def inventory(files):
    return "".join(f"{sha(v)}  {k}\n" for k, v in sorted(files.items())).encode()


def archive(files):
    """Fixed order/time. Verify each member after closing the archive."""
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, "w") as out:
        for name in sorted(files, key=lambda x: (x != MF, x)):
            check(not name.startswith("/") and ".." not in name.split("/") and "\\" not in name, name)
            info = zipfile.ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            method = zipfile.ZIP_STORED if name.endswith((".jar", ".zip")) else zipfile.ZIP_DEFLATED
            out.writestr(info, files[name], compress_type=method, compresslevel=6)
    with zipfile.ZipFile(stream) as reread:
        check(len(reread.infolist()) == len(files) and all(reread.read(k) == v for k, v in files.items()),
              "Archive did not round-trip")
    return stream.getvalue()


def read_base(ready):
    jar = (ready / "client/mods" / JAR).read_bytes()
    check(sha(jar) == BASE and jar == (ready/"server/mods"/JAR).read_bytes(), "Expected the same 0.1.0-coop.1 on both sides")
    with zipfile.ZipFile(io.BytesIO(jar)) as z:
        check(len(z.namelist()) == len(set(z.namelist())), "Duplicate baseline member")
        entries = {k: z.read(k) for k in z.namelist() if not k.endswith("/")}
    expected = inventory({k: v for k, v in entries.items() if k.startswith(("assets/", "data/"))})
    check((ready/"resources.sha256").read_text("utf-8-sig").splitlines() == expected.decode().splitlines(),
          "Baseline resource inventory mismatch")
    pack = ready/"client/resourcepacks"
    streets = (pack/STREETS).read_bytes()
    tide = (pack/MATERIALS).read_bytes()
    check(sha(tide) == "329bfbd77d6ae645a75c0fe1734debc337ff94eec94373438786d70c2209eb3b", MATERIALS)
    check(sha(streets) == "cc2a599826fe1391f4caacfad33eb19f8ddd323ff81fd03b6bd24b4cbd234654"
          and streets == (ART/"noon/world/LastCitadel-BR02-Streets/resources.zip").read_bytes()
          and streets == (ART/"approaches/world/LastCitadel-BR02-Approaches/resources.zip").read_bytes(), STREETS)
    check((ROOT/SRC/TIDE).read_bytes() == entries[TIDE] and
          json.loads((ROOT/"art/tidewatch/manifest.json").read_bytes()) == json.loads(entries[LOBBY]), "B-R01 drift")
    return entries, streets, tide


def names(rows):
    return {r["name"] for r in rows}


def nbt_names(entries):
    return {k[len(KINGDOM):-4] for k in entries if k.startswith(KINGDOM) and k.endswith(".nbt")}


def describe(entries):
    rows = json.loads(entries[CATALOG])
    return dict(files=len(entries), classes=sum(k.endswith(".class") for k in entries),
                assets=sum(k.startswith("assets/") for k in entries),
                data=sum(k.startswith("data/") for k in entries),
                roomsSha256=sha(entries[CATALOG]), rows=len(rows),
                roles={role: [r["name"] for r in rows if r["role"] == role]
                       for role in sorted({r["role"] for r in rows})},
                kingdomNbt=len(nbt_names(entries)), orphanNbt=sorted(nbt_names(entries)-names(rows)),
                metadataOnly=sorted(names(rows)-nbt_names(entries)))


def replace(original, files, approved):
    base = json.loads(original[CATALOG])
    previous = [r for r in base if r["role"] in ROLES]
    keep = [r for r in base if r["role"] not in ROLES]
    check(names(previous) == DISPLACED | names(approved[6:]) and len(base) == len(names(base)) == 29,
          "Unexpected co-op catalog")
    check(nbt_names(original) == names(base) | UNUSED, "Unexpected legacy templates")
    check([r for r in previous if r["name"].startswith("knell_")] == approved[6:], "Court metadata drift")
    for r in approved:
        key = KINGDOM + r["name"] + ".nbt"
        if r in approved[6:]:
            check(original[key] == files[SRC + key], ("Court drift", key))
        else:
            check(key not in original, ("Unexpected street in baseline", key))
    # Preserve the non-combat entries. v1 Kingdom.load requires the LOBBY marker
    # row. KingdomGameplay immediately substitutes TidewatchLobby.attach before use.
    rows = keep + approved
    check(len(rows) == len(names(rows)) == 20 and Counter(r["role"] for r in rows) == {
        "LOBBY": 1, "START": 1, "BATTLE": 3, "CONNECTOR": 1, "OBJECTIVE": 1,
        "CHEST": 3, "MERCHANT": 1, "REST": 2, "EVENT": 3, "MINIBOSS": 2, "FINAL_BOSS": 2
    }, "Invalid replacement counts")
    files[SRC + CATALOG] = encode(rows)
    remove = {KINGDOM + room + ".nbt" for room in DISPLACED | UNUSED} | EXTERNAL
    patch = {key.removeprefix(SRC): data for key, data in files.items() if key.startswith(SRC)}
    result = {k: v for k, v in original.items() if k not in remove}
    result.update(patch)
    tag = b"LastCitadel-Playtest: 0.1.0-coop.1\r\n"
    check(original[MF].count(tag) == 1, "Unrecognized JAR metadata")
    result[MF] = original[MF].replace(tag, b"LastCitadel-Playtest: QA-B01-map-test\r\n"
                                     b"LastCitadel-Maps: B-R02-GreyNoon-and-Courts\r\n")
    allowed = {MF, CATALOG} | remove
    check(all(result[k] == v for k, v in original.items() if k not in allowed), "Unexpected code/resource change")
    check(nbt_names(result) == names(rows)-{"court"} and not EXTERNAL & result.keys(), "Orphan or duplicate NBT")
    check({k for k in result if k not in original} == {KINGDOM + r["name"] + ".nbt" for r in approved[:6]},
          "Unexpected additions")
    decisions = dict(base=BASE, oldCatalogSha256=sha(original[CATALOG]), catalogSha256=sha(result[CATALOG]),
                     delete={SRC+k: sha(original[k]) for k in sorted(remove)},
                     add=[SRC+k for k in sorted(result.keys()-original.keys())], replace=[SRC+CATALOG],
                     unchanged=[SRC+k for k in sorted(patch) if k in original and patch[k] == original[k]])
    files["changes.json"] = encode(decisions)
    return result


def rehearsal(original, candidate):
    # A-R03 still calls readIsland(). This pack is strictly for a disposable test
    # world, never for Tidewatch or migration. No lobby geometry inside the JAR.
    pack = {"pack.mcmeta": encode({"pack": {"pack_format": 48,
            "description": "QA-B01 disposable run only / A-R03 bootstrap"}}), TIDE: original[TIDE]}
    return {"mods/" + JAR: archive(candidate), "datapacks/QA-B01-test-only.zip": archive(pack)}


def local_file(name):
    return (HERE / name).read_bytes().replace(b"\r\n", b"\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ready", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    out = args.out.resolve()
    check(not out.exists(), "Use a fresh destination")
    original, streets, tide = read_base(args.ready)
    files, approved, checks = build_maps(original)
    candidate = replace(original, files, approved)
    world, stats = export_world(original[TIDE], json.loads(original[LOBBY]), tide)
    dimension = isolated_dimension(world)
    dimension["lastcitadel/README.txt"] = local_file("DIMENSION.txt")
    world["lastcitadel/README.txt"] = local_file("TIDEWATCH.txt")
    preview = rehearsal(original, candidate)
    preview["RUN.txt"] = local_file("RUN.txt")
    for name in ("verify_maps.py", "stage_maps.py", "COMBAT.txt", "RUN.txt"):
        files[name] = local_file(name)
    report = dict(approved={k: v[0] for k, v in APPROVALS.items()}, tidewatchCommit=BR01,
                  baseline=dict(sha256=BASE, **describe(original)),
                  test=dict(sha256=sha(preview["mods/"+JAR]), **describe(candidate)),
                  geometry=checks, tidewatch=stats)
    files.update({"resourcepacks/"+STREETS: streets, "audit.json": encode(report),
                  "coop.1.sha256": inventory(original), "QA-B01.sha256": inventory(candidate)})
    files["SHA256SUMS"] = inventory(files)
    preview["SHA256SUMS"] = inventory(preview)
    artifacts = {"QA-B01-Combat.zip": archive(files), "QA-B01-Run.zip": archive(preview),
                 "Tidewatch-A.zip": archive(dimension),
                 "Tidewatch.zip": archive({"Tidewatch/"+k: v for k, v in world.items()})}
    out.mkdir(parents=True, exist_ok=False)
    for folder, items in [("Combat", files), ("Run", preview), ("Tidewatch", world),
                          ("Tidewatch-A", dimension), ("", artifacts)]:
        for key, data in items.items():
            dest = out / folder / key
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
    print(verify(out/"Combat", out/"Run/mods"/JAR))
    sums = inventory(artifacts)
    (out/"SHA256SUMS").write_bytes(sums)
    print(sums.decode(), "JAR", report["test"]["sha256"])
    print("Geometry", checks, "Tidewatch", stats["chunks"], "chunks,", stats["markers"], "markers")


if __name__ == "__main__":
    main()
