"""Stitch Blender 5.2 renders for COSMETICS-3D-DRAFT (46 assets) into crisp 1280x396 WebPs & hash .blend files."""
from __future__ import annotations

import hashlib
import json
import shutil
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
TMP = ROOT / ".tools/cosmetics_drafts/tmp"
OUT = ROOT / "docs/handoff/cosmetics_drafts"
MAN = ROOT / "docs/cosmetics/draft_manifest.json"
BLEND = ROOT / "art/cosmetics/drafts"


def font(sz: int, bold=False):
    for p in ([r"C:\Windows\Fonts\segoeuib.ttf", r"C:\Windows\Fonts\arialbd.ttf"] if bold else [r"C:\Windows\Fonts\segoeui.ttf", r"C:\Windows\Fonts\arial.ttf"]):
        if Path(p).exists():
            return ImageFont.truetype(p, sz)
    return ImageFont.load_default()


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for ch in iter(lambda: f.read(1 << 20), b""):
            h.update(ch)
    return h.hexdigest()


def main():
    batch = sys.argv[sys.argv.index("--batch") + 1] if "--batch" in sys.argv else "all"
    OUT.mkdir(parents=True, exist_ok=True)
    man = json.loads(MAN.read_bytes())
    sel = [a for a in man["assets"].values() if batch == "all" or a["batch"] == batch]
    labels_def = [("f", "ФАС"), ("s", "ПРОФИЛЬ"), ("b", "СПИНА"), ("q", "3/4")]
    labels_trail = [("f", "СЗАДИ"), ("s", "СПРАВА"), ("b", "СЛЕВА"), ("q", "СВЕРХУ")]
    f_l, f_h = font(13, True), font(16, True)
    cnt = 0
    for a in sel:
        aid = a["id"]
        labels = labels_trail if a["category"] == "trails" else labels_def
        parts = [TMP / f"{aid}_{s}.png" for s, _ in labels]
        if not all(p.exists() for p in parts):
            continue
        sh = Image.new("RGB", (1280, 396), (20, 24, 32))
        dr = ImageDraw.Draw(sh)
        col = (223, 162, 85) if a["medium"] == "mesh_draft" else ((98, 176, 168) if a["medium"] == "decal_draft" else (162, 114, 196))
        dr.rectangle([0, 0, 1280, 4], fill=col)
        dr.text((12, 8), f"{a['code']} · {a['name_ru']}   [{a['medium']} · slot: {a['socket']}]", font=f_h, fill=(244, 240, 232))
        for i, ((_s, lb), pp) in enumerate(zip(labels, parts)):
            sh.paste(Image.open(pp).convert("RGB"), (i * 320, 36))
            dr.rectangle([i * 320 + 6, 42, i * 320 + 86, 64], fill=(16, 20, 28))
            dr.text((i * 320 + 12, 45), lb, font=f_l, fill=(238, 224, 186))
        wp = OUT / f"{aid}.webp"
        sh.save(wp, format="WEBP", quality=84, method=5)
        bp = BLEND / f"{aid}.blend"
        if bp.exists():
            a["sha256"]["blend"] = sha(bp)
            a["blend_bytes"] = bp.stat().st_size
        a["sha256"]["render"] = sha(wp)
        cnt += 1
    MAN.write_text(json.dumps(man, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if TMP.exists():
        shutil.rmtree(TMP, ignore_errors=True)
    print(f"STITCHED {cnt} cosmetic draft WebPs (batch={batch})")


if __name__ == "__main__":
    main()
