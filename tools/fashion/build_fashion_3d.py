"""Export real editable 3D draft assets for FASHION-R02 (all 240 concepts):
  - art/fashion/sources/<id>.bbmodel (Blockbench 4.10, embedded 128x128 PNG, named bone groups)
  - src/main/resources/assets/lastcitadel/figures/fashion/<id>.json (C-R05 compatible contract)
  - src/main/resources/assets/lastcitadel/textures/entity/fashion/<id>.png (128x128 pixel atlas)
  - docs/fashion/draft_index.json (semantic nodes, slots, offsets, exact collision/polish audit)

Usage:
  python -B tools/fashion/build_fashion_3d.py [--batch priority|F01|F02|...|F16|all]
"""
from __future__ import annotations

import base64
import hashlib
import io
import json
import sys
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))

from voxel_render import build_item_boxes
from fabric_atlas import pack_fashion_atlas, detect_fabric

CATALOG_PATH = ROOT / "docs/fashion/catalog.json"
TEX_DIR = ROOT / "src/main/resources/assets/lastcitadel/textures/entity/fashion"
FIG_DIR = ROOT / "src/main/resources/assets/lastcitadel/figures/fashion"
BB_DIR = ROOT / "art/fashion/sources"
IDX_PATH = ROOT / "docs/fashion/draft_index.json"


def _uid(seed: str) -> str:
    return str(uuid.uuid5(uuid.NAMESPACE_DNS, f"lastcitadel.fashion.{seed}"))


def _sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _semantic_bone(cat: str, slot: str, cx: float, cy: float, cz: float, sx: float, sy: float, sz: float) -> str:
    if cat in ("track_pants", "jeans", "cargo_tech"):
        if cy >= 11.8 and sx > 6.5:
            return "waistband"
        return "leg_r" if cx < -0.5 else ("leg_l" if cx > 0.5 else "waist_trim")
    if cat == "footwear":
        side = "r" if cx < 0 else "l"
        return f"sole_{side}" if cy <= 2.2 else f"boot_{side}"
    if cat == "headwear":
        return "brim_front" if cz < -3.5 else "head_shell"
    if cat == "face_neck":
        if cy < 20.5 and abs(cx) > 3.5:
            return "arm_r" if cx < 0 else "arm_l"
        if cy < 24.5:
            return "neck_scarf"
        return "face_piece"
    if cat == "bags_belts":
        if cy < 14.0:
            return "waist_belt"
        if cz > 2.2:
            return "back_pack"
        return "chest_sling" if cz < -1.8 else "straps"
    if cat == "jewelry":
        if cy > 25.0:
            return "face_pierce"
        if abs(cx) > 4.0 and cy < 18.0:
            return "wrist_r" if cx < 0 else "wrist_l"
        return "neck_chain"
    if cat == "coats_trenches":
        if cy > 24.2:
            return "collar_hood"
        if cy < 9.5:
            return "hem_panel_r" if cx < -0.2 else ("hem_panel_l" if cx > 0.2 else "hem_core")
        if cx < -5.8:
            return "sleeve_r"
        if cx > 5.8:
            return "sleeve_l"
        return "coat_body"
    if cat == "avant_garde":
        if cy > 23.8:
            return "sculpt_collar"
        if cy < 11.5:
            return "lower_sculpt"
        if cx < -5.5:
            return "sculpt_r"
        if cx > 5.5:
            return "sculpt_l"
        return "torso_core"
    # jackets / track tops / hoodies / tees / puffers / diy
    if cy > 24.4:
        return "collar_hood"
    if cx < -5.4:
        return "sleeve_r"
    if cx > 5.4:
        return "sleeve_l"
    return "torso_body"


