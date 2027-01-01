"""Make one local, self-contained gallery of the assembled Java block models."""

import argparse
from base64 import b64encode
from io import BytesIO
import json
from pathlib import Path
from PIL import Image

from build_kit import ART, MODELS, PNG, ROOT, bounds, other_hinge, tidy


def atlas(parts, png_dir=PNG):
    images = {k: Image.open(png_dir / (k + ".png")).convert("RGBA") for k in {p["id"] for p in parts}}
    for side in (128, 256, 512, 1024, 2048):
        if max(i.width for i in images.values()) > side:
            continue
        pos = {}
        x = y = h = 0
        for key in sorted(images, key=lambda k: (-images[k].width, k)):
            im = images[key]
            if x + im.width > side:
                x, y, h = 0, y + h, 0
            if y + im.height > side:
                break
            pos[key] = (x, y, im.width)
            x += im.width
            h = max(h, im.height)
        else:
            preview = Image.new("RGBA", (side, side))
            for k, im in images.items():
                preview.paste(im, pos[k][:2])
            buf = BytesIO()
            preview.save(buf, format="PNG")
            return side, pos, "data:image/png;base64," + b64encode(buf.getvalue()).decode()
    raise ValueError("Gallery atlas is too large")


def combine(plan, *, models=MODELS, png_dir=PNG, view=None):
    elements = []
    side, rects, uri = atlas(plan["parts"], png_dir)
    for part in plan["parts"]:
        key, at = part["id"], part["pos"]
        offset = rects[key]
        for cube in json.loads((models / (key + ".json")).read_text("utf-8"))["elements"]:
            if part.get("hinge") == "right":
                cube = other_hinge(cube)
            vectors = [cube["from"], cube["to"]]
            if "rotation" in cube:
                vectors.append(cube["rotation"]["origin"])
            for p in vectors:
                p[:] = [tidy(n + 16 * a) for n, a in zip(p, at)]
            for f in cube["faces"].values():
                f["uv"] = [(offset[i % 2] * 16 + offset[2] * v) / side for i, v in enumerate(f["uv"])]
            elements.append(cube)
    group = plan["group"]
    angle = view or {
        "windows": [15, 9],
        "gates": [23, 12],
        "columns": [25, 15],
        "arches": [21, 11],
        "doors": [16, 13],
        "wall": [25, 13],
    }[group]
    support = {
        "required_wall": "Стена +Z",
        "required_ceiling": "Балка +Y",
        "required_floor": "Пол",
        "recommended_floor": "Основание",
    }[plan["support"]["kind"]]
    facts = [
        ["Размер", " × ".join(map(str, plan["size"]))],
        ["Опора", support],
        ["Модулей", len(plan["parts"])],
        ["Ячеек", plan["cells"]],
    ]
    if plan["hall_centres"]:
        facts.append(["Стык hall", "X = " + ", ".join(str(p[0]) for p in plan["hall_centres"])])
    return dict(
        id=plan["template"],
        name=plan["name"],
        angle=angle,
        facts=facts,
        command="/place template " + plan["template"] + " ~2 ~ ~",
        texture_px=side,
        atlas=uri,
        geometry=elements,
        bounds_north_blocks=bounds(elements),
    )


def export(path):
    plans = json.loads((ART / "catalog.json").read_text("utf-8"))["assemblies"]
    groups = {}
    models = []
    for group, title in (
        ("arches", "Арки"),
        ("gates", "Ворота"),
        ("doors", "Двери"),
        ("columns", "Колонны"),
        ("windows", "Витражи"),
        ("wall", "Свет и геральдика"),
    ):
        groups[len(models)] = title
        models.extend(combine(a) for a in plans if a["group"] == group)
    payload = json.dumps(
        dict(groups=groups, models=models, copyLabel="Копировать /place"), ensure_ascii=False, separators=(",", ":")
    ).replace("<", r"\u003c")
    html = (ROOT / "tools/props/gallery.html").read_text("utf-8")
    html = html.replace("Медная звезда", "Рубеж зари").replace("Скопировать /give", "Копировать /place")
    html = html.replace("Копировать команду выдачи", "Скопировать команду установки шаблона")
    html = html.replace("Команда выдачи", "Установка шаблона").replace("Игровые JSON и PNG", "19 сборок · 41 модуль")
    html = html.replace("#2c6e71", "#b83f34").replace("#97d2c7", "#abccf3")
    html = html.replace("</style>", "code{overflow-wrap:anywhere} #facts{column-gap:26px}</style>")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(html.replace("__MODELS__", payload), encoding="utf-8")
    print(path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dest", type=Path, nargs="?", default=ROOT / "build/LastCitadel-Architecture.html")
    export(parser.parse_args().dest)
