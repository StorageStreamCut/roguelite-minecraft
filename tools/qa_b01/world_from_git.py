"""Recover the editable workshop from Git, without a co-op installation or local ZIP."""
import argparse
from datetime import datetime
import hashlib
import io
import json
from pathlib import Path
import sys
import zipfile

from from_git import DOC, ROOT, sums

sys.path.insert(0, str(ROOT / "art/knell"))
from tidewatch import SOURCE, isolated_dimension, level_dat
sys.path.insert(0, str(ROOT / "art/tidewatch"))
import pack


def materials():
    # The approved pack used ZipFile.write and stored Windows source-file mtimes.
    # A Git checkout changes them. Preserve the published order and timestamps.
    times = json.loads((DOC / "br01-pack.json").read_bytes())
    buf = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(pack.pack())) as source, zipfile.ZipFile(buf, "w") as out:
        if set(times) != set(source.namelist()) or len(times) != len(source.infolist()):
            raise ValueError("BR01 resource list changed")
        for key, stamp in times.items():
            entry = zipfile.ZipInfo(key, datetime.fromisoformat(stamp).timetuple()[:6])
            entry.create_system = 0
            entry.external_attr = 0o100666 << 16
            data = source.read(key)
            if key.endswith(".mcmeta"):
                data = data.replace(b"\r\n", b"\n")
            out.writestr(entry, data, compress_type=zipfile.ZIP_DEFLATED)
    return buf.getvalue()


def sources(dimension):
    files = {"region/" + p.name: p.read_bytes() for p in (SOURCE / "region").glob("*.mca")}
    files["lastcitadel/tidewatch.json"] = (DOC / "tidewatch.json").read_bytes()
    if dimension:
        files = isolated_dimension(files)
        name, instructions = "Tidewatch-A", "DIMENSION.txt"
    else:
        files.update({"level.dat": level_dat(), "icon.png": (SOURCE / "icon.png").read_bytes(),
                      "resources.zip": materials()})
        name, instructions = "Tidewatch", "TIDEWATCH.txt"
    files["lastcitadel/README.txt"] = Path(__file__).with_name(instructions).read_bytes().replace(b"\r\n", b"\n")
    expected = {k.removeprefix(name + "/"): h for k, h in sums("delivery.sha256").items()
                if k.startswith(name + "/")}
    if files.keys() != expected.keys():
        raise ValueError("Wrong inventory for " + name)
    for k, data in files.items():
        if hashlib.sha256(data).hexdigest() != expected[k]:
            raise ValueError("Wrong SHA-256 for " + name + "/" + k)
    return files


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dimension", action="store_true", help="Alternative regions for A, no level.dat")
    parser.add_argument("--out", type=Path, help="New empty destination. Omit to verify only.")
    args = parser.parse_args()
    files = sources(args.dimension)
    if args.out:
        args.out.mkdir(parents=True, exist_ok=False)
        for key, data in files.items():
            dest = args.out / key
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
    print("PASS", "Tidewatch-A" if args.dimension else "Tidewatch", len(files), "files verified")
