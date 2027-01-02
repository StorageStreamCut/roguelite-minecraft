"""Pure-Python volumetric 3D box-projection renderer for Minecraft fashion silhouettes.

Projects true 3D boxes (center, size, yaw-rotated camera, pitch-tilted orthographic/perspective blend)
with painter's depth sort, directional Lambertian lighting, subtle rim ink, and extruded detail strips
so EVERY garment visibly has thickness, collars, folds, wide pants, stacked cuffs, pockets, zippers,
buckles, stripes, snaps, chains, and chunky soles around a neutral Minecraft humanoid mannequin.
"""
from __future__ import annotations

import math
from PIL import Image, ImageDraw, ImageFont


def hex_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def shade(rgb: tuple[int, int, int], f: float) -> tuple[int, int, int]:
    return (
        max(0, min(255, int(rgb[0] * f))),
        max(0, min(255, int(rgb[1] * f))),
        max(0, min(255, int(rgb[2] * f))),
    )


def mix(a: tuple[int, int, int], b: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    return (
        int(a[0] + (b[0] - a[0]) * t),
        int(a[1] + (b[1] - a[1]) * t),
        int(a[2] + (b[2] - a[2]) * t),
    )


def get_font(size: int, bold: bool = False):
    cands = [r"C:\Windows\Fonts\segoeuib.ttf", r"C:\Windows\Fonts\arialbd.ttf"] if bold else [r"C:\Windows\Fonts\segoeui.ttf", r"C:\Windows\Fonts\arial.ttf"]
    for p in cands:
        try:
            return ImageFont.truetype(p, size)
        except Exception:
            pass
    return ImageFont.load_default()


# Box primitive: (cx, cy, cz, sx, sy, sz, rgb, alpha, tag)
# Model space: +Y up (feet Y=0, head top Y=32), -Z front, +X viewer-right when yaw=0 (Wait: hero faces -Z!)
# Standard MC mannequin: head 8x8x8 (y=24..32), torso 8x12x4 (y=12..24), arms 4x12x4 (x=±6, y=12..24), legs 4x12x4 (x=±2, y=0..12)
def b(cx, cy, cz, sx, sy, sz, col, alpha=255, outline=None):
    rgb = hex_rgb(col) if isinstance(col, str) else col
    return (float(cx), float(cy), float(cz), float(sx), float(sy), float(sz), rgb, alpha, outline)


def mannequin_boxes(dim: bool = False) -> list:
    skin = (146, 152, 162) if not dim else (112, 118, 128)
    body = (108, 114, 124) if not dim else (86, 92, 102)
    limb = (118, 124, 134) if not dim else (94, 100, 110)
    return [
        b(0, 28, 0, 8, 8, 8, skin),
        b(0, 18, 0, 8, 12, 4, body),
        b(-6, 18, 0, 4, 12, 4, limb),
        b(6, 18, 0, 4, 12, 4, limb),
        b(-2, 6, 0, 4, 12, 4, limb),
        b(2, 6, 0, 4, 12, 4, limb),
        # subtle facial eye line on front (-Z) so front orientation reads instantly
        b(-1.7, 28.4, -4.08, 1.3, 0.7, 0.14, (45, 50, 58)),
        b(1.7, 28.4, -4.08, 1.3, 0.7, 0.14, (45, 50, 58)),
    ]


# ─── Per-Category Volumetric Geometry Builders ───────────────────────────────
def _add_leg_stripes(out, sx_leg, y_bot, y_top, w, d, col, count=3, snaps=False):
    if count <= 0:
        return
    step = 0.78
    for side in (-1, 1):
        cx = sx_leg + side * (w * 0.5 + 0.08)
        for i in range(count):
            oz = (i - (count - 1) * 0.5) * step
            out.append(b(cx, (y_bot + y_top) * 0.5, oz, 0.28, y_top - y_bot - 0.3, 0.44, col))
        if snaps:
            for k in range(6):
                sy = y_bot + 1.0 + k * ((y_top - y_bot - 1.6) / 5.0)
                out.append(b(cx + side * 0.16, sy, 0, 0.28, 0.50, 0.50, "#d8dee6"))


def build_item_boxes(it: dict) -> list:
    cat = it["category"]
    p = it["params"]
    base = p.get("base", it["colors"][0]["hex"])
    acc = p.get("accent", it["colors"][min(1, len(it["colors"]) - 1)]["hex"])
    pop = p.get("pop", it["colors"][-1]["hex"])
    stripe_c = p.get("stripe_c", acc)
    stitch = p.get("stitch", acc)
    out = []

    if cat in ("track_pants", "jeans", "cargo_tech"):
        w = float(p.get("w", 6.2))
        d = max(5.0, w * 0.86)
        cuff = p.get("cuff", "straight")
        top_y = 13.0 if not p.get("double_waist") else 13.9
        # Waistband + optional double waist
        out.append(b(0, 12.6, 0, 4.0 + w + 0.6, 1.8, d + 0.5, base))
        if p.get("double_waist"):
            out.append(b(0, 13.9, 0, 4.0 + w - 0.2, 1.4, d - 0.2, acc))
            out.append(b(-0.6, 10.6, -d * 0.5 - 0.25, 0.4, 4.2, 0.25, "#e2dccf"))
            out.append(b(0.6, 10.1, -d * 0.5 - 0.25, 0.4, 4.9, 0.25, "#e2dccf"))
        if p.get("long_strings"):
            out.append(b(-0.7, 8.6, -d * 0.5 - 0.25, 0.4, 7.6, 0.28, stripe_c))
            out.append(b(0.7, 8.1, -d * 0.5 - 0.25, 0.4, 8.4, 0.28, stripe_c))

        # Two thick legs wider than MC 4x12x4 legs!
        sep = max(2.2, (w * 0.5) - 0.65)
        y_bot = 3.2 if p.get("cropped") else 0.15
        for side in (-1, 1):
            cx = side * sep
            if cuff in ("puddle", "stacked"):
                out.append(b(cx, 7.8, 0, w, 9.6, d, base))
                out.append(b(cx, 2.3, -0.35, w + 0.85, 2.4, d + 1.0, shade(hex_rgb(base), 0.90)))
                out.append(b(cx, 0.85, -0.55, w + 1.25, 1.7, d + 1.45, shade(hex_rgb(base), 0.82)))
            elif cuff in ("flare", "split_flare", "split_front", "gusset"):
                fl = float(p.get("flare", w + 1.0))
                out.append(b(cx, 9.1, 0, w * 0.88, 6.2, d * 0.90, base))
                out.append(b(cx, 4.2, -0.1, (w + fl) * 0.5, 4.2, d * 1.02, base))
                out.append(b(cx, 1.2, -0.3, fl, 2.4, d * 1.15, shade(hex_rgb(base), 0.92)))
                if cuff in ("split_flare", "gusset"):
                    out.append(b(cx + side * (fl * 0.48), 1.7, -0.1, 0.35, 3.2, 1.5, acc))
                if cuff == "split_front":
                    out.append(b(cx, 1.5, -d * 0.58, 1.1, 3.0, 0.35, "#23262c"))
            elif cuff in ("cinched", "strap_cinch", "ribbed"):
                tp = float(p.get("taper", max(4.6, w * 0.78)))
                out.append(b(cx, 7.9, 0.1, w, 9.0, d, base))
                if p.get("knee_dart"):
                    out.append(b(cx, 6.2, -d * 0.5 - 0.35, w * 0.72, 2.6, 0.75, shade(hex_rgb(base), 1.07)))
                out.append(b(cx, 2.0, 0, tp, 2.5, tp * 0.92, acc if cuff == "ribbed" else base))
                if cuff == "strap_cinch":
                    out.append(b(cx, 1.9, 0, tp + 0.5, 0.85, tp * 0.98 + 0.4, "#1a1a1d"))
                    out.append(b(cx + side * (tp * 0.52), 1.9, -0.6, 0.3, 1.1, 0.9, "#c0c6ce"))
            else:
                out.append(b(cx, (y_bot + 12.2) * 0.5, 0, w, 12.2 - y_bot, d, base))
                if cuff in ("cuffed", "crop_cuff"):
                    out.append(b(cx, y_bot + 0.9, 0, w + 0.55, 1.8, d + 0.55, acc))
                if cuff == "fray":
                    out.append(b(cx, y_bot + 0.35, 0, w + 0.4, 0.7, d + 0.4, stitch))

            # Optional stripes/snaps (cat 1 & refl)
            if p.get("stripes", 0):
                _add_leg_stripes(out, cx, y_bot + 0.6, 12.4, w, d, stripe_c, p["stripes"], p.get("snaps", False))
            # Wide leather stripe
            if p.get("wide_stripe"):
                out.append(b(cx + side * (w * 0.5 + 0.05), 6.2, 0, 0.25, 11.4, 1.5, stripe_c))
            # Cargo bellow pockets
            npk = int(p.get("pockets", 0))
            if npk >= 2:
                out.append(b(cx + side * (w * 0.5 + 0.58), 7.1, 0.1, 1.15, 3.8, 3.3, shade(hex_rgb(base), 0.92)))
                out.append(b(cx + side * (w * 0.5 + 0.65), 8.6, 0.1, 1.25, 0.9, 3.45, acc))
            if npk >= 4:
                out.append(b(cx + side * (w * 0.5 + 0.48), 3.6, -0.1, 0.95, 2.7, 2.6, shade(hex_rgb(base), 0.88)))
                out.append(b(cx, 8.9, -d * 0.5 - 0.32, w * 0.55, 2.2, 0.65, shade(hex_rgb(base), 0.94)))
            # Straps / D-rings / double knee / rips / splatter / patchwork / pleats
            if p.get("double_knee"):
                out.append(b(cx, 6.2, -d * 0.5 - 0.18, w * 0.80, 4.4, 0.42, shade(hex_rgb(base), 0.82)))
            if p.get("rips"):
                out.append(b(cx, 6.4, -d * 0.5 - 0.06, w * 0.62, 1.7, 0.22, "#464d56"))
                out.append(b(cx, 6.8, -d * 0.5 - 0.14, w * 0.64, 0.26, 0.24, "#ece6dc"))
                out.append(b(cx, 6.0, -d * 0.5 - 0.14, w * 0.64, 0.26, 0.24, "#ece6dc"))
            if p.get("knee_zip"):
                out.append(b(cx, 6.4, 0, w + 0.35, 0.55, d + 0.35, "#b8bdc4"))
            if p.get("splatter"):
                out.append(b(cx - 0.8, 7.6, -d * 0.5 - 0.08, 1.1, 0.9, 0.18, stitch))
                out.append(b(cx + 0.7, 4.2, -d * 0.5 - 0.08, 1.4, 0.7, 0.18, stitch))
                out.append(b(cx, 9.4, d * 0.5 + 0.08, 1.6, 1.0, 0.18, stitch))
            if p.get("patch"):
                out.append(b(cx, 8.6, -d * 0.5 - 0.08, w * 0.65, 2.8, 0.22, acc))
                out.append(b(cx, 4.3, d * 0.5 + 0.08, w * 0.60, 2.5, 0.22, acc))
            if p.get("straps"):
                out.append(b(cx, 5.2, 0, w + 0.45, 0.62, d + 0.45, acc))
                out.append(b(cx, 8.8, 0, w + 0.42, 0.62, d + 0.42, acc))
                if p.get("drings"):
                    out.append(b(cx + side * (w * 0.5 + 0.3), 5.2, -d * 0.4, 0.4, 1.1, 1.1, "#c8cfd6"))
            if p.get("camo"):
                out.append(b(cx - 0.6, 9.0, -d * 0.5 - 0.06, 2.0, 1.6, 0.16, acc))
                out.append(b(cx + 0.5, 5.0, -d * 0.5 - 0.06, 2.2, 1.9, 0.16, "#8b7a5e"))
                out.append(b(cx, 7.2, d * 0.5 + 0.06, 2.4, 1.8, 0.16, acc))
            if p.get("side_lace"):
                for k in range(5):
                    out.append(b(cx + side * (w * 0.5 + 0.1), 4.0 + k * 1.4, 0, 0.25, 0.42, 1.25, "#dfd9cc"))
            if p.get("pleats"):
                out.append(b(cx - 0.9, 7.2, -d * 0.5 - 0.12, 0.42, 9.4, 0.32, shade(hex_rgb(base), 0.78)))
                out.append(b(cx + 0.9, 7.2, -d * 0.5 - 0.12, 0.42, 9.4, 0.32, shade(hex_rgb(base), 0.78)))
            if p.get("inside_out"):
                out.append(b(cx, 10.6, -d * 0.5 - 0.22, 2.5, 2.8, 0.36, "#e5dfd3"))
            if p.get("big_pockets"):
                out.append(b(cx, 8.8, d * 0.5 + 0.28, w * 0.72, 4.8, 0.48, shade(hex_rgb(base), 0.88)))
            if p.get("pintuck"):
                out.append(b(cx, 6.8, -d * 0.5 - 0.1, 0.36, 10.8, 0.22, shade(hex_rgb(base), 1.18)))
            if p.get("apron") and side == 1:
                out.append(b(0, 7.8, -d * 0.5 - 0.45, 4.2 + w * 0.95, 7.8, 0.55, acc))
            if p.get("pulltab"):
                out.append(b(cx + side * (w * 0.5 + 0.3), 10.2, -1.0, 0.32, 1.8, 0.48, p["pulltab"]))
            if p.get("zip_side") or p.get("zip_front"):
                out.append(b(cx, 6.4, -d * 0.5 - 0.1, 0.28, 7.6, 0.24, "#c8cdd4"))
            if p.get("asym_panel") and side == -1:
                out.append(b(cx, 6.6, -d * 0.5 - 0.14, w * 0.65, 5.2, 0.26, acc))
            if p.get("mesh"):
                out.append(b(cx, 6.8, 0, w + 0.45, 10.8, d + 0.45, acc, alpha=105))
            if p.get("twist"):
                out.append(b(cx, 8.6, -d * 0.5 - 0.12, 1.4, 2.2, 0.25, stripe_c))
                out.append(b(cx + side * 1.1, 5.8, -d * 0.5 - 0.12, 1.4, 2.2, 0.25, stripe_c))
                out.append(b(cx + side * 1.8, 3.0, -d * 0.5 - 0.12, 1.4, 2.2, 0.25, stripe_c))
        if p.get("loop"):
            out.append(b(-sep - w * 0.52, 8.6, 0.2, 0.45, 0.55, 2.4, stitch))
        return out

    if cat in ("leather_denim_jkt", "track_jackets", "hoodies_zips", "tees_knits", "puffers_bombers", "diy_subculture"):
        tw = float(p.get("w", 12.0))
        if cat == "tees_knits":
            td = 5.2
        elif cat == "hoodies_zips":
            td = 5.7
        elif cat == "puffers_bombers":
            td = 7.6 if p.get("kind") == "puffer" else 6.6
        else:
            td = 6.3
        cropped = bool(p.get("cropped", False))
        long_top = bool(p.get("long", False) or p.get("kind") == "long_top")
        y_bot = 14.0 if cropped else (7.0 if long_top else 11.4)
        y_top = 24.4
        cy = (y_bot + y_top) * 0.5
        h = y_top - y_bot
        vest = p.get("kind") == "vest" or bool(p.get("sleeveless", False))
        short_sl = bool(p.get("short_sleeve", False))
        baffles = int(p.get("baffles", 0))

        # Torso shell (real thick box!)
        if baffles:
            bh = h / baffles
            for i in range(baffles):
                by = y_bot + (i + 0.5) * bh
                bulge = 0.55 if i % 2 == 0 else 0.25
                out.append(b(0, by, 0, tw - 0.4 + bulge, bh - 0.22, td + bulge * 1.1, base))
                out.append(b(0, by - bh * 0.48, 0, tw - 0.8, 0.26, td + 0.2, acc))
        else:
            out.append(b(0, cy, 0, tw, h, td, base))

        # Sleeves (unless vest/sleeveless)
        if not vest:
            sw = 5.4 if tw >= 12.4 else 4.9
            sl_bot = 17.5 if short_sl else 10.6
            sl_top = 24.1
            for side in (-1, 1):
                sx = side * (tw * 0.5 + sw * 0.22 - 0.85)
                if baffles:
                    nseg = 3
                    sh = (sl_top - sl_bot) / nseg
                    for i in range(nseg):
                        out.append(b(sx, sl_bot + (i + 0.5) * sh, 0, sw + 0.6, sh - 0.2, sw + 0.8, base))
                else:
                    out.append(b(sx, (sl_bot + sl_top) * 0.5, 0, sw, sl_top - sl_bot, sw + 0.3, acc if p.get("raglan") else base))
                # Ribbed cuffs
                if not short_sl:
                    out.append(b(sx, sl_bot + 0.55, 0, sw - 0.2, 1.15, sw + 0.1, acc))
                if p.get("stripes", 0) and cat == "track_jackets":
                    for i in range(p["stripes"]):
                        out.append(b(sx + side * (sw * 0.5 + 0.06), (sl_bot + sl_top) * 0.5, (i - 1) * 0.72, 0.18, sl_top - sl_bot - 1.0, 0.34, stripe_c))
                if p.get("layered"):
                    out.append(b(sx, sl_bot - 2.2, 0, sw * 0.74, 4.4, sw * 0.74, acc))
                if p.get("elbow"):
                    out.append(b(sx, 16.5, sw * 0.5 + 0.08, sw * 0.62, 2.2, 0.3, acc))

        # Collars, hoods, zippers, pockets, flaps, graphics
        collar = p.get("collar", "")
        if p.get("hood") or collar == "hood":
            out.append(b(0, 25.4, 2.6, 8.8, 3.2, 5.2, base))
            out.append(b(0, 26.8, 2.2, 8.4, 1.4, 4.4, shade(hex_rgb(base), 0.90)))
            if p.get("pointed_hood"):
                out.append(b(0, 26.8, 5.6, 4.6, 2.6, 3.6, base))
            if p.get("mask_hood"):
                out.append(b(0, 26.0, -3.5, 8.2, 3.2, 2.2, base))
        if collar in ("stand", "funnel", "fur"):
            ch = 3.2 if collar == "funnel" else (2.4 if collar == "fur" else 2.0)
            cc = acc if collar == "fur" else base
            out.append(b(0, y_top + ch * 0.45, 0, 8.6, ch, td - 0.6, cc))
        elif collar in ("fold", "double", "lapel", "band"):
            out.append(b(-2.6, y_top + 0.5, -td * 0.25, 3.8, 1.4, td * 0.55, acc))
            out.append(b(2.6, y_top + 0.5, -td * 0.25, 3.8, 1.4, td * 0.55, acc))
            if collar == "double":
                out.append(b(-2.8, y_top + 1.4, -td * 0.2, 3.4, 1.1, td * 0.48, base))
                out.append(b(2.8, y_top + 1.4, -td * 0.2, 3.4, 1.1, td * 0.48, base))

        # Front zip / buttons / snaps / pockets / chevron
        if p.get("zip") == "asym" or p.get("asym_zip"):
            for k in range(6):
                out.append(b(-2.0 + k * 0.85, y_bot + 1.2 + k * ((h - 2.0) / 5.0), -td * 0.5 - 0.14, 0.55, 1.6, 0.25, "#c2c7cf"))
        elif p.get("zip") or p.get("snaps") or p.get("cardigan"):
            out.append(b(0, cy, -td * 0.5 - 0.12, 0.52, h - 0.6, 0.24, "#bfc5cd" if not p.get("snaps") else acc))
            if p.get("snaps"):
                for k in range(5):
                    out.append(b(0, y_bot + 1.5 + k * ((h - 2.8) / 4.0), -td * 0.5 - 0.22, 0.65, 0.65, 0.24, "#d0d6de"))
        if p.get("chevron"):
            out.append(b(-2.6, cy + 1.2, -td * 0.5 - 0.12, 4.4, 1.8, 0.24, p["chevron"]))
            out.append(b(2.6, cy + 1.2, -td * 0.5 - 0.12, 4.4, 1.8, 0.24, p["chevron"]))
            out.append(b(0, cy - 0.2, -td * 0.5 - 0.14, 3.4, 1.9, 0.26, acc))
        if p.get("pockets"):
            out.append(b(-tw * 0.26, y_bot + 2.8, -td * 0.5 - 0.32, 3.0, 2.8, 0.65, shade(hex_rgb(base), 0.90)))
            out.append(b(tw * 0.26, y_bot + 2.8, -td * 0.5 - 0.32, 3.0, 2.8, 0.65, shade(hex_rgb(base), 0.90)))
        if p.get("patch"):
            out.append(b(-2.8, cy + 1.4, -td * 0.5 - 0.16, 2.6, 2.2, 0.28, acc))
            out.append(b(2.6, cy - 1.2, -td * 0.5 - 0.16, 2.4, 1.9, 0.28, "#8c3b32"))
            out.append(b(0, cy + 0.8, td * 0.5 + 0.16, 5.2, 4.4, 0.28, acc))
        if p.get("plaid"):
            for rx in (-3.2, 0.0, 3.2):
                out.append(b(rx, cy, -td * 0.5 - 0.08, 0.65, h - 0.4, 0.16, acc))
            for ry in (y_bot + 2.4, y_bot + 5.8, y_bot + 9.2):
                if ry < y_top:
                    out.append(b(0, ry, -td * 0.5 - 0.09, tw - 0.3, 0.65, 0.16, acc))
        if p.get("belt"):
            out.append(b(0, y_bot + 1.1, 0, tw + 0.4, 1.1, td + 0.4, "#1c1a1c"))
            out.append(b(0, y_bot + 1.1, -td * 0.5 - 0.3, 1.8, 1.5, 0.4, "#c8cfd6"))
        if p.get("splice"):
            out.append(b(tw * 0.25, cy, 0, tw * 0.5, h + 0.1, td + 0.12, acc))
        if p.get("studs"):
            for sx in (-4.4, -3.0, -1.6, 1.6, 3.0, 4.4):
                out.append(b(sx, y_top - 0.6, -td * 0.5 - 0.18, 0.42, 0.42, 0.45, "#cfd4dc"))
        if p.get("straps"):
            for sy in (14.5, 18.2, 21.8):
                out.append(b(0, sy, 0, tw + 0.4, 0.72, td + 0.4, "#18161a"))
        if p.get("mesh"):
            out.append(b(0, cy, 0, tw + 0.35, h + 0.2, td + 0.35, acc, alpha=95))
        if p.get("yoke"):
            out.append(b(0, y_top - 2.0, 0, tw + 0.35, 4.0, td + 0.35, acc))
        if p.get("distress"):
            out.append(b(-2.5, cy - 1.5, -td * 0.5 - 0.08, 2.2, 1.0, 0.18, acc))
            out.append(b(2.2, cy + 2.0, -td * 0.5 - 0.08, 1.9, 0.9, 0.18, acc))
        if p.get("high_neck"):
            out.append(b(0, 25.6, 0, 7.6, 3.4, 5.2, base))
        if p.get("piped") or p.get("stitch"):
            for sx in (-tw * 0.48, tw * 0.48):
                out.append(b(sx, cy, -td * 0.5 - 0.08, 0.3, h, 0.22, acc))
        if p.get("asym_hem"):
            out.append(b(tw * 0.25, y_bot - 2.2, 0, tw * 0.48, 4.4, td - 0.2, base))
        return out

    if cat == "coats_trenches":
        tw = float(p.get("w", 12.8))
        td = 7.3
        ln = p.get("len", "calf")
        y_bot = 1.6 if ln == "floor" else (4.2 if ln == "calf" else 6.8)
        y_top = 24.4
        cy = (y_bot + y_top) * 0.5
        h = y_top - y_bot
        alpha = 175 if p.get("translucent") else 255
        out.append(b(0, cy, 0, tw, h, td, base, alpha=alpha))
        # Subtle lower panel split silhouette
        out.append(b(-tw * 0.26, y_bot + 2.5, -0.15, tw * 0.47, 5.4, td + 0.3, shade(hex_rgb(base), 0.92), alpha=alpha))
        out.append(b(tw * 0.26, y_bot + 2.5, 0.15, tw * 0.47, 5.4, td + 0.3, shade(hex_rgb(base), 0.88), alpha=alpha))
        # Sleeves (wide architectural!)
        sw = 5.4 if p.get("cape") else 4.9
        for side in (-1, 1):
            out.append(b(side * (tw * 0.5 + 1.0), 17.6, 0, sw, 13.6, sw + 0.6, base, alpha=alpha))
            if p.get("stripes"):
                out.append(b(side * (tw * 0.5 + sw * 0.5 + 1.05), 17.6, 0, 0.25, 12.6, 0.9, acc))
        # Broad lapels / hood / collar
        if p.get("hood"):
            out.append(b(0, 26.2, 2.2, 9.2, 3.8, 5.8, base, alpha=alpha))
        elif p.get("collar") == "funnel":
            out.append(b(0, 26.0, 0, 9.0, 3.4, td - 0.5, base, alpha=alpha))
        else:
            out.append(b(-3.2, 22.8, -td * 0.5 - 0.32, 3.4, 5.2, 0.75, acc, alpha=alpha))
            out.append(b(3.2, 22.8, -td * 0.5 - 0.32, 3.4, 5.2, 0.75, acc, alpha=alpha))
        if p.get("belt"):
            out.append(b(0, 14.5, 0, tw + 0.55, 1.4, td + 0.55, acc))
            out.append(b(-1.8, 11.2, -td * 0.5 - 0.35, 1.0, 6.2, 0.32, acc))
            out.append(b(1.8, 12.0, -td * 0.5 - 0.35, 1.0, 4.6, 0.32, acc))
        if p.get("fishtail"):
            out.append(b(-2.8, y_bot - 1.4, td * 0.38, 4.0, 3.2, 1.8, base))
            out.append(b(2.8, y_bot - 1.4, td * 0.38, 4.0, 3.2, 1.8, base))
        if p.get("patch"):
            out.append(b(-2.8, 16.0, -td * 0.5 - 0.16, 3.4, 4.8, 0.3, acc))
            out.append(b(2.6, 9.5, -td * 0.5 - 0.16, 3.6, 5.2, 0.3, acc))
        if p.get("plaid"):
            for rx in (-3.8, 0, 3.8):
                out.append(b(rx, cy, -td * 0.5 - 0.08, 0.7, h - 0.6, 0.18, acc))
            for ry in (8.0, 14.0, 20.0):
                out.append(b(0, ry, -td * 0.5 - 0.09, tw - 0.4, 0.7, 0.18, acc))
        return out

    if cat == "footwear":
        sole = p.get("sole", "#e0dad0")
        sh = 1.9 if p.get("platform") else (1.55 if (p.get("triple") or p.get("shark")) else 1.15)
        gh = 9.2 if p.get("tall") else (7.0 if p.get("high") else 3.6)
        for side in (-1, 1):
            cx = side * 2.35
            bw = 5.4 if (p.get("bulb") or p.get("triple")) else 4.9
            bl = 7.4 if (p.get("bulb") or p.get("triple")) else 6.6
            # Chunky sole + shark teeth / triple stack
            out.append(b(cx, sh * 0.5, -0.95, bw + 0.55, sh, bl + 0.65, sole))
            if p.get("triple"):
                out.append(b(cx, sh * 0.85, -1.0, bw + 0.3, sh * 0.45, bl + 0.4, acc))
                out.append(b(cx, sh * 1.25, -0.95, bw + 0.1, sh * 0.35, bl + 0.2, "#dcd6ca"))
            if p.get("shark"):
                for k in range(3):
                    out.append(b(cx, 0.25, -3.2 + k * 2.0, bw + 0.6, 0.5, 1.0, sole))
            # Boot shaft / upper
            out.append(b(cx, sh + gh * 0.5, 0.0, bw - 0.25, gh, 5.1, base))
            # Toe box projecting forward (-Z)
            if p.get("tabi"):
                out.append(b(cx - 1.15, sh + 1.0, -2.9, 1.95, 2.0, 2.6, base))
                out.append(b(cx + 1.15, sh + 1.0, -2.9, 1.95, 2.0, 2.6, base))
            else:
                out.append(b(cx, sh + 1.25, -2.6, bw - 0.15, 2.5 if not p.get("bulb") else 3.3, 3.3, base))
            # High Rick tongue
            if p.get("shark") and p.get("high"):
                out.append(b(cx, sh + gh + 1.5, -2.15, 3.2, 3.4, 0.9, base))
                out.append(b(cx, sh + gh + 1.3, -2.65, 2.6, 2.6, 0.25, sole))
            if p.get("laces") or p.get("shark"):
                for k in range(4):
                    out.append(b(cx, sh + 2.2 + k * 1.0, -2.55, 2.3, 0.32, 0.35, "#dcd6ca"))
            if p.get("buckles"):
                out.append(b(cx, sh + 2.8, -0.5, bw + 0.25, 0.72, 5.4, "#231c18"))
                out.append(b(cx + side * (bw * 0.52), sh + 2.8, -1.6, 0.35, 1.1, 1.1, acc))
                out.append(b(cx, sh + gh - 1.4, 0, bw + 0.25, 0.72, 5.4, "#231c18"))
            if p.get("stripes"):
                for i in range(p["stripes"]):
                    out.append(b(cx + side * (bw * 0.5), sh + 1.6, -1.2 + i * 1.05, 0.2, 1.8, 0.4, acc))
            if p.get("splatter"):
                out.append(b(cx + 0.9, sh + 1.8, -2.8, 0.9, 0.8, 0.2, "#e8e4da"))
                out.append(b(cx - 1.1, sh + 1.1, -1.2, 0.9, 0.9, 0.2, "#373a42"))
        return out

    if cat == "headwear":
        kd = p.get("kind", "cap")
        if kd == "balaclava":
            out.append(b(0, 28.0, 0, 9.2, 9.2, 9.2, base))
            out.append(b(0, 23.8, 0, 8.6, 2.4, 7.6, base))
            out.append(b(0, 28.4, -4.65, 5.6, 1.9, 0.24, "#2c2f36"))
            out.append(b(0, 25.8, -4.65, 3.0, 1.1, 0.24, "#2c2f36"))
            out.append(b(0, 28.4, -4.76, 6.0, 0.35, 0.22, acc))
        elif kd in ("cap", "veil_cap"):
            out.append(b(0, 30.2, 0.2, 9.1, 5.0, 9.2, base))
            out.append(b(0, 28.2, -5.6, 8.6, 0.9, 4.6, shade(hex_rgb(base), 0.88)))
            if kd == "veil_cap":
                out.append(b(0, 26.2, -6.4, 8.4, 3.8, 0.3, acc, alpha=145))
        elif kd == "ushanka":
            out.append(b(0, 30.2, 0, 10.6, 5.8, 10.4, base))
            out.append(b(0, 29.8, -5.2, 9.8, 3.6, 1.8, acc))
            out.append(b(-5.8, 25.6, 0, 2.8, 6.8, 5.2, base))
            out.append(b(5.8, 25.6, 0, 2.8, 6.8, 5.2, base))
        elif kd == "bucket":
            out.append(b(0, 30.6, 0, 9.2, 4.2, 9.2, base))
            out.append(b(0, 28.4, 0, 13.6, 1.0, 13.6, shade(hex_rgb(base), 0.90)))
            out.append(b(0, 27.9, 0, 14.0, 0.4, 14.0, acc))
        elif kd == "wide_hat":
            out.append(b(0, 31.0, 0, 9.0, 5.4, 9.0, base))
            out.append(b(0, 28.7, 0, 18.8, 0.85, 18.2, base))
            out.append(b(0, 29.5, 0, 9.3, 1.1, 9.3, acc))
        elif kd == "hood":
            out.append(b(0, 28.4, 0.9, 10.4, 9.6, 10.2, base))
            out.append(b(0, 31.8, -4.6, 10.0, 1.2, 3.6, shade(hex_rgb(base), 0.85)))
            out.append(b(0, 24.4, -3.2, 9.0, 2.6, 3.2, base))
            out.append(b(-4.6, 25.4, -4.8, 0.4, 3.8, 0.4, acc))
            out.append(b(4.6, 25.4, -4.8, 0.4, 3.8, 0.4, acc))
        elif kd == "down_hood":
            out.append(b(0, 28.5, 0.5, 12.2, 10.4, 11.4, base))
            out.append(b(0, 28.0, -5.2, 7.6, 5.6, 0.5, "#3a4048"))
            out.append(b(0, 28.0, -5.5, 8.2, 0.8, 0.5, acc))
        elif kd == "ears":
            out.append(b(0, 29.8, 0, 9.2, 5.6, 9.2, base))
            out.append(b(-3.4, 33.4, 0, 2.5, 3.0, 2.2, base))
            out.append(b(3.4, 33.4, 0, 2.5, 3.0, 2.2, base))
            out.append(b(-3.4, 32.8, -1.15, 1.2, 1.6, 0.25, acc))
            out.append(b(3.4, 32.8, -1.15, 1.2, 1.6, 0.25, acc))
        else:  # beanie
            out.append(b(0, 30.8, 0.5, 9.1, 5.2, 9.2, base))
            out.append(b(0, 28.9, 0.0, 9.7, 2.4, 9.7, shade(hex_rgb(base), 0.88)))
            out.append(b(0, 31.2, 4.9, 8.2, 4.6, 2.6, base))
        return out

    if cat == "bags_belts":
        kd = p.get("kind", "sling")
        if kd == "sling":
            # diagonal strap + chest rig pod
            for k in range(6):
                out.append(b(-4.0 + k * 1.5, 22.8 - k * 1.8, -2.55, 1.6, 2.2, 0.55, "#191b1f"))
                out.append(b(-4.0 + k * 1.5, 22.8 - k * 1.8, 2.55, 1.6, 2.2, 0.55, "#191b1f"))
            out.append(b(0.5, 18.0, -3.15, 6.2, 4.4, 2.1, base))
            out.append(b(0.5, 18.0, -4.3, 2.2, 1.5, 0.45, acc))
            if p.get("pop"):
                out.append(b(3.2, 19.6, -4.2, 0.8, 1.4, 0.4, p["pop"]))
        elif kd == "backpack":
            out.append(b(0, 17.8, 4.8, 9.8, 12.6, 5.4, base))
            out.append(b(0, 19.2, 7.6, 7.4, 4.2, 0.9, shade(hex_rgb(base), 0.88)))
            out.append(b(-3.2, 18.4, -2.4, 1.3, 10.6, 0.65, acc))
            out.append(b(3.2, 18.4, -2.4, 1.3, 10.6, 0.65, acc))
        elif kd == "barrel":
            out.append(b(0, 17.4, 4.9, 11.4, 6.0, 5.6, base))
            out.append(b(-3.2, 17.4, 4.9, 1.0, 6.3, 6.0, acc))
            out.append(b(3.2, 17.4, 4.9, 1.0, 6.3, 6.0, acc))
        elif kd == "shoulder":
            out.append(b(6.8, 12.4, -0.5, 3.6, 7.2, 8.6, base))
            out.append(b(4.6, 18.2, -0.5, 0.9, 10.2, 1.2, acc))
            out.append(b(8.7, 13.4, -2.0, 0.45, 2.2, 2.2, acc))
        elif kd == "waist":
            out.append(b(0, 12.5, 0, 9.4, 1.8, 5.2, "#19191c"))
            for ox in (-3.2, 0.0, 3.2):
                out.append(b(ox, 11.6, -3.4, 2.8, 3.2, 1.9, base))
                out.append(b(ox, 12.8, -4.4, 1.2, 0.9, 0.4, acc))
        elif kd == "harness":
            for sx in (-3.0, 3.0):
                out.append(b(sx, 18.0, -2.4, 1.1, 12.2, 0.5, base))
                out.append(b(sx, 18.0, 2.4, 1.1, 12.2, 0.5, base))
            out.append(b(0, 16.5, 0, 9.0, 1.2, 5.2, base))
            out.append(b(0, 19.5, -2.65, 2.2, 2.2, 0.4, acc))
        else:  # belt / longbelt / hipchain
            out.append(b(0, 12.4, 0, 9.2, 1.9, 5.2, base))
            out.append(b(0, 12.4, -2.8, 2.4, 2.4, 0.55, acc))
            out.append(b(-1.8, 8.0, -2.7, 1.2, 8.2, 0.42, base))
            out.append(b(4.8, 9.6, -1.6, 0.55, 3.6, 4.6, acc))
        return out

    if cat == "jewelry":
        kd = p.get("kind", "neck_heavy")
        if kd in ("neck_heavy", "choker", "neck_long", "neck_pendant"):
            rad = 0.85 if kd == "neck_heavy" else 0.5
            y0 = 23.0 if kd == "choker" else 21.8
            out.append(b(0, y0, 0, 9.0, rad, 5.0, base))
            if kd == "neck_long":
                out.append(b(-2.2, 18.6, -2.4, 0.7, 6.8, 0.7, base))
                out.append(b(2.2, 18.6, -2.4, 0.7, 6.8, 0.7, acc))
                out.append(b(0, 15.6, -2.55, 4.8, 0.8, 0.8, base))
            elif kd == "neck_pendant":
                out.append(b(0, 18.2, -2.65, 2.8, 3.4, 1.1, base))
                out.append(b(0, 20.1, -2.65, 1.6, 1.4, 0.7, acc))
        elif kd == "wrists":
            for side in (-1, 1):
                out.append(b(side * 6.0, 14.0, 0, 4.9, 2.2, 4.9, base))
                out.append(b(side * 8.6, 14.0, 0, 0.65, 1.1, 1.1, acc))
        elif kd == "face_rings":
            out.append(b(0, 26.2, -4.35, 1.2, 1.2, 0.5, base))
            out.append(b(-2.2, 29.8, -4.25, 0.55, 1.1, 0.45, base))
            out.append(b(4.35, 26.6, -1.2, 0.45, 2.8, 0.9, base))
        elif kd == "body_chain":
            for k in range(6):
                out.append(b(-3.6 + k * 1.45, 23.0 - k * 1.9, -2.45, 1.15, 1.15, 0.45, base))
        return out

    if cat == "face_neck":
        kd = p.get("kind", "visor")
        if kd in ("visor", "shades"):
            h = 2.6 if kd == "visor" else 1.4
            w = 10.2 if kd == "visor" else 8.8
            out.append(b(0, 28.4, -4.55, w, h, 1.0, base))
            out.append(b(-4.5, 28.4, -0.8, 0.6, 1.0, 7.6, base))
            out.append(b(4.5, 28.4, -0.8, 0.6, 1.0, 7.6, base))
            out.append(b(-2.2, 28.6, -5.12, 2.6, 0.45, 0.14, acc))
        elif kd in ("mask", "resp"):
            out.append(b(0, 25.9, -4.5, 8.6, 3.4, 1.3, base))
            if kd == "resp":
                out.append(b(-3.1, 25.6, -5.4, 2.4, 2.4, 1.6, acc))
                out.append(b(3.1, 25.6, -5.4, 2.4, 2.4, 1.6, acc))
            else:
                out.append(b(0, 25.8, -5.2, 5.2, 0.48, 0.2, acc))
        elif kd in ("scarf_long", "puff_scarf"):
            out.append(b(0, 23.6, 0, 11.4 if kd == "puff_scarf" else 10.6, 3.4, 7.4, base))
            if kd == "scarf_long":
                out.append(b(-2.6, 15.6, -3.2, 3.0, 13.0, 1.1, base))
                out.append(b(2.2, 17.8, -3.0, 2.8, 9.2, 1.1, acc))
        elif kd == "gloves":
            for side in (-1, 1):
                out.append(b(side * 6.0, 15.4, 0, 4.9, 6.8, 4.9, base))
                out.append(b(side * 6.0, 18.6, 0, 5.1, 1.0, 5.1, acc))
        return out

    if cat == "avant_garde":
        kd = p.get("kind", "lumps")
        tw = float(p.get("w", 13.6))
        if kd == "lumps":
            out.append(b(0, 16.4, 0, 11.6, 16.2, 6.4, base))
            out.append(b(-6.6, 22.8, 0.2, 5.4, 5.8, 6.8, acc))   # exaggerated left bump
            out.append(b(6.2, 14.0, -0.4, 5.6, 6.8, 7.2, acc))   # asymmetric hip bump
            out.append(b(0, 24.4, -0.4, 9.2, 2.8, 6.8, base))
        elif kd == "fan":
            for i in range(-4, 5):
                ang = i * 1.65
                out.append(b(ang, 16.6, (abs(i) % 2) * 0.9 - 0.3, 1.35, 16.0 - abs(i) * 0.6, 5.6 + abs(i) * 0.7, base if i % 2 == 0 else acc))
            out.append(b(0, 25.0, 0, 11.8, 2.4, 6.2, acc))
        elif kd == "cascade":
            out.append(b(-1.8, 17.8, 0, 11.0, 14.2, 6.2, base))
            out.append(b(2.2, 15.4, -0.8, 10.6, 14.0, 5.8, acc))
            out.append(b(0.0, 18.6, -3.5, 4.4, 9.8, 1.6, p.get("pop", base)))
            out.append(b(-6.4, 15.6, 0, 4.6, 12.6, 4.8, base))
            out.append(b(6.6, 13.8, -0.5, 4.6, 12.6, 4.8, acc))
        elif kd == "pylon":
            out.append(b(0, 14.4, 0, 11.0, 20.0, 6.0, base))
            out.append(b(-7.0, 24.4, 0, 5.2, 10.2, 6.6, base))
            out.append(b(7.0, 24.4, 0, 5.2, 10.2, 6.6, base))
            out.append(b(-5.2, 22.8, -3.3, 2.8, 7.6, 0.8, acc))
            out.append(b(5.2, 22.8, -3.3, 2.8, 7.6, 0.8, acc))
        elif kd == "corset":
            out.append(b(0, 18.0, 0, 10.6, 11.6, 5.6, base))
            for ox in (-3.6, -1.2, 1.2, 3.6):
                out.append(b(ox, 17.8, -3.0, 0.72, 12.0, 0.65, acc))
            out.append(b(0, 20.2, 0, 11.4, 1.2, 6.4, acc))
            out.append(b(0, 14.4, 0, 11.2, 1.2, 6.4, acc))
        elif kd == "cocoon":
            out.append(b(0, 18.2, 1.8, 13.6, 13.2, 10.8, base))
            out.append(b(-7.2, 18.8, 0.8, 5.2, 9.0, 6.2, base))
            out.append(b(7.2, 18.8, 0.8, 5.2, 9.0, 6.2, base))
            out.append(b(0, 23.8, -2.8, 8.8, 2.2, 2.4, acc))
        elif kd == "split":
            out.append(b(-3.4, 15.2, 0, 6.8, 19.6, 6.0, base))
            out.append(b(3.8, 12.4, 0, 8.2, 25.0, 7.4, acc))
            out.append(b(-7.2, 18.0, 0, 4.4, 12.0, 4.6, base))
            out.append(b(9.0, 16.6, 0, 5.6, 14.8, 5.8, acc))
        elif kd == "halo":
            out.append(b(0, 12.8, 0, 11.2, 22.8, 6.2, acc))
            out.append(b(0, 24.4, 0, 15.4, 5.2, 11.6, base))
            out.append(b(0, 24.8, 0, 16.6, 2.8, 12.6, shade(hex_rgb(base), 1.08)))
        elif kd == "cage":
            for hy in (3.0, 7.6, 12.2):
                r = 6.8 + (12.2 - hy) * 0.25
                out.append(b(0, hy, -r * 0.55, r * 2, 0.65, 0.65, base))
                out.append(b(0, hy, r * 0.55, r * 2, 0.65, 0.65, base))
                out.append(b(-r, hy, 0, 0.65, 0.65, r * 1.15, base))
                out.append(b(r, hy, 0, 0.65, 0.65, r * 1.15, base))
            for ox in (-5.6, 0.0, 5.6):
                out.append(b(ox, 7.6, -4.4, 0.65, 9.6, 0.65, acc))
                out.append(b(ox, 7.6, 4.4, 0.65, 9.6, 0.65, acc))
        elif kd == "four_sleeve":
            out.append(b(0, 13.8, 0, 12.2, 21.2, 6.4, base))
            for side in (-1, 1):
                out.append(b(side * 7.6, 17.6, 0, 5.0, 13.4, 5.2, base))
                out.append(b(side * 4.4, 13.2, -4.0, 3.8, 13.6, 3.2, acc))  # extra hanging front sleeves!
        return out

    return out


# ─── 3D Painter Projection Engine ─────────────────────────────────────────────
FACE_DEFS = [
    # (corner indices, normal)
    ((0, 1, 2, 3), (0, 0, -1)),   # front (-Z)
    ((5, 4, 7, 6), (0, 0, 1)),    # back (+Z)
    ((4, 0, 3, 7), (-1, 0, 0)),   # left (-X)
    ((1, 5, 6, 2), (1, 0, 0)),    # right (+X)
    ((3, 2, 6, 7), (0, 1, 0)),    # top (+Y)
    ((4, 5, 1, 0), (0, -1, 0)),   # bottom (-Y)
]


def _rot(x, y, z, yaw_rad, pitch_rad):
    cy, sy = math.cos(yaw_rad), math.sin(yaw_rad)
    # rotate around Y
    x1 = x * cy + z * sy
    z1 = -x * sy + z * cy
    cp, sp = math.cos(pitch_rad), math.sin(pitch_rad)
    # tilt camera downward slightly
    y2 = y * cp - z1 * sp
    z2 = y * sp + z1 * cp
    return x1, y2, z2


def render_scene(
    boxes: list,
    width: int,
    height: int,
    yaw_deg: float = 24.0,
    pitch_deg: float = -10.0,
    scale: float = 10.6,
    cx_off: float = 0.0,
    cy_off: float = 0.0,
    bg=(56, 63, 76),
    floor=(72, 81, 96),
    draw_grid: bool = True,
) -> Image.Image:
    im = Image.new("RGBA", (width, height), bg + (255,))
    dr = ImageDraw.Draw(im, "RGBA")

    # Center of mannequin vertically ~ Y=16.0; place floor horizon right under feet (model_y=0)
    origin_x = width * 0.5 + cx_off
    origin_y = height * 0.53 + cy_off
    hy = max(0, min(height, int(origin_y + 16.0 * scale)))
    if hy < height:
        dr.rectangle([0, hy, width, height], fill=floor + (255,))
        dr.line([0, hy, width, hy], fill=(78, 88, 108, 255), width=2)
    if draw_grid:
        for gx in range(0, width, 40):
            dr.line([gx, 0, gx, hy], fill=(52, 58, 72, 120), width=1)
        for gy in range(0, hy, 40):
            dr.line([0, gy, width, gy], fill=(52, 58, 72, 120), width=1)

    yaw_r = math.radians(yaw_deg)
    pitch_r = math.radians(pitch_deg)
    # Light from front-upper-left
    lx, ly, lz = -0.45, 0.72, -0.52
    ll = math.sqrt(lx * lx + ly * ly + lz * lz)
    lx, ly, lz = lx / ll, ly / ll, lz / ll

    faces = []
    for box in boxes:
        bx, by, bz, sx, sy, sz, rgb, alpha, _ol = box
        hx, hy2, hz = sx * 0.5, sy * 0.5, sz * 0.5
        cs = [
            (bx - hx, by - hy2, bz - hz),
            (bx + hx, by - hy2, bz - hz),
            (bx + hx, by + hy2, bz - hz),
            (bx - hx, by + hy2, bz - hz),
            (bx - hx, by - hy2, bz + hz),
            (bx + hx, by - hy2, bz + hz),
            (bx + hx, by + hy2, bz + hz),
            (bx - hx, by + hy2, bz + hz),
        ]
        rcs = [_rot(x, y - 16.0, z, yaw_r, pitch_r) for (x, y, z) in cs]
        for idx4, n in FACE_DEFS:
            rn = _rot(n[0], n[1], n[2], yaw_r, pitch_r)
            # Backface cull: camera looks toward +Z in rotated space
            if rn[2] >= 0.0:
                continue
            pts3 = [rcs[i] for i in idx4]
            z_avg = sum(p[2] for p in pts3) / 4.0
            # Lambert + subtle hemisphere boost so black clothes remain legible!
            dot = max(0.0, n[0] * lx + n[1] * ly + n[2] * lz)
            fac = 0.62 + 0.56 * dot
            if n[1] > 0.5:
                fac += 0.10
            col = shade(rgb, fac)
            # Slight perspective blend
            pts2 = []
            for rx, ry, rz in pts3:
                persp = 1.0 + (-rz) * 0.0085
                pts2.append((origin_x + rx * scale * persp, origin_y - ry * scale * persp))
            edge = mix(col, (205, 214, 228), 0.24) if sum(rgb) < 160 else shade(col, 0.72)
            faces.append((z_avg, pts2, col + (alpha,), edge + (min(alpha, 220),)))

    faces.sort(key=lambda f: f[0], reverse=True)
    for _z, pts2, fill, edge in faces:
        dr.polygon(pts2, fill=fill, outline=edge)
    return im.convert("RGB")


def render_item_card(it: dict, out_path) -> None:
    boxes = mannequin_boxes(dim=True) + build_item_boxes(it)
    # Tighter framing for shoes/headwear/jewelry
    cat = it["category"]
    if cat == "footwear":
        im = render_scene(boxes, 420, 500, yaw_deg=32, pitch_deg=-12, scale=11.0, cy_off=-56)
    elif cat in ("headwear", "face_neck"):
        im = render_scene(boxes, 420, 500, yaw_deg=24, pitch_deg=-7, scale=11.4, cy_off=28)
    elif cat == "jewelry":
        im = render_scene(boxes, 420, 500, yaw_deg=22, pitch_deg=-6, scale=10.6, cy_off=-26)
    else:
        im = render_scene(boxes, 420, 500, yaw_deg=26, pitch_deg=-8, scale=9.0, cy_off=-38)

    dr = ImageDraw.Draw(im)
    # Top badge & bottom clean label bar
    dr.rectangle([0, 0, 420, 5], fill=hex_rgb(it["colors"][0]["hex"]))
    dr.rectangle([0, 0, 420, 34], fill=(18, 22, 29))
    f_b = get_font(14, True)
    f_t = get_font(15, True)
    f_s = get_font(12, False)
    prio_tag = " · [3D]" if it["priority_3d"] else ""
    dr.text((12, 8), f"#{it['num']:03d} · {it['code']}{prio_tag}", font=f_b, fill=(246, 214, 152) if it["priority_3d"] else (238, 232, 218))
    dr.text((310, 9), it["slot"], font=f_s, fill=(168, 178, 194))

    dr.rectangle([0, 420, 420, 500], fill=(18, 22, 29))
    nm = it["name_ru"]
    if len(nm) > 36:
        nm = nm[:35] + "…"
    dr.text((12, 428), nm, font=f_t, fill=(244, 240, 232))
    dr.text((12, 450), f"{it['references'][0]['house']} · {it['fit']}", font=f_s, fill=(176, 186, 200))
    # Swatches row
    sx = 12
    for c in it["colors"][:4]:
        dr.rectangle([sx, 472, sx + 22, 488], fill=hex_rgb(c["hex"]), outline=(120, 128, 140))
        sx += 28
    dr.text((sx + 6, 472), it["style_tags"][0], font=f_s, fill=(140, 188, 182))
    im.save(out_path, format="WEBP", quality=86, method=5)


def render_turnaround(it: dict, out_path) -> None:
    """3-panel Front / Side / Back turnaround (1080x440) for the 24 priority designs."""
    canvas = Image.new("RGB", (1080, 440), (20, 24, 32))
    dr = ImageDraw.Draw(canvas)
    dr.rectangle([0, 0, 1080, 5], fill=(223, 162, 85))
    dr.text((16, 14), f"#{it['num']:03d} {it['code']} · {it['name_ru']}  ({it['references'][0]['house']} · {it['fit']})", font=get_font(20, True), fill=(244, 240, 232))

    boxes = mannequin_boxes(dim=True) + build_item_boxes(it)
    panels = [("СПЕРЕДИ", 0), ("СБОКУ", 90), ("СЗАДИ", 180)]
    for i, (label, yaw) in enumerate(panels):
        cat = it["category"]
        if cat == "footwear":
            sc, cyo = 9.8, -32
        elif cat in ("headwear", "face_neck"):
            sc, cyo = 10.2, 46
        else:
            sc, cyo = 8.6, -8
        pan = render_scene(boxes, 344, 368, yaw_deg=yaw, pitch_deg=-7, scale=sc, cy_off=cyo)
        px = 16 + i * 352
        canvas.paste(pan, (px, 52))
        pd = ImageDraw.Draw(canvas)
        pd.rectangle([px, 52, px + 344, 420], outline=(76, 86, 104), width=2)
        pd.rectangle([px + 6, 58, px + 92, 82], fill=(16, 20, 28))
        pd.text((px + 14, 62), label, font=get_font(13, True), fill=(238, 224, 186))
    canvas.save(out_path, format="WEBP", quality=87, method=5)


def render_outfit_panel(look: dict, by_code: dict, width: int = 380, height: int = 490) -> Image.Image:
    boxes = mannequin_boxes(dim=True)
    # Layer order: feet -> legs -> inner -> outer -> coats/avant -> head/face -> bags -> jewelry
    order = {"feet": 0, "legs": 1, "torso_inner": 2, "torso_outer": 3, "torso_over": 4, "full_look": 4, "head": 5, "face_acc": 6, "back_bag": 7, "jewelry": 8}
    parts = sorted((by_code[k] for k in look["items"]), key=lambda x: order.get(x["slot"], 5))
    for part in parts:
        boxes.extend(build_item_boxes(part))
    im = render_scene(boxes, width, height, yaw_deg=26, pitch_deg=-8, scale=8.8, cy_off=-31)
    dr = ImageDraw.Draw(im)
    dr.rectangle([0, 0, width, 4], fill=(104, 174, 168))
    dr.rectangle([0, 0, width, 34], fill=(16, 20, 27))
    lname = f"{look['id']} · {look['name_ru']}"
    if len(lname) > 30:
        lname = lname[:29] + "…"
    dr.text((12, 8), lname, font=get_font(14, True), fill=(244, 240, 232))
    dr.text((width - 82, 10), look["style"], font=get_font(11, True), fill=(138, 206, 198))
    dr.rectangle([0, height - 66, width, height], fill=(16, 20, 27))
    dr.text((10, height - 58), " · ".join(look["items"]), font=get_font(11, True), fill=(223, 182, 118))
    note = look["note"]
    if len(note) > 64:
        note = note[:63] + "…"
    dr.text((10, height - 36), note, font=get_font(11, False), fill=(182, 192, 206))
    return im