def _group_into_nodes(it: dict) -> dict:
    raw = build_item_boxes(it)
    nodes = {"root": {"parent": None, "offset": [0.0, 0.0, 0.0], "rotation": [0.0, 0.0, 0.0], "boxes": []}}
    grouped: dict[str, list] = {}
    for bx, by, bz, sx, sy, sz, rgb, alpha, _ol in raw:
        # Clamp tiny thicknesses >= 0.14 so zero degenerate faces in Blender QA
        sx = max(0.14, round(sx, 3))
        sy = max(0.14, round(sy, 3))
        sz = max(0.14, round(sz, 3))
        bn = _semantic_bone(it["category"], it["slot"], bx, by, bz, sx, sy, sz)
        grouped.setdefault(bn, []).append({
            "center": [round(bx, 3), round(by, 3), round(bz, 3)],
            "size": [sx, sy, sz],
            "rotation": [0.0, 0.0, 0.0],
            "color": tuple(rgb),
            "alpha": int(alpha),
            "fabric": "",
        })
    # Clean semantic bone parent hierarchy (always rooted at 'root')
    for bn, bxs in grouped.items():
        nodes[bn] = {
            "parent": "root",
            "offset": [0.0, 0.0, 0.0],
            "rotation": [0.0, 0.0, 0.0],
            "boxes": bxs,
        }
    return nodes


def _compute_class_offsets(it: dict) -> dict:
    cat = it["category"]
    if cat == "headwear":
        return {"default": [0, 0, 0], "warrior": [0, 0.5, -0.4], "ranger": [0, 0.6, 0.0], "mage": [0, -2.6, 0.0], "priest": [0, 0.5, 0.0]}
    if cat == "face_neck":
        kd = it["params"].get("kind", "visor")
        if kd in ("visor", "shades", "mask", "resp"):
            return {"default": [0, 0, 0], "warrior": [0, 0.2, -1.6], "ranger": [0, -0.3, -2.2], "mage": [0, -2.0, -0.2], "priest": [0, 0.3, -1.1]}
        return {"default": [0, 0, 0], "warrior": [0, 0.4, 0.0], "ranger": [0, 0.3, 0.0], "mage": [0, 0.0, 0.0], "priest": [0, 0.3, 0.0]}
    if cat == "bags_belts":
        return {"default": [0, 0, 0], "warrior": [0, 0.4, 0.8], "ranger": [0, 0.2, 0.5], "mage": [0, 0.0, 0.3], "priest": [0, 0.2, 0.6]}
    return {"default": [0, 0, 0], "warrior": [0, 0.0, 0.0], "ranger": [0, 0.0, 0.0], "mage": [0, 0.0, 0.0], "priest": [0, 0.0, 0.0]}


def _bbox_from_nodes(nodes: dict):
    xs, ys, zs = [], [], []
    for n in nodes.values():
        for b in n["boxes"]:
            cx, cy, cz = b["center"]
            hx, hy, hz = b["size"][0] * 0.5, b["size"][1] * 0.5, b["size"][2] * 0.5
            xs.extend([cx - hx, cx + hx])
            ys.extend([cy - hy, cy + hy])
            zs.extend([cz - hz, cz + hz])
    if not xs:
        return [0, 0, 0], [0, 0, 0]
    return [round(min(xs), 2), round(min(ys), 2), round(min(zs), 2)], [round(max(xs), 2), round(max(ys), 2), round(max(zs), 2)]


