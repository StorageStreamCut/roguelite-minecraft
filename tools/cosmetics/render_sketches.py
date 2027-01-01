"""Render 240 unique dark-fantasy architectural ink & wash concept sketches (WebP, 420x480).

Every sketch is drawn procedurally from the concept's category, unique shape_key,
deterministic asset_id seed, and actual 5-color palette — zero reused generic icons.
"""
from __future__ import annotations

import hashlib
import json
import math
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
CONCEPTS = ROOT / "docs/cosmetics/concepts.json"
OUT_DIR = ROOT / "docs/handoff/cosmetics/sketches"

W, H = 420, 480
RAR_COL = {
    "common": (111, 118, 128),
    "rare": (75, 139, 140),
    "epic": (138, 92, 168),
    "mythic": (200, 146, 76),
}
RAR_RU = {"common": "РЕМЕСЛ.", "rare": "ОРДЕН.", "epic": "РЕЛИКТ.", "mythic": "ПЕЧАТЬ"}


def _rgb(h: str, a: int = 255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def _font(size: int, bold=False):
    cands = [r"C:\Windows\Fonts\segoeuib.ttf", r"C:\Windows\Fonts\arialbd.ttf"] if bold else [
        r"C:\Windows\Fonts\segoeui.ttf", r"C:\Windows\Fonts\arial.ttf"]
    for c in cands:
        if Path(c).exists():
            return ImageFont.truetype(c, size)
    return ImageFont.load_default()


F_NUM = _font(14, True)
F_TITLE = _font(16, True)
F_SUB = _font(12, False)
F_TAG = _font(10, True)


def _make_paper(seed: int) -> Image.Image:
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    vign = np.sqrt(((xx - W * 0.5) / (W * 0.6)) ** 2 + ((yy - H * 0.44) / (H * 0.56)) ** 2)
    base = np.zeros((H, W, 3), dtype=np.float32)
    base[..., 0] = 30.0 - 9.0 * vign
    base[..., 1] = 33.0 - 9.0 * vign
    base[..., 2] = 42.0 - 11.0 * vign
    noise = rng.normal(0.0, 2.8, (H, W, 1)).astype(np.float32)
    img = np.clip(base + noise, 10, 255).astype(np.uint8)
    return Image.fromarray(img, "RGB").convert("RGBA")


def _draw_grid(dr: ImageDraw.ImageDraw, cx: int, cy: int):
    grid_c = (68, 76, 94, 48)
    for x in range(28, W - 28, 32):
        dr.line([(x, 42), (x, 386)], fill=grid_c, width=1)
    for y in range(52, 388, 32):
        dr.line([(24, y), (W - 24, y)], fill=grid_c, width=1)
    # Center registration cross
    dr.line([(cx - 120, cy), (cx + 120, cy)], fill=(120, 128, 146, 55), width=1)
    dr.line([(cx, 56), (cx, 372)], fill=(120, 128, 146, 55), width=1)


def _draw_mannequin(dr: ImageDraw.ImageDraw, cx: int, cy: int, focus: str = "body"):
    ghost = (96, 104, 122, 65)
    gline = (145, 152, 170, 95)
    if focus == "head":
        dr.rounded_rectangle([cx - 56, cy - 68, cx + 56, cy + 54], radius=14, fill=ghost, outline=gline, width=2)
        dr.polygon([(cx - 88, cy + 92), (cx - 52, cy + 56), (cx + 52, cy + 56), (cx + 88, cy + 92)], fill=ghost, outline=gline)
    elif focus == "shoulder":
        dr.polygon([(cx - 72, cy + 12), (cx - 56, cy - 30), (cx + 56, cy - 30), (cx + 76, cy + 12),
                    (cx + 66, cy + 120), (cx - 66, cy + 120)], fill=ghost, outline=gline, width=2)
        dr.rounded_rectangle([cx - 32, cy - 94, cx + 32, cy - 30], radius=10, fill=ghost, outline=gline, width=2)
    elif focus == "weapon":
        # Stylized blade/staff guide silhouette
        dr.polygon([(cx - 6, cy + 122), (cx + 6, cy + 122), (cx + 8, cy + 44), (cx + 30, cy + 40),
                    (cx + 30, cy + 30), (cx + 12, cy + 28), (cx + 9, cy - 110), (cx, cy - 134),
                    (cx - 9, cy - 110), (cx - 12, cy + 28), (cx - 30, cy + 30), (cx - 30, cy + 40),
                    (cx - 8, cy + 44)], fill=(76, 84, 100, 120), outline=gline, width=2)
    elif focus == "floor":
        dr.ellipse([cx - 115, cy + 48, cx + 115, cy + 110], outline=(110, 120, 140, 80), width=1)
        dr.rounded_rectangle([cx - 26, cy - 82, cx + 26, cy - 32], radius=8, fill=ghost, outline=gline)
        dr.rectangle([cx - 32, cy - 30, cx + 32, cy + 34], fill=ghost, outline=gline)
        dr.rectangle([cx - 26, cy + 36, cx - 4, cy + 82], fill=ghost, outline=gline)
        dr.rectangle([cx + 4, cy + 36, cx + 26, cy + 82], fill=ghost, outline=gline)
    else:
        dr.rounded_rectangle([cx - 26, cy - 104, cx + 26, cy - 54], radius=7, fill=ghost, outline=gline, width=2)
        dr.rectangle([cx - 34, cy - 50, cx + 34, cy + 24], fill=ghost, outline=gline, width=2)
        dr.rectangle([cx - 56, cy - 48, cx - 36, cy + 22], fill=ghost, outline=gline)
        dr.rectangle([cx + 36, cy - 48, cx + 56, cy + 22], fill=ghost, outline=gline)
        dr.rectangle([cx - 30, cy + 28, cx - 4, cy + 104], fill=ghost, outline=gline)
        dr.rectangle([cx + 4, cy + 28, cx + 30, cy + 104], fill=ghost, outline=gline)


def _hatch(dr, box, col):
    x0, y0, x1, y1 = box
    for d in range(-int(y1 - y0), int(x1 - x0), 11):
        dr.line([(max(x0, x0 + d), max(y0, y0 - d)), (min(x1, x0 + d + (y1 - y0)), min(y1, y1))], fill=col, width=1)


def _draw_cloak(dr, cx, cy, p, shape, rng):
    c0, c1, c2, c3, c4 = [_rgb(h, 235) for h in p]
    ink = (18, 20, 26, 255)
    hi = _rgb(p[3], 210)
    asym = rng.choice([-1, 1]) * rng.randint(6, 22)
    if shape in ("narrow_banner", "stole_seals", "quad_ribbon"):
        cols = 4 if shape == "quad_ribbon" else (1 if shape == "narrow_banner" else 2)
        dr.line([(cx - 60, cy - 56), (cx + 60, cy - 56)], fill=c3, width=8)
        for i in range(cols):
            ox = int((i - (cols - 1) * 0.5) * (28 if cols == 4 else 40))
            w = 18 if cols == 4 else (58 if cols == 1 else 36)
            bot = cy + 92 + rng.randint(-18, 28)
            pts = [(cx + ox - w // 2, cy - 52), (cx + ox + w // 2, cy - 52),
                   (cx + ox + w // 2 + rng.randint(-6, 8), bot), (cx + ox, bot - rng.randint(12, 26)),
                   (cx + ox - w // 2 - rng.randint(-6, 8), bot + rng.randint(-6, 10))]
            dr.polygon(pts, fill=c0 if i % 2 == 0 else c2, outline=ink, width=2)
            sy = cy + rng.randint(-6, 38)
            dr.ellipse([cx + ox - 7, sy, cx + ox + 7, sy + 14], fill=c2, outline=ink)
    elif shape in ("long_scarf",):
        dr.rounded_rectangle([cx - 48, cy - 66, cx + 48, cy - 30], radius=12, fill=c0, outline=ink, width=2)
        for sgn, ln in [(-1, 130), (1, 95)]:
            pts = [(cx + sgn * 16, cy - 38), (cx + sgn * 42, cy - 38),
                   (cx + sgn * 64 + asym, cy + ln), (cx + sgn * 32 + asym, cy + ln - 18)]
            dr.polygon(pts, fill=c1 if sgn < 0 else c0, outline=ink, width=2)
    elif shape in ("feather_tier",):
        for tier in range(4):
            y0 = cy - 58 + tier * 24
            cnt = 6 + tier
            for k in range(cnt):
                fx = cx + int((k - (cnt - 1) * 0.5) * 18) + (asym // 4 if k > cnt // 2 else 0)
                dr.polygon([(fx - 10, y0), (fx + 10, y0), (fx + 4, y0 + 38), (fx - 5, y0 + 34)],
                           fill=c0 if (k + tier) % 2 == 0 else c1, outline=ink, width=2)
    else:
        top_w = 56 + rng.randint(-4, 14)
        bot_w = 78 + rng.randint(-8, 22)
        pts = [(cx - top_w, cy - 54), (cx - 18, cy - 72), (cx + 18, cy - 72), (cx + top_w, cy - 54),
               (cx + bot_w + asym // 2, cy + 92), (cx + bot_w // 2, cy + 72),
               (cx + asym, cy + 114), (cx - 8, cy + 84),
               (cx - bot_w // 2, cy + 108), (cx - bot_w, cy + 82)]
        dr.polygon(pts, fill=c0, outline=ink, width=3)
        # Lining / accent layer
        inner = [(cx - top_w + 18, cy - 46), (cx + top_w - 18, cy - 46),
                 (cx + bot_w - 30, cy + 68), (cx + asym, cy + 92), (cx - bot_w + 26, cy + 64)]
        dr.polygon(inner, fill=c2, outline=ink, width=1)
        if shape in ("fur_icicle",):
            for k in range(-3, 4):
                dr.ellipse([cx + k * 20 - 16, cy - 70, cx + k * 20 + 16, cy - 38], fill=c1, outline=ink, width=2)
                dr.polygon([(cx + k * 19 - 5, cy + 74), (cx + k * 19 + 5, cy + 74), (cx + k * 19, cy + 108 + (k % 2) * 14)],
                           fill=c3, outline=ink)
        elif shape in ("cinder_shred",):
            for k in range(5):
                sx = cx + (k - 2) * 26
                sy = cy + 96 + (k % 2) * 18
                dr.polygon([(sx - 7, sy), (sx + 7, sy + 2), (sx + 3, sy + 26), (sx - 5, sy + 22)], fill=c3, outline=ink)
        elif shape in ("crescent_back", "radial_cope"):
            dr.arc([cx - 38, cy - 26, cx + 38, cy + 50], 25, 310, fill=c3, width=6)
        elif shape in ("chain_grid",):
            for yy in range(cy - 36, cy + 82, 22):
                dr.line([(cx - 56, yy), (cx + 56, yy + 10)], fill=c3, width=2)
                dr.line([(cx + 56, yy), (cx - 56, yy + 10)], fill=c1, width=2)
        elif shape in ("ridge_scale",):
            for yy in range(cy - 44, cy + 70, 22):
                dr.polygon([(cx - 10, yy), (cx + 10, yy), (cx, yy + 20)], fill=c3, outline=ink)
        # Shoulder clasp
        dr.ellipse([cx - 38, cy - 58, cx - 18, cy - 38], fill=hi, outline=ink, width=2)


def _draw_wings(dr, cx, cy, p, shape, rng):
    c0, c1, c2, c3, c4 = [_rgb(h, 238) for h in p]
    ink = (18, 20, 26, 255)
    # Central yoke
    dr.polygon([(cx - 18, cy - 54), (cx + 18, cy - 54), (cx + 12, cy - 12), (cx - 12, cy - 12)], fill=c3, outline=ink, width=2)
    for sgn in (-1, 1):
        drop = 18 if shape == "broken_feather" and sgn == 1 else 0
        if shape in ("moth_double", "leaf_pair"):
            pts = [(cx + sgn * 14, cy - 42), (cx + sgn * 136, cy - 92), (cx + sgn * 150, cy - 28),
                   (cx + sgn * 102, cy + 4), (cx + sgn * 18, cy - 12)]
            dr.polygon(pts, fill=c0, outline=ink, width=3)
            hind = [(cx + sgn * 16, cy - 18), (cx + sgn * 110, cy + 16), (cx + sgn * 92, cy + 84),
                    (cx + sgn * 108, cy + 120), (cx + sgn * 72, cy + 92), (cx + sgn * 22, cy + 28)]
            dr.polygon(hind, fill=c1, outline=ink, width=2)
            dr.line([(cx + sgn * 14, cy - 42), (cx + sgn * 136, cy - 92)], fill=c3, width=5)
            dr.ellipse([cx + sgn * 78 - 16, cy - 54, cx + sgn * 78 + 16, cy - 22], fill=c4, outline=c2, width=3)
        elif shape in ("stained_glass", "shard_fan"):
            for k in range(5):
                ang = math.radians(-68 + k * 24)
                ln = 128 - k * 14
                ex = cx + sgn * int(math.cos(ang) * ln)
                ey = cy - 30 + int(math.sin(ang) * ln)
                ex2 = cx + sgn * int(math.cos(ang + 0.28) * (ln - 16))
                ey2 = cy - 30 + int(math.sin(ang + 0.28) * (ln - 16))
                col = [c1, c2, c3, c4, c1][k]
                dr.polygon([(cx + sgn * 14, cy - 32), (ex, ey), (ex2, ey2)], fill=col, outline=ink, width=3)
        elif shape in ("iron_ribs", "brazier_wing", "bone_multi"):
            for k in range(4):
                ex = cx + sgn * (140 - k * 18)
                ey = cy - 92 + k * 42
                dr.line([(cx + sgn * 14, cy - 34), (cx + sgn * 66, cy - 68 + k * 28), (ex, ey)], fill=c0 if k % 2 == 0 else c3, width=6)
                dr.polygon([(ex - 4, ey), (ex + 4, ey), (ex + sgn * 8, ey + 48)], fill=c2, outline=ink)
        elif shape in ("gear_wheel", "solar_disc"):
            if sgn == 1:
                dr.ellipse([cx - 88, cy - 118, cx + 88, cy + 58], outline=c0, width=18)
                dr.ellipse([cx - 56, cy - 86, cx + 56, cy + 26], outline=c3, width=8)
                for k in range(12):
                    a = math.radians(k * 30)
                    dr.line([(cx + int(math.cos(a) * 56), cy - 30 + int(math.sin(a) * 56)),
                             (cx + int(math.cos(a) * 102), cy - 30 + int(math.sin(a) * 102))], fill=c2, width=8)
        elif shape in ("split_obelisk", "iron_cross", "anchor_diag", "coffin_plank", "spine_spikes"):
            if sgn == 1:
                if shape == "coffin_plank":
                    dr.polygon([(cx - 40, cy - 96), (cx + 40, cy - 96), (cx + 58, cy - 22), (cx + 34, cy + 92),
                                (cx - 34, cy + 92), (cx - 58, cy - 22)], fill=c0, outline=ink, width=3)
                    dr.line([(cx - 42, cy - 36), (cx + 42, cy - 36)], fill=c1, width=7)
                elif shape == "iron_cross":
                    dr.rectangle([cx - 10, cy - 122, cx + 10, cy + 92], fill=c0, outline=ink, width=2)
                    dr.rectangle([cx - 64, cy - 72, cx + 64, cy - 52], fill=c0, outline=ink, width=2)
                elif shape == "anchor_diag":
                    dr.line([(cx - 52, cy - 82), (cx + 52, cy + 72)], fill=c0, width=14)
                    dr.arc([cx - 72, cy - 6, cx + 72, cy + 92], 10, 170, fill=c1, width=14)
                else:
                    for k in range(6):
                        yy = cy - 90 + k * 28
                        dr.polygon([(cx - 14, yy), (cx + 14, yy), (cx, yy - 24)], fill=c0 if k % 2 == 0 else c2, outline=ink, width=2)
        else:
            # Swept feathered / crescent / antler / pipe variants
            if shape == "pipe_organ" and sgn == 1:
                for k, h in enumerate([96, 128, 76]):
                    px = cx - 42 + k * 34
                    dr.rectangle([px - 11, cy - h, px + 11, cy + 44], fill=c0 if k != 1 else c1, outline=ink, width=2)
            elif shape != "pipe_organ":
                for k in range(5):
                    fx = cx + sgn * (142 - k * 14 - drop)
                    fy = cy - 90 + k * 34 + drop
                    pts = [(cx + sgn * 14, cy - 36 + k * 8), (fx, fy),
                           (fx - sgn * 22, fy + 26), (cx + sgn * 18, cy - 12 + k * 8)]
                    dr.polygon(pts, fill=c0 if k % 2 == 0 else c1, outline=ink, width=2)
                dr.line([(cx + sgn * 14, cy - 38), (cx + sgn * (142 - drop), cy - 90 + drop)], fill=c3, width=4)


def _draw_mask(dr, cx, cy, p, shape, rng):
    c0, c1, c2, c3, c4 = [_rgb(h, 242) for h in p]
    ink = (18, 20, 26, 255)
    if shape == "beak_mask":
        dr.polygon([(cx - 56, cy - 42), (cx + 56, cy - 42), (cx + 46, cy + 42), (cx, cy + 124), (cx - 46, cy + 42)],
                   fill=c0, outline=ink, width=3)
        dr.polygon([(cx - 18, cy - 2), (cx + 18, cy - 2), (cx + 6, cy + 120), (cx - 6, cy + 120)],
                   fill=c1, outline=ink, width=2)
        for sgn in (-1, 1):
            dr.ellipse([cx + sgn * 30 - 16, cy - 28, cx + sgn * 30 + 16, cy + 4], fill=c2, outline=c1, width=4)
    elif shape in ("half_mask", "split_face", "weeping_oval", "cracked_clay", "bark_oval", "idol_slab"):
        if shape == "idol_slab":
            dr.rectangle([cx - 50, cy - 66, cx + 50, cy + 56], fill=c0, outline=ink, width=3)
            for yy in (-28, -4, 22):
                dr.rectangle([cx - 30, cy + yy, cx + 30, cy + yy + 8], fill=c1, outline=ink)
        else:
            bot = cy + (12 if shape == "half_mask" else 56)
            dr.rounded_rectangle([cx - 54, cy - 58, cx + 54, bot], radius=22, fill=c0, outline=ink, width=3)
            if shape == "split_face":
                dr.rectangle([cx, cy - 58, cx + 54, bot], fill=c1, outline=ink, width=2)
                dr.line([(cx, cy - 56), (cx, bot - 2)], fill=c2, width=4)
            # Eye slits
            for sgn in (-1, 1):
                dr.polygon([(cx + sgn * 10, cy - 18), (cx + sgn * 38, cy - 26), (cx + sgn * 34, cy - 8), (cx + sgn * 12, cy - 10)],
                           fill=ink)
            # Crack line
            dr.line([(cx - 18, cy - 52), (cx - 12, cy - 26), (cx - 22, cy - 8), (cx - 14, bot - 6)], fill=c3, width=3)
            if shape == "weeping_oval":
                for sgn in (-1, 1):
                    dr.line([(cx + sgn * 22, cy - 8), (cx + sgn * 22, cy + 44)], fill=c1, width=5)
    elif shape in ("muzzle_cage", "ice_lattice", "jaw_bone", "lower_wrap"):
        dr.polygon([(cx - 54, cy - 4), (cx + 54, cy - 4), (cx + 42, cy + 54), (cx - 42, cy + 54)], fill=c0, outline=ink, width=3)
        for x in range(cx - 36, cx + 40, 18):
            dr.line([(x, cy - 4), (x, cy + 54)], fill=c2 if shape == "ice_lattice" else ink, width=3)
        dr.line([(cx - 48, cy + 24), (cx + 48, cy + 24)], fill=c3, width=3)
    elif shape == "monocle":
        dr.line([(cx - 56, cy - 18), (cx + 56, cy - 18)], fill=c0, width=5)
        dr.ellipse([cx - 46, cy - 42, cx - 2, cy + 2], fill=c1, outline=c0, width=6)
        dr.ellipse([cx - 36, cy - 32, cx - 12, cy - 8], fill=c3, outline=ink)
    elif shape == "diver_porthole":
        dr.ellipse([cx - 56, cy - 58, cx + 56, cy + 54], fill=c1, outline=ink, width=3)
        dr.ellipse([cx - 40, cy - 42, cx + 40, cy + 38], fill=c4, outline=c0, width=5)
        dr.line([(cx - 40, cy - 2), (cx + 40, cy - 2)], fill=c0, width=8)
        dr.line([(cx, cy - 42), (cx, cy + 38)], fill=c0, width=8)
    else:
        dr.polygon([(cx - 56, cy - 38), (cx + 56, cy - 38), (cx + 48, cy + 30), (cx, cy + 58), (cx - 48, cy + 30)],
                   fill=c0, outline=ink, width=3)
        dr.rectangle([cx - 44, cy - 20, cx + 44, cy - 10], fill=ink)
        if shape == "moth_mask":
            for sgn in (-1, 1):
                dr.line([(cx + sgn * 18, cy - 38), (cx + sgn * 72, cy - 92)], fill=c2, width=4)
        elif shape == "sealed_plate":
            dr.ellipse([cx + 12, cy + 6, cx + 42, cy + 36], fill=c2, outline=ink, width=2)
        elif shape == "scale_visor":
            for sgn in (-1, 1):
                dr.polygon([(cx + sgn * 48, cy - 18), (cx + sgn * 84, cy - 46), (cx + sgn * 56, cy + 12)], fill=c1, outline=ink, width=2)


def _draw_crown(dr, cx, cy, p, shape, rng):
    c0, c1, c2, c3, c4 = [_rgb(h, 240) for h in p]
    ink = (18, 20, 26, 255)
    if shape in ("broken_halo", "mini_orrery_halo", "wax_halo", "bell_arc", "mirror_arc"):
        cy_h = cy - 78
        if shape == "broken_halo":
            dr.arc([cx - 78, cy_h - 78, cx + 78, cy_h + 78], 35, 345, fill=c0, width=14)
            dr.arc([cx - 52, cy_h - 52, cx + 52, cy_h + 52], 60, 320, fill=c2, width=6)
            for k in range(12):
                if k in (1, 2): continue
                a = math.radians(k * 30)
                r2 = 108 if k % 3 == 0 else 94
                dr.line([(cx + math.cos(a) * 74, cy_h + math.sin(a) * 74),
                         (cx + math.cos(a) * r2, cy_h + math.sin(a) * r2)], fill=c2 if k % 3 == 0 else c1, width=6)
            dr.polygon([(cx - 10, cy_h - 14), (cx + 12, cy_h - 8), (cx + 6, cy_h + 18), (cx - 12, cy_h + 10)], fill=c3, outline=c4, width=2)
        elif shape == "mirror_arc":
            for k in range(8):
                a = math.radians(200 + k * 20)
                px = cx + int(math.cos(a) * 86); py = cy_h + int(math.sin(a) * 68)
                dr.polygon([(px, py - 24), (px + 10, py + 12), (px - 10, py + 16)], fill=c0, outline=c2, width=2)
        else:
            dr.ellipse([cx - 70, cy_h - 62, cx + 70, cy_h + 62], outline=c0, width=10)
            for px, py in [(cx - 64, cy_h), (cx, cy_h - 62), (cx + 64, cy_h)]:
                dr.ellipse([px - 10, py - 10, px + 10, py + 10], fill=c1, outline=ink, width=2)
    elif shape in ("antler_circlet", "horn_sun"):
        dr.rectangle([cx - 56, cy - 58, cx + 56, cy - 42], fill=c2, outline=ink, width=2)
        for sgn in (-1, 1):
            dr.line([(cx + sgn * 44, cy - 50), (cx + sgn * 96, cy - 110), (cx + sgn * 116, cy - 156)], fill=c0, width=9)
            dr.line([(cx + sgn * 78, cy - 88), (cx + sgn * 62, cy - 134)], fill=c0, width=6)
        if shape == "horn_sun":
            dr.ellipse([cx - 26, cy - 142, cx + 26, cy - 90], fill=c3, outline=ink, width=2)
    elif shape == "thorn_candles":
        dr.rectangle([cx - 60, cy - 56, cx + 60, cy - 38], fill=c0, outline=ink, width=2)
        for px, h in [(cx - 42, 48), (cx, 78), (cx + 42, 58)]:
            dr.rectangle([px - 7, cy - 56 - h, px + 7, cy - 56], fill=c2, outline=ink, width=2)
            dr.polygon([(px, cy - 56 - h - 22), (px + 7, cy - 56 - h - 4), (px - 7, cy - 56 - h - 4)], fill=c1, outline=ink)
    else:
        # Spired / ziggurat / tiara / moon / laurel
        dr.rectangle([cx - 58, cy - 56, cx + 58, cy - 38], fill=c0, outline=ink, width=2)
        n = 5 if shape not in ("three_moons",) else 3
        for k in range(n):
            px = cx + int((k - (n - 1) * 0.5) * (24 if n == 5 else 46))
            ph = 76 if k == n // 2 else (48 + (k % 2) * 18)
            if shape == "three_moons":
                dr.ellipse([px - 16, cy - 118, px + 16, cy - 86], fill=c2, outline=ink, width=2)
            elif shape == "ziggurat":
                dr.rectangle([px - 12, cy - 56 - ph, px + 12, cy - 56], fill=c0, outline=c1, width=2)
            else:
                dr.polygon([(px - 10, cy - 56), (px + 10, cy - 56), (px, cy - 56 - ph)], fill=c1 if k % 2 else c0, outline=ink, width=2)


def _draw_pauldron(dr, cx, cy, p, shape, rng):
    c0, c1, c2, c3, c4 = [_rgb(h, 240) for h in p]
    ink = (18, 20, 26, 255)
    # 3 tiered shoulder plates on hero left
    for i in range(3):
        yy = cy - 42 + i * 26
        ox = cx + 48 + i * 8
        dr.rounded_rectangle([ox - 40, yy, ox + 38, yy + 28], radius=6, fill=c0 if i % 2 == 0 else c1, outline=ink, width=3)
        dr.ellipse([ox + 22, yy + 10, ox + 30, yy + 18], fill=c2, outline=ink)
    if shape == "bell_pauldron":
        dr.arc([cx + 16, cy - 116, cx + 88, cy - 28], 180, 360, fill=c0, width=8)
        dr.polygon([(cx + 38, cy - 82), (cx + 66, cy - 82), (cx + 76, cy - 44), (cx + 28, cy - 44)], fill=c2, outline=ink, width=2)
        dr.ellipse([cx + 46, cy - 46, cx + 58, cy - 34], fill=c0, outline=ink)
    elif shape in ("dragon_pauldron", "ice_tusk", "nail_rail", "flanged_fin"):
        for k in range(3):
            px = cx + 32 + k * 20
            dr.polygon([(px - 8, cy - 40), (px + 8, cy - 40), (px + 18, cy - 110 + k * 14)],
                       fill=c2 if k == 1 else c1, outline=ink, width=2)
        if shape == "dragon_pauldron":
            dr.rectangle([cx + 26, cy - 28, cx + 70, cy - 16], fill=c3, outline=ink)
    elif shape in ("brazier_shoulder", "mini_hook"):
        dr.polygon([(cx + 24, cy - 86), (cx + 80, cy - 86), (cx + 70, cy - 48), (cx + 34, cy - 48)], fill=c0, outline=ink, width=2)
        dr.polygon([(cx + 52, cy - 116), (cx + 68, cy - 86), (cx + 36, cy - 86)], fill=c3, outline=ink)
    elif shape == "tome_guard":
        dr.rectangle([cx + 22, cy - 82, cx + 82, cy - 14], fill=c1, outline=ink, width=3)
        dr.rectangle([cx + 32, cy - 72, cx + 72, cy - 24], fill=c2, outline=ink)
    else:
        dr.polygon([(cx + 12, cy - 44), (cx + 48, cy - 102), (cx + 74, cy - 44)], fill=c2, outline=ink, width=2)


def _draw_relic(dr, cx, cy, p, shape, rng):
    c0, c1, c2, c3, c4 = [_rgb(h, 240) for h in p]
    ink = (18, 20, 26, 255)
    # Waist belt or back harness frame
    dr.rectangle([cx - 80, cy - 24, cx + 80, cy - 4], fill=c2 if shape == "lantern_crane" else c0, outline=ink, width=2)
    if shape == "lantern_crane":
        dr.rectangle([cx - 12, cy - 116, cx + 8, cy + 40], fill=c1, outline=ink, width=2)
        dr.line([(cx, cy - 112), (cx + 68, cy - 92), (cx + 68, cy - 58)], fill=c1, width=9)
        dr.polygon([(cx + 40, cy - 56), (cx + 96, cy - 56), (cx + 84, cy - 32), (cx + 52, cy - 32)], fill=c0, outline=ink, width=2)
        dr.rectangle([cx + 48, cy - 32, cx + 88, cy + 28], fill=c4, outline=ink, width=3)
        dr.polygon([(cx + 42, cy + 28), (cx + 94, cy + 28), (cx + 68, cy + 52)], fill=c0, outline=ink, width=2)
    elif shape in ("belt_censer", "pearl_cage", "caged_gem", "prism_cage", "ash_urn"):
        dr.line([(cx + 36, cy - 4), (cx + 36, cy + 36)], fill=c1, width=4)
        dr.ellipse([cx + 4, cy + 32, cx + 68, cy + 96], fill=c0, outline=ink, width=3)
        dr.ellipse([cx + 22, cy + 50, cx + 50, cy + 78], fill=c4 if shape != "ash_urn" else c2, outline=ink)
    elif shape in ("vial_rack",):
        for k, h in enumerate([58, 72, 48]):
            vx = cx - 44 + k * 34
            dr.rounded_rectangle([vx - 11, cy + 2, vx + 11, cy + h], radius=5, fill=c1, outline=ink, width=2)
            dr.rectangle([vx - 6, cy - 8, vx + 6, cy + 4], fill=c3, outline=ink)
    elif shape in ("hourglass",):
        dr.polygon([(cx - 28, cy + 2), (cx + 28, cy + 2), (cx, cy + 54)], fill=c0, outline=c1, width=3)
        dr.polygon([(cx, cy + 54), (cx + 28, cy + 106), (cx - 28, cy + 106)], fill=c0, outline=c1, width=3)
        dr.line([(cx, cy + 42), (cx, cy + 92)], fill=c2, width=4)
    elif shape in ("key_ring", "rosary_loop", "seal_cluster", "padlock_keys"):
        dr.ellipse([cx - 24, cy + 6, cx + 24, cy + 54], outline=c0, width=7)
        for k in range(3):
            kx = cx - 22 + k * 22
            dr.rectangle([kx - 4, cy + 50, kx + 4, cy + 108 - k * 8], fill=c1, outline=ink, width=2)
            dr.rectangle([kx + 4, cy + 92 - k * 8, kx + 14, cy + 100 - k * 8], fill=c1, outline=ink)
    else:
        dr.rounded_rectangle([cx - 38, cy + 8, cx + 38, cy + 72], radius=10, fill=c1, outline=ink, width=3)
        dr.ellipse([cx - 18, cy + 24, cx + 18, cy + 56], fill=c3, outline=ink, width=2)


def _draw_orbital(dr, cx, cy, p, shape, rng):
    c0, c1, c2, c3, c4 = [_rgb(h, 238) for h in p]
    ink = (18, 20, 26, 255)
    if shape in ("orrery_dual", "broken_ring", "planet_orb", "pendulum_arc"):
        dr.arc([cx - 118, cy - 58, cx + 118, cy + 58], 10, 330, fill=c0, width=10)
        dr.arc([cx - 96, cy - 82, cx + 96, cy + 82], 30, 300, fill=c1, width=7)
        for ang in (35, 135, 225, 315):
            a = math.radians(ang)
            rx, ry = cx + int(math.cos(a) * 116), cy + int(math.sin(a) * 58)
            dr.rectangle([rx - 10, ry - 20, rx + 10, ry + 20], fill=c2, outline=ink, width=2)
            dr.line([(rx, ry - 11), (rx, ry + 11)], fill=c3, width=3)
    elif shape == "orbit_tome":
        dr.polygon([(cx + 38, cy - 58), (cx + 106, cy - 42), (cx + 96, cy + 18), (cx + 30, cy + 2)], fill=c0, outline=ink, width=3)
        dr.polygon([(cx + 46, cy - 50), (cx + 98, cy - 38), (cx + 90, cy + 8), (cx + 38, cy - 2)], fill=c1, outline=ink)
        dr.line([(cx + 58, cy - 92), (cx + 78, cy - 26)], fill=c3, width=6)
    elif shape in ("orbit_blades", "orbit_fangs"):
        for k in range(3):
            ox = cx + (k - 1) * 76
            oy = cy - 42 + abs(k - 1) * 28
            dr.polygon([(ox - 8, oy + 26), (ox + 8, oy + 26), (ox, oy - 56)], fill=c0, outline=ink, width=2)
            dr.rectangle([ox - 16, oy + 22, ox + 16, oy + 30], fill=c1, outline=ink)
    elif shape in ("scales_bar",):
        dr.line([(cx - 102, cy - 72), (cx + 102, cy - 54)], fill=c0, width=8)
        for sx, dy in [(cx - 92, 22), (cx + 92, 52)]:
            dr.line([(sx, cy - 64), (sx - 24, cy + dy)], fill=c1, width=2)
            dr.line([(sx, cy - 64), (sx + 24, cy + dy)], fill=c1, width=2)
            dr.arc([sx - 26, cy + dy - 12, sx + 26, cy + dy + 16], 0, 180, fill=c2, width=8)
    else:
        for k in range(4):
            a = math.radians(k * 90 + 25)
            ox, oy = cx + int(math.cos(a) * 96), cy + int(math.sin(a) * 52)
            dr.polygon([(ox, oy - 22), (ox + 16, oy), (ox, oy + 22), (ox - 16, oy)], fill=c0 if k % 2 == 0 else c2, outline=ink, width=2)


def _draw_aura(dr, cx, cy, p, shape, rng):
    c0, c1, c2, c3, c4 = [_rgb(h, 232) for h in p]
    ink = (18, 20, 26, 255)
    if shape == "ice_spires":
        for k in range(8):
            a = math.radians(k * 45)
            px = cx + int(math.cos(a) * 96)
            py = cy + 78 + int(math.sin(a) * 26)
            h = 46 + (k % 3) * 26
            dr.polygon([(px - 10, py), (px + 10, py), (px, py - h)], fill=c0 if k % 2 == 0 else c2, outline=ink, width=2)
    elif shape == "brazier_ring":
        dr.ellipse([cx - 108, cy - 16, cx + 108, cy + 44], outline=c0, width=4)
        for k in range(3):
            a = math.radians(k * 120 + 20)
            px = cx + int(math.cos(a) * 102); py = cy + 14 + int(math.sin(a) * 30)
            dr.rectangle([px - 12, py - 8, px + 12, py + 12], fill=c0, outline=ink, width=2)
            dr.polygon([(px, py - 38), (px + 10, py - 8), (px - 10, py - 8)], fill=c2, outline=ink)
    else:
        for r_x, r_y, col, w in [(112, 34, c0, 7), (86, 24, c1, 4), (60, 16, c2, 3)]:
            dr.ellipse([cx - r_x, cy + 68 - r_y, cx + r_x, cy + 68 + r_y], outline=col, width=w)
        for k in range(8):
            a = math.radians(k * 45 + rng.randint(0, 12))
            px = cx + int(math.cos(a) * rng.randint(72, 114))
            py = cy + rng.randint(-64, 62)
            dr.polygon([(px, py - 10), (px + 6, py), (px, py + 10), (px - 6, py)], fill=c3 if k % 2 else c2, outline=ink)


def _draw_trail(dr, cx, cy, p, shape, rng):
    c0, c1, c2, c3, c4 = [_rgb(h, 238) for h in p]
    ink = (18, 20, 26, 255)
    for k in range(5):
        px = cx + (-1 if k % 2 == 0 else 1) * 28 + (k - 2) * 24
        py = cy + 88 - k * 16
        sz = 20 - k * 2
        if shape in ("claw_marks",):
            for s in (-1, 0, 1):
                dr.line([(px + s * 8 - 10, py + 10), (px + s * 8 + 14, py - 18)], fill=c2 if s == 0 else c0, width=4)
        elif shape in ("salt_steps", "moss_tuft", "thorn_x"):
            for s in (-1, 0, 1):
                dr.polygon([(px + s * 10 - 6, py + 6), (px + s * 10 + 6, py + 6), (px + s * 10, py - sz - 10)],
                           fill=c1 if s == 0 else c0, outline=ink, width=2)
        elif shape in ("ember_steps", "mosaic_tile", "sand_glyph"):
            dr.polygon([(px - sz, py), (px, py - sz // 2), (px + sz, py), (px, py + sz // 2)], fill=c0, outline=ink, width=2)
            dr.line([(px - sz // 2, py), (px + sz // 2, py - 4)], fill=c3, width=3)
        else:
            dr.ellipse([px - sz, py - sz // 2, px + sz, py + sz // 2], fill=c0 if k % 2 == 0 else c2, outline=ink, width=2)
        if k % 2 == 0:
            dr.polygon([(px, py - 38), (px + 5, py - 30), (px, py - 22), (px - 5, py - 30)], fill=c3, outline=ink)


def _draw_pet(dr, cx, cy, p, shape, rng):
    c0, c1, c2, c3, c4 = [_rgb(h, 244) for h in p]
    ink = (18, 20, 26, 255)
    px, py = cx + 10, cy - 16
    if shape == "pet_jelly":
        dr.pieslice([px - 68, py - 68, px + 68, py + 44], 180, 360, fill=c1, outline=ink, width=3)
        dr.rectangle([px - 70, py - 18, px + 70, py - 4], fill=c2, outline=ink, width=2)
        for k in range(-2, 3):
            tx = px + k * 24
            pts = [(tx, py - 4), (tx + rng.randint(-12, 12), py + 44), (tx + rng.randint(-14, 14), py + 96)]
            dr.line(pts, fill=c3 if k % 2 == 0 else c1, width=5)
    elif shape in ("pet_raven", "pet_bat", "pet_owl", "pet_wyrm", "pet_moth", "pet_origami"):
        for sgn in (-1, 1):
            dr.polygon([(px, py), (px + sgn * 116, py - 56), (px + sgn * 84, py + 12), (px + sgn * 16, py + 18)],
                       fill=c0 if sgn == -1 else c1, outline=ink, width=3)
        dr.ellipse([px - 28, py - 32, px + 28, py + 32], fill=c1, outline=ink, width=3)
        dr.polygon([(px - 10, py - 16), (px + 28, py - 8), (px - 6, py + 2)], fill=c2, outline=ink, width=2)
        dr.ellipse([px - 12, py - 20, px - 2, py - 10], fill=c3, outline=ink)
        if shape == "pet_raven":
            dr.rectangle([px - 12, py + 42, px + 12, py + 76], fill=c3, outline=ink, width=2)
    else:
        dr.ellipse([px - 44, py - 44, px + 44, py + 44], fill=c0, outline=c2, width=4)
        dr.ellipse([px - 22, py - 22, px + 22, py + 22], fill=c3 if len(p) > 3 else c1, outline=ink, width=2)
        dr.arc([px - 74, py - 26, px + 74, py + 26], 18, 330, fill=c1, width=5)


def _draw_weapon_fx(dr, cx, cy, p, shape, rng):
    c0, c1, c2, c3, c4 = [_rgb(h, 240) for h in p]
    ink = (18, 20, 26, 255)
    if shape == "fx_chain":
        for yy in range(cy - 86, cy + 40, 28):
            dr.arc([cx - 46, yy - 12, cx + 46, yy + 22], 0, 340, fill=c3 if yy % 56 == 0 else c0, width=7)
    elif shape == "fx_shards":
        for k in range(6):
            a = math.radians(k * 60 + 15)
            ox = cx + int(math.cos(a) * 52); oy = cy - 22 + int(math.sin(a) * 56)
            dr.polygon([(ox, oy - 24), (ox + 10, oy), (ox, oy + 20), (ox - 10, oy)], fill=c0 if k % 2 else c2, outline=ink, width=2)
    elif shape == "fx_ribbon":
        for sgn in (-1, 1):
            dr.polygon([(cx + sgn * 8, cy + 36), (cx + sgn * 62, cy + 88), (cx + sgn * 48, cy + 122), (cx + sgn * 4, cy + 44)],
                       fill=c0 if sgn < 0 else c2, outline=ink, width=2)
    else:
        for k in range(5):
            yy = cy - 92 + k * 30
            dr.arc([cx - 38, yy, cx + 38, yy + 22], 0, 320, fill=c2 if k % 2 else c1, width=5)


def _draw_pose(dr, cx, cy, p, shape, rng):
    c0, c1, c2, c3, c4 = [_rgb(h, 240) for h in p]
    ink = (18, 20, 26, 255)
    def lim(a, b, col=c0, w=12):
        dr.line([a, b], fill=col, width=w)
    if shape in ("pose_kneel", "pose_crouch"):
        dr.ellipse([cx - 18, cy - 72, cx + 18, cy - 36], fill=c1, outline=ink, width=2)
        lim((cx, cy - 34), (cx - 10, cy + 28), c0, 18)
        lim((cx - 10, cy + 28), (cx - 38, cy + 82), c0, 14)
        lim((cx - 38, cy + 82), (cx - 6, cy + 90), c0, 12)
        lim((cx - 10, cy + 28), (cx + 28, cy + 52), c0, 14)
        lim((cx + 28, cy + 52), (cx + 34, cy + 92), c0, 12)
        lim((cx, cy - 22), (cx + 22, cy + 16), c2, 11)
        dr.line([(cx + 36, cy - 42), (cx + 36, cy + 92)], fill=c3, width=6)
    elif shape in ("pose_ascend", "pose_praise"):
        dr.ellipse([cx - 18, cy - 118, cx + 18, cy - 82], fill=c1, outline=ink, width=2)
        lim((cx, cy - 80), (cx, cy - 12), c0, 18)
        lim((cx, cy - 72), (cx - 68, cy - 116), c2, 12)
        lim((cx, cy - 72), (cx + 68, cy - 116), c2, 12)
        lim((cx, cy - 12), (cx - 18, cy + 56), c0, 14)
        lim((cx, cy - 12), (cx + 18, cy + 62), c0, 14)
        dr.ellipse([cx - 88, cy + 62, cx + 88, cy + 98], outline=c2, width=5)
    elif shape in ("pose_bow", "pose_brace"):
        dr.ellipse([cx + 22, cy - 58, cx + 56, cy - 24], fill=c1, outline=ink, width=2)
        lim((cx - 18, cy + 18), (cx + 24, cy - 28), c0, 18)
        lim((cx - 18, cy + 18), (cx - 24, cy + 92), c0, 14)
        lim((cx - 18, cy + 18), (cx + 12, cy + 92), c0, 14)
        lim((cx + 10, cy - 14), (cx + 42, cy + 12), c2, 12)
    elif shape in ("pose_point", "pose_salute", "pose_beckon"):
        dr.ellipse([cx - 18, cy - 96, cx + 18, cy - 60], fill=c1, outline=ink, width=2)
        lim((cx, cy - 58), (cx, cy + 12), c0, 18)
        lim((cx, cy - 48), (cx + 88, cy - 66 if shape == "pose_salute" else cy - 44), c2, 12)
        lim((cx, cy - 48), (cx - 24, cy + 2), c0, 11)
        lim((cx, cy + 12), (cx - 24, cy + 92), c0, 14)
        lim((cx, cy + 12), (cx + 28, cy + 92), c0, 14)
    else:
        dr.ellipse([cx - 18, cy - 98, cx + 18, cy - 62], fill=c1, outline=ink, width=2)
        lim((cx, cy - 60), (cx, cy + 10), c0, 18)
        lim((cx, cy - 50), (cx - 56, cy - 26), c2, 12)
        lim((cx, cy - 50), (cx + 56, cy - 26), c2, 12)
        lim((cx, cy + 10), (cx - 34, cy + 92), c0, 14)
        lim((cx, cy + 10), (cx + 34, cy + 92), c0, 14)


DRAWERS = {
    "cloaks": (_draw_cloak, "body"),
    "wings_back": (_draw_wings, "body"),
    "masks": (_draw_mask, "head"),
    "crowns": (_draw_crown, "head"),
    "pauldrons": (_draw_pauldron, "shoulder"),
    "relics_belt": (_draw_relic, "body"),
    "orbitals": (_draw_orbital, "body"),
    "auras": (_draw_aura, "floor"),
    "trails": (_draw_trail, "floor"),
    "pets": (_draw_pet, "body"),
    "weapon_fx": (_draw_weapon_fx, "weapon"),
    "emotes_poses": (_draw_pose, "floor"),
}


def render_card(c: dict):
    seed = int(hashlib.blake2b(c["asset_id"].encode(), digest_size=4).hexdigest(), 16)
    rng = random.Random(seed)
    img = _make_paper(seed)
    dr = ImageDraw.Draw(img, "RGBA")
    accent = RAR_COL[c["rarity"]]
    cx, cy = W // 2, 224

    # Outer architectural border
    dr.rectangle([8, 8, W - 9, H - 9], outline=(62, 68, 84, 255), width=2)
    dr.rectangle([8, 8, W - 9, 13], fill=accent + (255,))
    _draw_grid(dr, cx, cy)

    fn, focus = DRAWERS[c["category"]]
    _draw_mannequin(dr, cx, cy, focus)
    fn(dr, cx, cy, c["palette"], c["shape_key"], rng)
    _hatch(dr, (22, 344, 120, 382), (20, 22, 28, 36))

    # Top labels
    dr.rectangle([16, 20, 118, 42], fill=(18, 20, 26, 220), outline=accent + (220,), width=1)
    dr.text((24, 22), f"#{c['num']:03d} · {c['code']}", font=F_NUM, fill=(235, 232, 224, 255))
    badge_txt = ("3D · " if c["prototype"] else "") + RAR_RU[c["rarity"]]
    dr.rectangle([W - 116, 20, W - 16, 42], fill=(22, 25, 34, 225), outline=accent + (220,), width=1)
    dr.text((W - 108, 24), badge_txt, font=F_TAG, fill=accent + (255,))

    # Footer panel
    dr.rectangle([10, 392, W - 10, H - 10], fill=(18, 21, 28, 240))
    dr.line([(10, 392), (W - 10, 392)], fill=(70, 76, 92, 255), width=1)
    title = c["name_ru"] if len(c["name_ru"]) <= 30 else c["name_ru"][:29] + "…"
    dr.text((20, 400), title, font=F_TITLE, fill=(238, 234, 224, 255))
    dr.text((20, 424), f"{c['name_en']} · {c['theme']}", font=F_SUB, fill=(158, 166, 182, 255))

    # 5 palette swatches
    for i, hx in enumerate(c["palette"][:5]):
        x0 = 20 + i * 28
        dr.rectangle([x0, 446, x0 + 22, 460], fill=_rgb(hx, 255), outline=(90, 96, 112, 255), width=1)
    dr.text((W - 140, 446), f"socket: {c['socket']}", font=F_SUB, fill=(138, 146, 162, 255))

    img.convert("RGB").save(OUT_DIR / f"{c['num']:03d}.webp", format="WEBP", quality=80, method=4)


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    data = json.loads(CONCEPTS.read_bytes())
    for c in data["concepts"]:
        render_card(c)
    total_bytes = sum(p.stat().st_size for p in OUT_DIR.glob("*.webp"))
    print(f"SKETCHES DONE: {len(data['concepts'])} files, {total_bytes / (1024*1024):.2f} MiB total")


if __name__ == "__main__":
    main()
