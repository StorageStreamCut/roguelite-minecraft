"""Stitch Blender 5.2 temp PNGs into compact 4-view (and 4-class) WebP sheets, record SHA-256 + QA, and clean temp."""
from __future__ import annotations

import hashlib
import json
import shutil
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
TMP_OUT = ROOT / ".tools/fashion/tmp_renders"
OUT_DIR = ROOT / "docs/handoff/fashion/renders"
IDX_PATH = ROOT / "docs/fashion/draft_index.json"
QA_PATH = ROOT / ".tools/fashion/qa_batch.json"
BLEND_DIR = ROOT / "art/fashion/sources"


def font(sz: int, bold=False):
    for p in ([r"C:\Windows\Fonts\segoeuib.ttf", r"C:\Windows\Fonts\arialbd.ttf"] if bold else [r"C:\Windows\Fonts\segoeui.ttf", r"C:\Windows\Fonts\arial.ttf"]):
        if Path(p).exists():
            return ImageFont.truetype(p, sz)
    return ImageFont.load_default()


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for ch in iter(lambda: f.read(1 << 20), b""):
            h.update(ch)
    return h.hexdigest()


def main():
    batch = sys.argv[sys.argv.index("--batch") + 1] if "--batch" in sys.argv else "priority"
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    idx = json.loads(IDX_PATH.read_bytes())
    qa = json.loads(QA_PATH.read_bytes()) if QA_PATH.exists() else {}

    models = list(idx["models"].values())
    if batch == "priority":
        sel = [m for m in models if m["priority_3d"]]
    elif batch == "all":
        sel = models
    else:
        sel = [m for m in models if m["code"].startswith(batch + "-")]

    labels = [("f", "ФАС"), ("s", "ПРОФИЛЬ"), ("b", "СПИНА"), ("q", "3/4")]
    cls_labels = ["WARRIOR (BASE)", "RANGER (BASE)", "MAGE (BASE)", "PRIEST (BASE)"]
    f_l = font(13, True)
    f_h = font(16, True)

    done = 0
    for m in sel:
        aid = m["id"]
        if "--skip-existing" in sys.argv and (OUT_DIR / f"{aid}.webp").exists() and "blend" in m.get("sha256", {}):
            continue
        parts = [TMP_OUT / f"{aid}_{s}.png" for s, _ in labels]
        if not all(p.exists() for p in parts):
            print(f"SKIP MISSING PNGS: {aid}")
            continue
        sheet = Image.new("RGB", (1280, 396), (20, 24, 32))
        dr = ImageDraw.Draw(sheet)
        dr.rectangle([0, 0, 1280, 4], fill=(223, 162, 85) if m["priority_3d"] else (98, 176, 168))
        dr.text((12, 8), f"#{m['num']:03d} {m['code']} · {m['name_ru']}   [Blender 5.2 EEVEE · слот: {m['slot']}]", font=f_h, fill=(244, 240, 232))
        for i, ((_s, lbl), pp) in enumerate(zip(labels, parts)):
            im = Image.open(pp).convert("RGB")
            x = i * 320
            sheet.paste(im, (x, 36))
            dr.rectangle([x + 6, 42, x + 86, 64], fill=(16, 20, 28))
            dr.text((x + 12, 45), lbl, font=f_l, fill=(238, 224, 186))
            dr.line([x, 36, x, 396], fill=(48, 56, 70), width=1)
        out_wp = OUT_DIR / f"{aid}.webp"
        sheet.save(out_wp, format="WEBP", quality=84, method=5)

        # Optional 4-class fitting sheet
        cls_wp = OUT_DIR / f"{aid}_classes.webp"
        cparts = [TMP_OUT / f"{aid}_cls_{i}.png" for i in range(4)]
        if all(p.exists() for p in cparts):
            cs = Image.new("RGB", (1280, 396), (20, 24, 32))
            cdr = ImageDraw.Draw(cs)
            cdr.rectangle([0, 0, 1280, 4], fill=(98, 176, 168))
            cdr.text((12, 8), f"Посадка на пустых манекенах 4 классов (без брони) · #{m['num']:03d} {m['code']} {m['name_ru']}", font=f_h, fill=(244, 240, 232))
            for i, (cl, pp) in enumerate(zip(cls_labels, cparts)):
                im = Image.open(pp).convert("RGB")
                x = i * 320
                cs.paste(im, (x, 36))
                cdr.rectangle([x + 6, 42, x + 138, 64], fill=(16, 20, 28))
                cdr.text((x + 12, 45), cl, font=f_l, fill=(142, 220, 210))
                cdr.line([x, 36, x, 396], fill=(48, 56, 70), width=1)
            cs.save(cls_wp, format="WEBP", quality=84, method=5)
            m["sha256"]["render_classes"] = sha256(cls_wp)

        bp = BLEND_DIR / f"{aid}.blend"
        if bp.exists():
            m["sha256"]["blend"] = sha256(bp)
            m["blend_bytes"] = bp.stat().st_size
        m["sha256"]["render_4view"] = sha256(out_wp)
        if aid in qa:
            m["blender_qa"] = qa[aid]
        done += 1

    IDX_PATH.write_text(json.dumps(idx, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if TMP_OUT.exists():
        shutil.rmtree(TMP_OUT, ignore_errors=True)
    print(f"STITCHED {done} WebP sheets (batch={batch}); temp cleaned.")


if __name__ == "__main__":
    main()
