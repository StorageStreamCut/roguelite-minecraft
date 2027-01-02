"""Generate LARGE, bright, crystal-clear 2-page Minecraft 1.21.1 overview sheets + 12-category sketch sheet."""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFont

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs/handoff/cosmetics"
CONCEPTS = ROOT / "docs/cosmetics/concepts.json"
ART_DIR = Path(r"C:\Users\lovea.DESKTOP-8D16NAC\.gemini\antigravity\brain\4409ef45-d642-4826-b0ee-82abb83cd5d8")

RAR_COL = {
    "common": (123, 132, 146),
    "rare": (82, 164, 165),
    "epic": (162, 114, 196),
    "mythic": (223, 162, 85),
}


def font(sz: int, bold=False):
    for p in ([r"C:\Windows\Fonts\segoeuib.ttf", r"C:\Windows\Fonts\arialbd.ttf"] if bold
              else [r"C:\Windows\Fonts\segoeui.ttf", r"C:\Windows\Fonts\arial.ttf"]):
        if Path(p).exists():
            return ImageFont.truetype(p, sz)
    return ImageFont.load_default()


def brighten(im: Image.Image) -> Image.Image:
    im = ImageEnhance.Brightness(im).enhance(1.24)
    im = ImageEnhance.Contrast(im).enhance(1.08)
    return im


def make_mc_page(items: list[dict], title: str, out_name: str):
    cols, rows = 3, 4
    tw, th = 640, 360
    pad, hdr = 16, 84
    canvas = Image.new("RGB", (cols * tw + (cols + 1) * pad, hdr + rows * th + (rows + 1) * pad), (18, 22, 30))
    dr = ImageDraw.Draw(canvas)
    f_t = font(32, True)
    f_l = font(18, True)
    dr.rectangle([0, 0, canvas.width, 6], fill=(223, 162, 85))
    dr.text((pad, 20), title, font=f_t, fill=(242, 238, 228))

    for i, c in enumerate(items):
        r, col = divmod(i, cols)
        x = pad + col * (tw + pad)
        y = hdr + pad + r * (th + pad)
        src = DOCS / f"mc_{c['asset_id']}.webp"
        ac = RAR_COL[c["rarity"]]
        if src.exists():
            im = brighten(Image.open(src).convert("RGB")).resize((tw, th), Image.Resampling.LANCZOS)
            canvas.paste(im, (x, y))
        dr.rectangle([x, y, x + tw, y + th], outline=ac, width=3)
        dr.rectangle([x + 8, y + 8, x + tw - 8, y + 40], fill=(14, 18, 25))
        tag = f"#{c['num']:03d} {c['code']} · {c['name_ru']}"
        if len(tag) > 46:
            tag = tag[:45] + "…"
        dr.text((x + 16, y + 12), tag, font=f_l, fill=(242, 238, 228))

    out = DOCS / out_name
    canvas.save(out, format="WEBP", quality=88, method=5)
    canvas.save(ART_DIR / out_name, format="WEBP", quality=88, method=5)
    print(f"OK: {out_name} ({out.stat().st_size/1024:.1f} KiB)")


def make_sketch_sample(data: dict):
    cols, rows = 4, 3
    tw, th = 360, 411
    pad, hdr = 14, 80
    canvas = Image.new("RGB", (cols * tw + (cols + 1) * pad, hdr + rows * th + (rows + 1) * pad), (18, 22, 30))
    dr = ImageDraw.Draw(canvas)
    dr.rectangle([0, 0, canvas.width, 6], fill=(82, 164, 165))
    dr.text((pad, 18), "Примеры эскизов: по 1 карточке из каждой из 12 категорий (всего 240 в catalog.html)", font=font(24, True), fill=(242, 238, 228))
    for i, cat in enumerate(data["categories"]):
        # Pick 3rd concept (non-prototype!) from each category so user sees honest concept sketches
        sample = [c for c in data["concepts"] if c["category"] == cat["id"]][2]
        r, col = divmod(i, cols)
        x = pad + col * (tw + pad)
        y = hdr + pad + r * (th + pad)
        im = Image.open(DOCS / sample["sketch"]).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
        canvas.paste(im, (x, y))
    out = DOCS / "sketches_12_sample.webp"
    canvas.save(out, format="WEBP", quality=86, method=5)
    canvas.save(ART_DIR / "sketches_12_sample.webp", format="WEBP", quality=86, method=5)
    print(f"OK: sketches_12_sample.webp ({out.stat().st_size/1024:.1f} KiB)")


def main():
    data = json.loads(CONCEPTS.read_bytes())
    protos = [c for c in data["concepts"] if c["prototype"]]
    make_mc_page(protos[:12], "Minecraft 1.21.1 · Прототипы 1–12 (Плащи, Крылья, Маски, Короны, Наплечники, Пояс)", "mc_page_1.webp")
    make_mc_page(protos[12:], "Minecraft 1.21.1 · Прототипы 13–24 (Орбиты, Ауры, Следы, Питомцы, Оружие, Эмоции)", "mc_page_2.webp")
    make_sketch_sample(data)


if __name__ == "__main__":
    main()
