"""Compose a crisp 6x4 overview contact sheet of ALL 24 real Minecraft 1.21.1 exhibit stills."""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs/handoff/cosmetics"
CONCEPTS = ROOT / "docs/cosmetics/concepts.json"

RAR_COL = {
    "common": (111, 118, 128),
    "rare": (75, 139, 140),
    "epic": (138, 92, 168),
    "mythic": (200, 146, 76),
}


def font(sz: int, bold=False):
    for p in ([r"C:\Windows\Fonts\segoeuib.ttf", r"C:\Windows\Fonts\arialbd.ttf"] if bold
              else [r"C:\Windows\Fonts\segoeui.ttf", r"C:\Windows\Fonts\arial.ttf"]):
        if Path(p).exists():
            return ImageFont.truetype(p, sz)
    return ImageFont.load_default()


def main():
    data = json.loads(CONCEPTS.read_bytes())
    protos = [c for c in data["concepts"] if c["prototype"]]
    cols, rows = 4, 6
    tw, th = 480, 270
    pad, hdr = 14, 92
    canvas = Image.new("RGB", (cols * tw + (cols + 1) * pad, hdr + rows * th + (rows + 1) * pad), (14, 17, 23))
    dr = ImageDraw.Draw(canvas)
    f_t = font(34, True)
    f_s = font(18, False)
    f_l = font(14, True)
    dr.rectangle([0, 0, canvas.width, 6], fill=(200, 146, 76))
    dr.text((pad, 16), "LastCitadel · 24 3D-прототипа в настоящем клиенте Minecraft 1.21.1", font=f_t, fill=(238, 234, 224))
    dr.text((pad, 58), "12 категорий × 2 модели · 20 анимированных + 4 статичных эталона · ночной двор без шейдеров · совместимы с классами C-R05", font=f_s, fill=(166, 174, 188))

    for i, c in enumerate(protos):
        r, col = divmod(i, cols)
        x = pad + col * (tw + pad)
        y = hdr + pad + r * (th + pad)
        src = DOCS / f"mc_{c['asset_id']}.webp"
        ac = RAR_COL[c["rarity"]]
        if src.exists():
            im = Image.open(src).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
            canvas.paste(im, (x, y))
        dr.rectangle([x, y, x + tw, y + th], outline=ac, width=2)
        dr.rectangle([x + 6, y + 6, x + tw - 6, y + 32], fill=(14, 17, 23))
        tag = f"#{c['num']:03d} {c['code']} · {c['name_ru']}"
        if len(tag) > 40:
            tag = tag[:39] + "…"
        dr.text((x + 12, y + 10), tag, font=f_l, fill=(235, 232, 224))

    out = DOCS / "mc_overview_24.webp"
    canvas.save(out, format="WEBP", quality=85, method=6)
    print(f"OK: {out} ({out.stat().st_size / 1024:.1f} KiB)")


if __name__ == "__main__":
    main()
