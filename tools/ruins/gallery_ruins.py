"""An offline viewer of the actual exports, Minecraft photos and rotated mounting points."""

import argparse
import json
from base64 import b64encode
from pathlib import Path

from build_ruins import ART, MODELS, PNG, ROOT
from gallery_kit import combine

# Each entry pairs a template with the closest unedited view of that assembly on the test stand.
CHAPTERS = (
    ("Каменная стража", "mourner oath helm"),
    ("Некрополь", "tomb cross epitaph"),
    ("Руины монастыря", "cloister arch breach pillar stump drum"),
    ("Святилище", "shrine chalice lectern votive obelisk splinter"),
    ("Темница", "gibbet cage fetters manacles"),
    ("Оружейная", "arsenal blades pikes"),
    ("Осада", "barricade mantlet stakes chips scrap"),
    ("Обоз", "wagon handcart"),
    ("Два дома", "banner_crown arms_crown banner_stag arms_stag"),
)
PHOTOS = {
    "cross": "tomb",
    "epitaph": "pillar",
    "arch": "court",
    "stump": "fragments",
    "drum": "fragments",
    "chalice": "shrine",
    "votive": "shrine",
    "cage": "locks",
    "fetters": "locks",
    "blades": "arsenal",
    "pikes": "arsenal",
    "mantlet": "barricade",
    "stakes": "barricade",
    "chips": "fragments",
    "banner_crown": "crown",
    "arms_crown": "crown",
    "banner_stag": "stag",
    "arms_stag": "stag",
}
EXTRA_PHOTOS = {
    "mourner": ["court"],
    "cloister": ["vespers"],
    "tomb": ["vespers"],
    "lectern": ["script"],
    "wagon": ["cargo"],
    "gibbet": ["locks"],
}
ANGLES = {
    "mourner": [13, 9],
    "tomb": [42, 30],
    "helm": [34, 22],
    "lectern": [26, 33],
    "scrap": [27, 60],
    "chips": [36, 39],
    "gibbet": [25, 16],
    "carts": [35, 18],
    "arches": [16, 11],
    "stones": [18, 12],
    "wall": [15, 8],
    "arms": [16, 15],
    "altar": [21, 20],
}
CREST = """<svg viewBox="0 0 80 94" aria-hidden="true">
<path fill="#442835" stroke="#cf9957" stroke-width="2" d="M40 3 74 16 70 63 40 90 10 63 6 16Z"/>
<path fill="#803236" d="M40 9 67 21 64 59 40 82 16 59 13 21Z"/>
<path fill="#f3c583" d="M16 33 32 43 40 22 48 43 64 33 58 54H22ZM23 57H57V62H23Z"/>
<path fill="#402333" d="M38 31 44 43 39 48 44 51 39 68 39 53 34 49 40 44Z"/>
<path fill="#86e3cf" stroke="#fddc96" d="M40 11 44 17 40 23 36 17Z M40 65 44 71 40 77 36 71Z"/>
</svg>"""


def frame_url(frame):
    image = (ROOT / "docs/handoff/ruins" / f"{frame}.png").read_bytes()
    return "data:image/png;base64," + b64encode(image).decode()


def export(path, photos=True):
    catalog = json.loads((ART / "catalog.json").read_text("utf-8"))
    blocks = {b["id"].split(":")[-1]: b for b in catalog["blocks"]}
    plans = {a["template"].split("/")[-1]: a for a in catalog["assemblies"]}
    models, groups, stills = [], {}, {}
    for title, keys in CHAPTERS:
        groups[len(models)] = title
        for key in keys.split():
            plan = plans.pop(key)
            angle = ANGLES.get(key, ANGLES.get(plan["group"], [26, 16]))
            model = combine(plan, models=MODELS, png_dir=PNG, view=angle)
            frames = [PHOTOS.get(key, key), *EXTRA_PHOTOS.get(key, [])]
            for frame in frames:
                if photos and frame not in stills:
                    stills[frame] = frame_url(frame)
            model.update(photos=frames, plan=plan)
            models.append(model)
    if plans:
        raise ValueError(f"Unlisted structures: {plans.keys()}")
    payload = json.dumps(
        {
            "models": models,
            "groups": groups,
            "photos": stills,
            "overview": frame_url("overview") if photos else None,
            "blocks": blocks,
            "copyLabel": "Копировать /place",
        },
        ensure_ascii=False,
        separators=(",", ":"),
    ).replace("<", r"\u003c")
    html = (ROOT / "tools/props/gallery.html").read_text("utf-8")
    before, _, logo = html.partition("<svg ")
    html = before + CREST + logo.split("</svg>", 1)[1]
    extension = Path(__file__).with_name("viewer.html").read_text("utf-8")
    html = html.replace("Медная звезда", "Пепел короны").replace("Скопировать /give", "Копировать /place")
    html = html.replace("Копировать команду выдачи", "Скопировать команду установки шаблона")
    html = html.replace("Игровые JSON и PNG · Свет условный", "36 сборок · 52 модуля")
    html = html.replace("Модель '", "Сборка '")
    html = html.replace("  reset();\n}\ndata.forEach", "  reset(); window.displayMount?.(item);\n}\ndata.forEach")
    html = html.replace("</html>", extension + "\n</html>")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(html.replace("__MODELS__", payload), encoding="utf-8")
    print(path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dest", type=Path, nargs="?", default=ROOT / "build/LastCitadel-Ruins.html")
    parser.add_argument("--models-only", action="store_true", help="Omit the Minecraft photos for a smaller file")
    args = parser.parse_args()
    export(args.dest, not args.models_only)