def _audit_collisions(it: dict, bmin: list, bmax: list) -> tuple[list[str], list[str]]:
    cols, polish = [], []
    slot = it["slot"]
    cat = it["category"]
    # Real numerical checks against verified C-R05 class bounds
    if bmax[0] > 11.5 or bmin[0] < -11.5:
        cols.append("Широкий силуэт (|X|>11.5): проверить пересечение с тетивой Следопыта и полями шляпы Мага.")
    if bmax[2] > 5.6:
        cols.append(f"Спинной выступ Z={bmax[2]}: на Воине (меч Z=10.66) и Следопыте (колчан Z=8.72) нужен hide_back_gear.")
    if bmin[2] < -6.2 and bmax[1] > 23.0:
        cols.append(f"Передний выступ головы/груди Z={bmin[2]}: проверить зазор с капюшоном Следопыта (Z=-6.64) и книгой Жреца.")
    if slot == "legs" and (bmax[0] - bmin[0]) > 12.0:
        cols.append("Широкие штанины: у Воина низ щита опускается до Y=1.97; у Мага/Жреца нижняя пола мантии перекрывает верх брюк.")
    if cat == "coats_trenches" and bmin[1] < 5.0:
        cols.append("Длинный подол (<Y=5): нужен сплит на 4 панели и ограничение маха ног при беге.")
    if cat == "footwear" and bmax[1] > 6.5:
        cols.append("Высокое голенище (>Y=6.5): скрывать внутреннюю часть голени (skin cull) и стыковать с puddle-штанами.")
    if cat == "headwear" or (cat == "face_neck" and it["params"].get("kind") in ("visor", "shades", "mask", "resp")):
        cols.append("Требуется режим hide_helmet (Воин/Жрец) или замена шляпы (Маг) при надевании.")

    # Honest polish checklist for senior 3D artists ("Доты")
    polish.append("Доработать органические складки ткани, фаски и асимметрию сверх черновой блочной болванки.")
    if cat in ("track_pants", "jeans", "cargo_tech", "coats_trenches", "avant_garde"):
        polish.append("Добавить кости колена/голени (thigh_l/r, shin_l/r) и весовую привязку под анимацию ходьбы и бега.")
    elif cat in ("leather_denim_jkt", "track_jackets", "hoodies_zips", "tees_knits", "puffers_bombers", "diy_subculture"):
        polish.append("Привязать рукава к upper/lower arm костям C-R05 и доработать швы проймы.")
    polish.append("Уточнить финальный пиксельный атлас (потёртости, строчки, логотипы-заменители, emissive где нужно) под свет Tidewatch.")
    return cols, polish


def _export_bbmodel(aid: str, nodes: dict, tex_img, size: int = 128) -> dict:
    buf = io.BytesIO()
    tex_img.save(buf, format="PNG")
    b64 = "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")
    elements, outliner_kids = [], {}
    node_uuids = {nm: _uid(f"{aid}:node:{nm}") for nm in nodes}
    for nm, n in nodes.items():
        grp_elems = []
        for i, bx in enumerate(n["boxes"]):
            cx, cy, cz = bx["center"]
            sx, sy, sz = bx["size"]
            euid = _uid(f"{aid}:box:{nm}:{i}")
            faces = {f: {"uv": [int(v) for v in uv], "texture": 0} for f, uv in bx["uv"].items()}
            elements.append({
                "type": "cube",
                "uuid": euid,
                "name": f"{nm}_{i:03d}",
                "origin": [cx, cy, cz],
                "rotation": bx["rotation"],
                "from": [round(cx - sx * 0.5, 3), round(cy - sy * 0.5, 3), round(cz - sz * 0.5, 3)],
                "to": [round(cx + sx * 0.5, 3), round(cy + sy * 0.5, 3), round(cz + sz * 0.5, 3)],
                "faces": faces,
            })
            grp_elems.append(euid)
        outliner_kids[nm] = grp_elems

    def build_tree(nm: str):
        kids = list(outliner_kids[nm]) + [build_tree(c) for c, cn in nodes.items() if cn["parent"] == nm]
        return {"name": nm, "uuid": node_uuids[nm], "origin": [0, 0, 0], "rotation": [0, 0, 0], "children": kids, "isOpen": True}

    return {
        "meta": {"format_version": "4.10", "model_format": "free", "box_uv": False},
        "name": aid,
        "resolution": {"width": size, "height": size},
        "elements": elements,
        "outliner": [build_tree("root")],
        "textures": [{"name": f"{aid}.png", "id": "0", "uuid": _uid(f"{aid}:tex:0"), "mode": "bitmap", "source": b64}],
    }


