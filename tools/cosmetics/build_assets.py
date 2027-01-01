"""Build all 8 cosmetic prototypes: atlases, C-R05 figure JSON, NeoForge animations, Blockbench .bbmodel, and manifest."""
from __future__ import annotations

import base64
import io
import json
import math
import uuid
from pathlib import Path
import numpy as np

from atlas import pack_atlas
from specs import all_prototypes
from specs_extra import extra_prototypes

ROOT = Path(__file__).resolve().parents[2]
TEX_DIR = ROOT / "src/main/resources/assets/lastcitadel/textures/entity/cosmetics"
FIG_DIR = ROOT / "src/main/resources/assets/lastcitadel/figures/cosmetics"
ANIM_DIR = ROOT / "src/main/resources/assets/lastcitadel/neoforge/animations/entity/cosmetics"
BB_DIR = ROOT / "art/cosmetics/sources"
DOCS_DIR = ROOT / "docs/cosmetics"


def _uid(seed: str) -> str:
    return str(uuid.uuid5(uuid.NAMESPACE_DNS, f"lastcitadel.cosmetics.{seed}"))


def _rot_x(a):
    r = math.radians(a); c, s = math.cos(r), math.sin(r)
    return np.array([[1, 0, 0, 0], [0, c, -s, 0], [0, s, c, 0], [0, 0, 0, 1]], dtype=float)


def _rot_y(a):
    r = math.radians(a); c, s = math.cos(r), math.sin(r)
    return np.array([[c, 0, s, 0], [0, 1, 0, 0], [-s, 0, c, 0], [0, 0, 0, 1]], dtype=float)


def _rot_z(a):
    r = math.radians(a); c, s = math.cos(r), math.sin(r)
    return np.array([[c, -s, 0, 0], [s, c, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]], dtype=float)


def _trans(v):
    m = np.eye(4); m[:3, 3] = v; return m


def _node_world_mats(nodes):
    mats = {}
    def get(nm):
        if nm in mats:
            return mats[nm]
        n = nodes[nm]
        pm = get(n["parent"]) if n["parent"] else np.eye(4)
        rx, ry, rz = n["rotation"]
        lm = _trans(n["offset"]) @ _rot_z(rz) @ _rot_y(ry) @ _rot_x(rx)
        mats[nm] = pm @ lm
        return mats[nm]
    for nm in nodes:
        get(nm)
    return mats


def _bbox_world(nodes):
    mats = _node_world_mats(nodes)
    pts = []
    for nm, n in nodes.items():
        m = mats[nm]
        for b in n["boxes"]:
            hx, hy, hz = [s * 0.5 for s in b["size"]]
            c = np.array([[sx * hx, sy * hy, sz * hz, 1.0] for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)])
            rx, ry, rz = b["rotation"]
            bm = _trans(b["center"]) @ _rot_z(rz) @ _rot_y(ry) @ _rot_x(rx)
            w = (m @ bm @ c.T).T[:, :3]
            pts.append(w)
    ap = np.vstack(pts)
    return ap.min(axis=0).tolist(), ap.max(axis=0).tolist()


def _export_bbmodel(proto, tex_img, size=128):
    aid = proto["id"]
    nodes = proto["nodes"]
    buf = io.BytesIO()
    tex_img.save(buf, format="PNG")
    b64 = "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")

    # Blockbench stores cumulative origins for nested groups (matching C-R04 export convention)
    origins = {}
    def get_origin(nm):
        if nm in origins:
            return origins[nm]
        n = nodes[nm]
        po = np.array(get_origin(n["parent"])) if n["parent"] else np.zeros(3)
        origins[nm] = (po + np.array(n["offset"])).tolist()
        return origins[nm]
    for nm in nodes:
        get_origin(nm)

    elements = []
    children_map = {nm: [] for nm in nodes}
    node_uuids = {nm: _uid(f"{aid}:node:{nm}") for nm in nodes}
    group_children = {nm: [] for nm in nodes}

    for nm, n in nodes.items():
        if n["parent"]:
            children_map[n["parent"]].append(nm)
        ox, oy, oz = origins[nm]
        for i, b in enumerate(n["boxes"]):
            cx, cy, cz = b["center"]
            sx, sy, sz = b["size"]
            euid = _uid(f"{aid}:box:{nm}:{i}")
            faces = {f: {"uv": [int(v) for v in uv], "texture": 0} for f, uv in b["uv"].items()}
            elements.append({
                "type": "cube",
                "uuid": euid,
                "name": f"{nm}_{i:03d}",
                "origin": [round(ox + cx, 3), round(oy + cy, 3), round(oz + cz, 3)],
                "rotation": b["rotation"],
                "from": [round(ox + cx - sx * 0.5, 3), round(oy + cy - sy * 0.5, 3), round(oz + cz - sz * 0.5, 3)],
                "to": [round(ox + cx + sx * 0.5, 3), round(oy + cy + sy * 0.5, 3), round(oz + cz + sz * 0.5, 3)],
                "faces": faces,
            })
            group_children[nm].append(euid)

    def build_outliner(nm):
        n = nodes[nm]
        ox, oy, oz = origins[nm]
        kids = list(group_children[nm]) + [build_outliner(c) for c in children_map[nm]]
        return {
            "name": nm,
            "uuid": node_uuids[nm],
            "origin": [round(ox, 3), round(oy, 3), round(oz, 3)],
            "rotation": n["rotation"],
            "children": kids,
            "isOpen": True,
        }

    roots = [nm for nm, n in nodes.items() if n["parent"] is None]
    bb = {
        "meta": {"format_version": "4.10", "model_format": "free", "box_uv": False},
        "name": aid,
        "resolution": {"width": size, "height": size},
        "elements": elements,
        "outliner": [build_outliner(r) for r in roots],
        "textures": [{
            "name": f"{aid}.png",
            "id": "0",
            "uuid": _uid(f"{aid}:tex:0"),
            "mode": "bitmap",
            "source": b64,
        }],
    }
    return bb


