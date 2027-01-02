"""Procedural 128x128 RGBA pixel-art fashion textile atlas packer.

Generates crisp fabric grain per garment material (denim twill, ripstop grid, leather grain,
glossy tricot sheen, brushed mohair/wool, canvas weave, plaid, velour, smoked TPU/mesh,
sherpa fleece, oxidized metal, rubber sole) with Nearest-neighbor pixel clarity.
"""
from __future__ import annotations

import hashlib
import math
import numpy as np
from PIL import Image

SIDES = ("north", "south", "east", "west", "up", "down")


def _rgb(h: str | tuple[int, int, int]) -> np.ndarray:
    if isinstance(h, tuple):
        return np.array(h, dtype=np.float32)
    h = h.lstrip("#")
    return np.array([int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)], dtype=np.float32)


def detect_fabric(material_desc: str, color_rgb: np.ndarray) -> str:
    m = material_desc.lower()
    if "деним" in m or "denim" in m or "селвидж" in m or "selvedge" in m or "твил" in m:
        return "denim"
    if "рипстоп" in m or "ripstop" in m or "софтшелл" in m or "мембран" in m or "нейлон" in m or "кордура" in m or "cordura" in m or "таслан" in m:
        return "ripstop"
    if "кож" in m or "leather" in m or "замш" in m or "suede" in m:
        return "leather"
    if "трико" in m or "джерси" in m or "интерлок" in m or "пике" in m:
        return "tricot"
    if "шерпа" in m or "мех" in m or "овчин" in m or "sherpa" in m:
        return "sherpa"
    if "мохер" in m or "шерст" in m or "драп" in m or "сукно" in m or "фетр" in m or "вязк" in m or "пряж" in m:
        return "wool"
    if "фланел" in m or "тартан" in m or "клетк" in m:
        return "plaid"
    if "велюр" in m:
        return "velour"
    if "сетк" in m or "tpu" in m or "пвх" in m or "полиуретан" in m or "поликарбонат" in m or "акрил" in m:
        return "tech_sheen"
    if "стал" in m or "серебр" in m or "титан" in m or "алюмин" in m or "никель" in m or "металл" in m or "хром" in m:
        return "metal"
    if "резин" in m or "eva" in m or "каучук" in m:
        return "rubber"
    if "канва" in m or "холст" in m or "лён" in m or "хлопок" in m or "футер" in m or "флис" in m:
        return "canvas"
    # fallback from luminance
    return "metal" if (color_rgb.mean() > 145 and np.ptp(color_rgb) < 20) else "canvas"


def paint_patch(w: int, h: int, color, alpha: int, fabric: str, face: str, seed: int) -> np.ndarray:
    base = _rgb(color)
    rng = np.random.default_rng(seed)
    noise = rng.random((h, w), dtype=np.float32)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    ny = yy / max(1, h - 1) if h > 1 else np.zeros_like(yy)
    nx = xx / max(1, w - 1) if w > 1 else np.zeros_like(xx)

    bias = {"up": 0.14, "north": 0.06, "east": 0.02, "west": -0.05, "south": -0.04, "down": -0.16}.get(face, 0.0)
    lum_grad = 1.0 + bias + (0.09 - 0.18 * ny)
    rgb = base[None, None, :] * lum_grad[..., None]

    if fabric == "denim":
        twill = (((xx.astype(int) + yy.astype(int)) % 3) == 0).astype(np.float32) * 10.0 - 3.5
        fade = np.exp(-((ny - 0.45) ** 2) / 0.18) * 14.0 * (base.mean() < 150)
        rgb += twill[..., None] + fade[..., None] + (noise[..., None] - 0.5) * 9.0
    elif fabric == "ripstop":
        grid = (((xx.astype(int) % 4) == 0) | ((yy.astype(int) % 4) == 0)).astype(np.float32) * 8.0
        rgb += grid[..., None] + (noise[..., None] - 0.5) * 6.0
    elif fabric == "leather":
        crackle = ((noise > 0.85) | (noise < 0.14)).astype(np.float32) * -14.0
        sheen = np.exp(-((ny - 0.28) ** 2) / 0.06) * 16.0
        rgb += crackle[..., None] + sheen[..., None] + (noise[..., None] - 0.5) * 8.0
    elif fabric == "tricot":
        sheen = np.exp(-((nx - 0.38) ** 2) / 0.12) * 14.0
        rib = ((xx.astype(int) % 2) * 2 - 1) * 3.5
        rgb += sheen[..., None] + rib[..., None] + (noise[..., None] - 0.5) * 5.0
    elif fabric == "wool":
        rib = np.sin(ny * math.pi * 3.0 + seed % 5) * 7.0
        rgb += rib[..., None] + (noise[..., None] - 0.5) * 18.0
    elif fabric == "sherpa":
        clumps = (noise > 0.62).astype(np.float32) * 18.0 - (noise < 0.25).astype(np.float32) * 14.0
        rgb += clumps[..., None]
    elif fabric == "plaid":
        stripe = (((xx.astype(int) % 4) == 0).astype(np.float32) + ((yy.astype(int) % 4) == 0).astype(np.float32))
        rgb = rgb * (1.0 - np.clip(stripe * 0.16, 0, 0.32))[..., None] + (noise[..., None] - 0.5) * 8.0
    elif fabric == "velour":
        sheen = np.exp(-((ny - 0.35) ** 2) / 0.10) * 18.0
        rgb += sheen[..., None] + (noise[..., None] - 0.5) * 9.0
    elif fabric == "tech_sheen":
        sheen = np.exp(-((nx + ny - 0.8) ** 2) / 0.08) * 22.0
        rgb += sheen[..., None] + (noise[..., None] - 0.5) * 4.0
    elif fabric == "metal":
        spec = np.where((xx == 0) | (yy == 0), 26.0, np.where((xx == w - 1) | (yy == h - 1), -20.0, 0.0))
        rgb += spec[..., None] + (noise[..., None] - 0.5) * 12.0
    elif fabric == "rubber":
        tread = ((yy.astype(int) % 2) == 0).astype(np.float32) * -6.0
        rgb += tread[..., None] + (noise[..., None] - 0.5) * 8.0
    else:  # canvas
        weave = (((xx.astype(int) + yy.astype(int)) % 2) * 2 - 1) * 4.5
        rgb += weave[..., None] + (noise[..., None] - 0.5) * 10.0

    # Subtle seam edge definition (lighter bevel on dark fabrics, darker on light!)
    if w >= 3 and h >= 3:
        edge = (xx == 0) | (xx == w - 1) | (yy == 0) | (yy == h - 1)
        if base.mean() < 75:
            rgb[edge] = rgb[edge] * 0.84 + 28.0
        else:
            rgb[edge] = rgb[edge] * 0.88

    # Keep away from pure #000 so dark garments retain silhouette shading in Blender/MC
    rgb = np.clip(np.round(rgb), 22.0, 246.0).astype(np.uint8)
    out = np.zeros((h, w, 4), dtype=np.uint8)
    out[..., :3] = rgb
    out[..., 3] = np.uint8(max(0, min(255, alpha)))
    return out


