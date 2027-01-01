"""Procedural pixel-art atlas packer and dark-fantasy material painter (128x128 RGBA)."""
from __future__ import annotations

import hashlib
import math
import numpy as np
from PIL import Image


def _hex(h: str) -> np.ndarray:
    h = h.lstrip("#")
    return np.array([int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)], dtype=np.float32)


def _clamp_u8(arr: np.ndarray) -> np.ndarray:
    return np.clip(np.round(arr), 0, 255).astype(np.uint8)


def _hash_noise(w: int, h: int, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    return rng.random((h, w), dtype=np.float32)


# Rich, muted dark-fantasy material palettes (no pure #000000, no all-gold soup)
MATERIALS = {
    "navy_cloth":    {"base": "#2B3752", "dark": "#1D2436", "hi": "#405073", "kind": "cloth"},
    "crimson_trim":  {"base": "#662831", "dark": "#3F171E", "hi": "#8C3C46", "kind": "cloth"},
    "charcoal_silk": {"base": "#2A2630", "dark": "#1B1821", "hi": "#423B4A", "kind": "velvet"},
    "moth_wing":     {"base": "#2E2A33", "dark": "#1E1B24", "hi": "#4F4655", "kind": "moth_vane"},
    "moth_eye":      {"base": "#B39F82", "dark": "#5A4434", "hi": "#D9A862", "kind": "eyespot", "emissive": "#C98B42"},
    "bone_trim":     {"base": "#BFB49C", "dark": "#8C806D", "hi": "#DDD3BE", "kind": "bone"},
    "iron":          {"base": "#393F48", "dark": "#232730", "hi": "#5E6775", "kind": "metal"},
    "blued_steel":   {"base": "#444E5E", "dark": "#2A303C", "hi": "#7D8CA1", "kind": "metal"},
    "bronze":        {"base": "#856642", "dark": "#4E3A24", "hi": "#B89362", "kind": "metal_warm"},
    "verdigris":     {"base": "#42736A", "dark": "#274742", "hi": "#6FA093", "kind": "verdigris"},
    "obsidian":      {"base": "#241E2B", "dark": "#16121C", "hi": "#4A3E59", "kind": "stone"},
    "slate_rune":    {"base": "#3E4552", "dark": "#262B35", "hi": "#646F82", "kind": "rune_slate", "emissive": "#5BA8A0"},
    "leather":       {"base": "#4D3729", "dark": "#2E2018", "hi": "#6F503B", "kind": "leather"},
    "oxblood_lthr":  {"base": "#54272D", "dark": "#33171B", "hi": "#7A3B42", "kind": "leather"},
    "parchment":     {"base": "#C9B99B", "dark": "#938368", "hi": "#E0D4BC", "kind": "parchment"},
    "wax_seal":      {"base": "#7E292E", "dark": "#4D171A", "hi": "#AB4046", "kind": "stone"},
    "ember_glass":   {"base": "#C97D36", "dark": "#7B3E18", "hi": "#F2BD70", "kind": "glow", "emissive": "#E89942"},
    "teal_glass":    {"base": "#52A39A", "dark": "#2A5E5A", "hi": "#9ADBD2", "kind": "glow", "emissive": "#66C2B8"},
    "charred_stone": {"base": "#2F2929", "dark": "#1D191A", "hi": "#544845", "kind": "scorch"},
    "ember_crack":   {"base": "#B55D28", "dark": "#6E2E14", "hi": "#EBA152", "kind": "glow", "emissive": "#E08438"},
    "raven_feather": {"base": "#262D3B", "dark": "#181C26", "hi": "#445169", "kind": "feather"},
    "brass_beak":    {"base": "#997B4B", "dark": "#5C4729", "hi": "#CFAF74", "kind": "metal_warm"},
    "clock_dial":    {"base": "#8A7148", "dark": "#362C20", "hi": "#CFB37E", "kind": "dial"},
    # Extended palette for the 16 expanded 3D prototypes (all 12 themes)
    "frost_fur":     {"base": "#9AAAB5", "dark": "#5C6B75", "hi": "#D4E0E8", "kind": "cloth"},
    "frost_wool":    {"base": "#364657", "dark": "#212B36", "hi": "#5A728A", "kind": "cloth"},
    "ice_crystal":   {"base": "#7FAAC4", "dark": "#42637C", "hi": "#D2E6F2", "kind": "glow", "emissive": "#6FA4C4"},
    "ice_matte":     {"base": "#87B3CC", "dark": "#486880", "hi": "#CCE2EE", "kind": "stone"},
    "glass_blue":    {"base": "#445E7A", "dark": "#27374A", "hi": "#7CA0C4", "kind": "glow", "emissive": "#4F7CA8"},
    "glass_ruby":    {"base": "#7D303A", "dark": "#4A1A20", "hi": "#BD5A66", "kind": "glow", "emissive": "#A63D49"},
    "glass_moss":    {"base": "#3F6E61", "dark": "#24423A", "hi": "#78B3A0", "kind": "glow", "emissive": "#529E8B"},
    "lead_frame":    {"base": "#2E3138", "dark": "#1B1D22", "hi": "#525763", "kind": "metal"},
    "porcelain":     {"base": "#CFC6B6", "dark": "#918778", "hi": "#E6DFD2", "kind": "bone"},
    "brass_lens":    {"base": "#4A786C", "dark": "#26423B", "hi": "#84C2B1", "kind": "glow", "emissive": "#58A692"},
    "candle_wax":    {"base": "#C9BFA8", "dark": "#8F846E", "hi": "#E3DCCB", "kind": "bone"},
    "flame_amber":   {"base": "#D98E3C", "dark": "#8A471A", "hi": "#FFD082", "kind": "glow", "emissive": "#E89A42"},
    "wyrm_obsidian": {"base": "#292229", "dark": "#171217", "hi": "#544552", "kind": "stone"},
    "wyrm_copper":   {"base": "#8A5434", "dark": "#4E2D1A", "hi": "#C28056", "kind": "metal_warm"},
    "necrotic_fire": {"base": "#4E998B", "dark": "#26544D", "hi": "#9ADFD2", "kind": "glow", "emissive": "#66C7B5"},
    "sapphire_glow": {"base": "#4D76B0", "dark": "#283E61", "hi": "#A0C4F0", "kind": "glow", "emissive": "#6B9CE0"},
    "tome_leather":  {"base": "#2A334A", "dark": "#181E2E", "hi": "#485880", "kind": "leather"},
    "salt_prism":    {"base": "#B3C2C7", "dark": "#75858A", "hi": "#DCE6E8", "kind": "stone"},
    "tide_moss":     {"base": "#477870", "dark": "#294742", "hi": "#78B3A8", "kind": "cloth"},
    "jelly_bell":    {"base": "#4A9E99", "dark": "#265957", "hi": "#9EE0DB", "kind": "glow", "emissive": "#5EC2BB"},
    "jelly_tent":    {"base": "#3B7D7B", "dark": "#1E4545", "hi": "#84C9C6", "kind": "cloth"},
    "silver_dull":   {"base": "#8E96A3", "dark": "#565D69", "hi": "#C2CBD6", "kind": "metal"},
    "blade_steel":   {"base": "#66707E", "dark": "#3A404A", "hi": "#A8B3C2", "kind": "metal"},
}


def paint_patch(w: int, h: int, mat_name: str, face: str, seed: int) -> tuple[np.ndarray, np.ndarray]:
    """Paint one UV face patch with crisp pixel-art shading and return (rgba, emissive_rgba)."""
    m = MATERIALS[mat_name]
    base = _hex(m["base"])
    dark = _hex(m["dark"])
    hi = _hex(m["hi"])
    kind = m["kind"]
    noise = _hash_noise(w, h, seed)
    img = np.zeros((h, w, 4), dtype=np.float32)
    em = np.zeros((h, w, 4), dtype=np.float32)

    # Subtle directional light bias per Minecraft face
    face_bias = {"up": 0.16, "north": 0.08, "east": 0.02, "west": -0.05, "south": -0.04, "down": -0.18}.get(face, 0.0)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    ny = yy / max(1, h - 1) if h > 1 else np.zeros_like(yy)
    nx = xx / max(1, w - 1) if w > 1 else np.zeros_like(xx)

    # Smooth vertical gradient (lighter top, cooler darker bottom)
    t = 0.55 - 0.32 * ny + face_bias
    for c in range(3):
        img[..., c] = np.where(t >= 0.5, base[c] + (hi[c] - base[c]) * (t - 0.5) * 1.4,
                               dark[c] + (base[c] - dark[c]) * np.clip(t * 2.0, 0, 1))
    img[..., 3] = 255.0

    edge = (xx == 0) | (xx == w - 1) | (yy == 0) | (yy == h - 1)
    top_edge = yy == 0
    bot_edge = yy == h - 1

    if kind == "cloth":
        weave = (((xx.astype(int) + yy.astype(int)) % 2) * 2 - 1) * 5.0
        fold = np.sin(nx * math.pi * 2.0 + (seed % 7)) * 8.0
        img[..., :3] += weave[..., None] + fold[..., None] + (noise[..., None] - 0.5) * 10.0
        if h >= 3:
            img[bot_edge, :3] = img[bot_edge, :3] * 0.72  # damp/sooty hem
            if w >= 4 and (seed % 3 == 0):
                notch = (xx.astype(int) + seed) % 3 == 0
                img[bot_edge & notch, :3] = dark * 0.85
    elif kind == "velvet":
        grain = (noise - 0.5) * 12.0
        sheen = np.exp(-((ny - 0.35) ** 2) / 0.08) * 11.0
        img[..., :3] += grain[..., None] + sheen[..., None]
    elif kind == "moth_vane":
        # Radiating subtle vein streaks + scalloped dust edge
        vein = (np.abs(np.sin((nx * 3.0 + ny * 0.9) * math.pi)) < 0.14).astype(np.float32)
        dust = np.clip((ny - 0.65) * 2.2, 0.0, 1.0) * (noise > 0.35)
        pale = _hex("#A89A82")
        img[..., :3] += (noise[..., None] - 0.5) * 14.0
        img[..., :3] = img[..., :3] * (1.0 - vein[..., None] * 0.25) + _hex("#6B5340")[None, None, :] * (vein[..., None] * 0.35)
        img[..., :3] = img[..., :3] * (1.0 - dust[..., None] * 0.45) + pale * (dust[..., None] * 0.45)
        if h >= 3:
            img[bot_edge, :3] = img[bot_edge, :3] * 0.65 + pale * 0.35
    elif kind == "eyespot":
        cy, cx = (h - 1) * 0.5, (w - 1) * 0.5
        rad = np.sqrt(((xx - cx) / max(1.0, w * 0.5)) ** 2 + ((yy - cy) / max(1.0, h * 0.5)) ** 2)
        ring_outer = (rad >= 0.45) & (rad <= 0.85)
        ring_inner = rad < 0.45
        img[..., :3] = dark
        img[ring_outer, :3] = base
        img[ring_inner, :3] = hi
        ec = _hex(m["emissive"])
        em[ring_inner, :3] = ec
        em[ring_inner, 3] = 255.0
    elif kind == "metal":
        # Specular top/left bevel, dark crevice bottom/right, crisp scratches
        img[..., :3] += (noise[..., None] - 0.5) * 12.0
        if w >= 3 and h >= 3:
            img[top_edge | (xx == 0), :3] = img[top_edge | (xx == 0), :3] * 0.45 + hi * 0.55
            img[bot_edge | (xx == w - 1), :3] = img[bot_edge | (xx == w - 1), :3] * 0.55 + dark * 0.45
        # Occasional pitting/rust speck
        rust = noise > 0.90
        img[rust, :3] = _hex("#6B422C")
    elif kind == "metal_warm":
        img[..., :3] += (noise[..., None] - 0.5) * 14.0
        if w >= 3 and h >= 3:
            img[top_edge | (xx == 0), :3] = img[top_edge | (xx == 0), :3] * 0.38 + hi * 0.62
            img[bot_edge | (xx == w - 1), :3] = img[bot_edge | (xx == w - 1), :3] * 0.5 + dark * 0.5
        tarnish = noise > 0.87
        img[tarnish, :3] = _hex("#3B5D56")  # subtle verdigris hint on bronze
    elif kind == "verdigris":
        patina = noise > 0.55
        img[patina, :3] = img[patina, :3] * 0.55 + hi * 0.45
        bronze = noise < 0.16
        img[bronze, :3] = _hex("#826342")
        if w >= 3 and h >= 3:
            img[edge, :3] = img[edge, :3] * 0.72 + _hex("#2A403C") * 0.28
    elif kind == "bone":
        img[..., :3] += (noise[..., None] - 0.5) * 14.0 + (np.sin(ny * 8.0) * 4.0)[..., None]
        if h >= 3:
            img[bot_edge, :3] = img[bot_edge, :3] * 0.75 + dark * 0.25
    elif kind == "leather":
        crackle = (noise > 0.84) | (noise < 0.12)
        img[..., :3] += (noise[..., None] - 0.5) * 10.0
        img[crackle, :3] *= 0.82
        if w >= 4 and h >= 4:
            stitch = ((xx == 1) | (xx == w - 2)) & ((yy.astype(int) % 2) == 0)
            img[stitch, :3] = _hex("#947C61")
    elif kind == "parchment":
        img[..., :3] += (noise[..., None] - 0.5) * 14.0
        if w >= 3 and h >= 4:
            lines = (yy.astype(int) % 2 == 1) & (xx >= 1) & (xx <= w - 2) & (noise > 0.38)
            img[lines, :3] = _hex("#4A3B31")
            if bot_edge.any():
                img[bot_edge, :3] = _hex("#806B50")
    elif kind == "rune_slate":
        img[..., :3] += (noise[..., None] - 0.5) * 16.0
        if w >= 3 and h >= 4:
            img[edge, :3] = dark
            cx = w // 2
            glyph = ((xx == cx) & (yy >= 1) & (yy <= h - 2)) | ((yy == h // 2) & (np.abs(xx - cx) <= 1)) | ((yy == 1) & (xx == cx + (1 if w > 3 else 0)))
            img[glyph, :3] = _hex("#8CE0D6")
            em[glyph, :3] = _hex(m["emissive"])
            em[glyph, 3] = 255.0
    elif kind == "stone":
        img[..., :3] += (noise[..., None] - 0.5) * 16.0
        if w >= 3 and h >= 3:
            img[top_edge, :3] = img[top_edge, :3] * 0.65 + hi * 0.35
    elif kind == "scorch":
        img[..., :3] += (noise[..., None] - 0.5) * 14.0
        crack = (np.abs(np.sin(nx * 5.0 + ny * 3.0)) < 0.14) & (noise > 0.45)
        img[crack, :3] = _hex("#181416")
    elif kind == "feather":
        barb = (((yy.astype(int) + xx.astype(int)) % 2) == 0).astype(np.float32)
        img[..., :3] += (barb[..., None] - 0.5) * 9.0 + (noise[..., None] - 0.5) * 8.0
        if w >= 3:
            shaft = xx == (w // 2)
            img[shaft, :3] = hi * 0.78
    elif kind == "dial":
        cy, cx = (h - 1) * 0.5, (w - 1) * 0.5
        rad = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
        ring = np.abs(rad - max(1.0, min(w, h) * 0.35)) < 0.8
        img[ring, :3] = hi
        if h >= 3 and w >= 3:
            img[int(cy), int(cx), :3] = dark
    elif kind == "glow":
        cy, cx = (h - 1) * 0.5, (w - 1) * 0.5
        rad = np.sqrt(((xx - cx) / max(1.0, w * 0.6)) ** 2 + ((yy - cy) / max(1.0, h * 0.6)) ** 2)
        glow_f = np.clip(1.0 - rad * 0.7, 0.25, 1.0)
        for c in range(3):
            img[..., c] = dark[c] + (hi[c] - dark[c]) * glow_f
        ec = _hex(m["emissive"])
        for c in range(3):
            em[..., c] = ec[c] * glow_f
        em[..., 3] = 255.0

    # Clamp away from pure black (#000) to preserve lighting readability
    img[..., :3] = np.clip(img[..., :3], 18.0, 245.0)
    return _clamp_u8(img), _clamp_u8(em)


SIDES = ("north", "south", "east", "west", "up", "down")


def pack_atlas(asset_id: str, nodes: dict, size: int = 128, px_per_unit: float = 2.0):
    """Assign pixel UVs for every box face across all nodes and paint atlas + emissive mask."""
    rects = []  # (node_name, box_idx, face, w, h, mat)
    for nname, node in nodes.items():
        for bidx, box in enumerate(node["boxes"]):
            sx, sy, sz = box["size"]
            face_dims = {
                "north": (sx, sy), "south": (sx, sy),
                "east": (sz, sy), "west": (sz, sy),
                "up": (sx, sz), "down": (sx, sz),
            }
            mats = box.get("face_mats", {})
            default_mat = box["mat"]
            for face in SIDES:
                fw, fh = face_dims[face]
                pw = max(2, int(round(fw * px_per_unit)))
                ph = max(2, int(round(fh * px_per_unit)))
                pw = min(pw, 30)
                ph = min(ph, 30)
                rects.append((nname, bidx, face, pw, ph, mats.get(face, default_mat)))

    # Shelf pack tallest-first with 1px padding; auto-shrink px_per_unit if needed
    def try_pack(scale_factor: float):
        scaled = [(r[0], r[1], r[2], max(2, int(round(r[3] * scale_factor))), max(2, int(round(r[4] * scale_factor))), r[5]) for r in rects]
        scaled.sort(key=lambda r: (-r[4], -r[3], r[0], r[1], r[2]))
        x, y, row_h = 1, 1, 0
        placed = []
        for item in scaled:
            nname, bidx, face, pw, ph, mat = item
            if x + pw + 1 > size:
                x = 1
                y += row_h + 1
                row_h = 0
            if y + ph + 1 > size:
                return None
            placed.append((nname, bidx, face, x, y, pw, ph, mat))
            x += pw + 1
            row_h = max(row_h, ph)
        return placed

    placed = None
    for sf in (1.0, 0.85, 0.72, 0.62, 0.52, 0.44):
        placed = try_pack(sf)
        if placed is not None:
            break
    if placed is None:
        raise RuntimeError(f"Atlas overflow for {asset_id} ({len(rects)} faces) at {size}x{size}")

    atlas = np.zeros((size, size, 4), dtype=np.uint8)
    emissive = np.zeros((size, size, 4), dtype=np.uint8)
    has_emissive = False

    # Clear UV maps first
    for node in nodes.values():
        for box in node["boxes"]:
            box["uv"] = {}

    for nname, bidx, face, x, y, pw, ph, mat in placed:
        seed = int(hashlib.blake2b(f"{asset_id}:{nname}:{bidx}:{face}".encode(), digest_size=4).hexdigest(), 16)
        patch, em = paint_patch(pw, ph, mat, face, seed)
        atlas[y:y + ph, x:x + pw] = patch
        if em[..., 3].any():
            emissive[y:y + ph, x:x + pw] = em
            has_emissive = True
        nodes[nname]["boxes"][bidx]["uv"][face] = [x, y, x + pw, y + ph]

    return Image.fromarray(atlas, mode="RGBA"), (Image.fromarray(emissive, mode="RGBA") if has_emissive else None)
