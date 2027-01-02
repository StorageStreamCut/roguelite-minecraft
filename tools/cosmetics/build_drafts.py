"""Build COSMETICS-3D-DRAFT: 46 approved concept-only assets without touching the 6 ready or 18 reference prototypes.

Outputs (isolated under cosmetics_drafts/ & art/cosmetics/drafts/):
  - Batch C1 (19 wearables) & C2 (9 complex) & 3 mesh trails: .bbmodel, figure JSON, 128x128 RGBA PNG (+ emissive)
  - 7 decal trails: 64x64 RGBA ground decal PNG, decal JSON spec, flat-quad .bbmodel
  - 8 particle trails: 128x128 (2x2 sprite sheet) RGBA PNG, emitter JSON spec
"""
from __future__ import annotations

import base64
import hashlib
import io
import json
import math
import sys
import uuid
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))

from atlas import pack_atlas
from draft_specs_c1 import batch_c1_specs
from draft_specs_c2 import batch_c2_specs
from draft_trails_c3 import TRAIL_SPECS

BB_DIR = ROOT / "art/cosmetics/drafts"
FIG_DIR = ROOT / "src/main/resources/assets/lastcitadel/figures/cosmetics_drafts"
TEX_DIR = ROOT / "src/main/resources/assets/lastcitadel/textures/entity/cosmetics_drafts"
PART_TEX_DIR = ROOT / "src/main/resources/assets/lastcitadel/textures/particle/cosmetics_drafts"
TRAIL_SPEC_DIR = ROOT / "src/main/resources/assets/lastcitadel/cosmetics_drafts/trails"
MAN_PATH = ROOT / "docs/cosmetics/draft_manifest.json"
APPROVED_JSON = ROOT / "docs/cosmetics/approved.json"


def _uid(s: str) -> str:
    return str(uuid.uuid5(uuid.NAMESPACE_DNS, f"lastcitadel.cosmetics.draft.{s}"))


def _sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for ch in iter(lambda: f.read(1 << 20), b""):
            h.update(ch)
    return h.hexdigest()


def _hex(h: str):
    h = h.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def _mesh_trail_nodes(spec: dict) -> dict:
    aid = spec["id"]
    base, acc = spec["base"], spec["accent"]
    if aid == "frost_shatter_print":
        return {
            "root": {"parent": None, "offset": [0, 0, 0], "rotation": [0, 0, 0], "boxes": []},
            "shatter": {"parent": "root", "offset": [0, 0.2, 4.0], "rotation": [0, 0, 0], "boxes": [
                {"center": [-2.2, 0.5, 0], "size": [1.8, 1.2, 4.6], "rotation": [12, 22, -14], "mat": base},
                {"center": [2.0, 0.4, 2.2], "size": [1.5, 0.9, 3.8], "rotation": [-10, -28, 16], "mat": acc},
                {"center": [0.2, 0.9, 5.2], "size": [1.1, 2.2, 1.2], "rotation": [22, 45, 0], "mat": base},
                {"center": [-1.8, 0.3, 6.8], "size": [3.2, 0.4, 1.4], "rotation": [0, 35, 0], "mat": acc},
            ]},
        }
    if aid == "dragon_scorch_claw":
        return {
            "root": {"parent": None, "offset": [0, 0, 0], "rotation": [0, 0, 0], "boxes": []},
            "claws": {"parent": "root", "offset": [0, 0.2, 5.0], "rotation": [0, 0, 0], "boxes": [
                {"center": [-2.6, 0.3, 0], "size": [1.2, 0.6, 8.8], "rotation": [0, 6, 0], "mat": base},
                {"center": [-2.6, 0.45, 0], "size": [0.45, 0.45, 7.2], "rotation": [0, 6, 0], "mat": acc},
                {"center": [0.0, 0.35, 1.4], "size": [1.4, 0.7, 10.6], "rotation": [0, 0, 0], "mat": base},
                {"center": [0.0, 0.52, 1.4], "size": [0.5, 0.45, 8.4], "rotation": [0, 0, 0], "mat": acc},
                {"center": [2.6, 0.3, 0.4], "size": [1.2, 0.6, 8.4], "rotation": [0, -6, 0], "mat": base},
                {"center": [2.6, 0.45, 0.4], "size": [0.45, 0.45, 6.8], "rotation": [0, -6, 0], "mat": acc},
            ]},
        }
    # vine_thorn_echo
    return {
        "root": {"parent": None, "offset": [0, 0, 0], "rotation": [0, 0, 0], "boxes": []},
        "thorns": {"parent": "root", "offset": [0, 0.2, 5.0], "rotation": [0, 0, 0], "boxes": [
            {"center": [0, 0.6, 0], "size": [1.4, 1.0, 12.0], "rotation": [0, 14, 0], "mat": base},
            {"center": [-1.8, 1.8, -2.0], "size": [0.7, 3.6, 0.7], "rotation": [24, 0, 32], "mat": acc},
            {"center": [1.6, 2.2, 1.5], "size": [0.7, 4.2, 0.7], "rotation": [-18, 0, -28], "mat": acc},
            {"center": [-1.2, 1.5, 4.2], "size": [0.65, 3.0, 0.65], "rotation": [12, 0, 26], "mat": base},
        ]},
    }


