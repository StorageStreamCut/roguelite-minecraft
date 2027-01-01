"""Compose crisp annotated contact sheets (WebP) from Blender renders and optional Minecraft frames."""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
RENDERS = ROOT / ".tools/cosmetics/renders"
OUT = ROOT / "docs/handoff/cosmetics"

RARITY_COLORS = {
    "common": (111, 118, 128),
    "rare": (75, 139, 140),
    "epic": (138, 92, 168),
    "mythic": (200, 146, 76),
}
RARITY_RU = {
    "common": "Ремесленный",
    "rare": "Орденский",
    "epic": "Реликтовый",
    "mythic": "Печать Ночи",
}
CLASS_RU = {
    "warrior": "Воин",
    "ranger": "Следопыт",
    "mage": "Маг",
    "priest": "Жрец",
}


def load_font(size: int):
    for cand in (
        r"C:\Windows\Fonts\segoeuib.ttf",
        r"C:\Windows\Fonts\arialbd.ttf",
        r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\arial.ttf",
    ):
        if Path(cand).exists():
            return ImageFont.truetype(cand, size)
    return ImageFont.load_default()


def load_font_reg(size: int):
    for cand in (
        r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\arial.ttf",
    ):
        if Path(cand).exists():
            return ImageFont.truetype(cand, size)
    return ImageFont.load_default()


def make_sheet(proto, out_path: Path, is_class_fit=False):
    aid = proto["id"]
    accent = RARITY_COLORS[proto["rarity"]]
    f_title = load_font(30)
    f_sub = load_font_reg(18)
    f_lbl = load_font(18)

    if is_class_fit:
        if proto["category"] == "emotes_poses":
            items = [("warrior", "Фаза 1 (5%)"), ("ranger", "Фаза 2 (30%)"), ("mage", "Фаза 3 (55%)"), ("priest", "Фаза 4 (85%)")]
            subtitle = f"{proto['concept_id']} · Фазы анимации эмоции/появления · Blender 5.2 EEVEE"
        else:
            items = [("warrior", "Воин"), ("ranger", "Следопыт"), ("mage", "Маг"), ("priest", "Жрец")]
            subtitle = f"{proto['concept_id']} · Проверка посадки на 4 классах C-R05 (с учётом class_offsets) · Blender 5.2 EEVEE"
        paths = [RENDERS / f"{aid}_fit_{k}.png" for k, _ in items]
        tw, th = 640, 480
        cols, rows = 2, 2
    else:
        items = [("hero34", "3/4 ракурс"), ("front", "Спереди"), ("side", "Сбоку"), ("back", "Сзади")]
        paths = [RENDERS / f"{aid}_{k}.png" for k, _ in items]
        anim_txt = "Анимированный" if proto["animated"] else "Статичный эталон формы"
        subtitle = f"{proto['concept_id']} · {RARITY_RU[proto['rarity']]} · {anim_txt} · {proto['boxes']} блоков / {proto['tris']} трис · Blender 5.2 EEVEE"
        tw, th = 640, 480
        cols, rows = 2, 2

    pad = 16
    hdr = 86
    canvas = Image.new("RGB", (cols * tw + (cols + 1) * pad, hdr + rows * th + (rows + 1) * pad), (18, 21, 28))
    dr = ImageDraw.Draw(canvas)
    dr.rectangle([0, 0, canvas.width, 5], fill=accent)
    dr.text((pad, 16), f"{proto['name_ru']}  ({aid})", font=f_title, fill=(235, 232, 224))
    dr.text((pad, 54), subtitle, font=f_sub, fill=(168, 174, 186))
    dr.rectangle([canvas.width - 210, 20, canvas.width - pad, 56], fill=(32, 36, 46), outline=accent, width=2)
    dr.text((canvas.width - 194, 27), RARITY_RU[proto["rarity"]], font=f_lbl, fill=accent)

    for idx, ((_, lbl), pth) in enumerate(zip(items, paths)):
        r, c = divmod(idx, cols)
        x = pad + c * (tw + pad)
        y = hdr + pad + r * (th + pad)
        if pth.exists():
            im = Image.open(pth).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
            canvas.paste(im, (x, y))
        else:
            dr.rectangle([x, y, x + tw, y + th], fill=(30, 32, 38))
        dr.rectangle([x, y, x + tw, y + th], outline=(52, 58, 70), width=1)
        dr.rectangle([x + 10, y + 10, x + 175, y + 40], fill=(14, 16, 22))
        dr.text((x + 20, y + 14), lbl, font=f_lbl, fill=(228, 224, 214))

    canvas.save(out_path, format="WEBP", quality=86, method=6)


def make_lineup(out_path: Path, front_name: str, back_name: str):
    f_title = load_font(34)
    f_sub = load_font_reg(20)
    f_lbl = load_font(20)
    im_f = Image.open(RENDERS / front_name).convert("RGB")
    im_b = Image.open(RENDERS / back_name).convert("RGB")
    tw, th = 1600, 800
    im_f = im_f.resize((tw, th), Image.Resampling.LANCZOS)
    im_b = im_b.resize((tw, th), Image.Resampling.LANCZOS)
    pad, hdr = 20, 92
    canvas = Image.new("RGB", (tw + pad * 2, hdr + th * 2 + pad * 3), (18, 21, 28))
    dr = ImageDraw.Draw(canvas)
    dr.rectangle([0, 0, canvas.width, 6], fill=(200, 146, 76))
    dr.text((pad, 16), "LastCitadel · Реликвии Пепла и Клятвы — 8 прототипов на 4 классах C-R05", font=f_title, fill=(235, 232, 224))
    dr.text((pad, 58), "Слева направо: Плащ · Ореол · Фонарь · Наплечник с колоколом · Крылья мотылька · Астролябия · Угольный след · Ворон-фонарщик", font=f_sub, fill=(168, 174, 186))
    for i, (im, lbl) in enumerate([(im_f, "Вид спереди"), (im_b, "Вид сзади")]):
        y = hdr + pad + i * (th + pad)
        canvas.paste(im, (pad, y))
        dr.rectangle([pad + 12, y + 12, pad + 210, y + 48], fill=(14, 16, 22))
        dr.text((pad + 26, y + 17), lbl, font=f_lbl, fill=(232, 228, 218))
    canvas.save(out_path, format="WEBP", quality=85, method=6)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    manifest = json.loads((ROOT / "docs/cosmetics/prototypes_manifest.json").read_bytes())
    for p in manifest["prototypes"]:
        make_sheet(p, OUT / f"{p['id']}_sheet.webp", is_class_fit=False)
        make_sheet(p, OUT / f"{p['id']}_classes.webp", is_class_fit=True)
        print("SHEET:", p["id"])
    if (RENDERS / "overview_lineup_front.png").exists() and (RENDERS / "overview_lineup_back.png").exists():
        make_lineup(OUT / "overview_lineup.webp", "overview_lineup_front.png", "overview_lineup_back.png")
        print("LINEUP: overview_lineup.webp")


if __name__ == "__main__":
    main()