def main():
    batch = "all"
    if "--batch" in sys.argv:
        batch = sys.argv[sys.argv.index("--batch") + 1]

    for d in (TEX_DIR, FIG_DIR, BB_DIR):
        d.mkdir(parents=True, exist_ok=True)

    cat = json.loads(CATALOG_PATH.read_bytes())
    all_items = cat["concepts"]
    if batch == "priority":
        sel = [c for c in all_items if c["priority_3d"]]
    elif batch == "all":
        sel = all_items
    else:
        sel = [c for c in all_items if c["code"].startswith(batch + "-")]

    # Merge into existing draft_index.json so partial batch runs accumulate cleanly!
    idx_data = json.loads(IDX_PATH.read_bytes()) if IDX_PATH.exists() else {"schema": 1, "units": 16, "atlas": [128, 128], "models": {}}

    for it in sel:
        aid = it["id"]
        if "--skip-existing" in sys.argv and aid in idx_data["models"] and (BB_DIR / f"{aid}.bbmodel").exists():
            continue
        nodes = _group_into_nodes(it)
        tex_img = pack_fashion_atlas(aid, nodes, it["material"], size=128, px_per_unit=2.0)
        tex_path = TEX_DIR / f"{aid}.png"
        tex_img.save(tex_path, optimize=True)

        # Strip authoring-only keys from figure JSON
        exp_nodes = {}
        box_cnt = 0
        for nm, n in nodes.items():
            bxs = []
            for bx in n["boxes"]:
                box_cnt += 1
                bxs.append({"center": bx["center"], "size": bx["size"], "rotation": bx["rotation"], "uv": bx["uv"]})
            exp_nodes[nm] = {"parent": n["parent"], "offset": n["offset"], "rotation": n["rotation"], "boxes": bxs}

        offsets = _compute_class_offsets(it)
        fig = {
            "id": f"lastcitadel:fashion/{aid}",
            "code": it["code"],
            "name_ru": it["name_ru"],
            "category": it["category"],
            "slot": it["slot"],
            "draft": True,
            "units": 16,
            "atlas": [128, 128],
            "texture": f"lastcitadel:textures/entity/fashion/{aid}.png",
            "class_offsets": offsets,
            "nodes": exp_nodes,
        }
        fig_path = FIG_DIR / f"{aid}.json"
        fig_path.write_text(json.dumps(fig, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

        bb = _export_bbmodel(aid, nodes, tex_img, size=128)
        bb_path = BB_DIR / f"{aid}.bbmodel"
        bb_path.write_text(json.dumps(bb, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

        bmin, bmax = _bbox_from_nodes(exp_nodes)
        cols, polish = _audit_collisions(it, bmin, bmax)

        idx_data["models"][aid] = {
            "num": it["num"],
            "code": it["code"],
            "id": aid,
            "name_ru": it["name_ru"],
            "category": it["category"],
            "slot": it["slot"],
            "priority_3d": it["priority_3d"],
            "status": "DRAFT_3D_READY",
            "nodes": len(exp_nodes),
            "boxes": box_cnt,
            "tris": box_cnt * 12,
            "bbox_min": bmin,
            "bbox_max": bmax,
            "class_offsets": offsets,
            "collisions": cols,
            "polish_checklist": polish,
            "files": {
                "bbmodel": f"art/fashion/sources/{aid}.bbmodel",
                "blend": f"art/fashion/sources/{aid}.blend",
                "figure_json": f"src/main/resources/assets/lastcitadel/figures/fashion/{aid}.json",
                "texture": f"src/main/resources/assets/lastcitadel/textures/entity/fashion/{aid}.png",
                "render_4view": f"docs/handoff/fashion/renders/{aid}.webp",
                "render_classes": f"docs/handoff/fashion/renders/{aid}_classes.webp" if it["priority_3d"] else None,
            },
            "sha256": {
                "bbmodel": _sha256(bb_path),
                "figure_json": _sha256(fig_path),
                "texture": _sha256(tex_path),
            },
        }

    IDX_PATH.write_text(json.dumps(idx_data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"EXPORTED {len(sel)} fashion 3D drafts (batch={batch}); index total={len(idx_data['models'])} / 240")


if __name__ == "__main__":
    main()