def _draw_decal_or_particle_png(spec: dict, out_path: Path):
    pat = spec["pattern"]
    c0 = _hex(spec["base"])
    c1 = _hex(spec["accent"])
    is_part = spec["medium"] == "particle_draft"
    sz = 128 if is_part else 64
    im = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im, "RGBA")

    def draw_decal(dx=0, dy=0, s=64):
        cx, cy = dx + s // 2, dy + s // 2
        if pat == "ink_splat":
            dr.ellipse([dx + 14, dy + 18, dx + 46, dy + 48], fill=c0 + (225,))
            dr.ellipse([dx + 40, dy + 10, dx + 52, dy + 22], fill=c1 + (195,))
            dr.ellipse([dx + 8, dy + 42, dx + 20, dy + 54], fill=c1 + (185,))
            dr.polygon([(cx, dy + 8), (cx + 7, dy + 22), (cx - 5, dy + 20)], fill=c0 + (210,))
        elif pat == "crescent":
            dr.ellipse([dx + 10, dy + 10, dx + 54, dy + 54], fill=c0 + (235,))
            dr.ellipse([dx + 22, dy + 12, dx + 60, dy + 52], fill=(0, 0, 0, 0))
            dr.arc([dx + 10, dy + 10, dx + 54, dy + 54], 100, 260, fill=c1 + (230,), width=3)
        elif pat == "glyph_sq":
            dr.rectangle([dx + 10, dy + 10, dx + 54, dy + 54], outline=c0 + (235,), width=4)
            dr.polygon([(cx, dy + 18), (dx + 46, cy), (cx, dy + 46), (dx + 18, cy)], outline=c1 + (220,), width=3)
            dr.rectangle([cx - 4, cy - 4, cx + 4, cy + 4], fill=c0 + (235,))
        elif pat == "wax_drops":
            for ox, oy, rr in [(20, 24, 9), (42, 30, 11), (28, 46, 7), (46, 14, 5)]:
                dr.ellipse([dx + ox - rr, dy + oy - rr, dx + ox + rr, dy + oy + rr], fill=c0 + (240,), outline=c1 + (200,))
        elif pat == "tile":
            dr.rectangle([dx + 6, dy + 6, dx + 58, dy + 58], fill=c0 + (170,), outline=c1 + (235,), width=3)
            dr.rectangle([dx + 16, dy + 16, dx + 48, dy + 48], outline=c1 + (185,), width=2)
            dr.line([dx + 6, cy, dx + 58, cy], fill=c1 + (120,), width=2)
            dr.line([cx, dy + 6, cx, dy + 58], fill=c1 + (120,), width=2)
        elif pat == "ring":
            dr.ellipse([dx + 6, dy + 6, dx + 58, dy + 58], outline=c0 + (230,), width=5)
            dr.ellipse([dx + 16, dy + 16, dx + 48, dy + 48], outline=c1 + (160,), width=2)
        elif pat == "chain_link":
            dr.rounded_rectangle([dx + 8, dy + 22, dx + 38, dy + 42], radius=8, outline=c0 + (240,), width=5)
            dr.rounded_rectangle([dx + 26, dy + 22, dx + 56, dy + 42], radius=8, outline=c1 + (240,), width=5)

    def draw_sprite_cell(dx, dy, idx):
        cx, cy = dx + 32, dy + 32
        if pat == "feather":
            ang = idx * 14
            dr.polygon([(cx - 16, cy + 16 - idx * 2), (cx + 16, cy - 16 + idx * 2), (cx + 12, cy - 4), (cx - 8, cy + 18)], fill=c0 + (235,))
            dr.line([cx - 16, cy + 16 - idx * 2, cx + 16, cy - 16 + idx * 2], fill=c1 + (240,), width=2)
        elif pat == "leaf_puff":
            for k in range(3):
                ox, oy = (k - 1) * 11, (idx % 2) * 5 - 3
                dr.ellipse([cx + ox - 8, cy + oy - 6, cx + ox + 8, cy + oy + 6], fill=(c0 if k != 1 else c1) + (210,))
        elif pat == "spark_star":
            r = 16 - idx * 2
            dr.polygon([(cx, cy - r), (cx + 4, cy - 4), (cx + r, cy), (cx + 4, cy + 4), (cx, cy + r), (cx - 4, cy + 4), (cx - r, cy), (cx - 4, cy - 4)], fill=c0 + (225,))
            dr.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=c1 + (255,))
        elif pat == "ash_streak":
            dr.rectangle([dx + 8 + idx * 2, cy - 5, dx + 54 - idx * 3, cy + 5], fill=c0 + (185 - idx * 22,))
            dr.rectangle([dx + 16, cy - 2, dx + 42, cy + 2], fill=c1 + (170,))
        elif pat == "spark_shard":
            dr.line([dx + 14, cy + 12, dx + 48 - idx * 4, cy - 14], fill=c0 + (240,), width=4)
            dr.line([dx + 22, cy + 6, dx + 44 - idx * 4, cy - 10], fill=c1 + (255,), width=2)
        elif pat == "foam_dots":
            for ox, oy, rr in [(-14, 6, 9), (0, -4, 11), (14, 8, 8), (6, -16, 5)]:
                dr.ellipse([cx + ox - rr, cy + oy - rr, cx + ox + rr, cy + oy + rr], fill=c1 + (190,), outline=c0 + (220,), width=2)
        elif pat == "petals":
            col = c0 if idx % 2 == 0 else c1
            dr.ellipse([cx - 14, cy - 8, cx + 14, cy + 8], fill=col + (235,))
            dr.ellipse([cx - 6, cy - 14, cx + 6, cy + 14], fill=c1 + (190,))
        else:  # dew_dots
            r = 10 - idx * 1
            dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=c0 + (180,))
            dr.ellipse([cx - r // 2, cy - r // 2, cx + r // 2, cy + r // 2], fill=c1 + (255,))

    if is_part:
        for i in range(4):
            draw_sprite_cell((i % 2) * 64, (i // 2) * 64, i)
    else:
        draw_decal(0, 0, 64)
    im.save(out_path, optimize=True)


def _export_bbmodel(aid: str, nodes: dict, tex_img: Image.Image, size: int = 128) -> dict:
    buf = io.BytesIO()
    tex_img.save(buf, format="PNG")
    b64 = "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")
    elements, grp_kids = [], {}
    nuuids = {nm: _uid(f"{aid}:node:{nm}") for nm in nodes}
    for nm, n in nodes.items():
        kids = []
        for i, bx in enumerate(n["boxes"]):
            cx, cy, cz = bx["center"]
            sx, sy, sz = bx["size"]
            euid = _uid(f"{aid}:box:{nm}:{i}")
            elements.append({
                "type": "cube", "uuid": euid, "name": f"{nm}_{i:03d}",
                "origin": [cx, cy, cz], "rotation": bx["rotation"],
                "from": [round(cx - sx * 0.5, 3), round(cy - sy * 0.5, 3), round(cz - sz * 0.5, 3)],
                "to": [round(cx + sx * 0.5, 3), round(cy + sy * 0.5, 3), round(cz + sz * 0.5, 3)],
                "faces": {f: {"uv": [int(v) for v in uv], "texture": 0} for f, uv in bx["uv"].items()},
            })
            kids.append(euid)
        grp_kids[nm] = kids

    def tree(nm):
        return {"name": nm, "uuid": nuuids[nm], "origin": [0, 0, 0], "rotation": [0, 0, 0],
                "children": grp_kids[nm] + [tree(c) for c, cn in nodes.items() if cn["parent"] == nm], "isOpen": True}

    return {
        "meta": {"format_version": "4.10", "model_format": "free", "box_uv": False},
        "name": aid, "resolution": {"width": size, "height": size},
        "elements": elements, "outliner": [tree("root")],
        "textures": [{"name": f"{aid}.png", "id": "0", "uuid": _uid(f"{aid}:tex:0"), "mode": "bitmap", "source": b64}],
    }


def main():
    batch = sys.argv[sys.argv.index("--batch") + 1] if "--batch" in sys.argv else "all"
    for d in (BB_DIR, FIG_DIR, TEX_DIR, PART_TEX_DIR, TRAIL_SPEC_DIR):
        d.mkdir(parents=True, exist_ok=True)

    # Snapshot SHA-256 of the 6 approved prototypes so we prove byte-for-byte preservation!
    ap = json.loads(APPROVED_JSON.read_bytes())
    ready_hashes = {}
    for x in ap["ready_3d"]:
        for fk, rel in x["files"].items():
            if isinstance(rel, str) and (ROOT / rel).exists():
                ready_hashes[rel] = _sha256(ROOT / rel)
            elif isinstance(rel, list):
                for rp in rel:
                    if (ROOT / rp).exists():
                        ready_hashes[rp] = _sha256(ROOT / rp)

    man = json.loads(MAN_PATH.read_bytes()) if MAN_PATH.exists() else {
        "schema": 1, "status": "IN_PROGRESS", "base_sha": "110f241",
        "approved_6_baseline_sha256": ready_hashes, "assets": {},
    }

    c1 = batch_c1_specs()
    c2 = batch_c2_specs()
    all_3d = []
    if batch in ("C1", "all"):
        all_3d.extend(("C1", s) for s in c1)
    if batch in ("C2", "all"):
        all_3d.extend(("C2", s) for s in c2)
    if batch in ("C3", "all"):
        for ts in TRAIL_SPECS:
            if ts["medium"] == "mesh_draft":
                all_3d.append(("C3", {
                    "id": ts["id"], "code": ts["code"], "name_ru": ts["name_ru"], "category": "trails", "socket": "root",
                    "medium": "mesh_draft", "why": ts["why"],
                    "class_offsets": {"default": [0, 0, 0], "warrior": [0, 0, 0], "ranger": [0, 0, 0], "mage": [0, 0, 0], "priest": [0, 0, 0]},
                    "nodes": _mesh_trail_nodes(ts),
                }))

    for btag, spec in all_3d:
        aid = spec["id"]
        nodes = spec["nodes"]
        tex_img, em_img = pack_atlas(aid, nodes, size=128, px_per_unit=2.0)
        tex_p = TEX_DIR / f"{aid}.png"
        tex_img.save(tex_p, optimize=True)
        has_em = False
        if em_img is not None:
            em_img.save(TEX_DIR / f"{aid}_emissive.png", optimize=True)
            has_em = True

        exp_nodes, bcnt = {}, 0
        for nm, n in nodes.items():
            bxs = []
            for bx in n["boxes"]:
                bcnt += 1
                bxs.append({"center": bx["center"], "size": bx["size"], "rotation": bx["rotation"], "uv": bx["uv"]})
            exp_nodes[nm] = {"parent": n["parent"], "offset": n["offset"], "rotation": n["rotation"], "boxes": bxs}

        fig = {
            "id": f"lastcitadel:cosmetics_drafts/{aid}", "code": spec["code"], "name_ru": spec["name_ru"],
            "category": spec["category"], "socket": spec["socket"], "draft": True, "units": 16, "atlas": [128, 128],
            "texture": f"lastcitadel:textures/entity/cosmetics_drafts/{aid}.png",
            "emissive_texture": f"lastcitadel:textures/entity/cosmetics_drafts/{aid}_emissive.png" if has_em else None,
            "class_offsets": spec["class_offsets"], "nodes": exp_nodes,
        }
        fig_p = FIG_DIR / f"{aid}.json"
        fig_p.write_text(json.dumps(fig, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        bb_p = BB_DIR / f"{aid}.bbmodel"
        bb_p.write_text(json.dumps(_export_bbmodel(aid, nodes, tex_img), ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

        man["assets"][aid] = {
            "batch": btag, "code": spec["code"], "id": aid, "name_ru": spec["name_ru"],
            "category": spec["category"], "socket": spec["socket"],
            "medium": spec.get("medium", "mesh_draft"), "why": spec.get("why", "Полноценная черновая 3D-геометрия."),
            "nodes": len(exp_nodes), "boxes": bcnt, "tris": bcnt * 12, "has_emissive": has_em,
            "status": "DRAFT_3D_READY",
            "files": {
                "bbmodel": f"art/cosmetics/drafts/{aid}.bbmodel",
                "blend": f"art/cosmetics/drafts/{aid}.blend",
                "figure_json": f"src/main/resources/assets/lastcitadel/figures/cosmetics_drafts/{aid}.json",
                "texture": f"src/main/resources/assets/lastcitadel/textures/entity/cosmetics_drafts/{aid}.png",
                "render": f"docs/handoff/cosmetics_drafts/{aid}.webp",
            },
            "sha256": {"bbmodel": _sha256(bb_p), "figure_json": _sha256(fig_p), "texture": _sha256(tex_p)},
        }

    # Decal & particle trails (15 of 18)
    if batch in ("C3", "all"):
        for ts in TRAIL_SPECS:
            if ts["medium"] == "mesh_draft":
                continue
            aid = ts["id"]
            ptex = PART_TEX_DIR / f"{aid}.png"
            _draw_decal_or_particle_png(ts, ptex)
            spec_out = {
                "id": f"lastcitadel:cosmetics_drafts/{aid}", "code": ts["code"], "name_ru": ts["name_ru"],
                "medium": ts["medium"], "socket": "root", "draft": True, "rationale": ts["why"],
                "texture": f"lastcitadel:textures/particle/cosmetics_drafts/{aid}.png",
                "sprite_grid": [2, 2] if ts["medium"] == "particle_draft" else [1, 1],
                "spawn_per_step": 3 if ts["medium"] == "particle_draft" else 1,
                "lifetime_sec": 1.6 if ts["medium"] == "decal_draft" else 1.2,
                "scale_blocks": 0.42 if ts["medium"] == "decal_draft" else 0.18,
                "gravity": -0.04 if ts["medium"] == "particle_draft" else 0.0,
                "limitations": "Требуется подключение Particle/Decal рендерера при будущей интеграции.",
            }
            sp_p = TRAIL_SPEC_DIR / f"{aid}.json"
            sp_p.write_text(json.dumps(spec_out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

            # Also save an editable flat-quad .bbmodel for decals/preview cards
            qnodes = {
                "root": {"parent": None, "offset": [0, 0, 0], "rotation": [0, 0, 0], "boxes": []},
                "quad": {"parent": "root", "offset": [0, 0.25 if ts["medium"] == "decal_draft" else 6.0, 5.0], "rotation": [0, 0, 0], "boxes": [
                    {"center": [0, 0, 0], "size": [10.0, 0.25, 10.0] if ts["medium"] == "decal_draft" else [8.0, 8.0, 0.25],
                     "rotation": [0, 0, 0], "uv": {f: [0, 0, 128 if ts["medium"] == "particle_draft" else 64, 128 if ts["medium"] == "particle_draft" else 64]
                                                   for f in ("north", "south", "east", "west", "up", "down")}},
                ]},
            }
            pimg = Image.open(ptex).convert("RGBA")
            bb_p = BB_DIR / f"{aid}.bbmodel"
            bb_p.write_text(json.dumps(_export_bbmodel(aid, qnodes, pimg, size=pimg.width), ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

            man["assets"][aid] = {
                "batch": "C3", "code": ts["code"], "id": aid, "name_ru": ts["name_ru"],
                "category": "trails", "socket": "root", "medium": ts["medium"], "why": ts["why"],
                "status": "DRAFT_EFFECT_READY",
                "files": {
                    "bbmodel": f"art/cosmetics/drafts/{aid}.bbmodel",
                    "blend": f"art/cosmetics/drafts/{aid}.blend",
                    "spec_json": f"src/main/resources/assets/lastcitadel/cosmetics_drafts/trails/{aid}.json",
                    "texture": f"src/main/resources/assets/lastcitadel/textures/particle/cosmetics_drafts/{aid}.png",
                    "render": f"docs/handoff/cosmetics_drafts/{aid}.webp",
                },
                "sha256": {"bbmodel": _sha256(bb_p), "spec_json": _sha256(sp_p), "texture": _sha256(ptex)},
            }

    MAN_PATH.write_text(json.dumps(man, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"COSMETICS DRAFTS EXPORTED (batch={batch}); total in manifest={len(man['assets'])} / 46")


if __name__ == "__main__":
    main()