def pack_fashion_atlas(asset_id: str, nodes: dict, material_desc: str, size: int = 128, px_per_unit: float = 2.0) -> Image.Image:
    rects = []
    for nname, node in nodes.items():
        for bidx, box in enumerate(node["boxes"]):
            sx, sy, sz = box["size"]
            fdims = {
                "north": (sx, sy), "south": (sx, sy),
                "east": (sz, sy), "west": (sz, sy),
                "up": (sx, sz), "down": (sx, sz),
            }
            for face in SIDES:
                fw, fh = fdims[face]
                pw = min(30, max(2, int(round(fw * px_per_unit))))
                ph = min(30, max(2, int(round(fh * px_per_unit))))
                rects.append((nname, bidx, face, pw, ph, box["color"], box.get("alpha", 255), box.get("fabric", "")))

    def try_pack(sf: float):
        scaled = [(r[0], r[1], r[2], max(2, int(round(r[3] * sf))), max(2, int(round(r[4] * sf))), r[5], r[6], r[7]) for r in rects]
        scaled.sort(key=lambda r: (-r[4], -r[3], r[0], r[1], r[2]))
        x, y, row_h = 1, 1, 0
        placed = []
        for item in scaled:
            nname, bidx, face, pw, ph, col, al, fab = item
            if x + pw + 1 > size:
                x = 1
                y += row_h + 1
                row_h = 0
            if y + ph + 1 > size:
                return None
            placed.append((nname, bidx, face, x, y, pw, ph, col, al, fab))
            x += pw + 1
            row_h = max(row_h, ph)
        return placed

    placed = None
    for sf in (1.0, 0.85, 0.72, 0.60, 0.48, 0.38, 0.30, 0.24):
        placed = try_pack(sf)
        if placed is not None:
            break
    if placed is None:
        raise RuntimeError(f"Atlas overflow for {asset_id} ({len(rects)} faces) at {size}x{size}")

    atlas = np.zeros((size, size, 4), dtype=np.uint8)
    for node in nodes.values():
        for box in node["boxes"]:
            box["uv"] = {}

    for nname, bidx, face, x, y, pw, ph, col, al, fab in placed:
        seed = int(hashlib.blake2b(f"{asset_id}:{nname}:{bidx}:{face}".encode(), digest_size=4).hexdigest(), 16)
        c_arr = _rgb(col)
        fk = fab or detect_fabric(material_desc, c_arr)
        atlas[y:y + ph, x:x + pw] = paint_patch(pw, ph, col, al, fk, face, seed)
        nodes[nname]["boxes"][bidx]["uv"][face] = [x, y, x + pw, y + ph]

    return Image.fromarray(atlas, mode="RGBA")
