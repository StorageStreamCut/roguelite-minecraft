"""Package the Java exports for a local, offline art review. No server or npm required."""
import argparse
from base64 import b64encode
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
ASSETS = PROJECT / "src/main/resources/assets/lastcitadel"


def export(dest):
    entries = json.loads((PROJECT/"art/props/catalog.json").read_text(encoding="utf-8"))
    for entry in entries:
        name = entry["id"].split(":")[1]
        model = ASSETS / "models/block/props" / (name+".json")
        texture = ASSETS / "textures/block/props" / (name+".png")
        entry["geometry"] = json.loads(model.read_text(encoding="utf-8"))["elements"]
        entry["atlas"] = "data:image/png;base64," + b64encode(texture.read_bytes()).decode()
    data = json.dumps(entries,ensure_ascii=False,separators=(",",":")).replace("<",r"\u003c")
    html = (HERE / "gallery.html").read_text("utf-8").replace("__MODELS__",data)
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text(html,encoding="utf-8")
    print(dest)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dest", nargs="?", type=Path, default=PROJECT/"build/LastCitadel-Props.html")
    export(parser.parse_args().dest)