def main():
    for d in (TEX_DIR, FIG_DIR, ANIM_DIR, BB_DIR, DOCS_DIR):
        d.mkdir(parents=True, exist_ok=True)

    manifest = {"schema": 1, "units": 16, "atlas": [128, 128], "prototypes": []}
    for proto in (all_prototypes() + extra_prototypes()):
        aid = proto["id"]
        nodes = proto["nodes"]
        tex_img, em_img = pack_atlas(aid, nodes, size=128, px_per_unit=2.0)

        tex_path = TEX_DIR / f"{aid}.png"
        tex_img.save(tex_path, optimize=True)
        has_em = False
        if em_img is not None:
            em_img.save(TEX_DIR / f"{aid}_emissive.png", optimize=True)
            has_em = True

        # Strip authoring-only keys ('mat', 'face_mats') from runtime figure export
        export_nodes = {}
        box_count = 0
        for nm, n in nodes.items():
            boxes_out = []
            for b in n["boxes"]:
                box_count += 1
                boxes_out.append({
                    "center": b["center"],
                    "size": b["size"],
                    "rotation": b["rotation"],
                    "uv": b["uv"],
                })
            export_nodes[nm] = {
                "parent": n["parent"],
                "offset": n["offset"],
                "rotation": n["rotation"],
                "boxes": boxes_out,
            }

        fig = {
            "id": f"lastcitadel:cosmetics/{aid}",
            "concept_id": proto["concept_id"],
            "name_ru": proto["name_ru"],
            "category": proto["category"],
            "rarity": proto["rarity"],
            "socket": proto["socket"],
            "animated": proto["animated"],
            "units": 16,
            "atlas": [128, 128],
            "texture": f"lastcitadel:textures/entity/cosmetics/{aid}.png",
            "emissive_texture": f"lastcitadel:textures/entity/cosmetics/{aid}_emissive.png" if has_em else None,
            "class_offsets": proto["class_offsets"],
            "nodes": export_nodes,
        }
        (FIG_DIR / f"{aid}.json").write_text(json.dumps(fig, ensure_ascii=False, indent=2), encoding="utf-8")

        anim_clips = {}
        if proto["animations"]:
            adir = ANIM_DIR / aid
            adir.mkdir(parents=True, exist_ok=True)
            for clip_name, clip_data in proto["animations"].items():
                # NeoForge KeyframeAnimations.posVec inverts Y relative to model +Y-up (matching C-R05 studio.py).
                out_anims = []
                for ch in clip_data["animations"]:
                    if ch["target"] == "minecraft:position":
                        out_anims.append({
                            "bone": ch["bone"],
                            "target": ch["target"],
                            "keyframes": [
                                {"timestamp": kf["timestamp"],
                                 "target": [kf["target"][0], -kf["target"][1], kf["target"][2]],
                                 "interpolation": kf["interpolation"]}
                                for kf in ch["keyframes"]
                            ],
                        })
                    else:
                        out_anims.append(ch)
                out_clip = {"length": clip_data["length"], "loop": clip_data["loop"], "animations": out_anims}
                (adir / f"{clip_name}.json").write_text(json.dumps(out_clip, indent=2), encoding="utf-8")
                anim_clips[clip_name] = {"length": out_clip["length"], "loop": out_clip["loop"],
                                         "channels": len(out_clip["animations"])}

        bb = _export_bbmodel(proto, tex_img, size=128)
        (BB_DIR / f"{aid}.bbmodel").write_text(json.dumps(bb, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

        bmin, bmax = _bbox_world(export_nodes)
        dims = [round(bmax[i] - bmin[i], 2) for i in range(3)]
        manifest["prototypes"].append({
            "id": aid,
            "concept_id": proto["concept_id"],
            "name_ru": proto["name_ru"],
            "category": proto["category"],
            "rarity": proto["rarity"],
            "socket": proto["socket"],
            "animated": proto["animated"],
            "nodes": len(export_nodes),
            "boxes": box_count,
            "tris": box_count * 12,
            "has_emissive": has_em,
            "bbox_min": [round(v, 2) for v in bmin],
            "bbox_max": [round(v, 2) for v in bmax],
            "dimensions_u": dims,
            "dimensions_blocks": [round(v / 16.0, 3) for v in dims],
            "animations": anim_clips,
            "class_offsets": proto["class_offsets"],
        })
        print(f"BUILT {aid:26s} nodes={len(export_nodes):2d} boxes={box_count:2d} tris={box_count*12:3d} "
              f"em={str(has_em):5s} anim={list(anim_clips.keys())} dims_u={dims}")

    (DOCS_DIR / "prototypes_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nDONE: {len(manifest['prototypes'])} prototypes exported.")


if __name__ == "__main__":
    main()
