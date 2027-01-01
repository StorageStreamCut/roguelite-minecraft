"""8 original dark-fantasy cosmetic prototypes in LastCitadel C-R05 rig format (16 u/block, +Y up, -Z forward)."""
from __future__ import annotations

import math


def _box(center, size, mat, rot=(0, 0, 0), face_mats=None):
    b = {"center": [round(float(v), 3) for v in center],
         "size": [round(float(v), 3) for v in size],
         "rotation": [round(float(v), 3) for v in rot],
         "mat": mat}
    if face_mats:
        b["face_mats"] = face_mats
    return b


def _node(parent, offset=(0, 0, 0), rot=(0, 0, 0), boxes=None):
    return {
        "parent": parent,
        "offset": [round(float(v), 3) for v in offset],
        "rotation": [round(float(v), 3) for v in rot],
        "boxes": boxes if boxes else [],
    }


def _kf(t, target):
    return {"timestamp": round(float(t), 5), "target": [round(float(v), 4) for v in target], "interpolation": "minecraft:linear"}


def _sample_clip(length, loop, bone_funcs, samples=25):
    anims = []
    for (bone, target), fn in bone_funcs.items():
        kfs = []
        for i in range(samples):
            t = (length * i) / (samples - 1)
            kfs.append(_kf(t, fn(t)))
        anims.append({"bone": bone, "target": f"minecraft:{target}", "keyframes": kfs})
    return {"length": round(float(length), 3), "loop": bool(loop), "animations": anims}


# ---------------------------------------------------------------------------
# 1. LC-CLK-01: Ashen Tidewatch Mantle (animated asymmetric heavy watch cloak)
# ---------------------------------------------------------------------------
def build_ashen_watch_cloak():
    nodes = {}
    nodes["root"] = _node(None, (0, 0, 0))
    # Shoulder yoke / high stiff storm collar curving cleanly behind neck
    nodes["collar_yoke"] = _node("root", (0, 22.8, 0.0), (0, 0, 0), [
        # High notched back collar plates
        _box((0, 1.8, 5.2), (9.8, 4.4, 1.3), "navy_cloth", (-14, 0, 0), {"south": "crimson_trim", "north": "crimson_trim"}),
        _box((-4.6, 1.6, 3.8), (1.8, 3.8, 4.4), "navy_cloth", (-10, 14, -8)),
        _box((4.6, 1.6, 3.8), (1.8, 3.8, 4.4), "navy_cloth", (-10, -14, 8)),
        # Rolled dark leather rim along top collar edge
        _box((0, 3.7, 5.75), (10.3, 0.85, 1.05), "leather", (-14, 0, 0)),
        # Asymmetric left shoulder mantle wrap (heavier side!)
        _box((5.2, 0.6, 2.2), (6.4, 1.5, 9.0), "navy_cloth", (0, 4, 10), {"down": "crimson_trim"}),
        _box((7.3, -1.2, 1.8), (2.4, 4.2, 7.6), "navy_cloth", (0, 5, 16)),
        # Bronze storm-clasp medallion & locking pin on left front chest
        _box((3.9, 0.2, -5.2), (2.6, 2.6, 0.9), "bronze", (0, 0, 14)),
        _box((4.0, 0.2, -5.7), (1.0, 1.0, 0.5), "iron", (0, 0, 45)),
        # Lighter right shoulder leather strap + iron clasp
        _box((-4.9, 0.5, 1.4), (4.6, 1.25, 7.6), "navy_cloth", (0, -4, -10)),
        _box((-3.8, 0.1, -5.0), (1.9, 1.9, 0.7), "iron", (0, 0, 0)),
        # Breast chain links arching across front collar
        _box((-1.9, -0.35, -5.3), (2.2, 0.5, 0.45), "bronze", (0, 0, -12)),
        _box((0.0, -0.65, -5.5), (2.1, 0.5, 0.45), "iron", (0, 0, 0)),
        _box((1.9, -0.35, -5.3), (2.2, 0.5, 0.45), "bronze", (0, 0, 12)),
    ])
    # Articulated hanging mantle segments starting behind class back/quiver zone
    nodes["cloak_upper"] = _node("collar_yoke", (0, 0.6, 6.4), (10, 0, 0), [
        _box((0.2, -3.5, 0.35), (12.8, 7.4, 1.0), "navy_cloth", (0, 0, 0), {"north": "crimson_trim"}),
        _box((6.3, -3.9, 0.05), (2.0, 7.0, 1.2), "navy_cloth", (0, -16, 4)),
        _box((-5.9, -3.4, 0.05), (1.8, 6.2, 1.2), "navy_cloth", (0, 16, -4)),
        # Reinforced bronze rivet bar across upper drape
        _box((0.2, -0.7, 0.9), (10.4, 0.7, 0.45), "leather"),
        _box((-3.9, -0.7, 1.15), (0.85, 0.85, 0.45), "bronze"),
        _box((4.3, -0.7, 1.15), (0.85, 0.85, 0.45), "bronze"),
    ])
    nodes["cloak_mid"] = _node("cloak_upper", (0, -6.9, 0.35), (6, 0, 0), [
        _box((0.35, -3.8, 0.0), (14.4, 7.9, 0.9), "navy_cloth", (0, 0, 0), {"north": "crimson_trim"}),
        # Torn layered overlap panel for depth
        _box((-1.8, -3.2, 0.62), (6.4, 5.6, 0.5), "navy_cloth", (0, 0, -3)),
        _box((3.9, -3.6, 0.60), (4.6, 6.4, 0.5), "crimson_trim", (0, 0, 4)),
        _box((7.1, -3.8, -0.25), (1.8, 7.6, 1.1), "navy_cloth", (0, -18, 5)),
        _box((-6.4, -3.3, -0.25), (1.8, 6.6, 1.1), "navy_cloth", (0, 18, -5)),
    ])
    # Asymmetrical tattered twin-tail hem segments with independent lag
    nodes["tail_l"] = _node("cloak_mid", (4.1, -7.6, 0.0), (5, 0, 2), [
        _box((0.2, -3.2, 0.0), (6.0, 6.6, 0.8), "navy_cloth", (0, 0, 3), {"north": "crimson_trim"}),
        _box((1.3, -7.1, 0.05), (3.4, 3.0, 0.72), "crimson_trim", (0, 0, 6)),
        _box((-1.4, -6.2, 0.0), (2.2, 2.0, 0.7), "navy_cloth", (0, 0, -4)),
    ])
    nodes["tail_r"] = _node("cloak_mid", (-3.8, -7.5, 0.0), (3, 0, -3), [
        _box((-0.1, -2.5, 0.0), (5.2, 5.3, 0.8), "navy_cloth", (0, 0, -4), {"north": "crimson_trim"}),
        _box((-0.8, -5.6, 0.05), (2.6, 2.6, 0.7), "navy_cloth", (0, 0, -7)),
    ])
    nodes["tail_c"] = _node("cloak_mid", (0.2, -7.4, 0.35), (7, 0, 0), [
        _box((0.0, -2.9, 0.0), (3.2, 6.1, 0.72), "crimson_trim", (0, 0, 1)),
        _box((0.1, -6.5, 0.0), (1.6, 2.4, 0.6), "navy_cloth", (0, 0, -3)),
    ])

    def idle_anim():
        w = 2 * math.pi / 4.0
        return _sample_clip(4.0, True, {
            ("cloak_upper", "rotation"): lambda t: (2.6 * math.sin(w * t), 1.4 * math.sin(w * t + 0.5), 0),
            ("cloak_mid", "rotation"): lambda t: (4.8 * math.sin(w * t - 0.85), 2.2 * math.sin(w * t - 0.4), 1.6 * math.sin(w * t)),
            ("tail_l", "rotation"): lambda t: (8.5 * math.sin(w * t - 1.55), 3.0 * math.cos(w * t), 2.6 * math.sin(w * t - 1.1)),
            ("tail_r", "rotation"): lambda t: (7.8 * math.sin(w * t - 1.75), -2.8 * math.cos(w * t), -2.4 * math.sin(w * t - 1.2)),
            ("tail_c", "rotation"): lambda t: (9.5 * math.sin(w * t - 1.6), 1.5 * math.sin(w * t - 0.9), 2.0 * math.cos(w * t - 0.8)),
        }, samples=25)

    def walk_anim():
        w = 2 * math.pi / 1.0
        return _sample_clip(1.0, True, {
            ("cloak_upper", "rotation"): lambda t: (14.0 + 4.0 * math.sin(w * t), 0, 2.5 * math.sin(w * t)),
            ("cloak_mid", "rotation"): lambda t: (11.0 + 6.0 * math.sin(w * t - 0.7), 2.0 * math.cos(w * t), 3.0 * math.sin(w * t - 0.5)),
            ("tail_l", "rotation"): lambda t: (8.0 + 9.0 * math.sin(w * t - 1.3), 0, 4.0 * math.sin(w * t - 1.1)),
            ("tail_r", "rotation"): lambda t: (7.0 + 8.5 * math.sin(w * t - 1.5), 0, -4.0 * math.sin(w * t - 1.2)),
            ("tail_c", "rotation"): lambda t: (10.0 + 10.0 * math.sin(w * t - 1.2), 0, 2.5 * math.cos(w * t)),
        }, samples=17)

    return {
        "id": "ashen_watch_cloak",
        "concept_id": "LC-CLK-01",
        "name_ru": "Плащ Дозорного Шторма",
        "category": "cloak",
        "rarity": "rare",
        "socket": "back",
        "animated": True,
        "nodes": nodes,
        "class_offsets": {
            "default": [0, 0, 0],
            "warrior": [0, 0.8, 5.2],
            "ranger": [0, 0.5, 4.0],
            "mage": [0, 0.3, 2.5],
            "priest": [0, 0.5, 2.6],
        },
        "animations": {"idle": idle_anim(), "walk": walk_anim()},
    }


# ---------------------------------------------------------------------------
# 2. LC-HD-01: Fractured Eclipse Halo (mythic cracked spiked nimbus + shards)
# ---------------------------------------------------------------------------
def build_fractured_eclipse_halo():
    nodes = {}
    nodes["root"] = _node(None, (0, 0, 0))
    # Main floating halo center behind & above head
    nodes["halo_root"] = _node("root", (0, 35.6, 8.2), (8, 0, -5))

    outer_boxes = []
    # 12 segments forming fractured circle (gap at index 1 and 2 -> dramatic upper-right split!)
    R_OUT = 10.2
    for i in range(12):
        if i in (1, 2):
            continue
        ang = math.radians(i * 30.0)
        cx, cy = R_OUT * math.cos(ang), R_OUT * math.sin(ang)
        deg = i * 30.0
        # Slight jagged shift near fracture
        dz = 0.4 if i == 0 else (-0.35 if i == 3 else 0.0)
        outer_boxes.append(_box((cx, cy, dz), (2.0, 6.0, 1.25), "iron", (0, 0, deg)))
        # Spiked ray protruding from every segment
        sp_len = 5.4 if i % 3 == 0 else 3.3
        sp_r = R_OUT + 1.0 + sp_len * 0.45
        sx, sy = sp_r * math.cos(ang), sp_r * math.sin(ang)
        mat = "bronze" if i % 3 == 0 else "blued_steel"
        outer_boxes.append(_box((sx, sy, dz), (sp_len, 1.1 if i % 3 == 0 else 0.82, 0.85), mat, (0, 0, deg)))
    nodes["ring_outer"] = _node("halo_root", (0, 0, 0), (0, 0, 0), outer_boxes)

    inner_boxes = []
    R_IN = 6.9
    for i in range(10):
        if i == 7:
            continue
        ang = math.radians(i * 36.0 + 14.0)
        cx, cy = R_IN * math.cos(ang), R_IN * math.sin(ang)
        inner_boxes.append(_box((cx, cy, -0.55), (1.05, 4.65, 0.78), "bronze", (0, 0, i * 36.0 + 14.0)))
    nodes["ring_inner"] = _node("halo_root", (0, 0, 0), (0, 0, 0), inner_boxes)

    # Obsidian eclipse core crescent + tiny recessed amber fracture ember
    nodes["eclipse_core"] = _node("halo_root", (0.5, 0.5, -0.9), (0, 0, 12), [
        _box((0, 0, 0), (4.8, 4.8, 0.9), "obsidian", (0, 0, 45)),
        _box((-1.6, 1.6, 0.3), (2.2, 2.2, 0.8), "obsidian", (0, 0, 20)),
        _box((1.5, -1.5, -0.15), (1.35, 3.4, 0.65), "ember_glass", (0, 0, -32)),
    ])

    # 3 floating broken shards orbiting asymmetrically near the gap
    nodes["shard_0"] = _node("halo_root", (8.8, 10.6, 1.0), (14, 18, 28), [
        _box((0, 0, 0), (1.3, 4.1, 0.85), "bronze", (0, 0, 12)),
        _box((0.2, 1.5, 0.3), (0.8, 1.8, 0.6), "ember_glass", (0, 0, 22)),
    ])
    nodes["shard_1"] = _node("halo_root", (12.4, 5.2, -0.6), (-12, 25, -24), [
        _box((0, 0, 0), (1.0, 3.2, 0.75), "blued_steel", (0, 0, -14)),
        _box((0, -1.2, 0.15), (0.7, 1.3, 0.65), "obsidian", (0, 0, 35)),
    ])
    nodes["shard_2"] = _node("halo_root", (-11.8, -5.8, 1.2), (10, -20, 40), [
        _box((0, 0, 0), (1.1, 2.9, 0.75), "bronze", (0, 0, 18)),
    ])

    def idle_anim():
        w = 2 * math.pi / 6.0
        return _sample_clip(6.0, True, {
            ("halo_root", "position"): lambda t: (0, 0.75 * math.sin(w * t), 0),
            ("ring_outer", "rotation"): lambda t: (0, 0, 360.0 * (t / 6.0)),
            ("ring_inner", "rotation"): lambda t: (3.0 * math.sin(w * t), 0, -360.0 * (t / 6.0)),
            ("eclipse_core", "rotation"): lambda t: (0, 0, 8.0 * math.sin(w * t * 2)),
            ("shard_0", "position"): lambda t: (0.7 * math.cos(w * t), 1.3 * math.sin(w * t), 0.6 * math.sin(w * t * 2)),
            ("shard_0", "rotation"): lambda t: (14 * math.sin(w * t), 18 * math.cos(w * t), 28 + 18 * math.sin(w * t)),
            ("shard_1", "position"): lambda t: (0.9 * math.sin(w * t + 1.0), -1.1 * math.cos(w * t), 0.5 * math.cos(w * t)),
            ("shard_1", "rotation"): lambda t: (-12 + 16 * math.cos(w * t), 25 * math.sin(w * t), -24 - 16 * math.sin(w * t)),
            ("shard_2", "position"): lambda t: (-0.8 * math.sin(w * t + 2.0), 1.0 * math.sin(w * t + 1.4), -0.5 * math.sin(w * t)),
            ("shard_2", "rotation"): lambda t: (10 + 14 * math.sin(w * t), -20, 40 + 22 * math.cos(w * t)),
        }, samples=25)

    return {
        "id": "fractured_eclipse_halo",
        "concept_id": "LC-HD-01",
        "name_ru": "Корона Треснувшего Затмения",
        "category": "head",
        "rarity": "mythic",
        "socket": "head",
        "animated": True,
        "nodes": nodes,
        "class_offsets": {
            "default": [0, 0, 0],
            "warrior": [0, 0.5, 0.2],
            "ranger": [0, 0.8, 1.0],
            "mage": [0, 4.4, 2.0],
            "priest": [0, 0.6, 0.4],
        },
        "animations": {"idle": idle_anim()},
    }


# ---------------------------------------------------------------------------
# 3. LC-BCK-01: Reliquary Lantern Pack (back crane harness + swinging lantern)
# ---------------------------------------------------------------------------
def build_reliquary_lantern_pack():
    nodes = {}
    nodes["root"] = _node(None, (0, 0, 0))
    nodes["pack_frame"] = _node("root", (0, 21.0, 5.8), (0, 0, 0), [
        # Riveted leather backplate
        _box((0, -2.6, 0.35), (8.2, 8.6, 1.4), "leather"),
        _box((0, -2.6, 1.15), (6.4, 6.8, 0.55), "iron"),
        # Diagonal forged iron X braces + brass rivets
        _box((0, -2.5, 1.48), (1.1, 8.4, 0.45), "blued_steel", (0, 0, 32)),
        _box((0, -2.5, 1.48), (1.1, 8.4, 0.45), "blued_steel", (0, 0, -32)),
        _box((0, -2.5, 1.72), (1.6, 1.6, 0.45), "bronze", (0, 0, 45)),
        # Tall iron spine mast rising above shoulder + curved gooseneck crane arm
        _box((0, 3.8, 1.45), (1.4, 13.8, 1.4), "iron"),
        _box((0, 9.8, 1.7), (2.2, 1.5, 1.9), "bronze"),
        _box((0, 10.6, 4.6), (1.25, 1.25, 6.2), "iron", (12, 0, 0)),
        _box((0, 9.2, 7.6), (1.2, 2.2, 1.2), "blued_steel", (22, 0, 0)),
        # Side shoulder bracket straps
        _box((-3.8, 0.2, -1.8), (1.1, 1.2, 5.4), "leather", (8, -14, 0)),
        _box((3.8, 0.2, -1.8), (1.1, 1.2, 5.4), "leather", (8, 14, 0)),
        # Brass hook ring at end of crane
        _box((0, 8.1, 7.6), (1.5, 1.5, 1.5), "bronze", (0, 0, 45)),
    ])
    # Hanging prayer tags pinned left/right of backplate
    nodes["tag_l"] = _node("pack_frame", (3.6, -5.8, 1.2), (4, 0, 5), [
        _box((0, -0.1, 0), (1.1, 1.1, 0.45), "wax_seal"),
        _box((0, -2.7, 0.05), (1.65, 4.9, 0.28), "parchment"),
        _box((0.05, -5.4, 0.1), (1.1, 1.4, 0.26), "parchment", (0, 0, 10)),
    ])
    nodes["tag_r"] = _node("pack_frame", (-3.5, -5.6, 1.25), (3, 0, -6), [
        _box((0, -0.1, 0), (1.1, 1.1, 0.45), "wax_seal"),
        _box((0, -2.2, 0.05), (1.5, 3.8, 0.28), "parchment"),
    ])
    # Chain suspension -> swinging octagonal verdigris shrine lantern
    nodes["chain_top"] = _node("pack_frame", (0, 7.6, 7.6), (0, 0, 0), [
        _box((0, -1.2, 0), (0.6, 2.5, 0.9), "iron"),
        _box((0, -3.1, 0), (0.9, 2.2, 0.6), "bronze"),
    ])
    nodes["lantern_pivot"] = _node("chain_top", (0, -4.1, 0), (0, 0, 0), [
        # Tiered pagoda-like verdigris copper roof cap
        _box((0, -0.6, 0), (1.9, 1.3, 1.9), "bronze", (0, 45, 0)),
        _box((0, -1.6, 0), (4.8, 1.05, 4.8), "verdigris"),
        _box((0, -2.35, 0), (6.1, 0.9, 6.1), "verdigris", (0, 45, 0)),
        # Inner solid amber shrine glass core
        _box((0, -4.8, 0), (3.1, 4.3, 3.1), "ember_glass"),
        # 4 corner iron cage bars framing glass cleanly
        _box((-1.95, -4.8, -1.95), (0.68, 4.8, 0.68), "iron"),
        _box((1.95, -4.8, -1.95), (0.68, 4.8, 0.68), "iron"),
        _box((-1.95, -4.8, 1.95), (0.68, 4.8, 0.68), "iron"),
        _box((1.95, -4.8, 1.95), (0.68, 4.8, 0.68), "iron"),
        # Middle bronze ring band
        _box((0, -4.8, 0), (4.4, 0.55, 4.4), "bronze"),
        # Heavy notched base bowl + finial spike
        _box((0, -7.4, 0), (5.2, 1.05, 5.2), "verdigris"),
        _box((0, -8.35, 0), (3.4, 1.0, 3.4), "iron", (0, 45, 0)),
        _box((0, -9.55, 0), (1.05, 1.9, 1.05), "bronze"),
    ])

    def idle_anim():
        w = 2 * math.pi / 3.6
        return _sample_clip(3.6, True, {
            ("chain_top", "rotation"): lambda t: (5.2 * math.sin(w * t), 2.0 * math.sin(w * t * 2), 6.4 * math.cos(w * t)),
            ("lantern_pivot", "rotation"): lambda t: (4.4 * math.sin(w * t - 0.7), 6.0 * math.sin(w * t * 0.5), 5.2 * math.cos(w * t - 0.6)),
            ("tag_l", "rotation"): lambda t: (7.5 * math.sin(w * t - 0.5), 0, 5.0 + 4.5 * math.sin(w * t - 0.8)),
            ("tag_r", "rotation"): lambda t: (6.5 * math.sin(w * t - 1.1), 0, -6.0 - 4.0 * math.cos(w * t - 0.6)),
        }, samples=25)

    def walk_anim():
        w = 2 * math.pi / 0.96
        return _sample_clip(0.96, True, {
            ("chain_top", "rotation"): lambda t: (14.0 + 10.0 * math.sin(w * t), 0, 9.0 * math.cos(w * t)),
            ("lantern_pivot", "rotation"): lambda t: (9.0 * math.sin(w * t - 0.8), 0, 8.0 * math.cos(w * t - 0.6)),
            ("tag_l", "rotation"): lambda t: (16.0 + 10.0 * math.sin(w * t - 0.4), 0, 8.0 * math.sin(w * t)),
            ("tag_r", "rotation"): lambda t: (14.0 + 9.0 * math.sin(w * t - 0.8), 0, -8.0 * math.sin(w * t)),
        }, samples=17)

    return {
        "id": "reliquary_lantern_pack",
        "concept_id": "LC-BCK-01",
        "name_ru": "Шепчущая жаровня на цепи",
        "category": "shoulder_back",
        "rarity": "rare",
        "socket": "back",
        "animated": True,
        "nodes": nodes,
        "class_offsets": {
            "default": [0, 0, 0],
            "warrior": [0, 0.5, 5.0],
            "ranger": [0, 0.2, 3.4],
            "mage": [0, 0.4, 1.8],
            "priest": [0, 0.4, 2.0],
        },
        "animations": {"idle": idle_anim(), "walk": walk_anim()},
    }


# ---------------------------------------------------------------------------
# 4. LC-BCK-03: Vespers Bell Pauldron (STATIC sculptural metal & leather hero)
# ---------------------------------------------------------------------------
def build_vespers_bell_pauldron():
    nodes = {}
    nodes["root"] = _node(None, (0, 0, 0))
    # Asymmetric left-shoulder sculpted dark-steel pauldron with bronze vespers bell
    nodes["pauldron_mount"] = _node("root", (8.6, 22.8, 0.0), (0, 0, 0), [
        # Oxblood padded leather collar base
        _box((-0.6, 0.1, 0.0), (5.2, 1.8, 6.9), "oxblood_lthr", (0, 0, 12)),
        # 3 overlapping fluted blued-steel lame plates
        _box((0.2, 0.8, 0.0), (6.0, 2.2, 7.6), "blued_steel", (0, 0, 18)),
        _box((0.0, 1.65, 0.0), (5.5, 0.85, 7.9), "bronze", (0, 0, 18)),  # trim ridge
        _box((1.5, -1.3, 0.0), (5.2, 2.4, 7.0), "iron", (0, 0, 28)),
        _box((2.4, -3.5, 0.0), (4.4, 2.1, 6.1), "blued_steel", (0, 0, 34)),
        # High flared gothic haute-piece blade guarding the neck
        _box((-1.5, 3.3, 0.0), (1.05, 5.1, 6.3), "iron", (0, 0, -14)),
        _box((-1.95, 5.6, 0.0), (0.8, 1.4, 5.0), "bronze", (0, 0, -16)),
        # Corner rivet studs
        _box((2.7, 0.9, -3.6), (0.7, 0.7, 0.55), "bronze"),
        _box((2.7, 0.9, 3.6), (0.7, 0.7, 0.55), "bronze"),
        _box((3.2, -1.3, -3.3), (0.7, 0.7, 0.55), "bronze"),
        _box((3.2, -1.3, 3.3), (0.7, 0.7, 0.55), "bronze"),
        # Forged belfry arch bracket rising above the shoulder
        _box((1.2, 4.4, -1.6), (0.85, 6.4, 0.85), "iron", (0, 0, 8)),
        _box((1.2, 4.4, 1.6), (0.85, 6.4, 0.85), "iron", (0, 0, 8)),
        _box((1.7, 7.5, 0.0), (1.4, 1.0, 4.4), "iron"),
        _box((1.7, 8.2, 0.0), (0.95, 1.5, 0.95), "bronze", (0, 45, 0)),
        # Sculpted bronze Vespers Bell nested inside arch
        _box((1.7, 6.4, 0.0), (1.2, 1.0, 1.2), "leather"),
        _box((1.7, 5.5, 0.0), (2.4, 1.4, 2.4), "bronze"),
        _box((1.7, 4.2, 0.0), (3.1, 1.6, 3.1), "bronze"),
        _box((1.7, 3.2, 0.0), (3.85, 0.95, 3.85), "verdigris"),
        _box((1.7, 2.6, 0.0), (1.1, 1.2, 1.1), "iron"),  # iron clapper peeking out
        # Notched burgundy heraldic strips hanging down outer arm
        _box((3.8, -5.8, -1.1), (0.55, 5.6, 1.8), "crimson_trim", (0, 0, 10)),
        _box((3.95, -6.4, 1.1), (0.55, 6.6, 1.7), "oxblood_lthr", (0, 0, 14)),
        _box((3.85, -8.8, 1.1), (0.6, 1.5, 1.3), "bronze", (0, 0, 14)),
        # Snug leather inner pad seating flush against shoulder (replaces protruding cross-chest straps)
        _box((-1.6, -0.2, 0.0), (4.2, 2.6, 5.6), "leather", (0, 0, 12)),
        _box((2.1, -0.4, 0.0), (0.95, 1.8, 3.2), "bronze", (0, 0, 18)),
    ])

    return {
        "id": "vespers_bell_pauldron",
        "concept_id": "LC-BCK-03",
        "name_ru": "Наплечник с вечерним колоколом",
        "category": "shoulder_back",
        "rarity": "epic",
        "socket": "torso",
        "animated": False,
        "nodes": nodes,
        "class_offsets": {
            "default": [0, 0, 0],
            "warrior": [1.8, 2.0, 0.0],
            "ranger": [-1.4, -0.2, 0.0],
            "mage": [-1.2, -0.2, 0.0],
            "priest": [0.0, 0.4, 0.0],
        },
        "animations": {},
    }


# ---------------------------------------------------------------------------
# 5. LC-WNG-01: Ashen Lantern-Moth Wings (layered articulated mythic moth wings)
# ---------------------------------------------------------------------------
def build_ashen_moth_wings():
    nodes = {}
    nodes["root"] = _node(None, (0, 0, 0))
    nodes["harness"] = _node("root", (0, 22.6, 6.8), (0, 0, 0), [
        # Ornate copper & iron dorsal spine yoke
        _box((0, 0.2, 0.2), (6.2, 6.8, 1.3), "leather"),
        _box((0, 0.4, 0.95), (2.4, 7.6, 0.95), "bronze"),
        _box((0, 0.5, 1.55), (2.6, 2.6, 0.7), "iron", (0, 0, 45)),
        _box((0, 0.5, 1.9), (1.1, 1.1, 0.5), "moth_eye", (0, 0, 45)),
        _box((-2.8, 1.4, 0.9), (2.2, 1.8, 1.2), "iron", (0, 0, -15)),
        _box((2.8, 1.4, 0.9), (2.2, 1.8, 1.2), "iron", (0, 0, 15)),
    ])

    def build_wing_side(side: str, sgn: float):
        # Forewing: wide dramatic layered scalloped silhouette
        fw_boxes = [
            # Leading copper spine rib
            _box((sgn * 6.5, 3.6, 0.4), (13.4, 1.5, 1.05), "bronze", (0, 0, sgn * 26)),
            _box((sgn * 14.5, 6.4, 0.5), (7.6, 1.2, 0.9), "iron", (0, 0, sgn * 14)),
            # Stepped velvety dark charcoal wing vane panels
            _box((sgn * 5.8, 0.6, 0.0), (10.8, 7.6, 0.65), "moth_wing", (0, 0, sgn * 18)),
            _box((sgn * 12.2, 2.8, 0.08), (11.2, 8.8, 0.62), "charcoal_silk", (0, 0, sgn * 12)),
            _box((sgn * 18.6, 4.6, 0.14), (7.2, 5.8, 0.55), "moth_wing", (0, 0, sgn * 4)),
            # Pale bone scalloped trailing edge trim aligned with forewing slope
            _box((sgn * 14.8, -1.2, 0.16), (9.2, 1.25, 0.48), "bone_trim", (0, 0, sgn * 12)),
            # Iconic warm amber-opal moth eyespot medallion
            _box((sgn * 13.6, 3.0, 0.48), (4.1, 4.1, 0.42), "moth_eye", (0, 0, 45)),
        ]
        nodes[f"fore_{side}"] = _node("harness", (sgn * 2.5, 1.6, 1.0), (0, sgn * -24, 0), fw_boxes)

        hw_boxes = [
            _box((sgn * 5.2, -3.0, -0.35), (9.8, 9.2, 0.58), "charcoal_silk", (0, 0, sgn * -12)),
            _box((sgn * 9.2, -5.6, -0.3), (6.8, 7.6, 0.52), "moth_wing", (0, 0, sgn * -22)),
            _box((sgn * 7.2, -5.8, 0.04), (2.4, 2.4, 0.36), "moth_eye", (0, 0, 45)),
            # Sweeping copper structural vein
            _box((sgn * 5.4, -4.1, 0.06), (9.0, 0.85, 0.42), "bronze", (0, 0, sgn * -34)),
        ]
        nodes[f"hind_{side}"] = _node(f"fore_{side}", (sgn * 1.2, -1.3, -0.2), (0, sgn * -4, 0), hw_boxes)

        # Delicate swallowtail streamer lagging below hindwing (shortened for crisp ground clearance)
        nodes[f"tail_{side}"] = _node(f"hind_{side}", (sgn * 9.4, -8.2, -0.3), (0, 0, sgn * -10), [
            _box((sgn * 1.0, -2.5, 0), (1.9, 5.4, 0.48), "moth_wing", (0, 0, sgn * -14)),
            _box((sgn * 2.0, -5.4, 0.05), (2.6, 2.1, 0.45), "bone_trim", (0, 0, sgn * 22)),
        ])

    build_wing_side("l", 1.0)
    build_wing_side("r", -1.0)

    def idle_anim():
        w = 2 * math.pi / 4.4
        return _sample_clip(4.4, True, {
            ("fore_l", "rotation"): lambda t: (4.0 * math.sin(w * t), -24.0 + 17.0 * math.sin(w * t), 5.0 * math.sin(w * t)),
            ("fore_r", "rotation"): lambda t: (4.0 * math.sin(w * t), 24.0 - 17.0 * math.sin(w * t), -5.0 * math.sin(w * t)),
            ("hind_l", "rotation"): lambda t: (5.0 * math.sin(w * t - 0.65), -4.0 + 9.0 * math.sin(w * t - 0.5), 0),
            ("hind_r", "rotation"): lambda t: (5.0 * math.sin(w * t - 0.65), 4.0 - 9.0 * math.sin(w * t - 0.5), 0),
            ("tail_l", "rotation"): lambda t: (7.5 * math.sin(w * t - 1.2), 0, -10.0 + 7.0 * math.sin(w * t - 1.0)),
            ("tail_r", "rotation"): lambda t: (7.5 * math.sin(w * t - 1.2), 0, 10.0 - 7.0 * math.sin(w * t - 1.0)),
        }, samples=25)

    def walk_anim():
        w = 2 * math.pi / 1.0
        return _sample_clip(1.0, True, {
            ("fore_l", "rotation"): lambda t: (10.0 + 5.0 * math.sin(w * t), -34.0 + 12.0 * math.sin(w * t), 6.0 * math.cos(w * t)),
            ("fore_r", "rotation"): lambda t: (10.0 + 5.0 * math.sin(w * t), 34.0 - 12.0 * math.sin(w * t), -6.0 * math.cos(w * t)),
            ("hind_l", "rotation"): lambda t: (8.0 + 6.0 * math.sin(w * t - 0.6), -6.0, 0),
            ("hind_r", "rotation"): lambda t: (8.0 + 6.0 * math.sin(w * t - 0.6), 6.0, 0),
            ("tail_l", "rotation"): lambda t: (14.0 + 8.0 * math.sin(w * t - 1.0), 0, -12.0 + 6.0 * math.sin(w * t)),
            ("tail_r", "rotation"): lambda t: (14.0 + 8.0 * math.sin(w * t - 1.0), 0, 12.0 - 6.0 * math.sin(w * t)),
        }, samples=17)

    return {
        "id": "ashen_moth_wings",
        "concept_id": "LC-WNG-01",
        "name_ru": "Крылья Пепельного Мотылька",
        "category": "wings",
        "rarity": "mythic",
        "socket": "back",
        "animated": True,
        "nodes": nodes,
        "class_offsets": {
            "default": [0, 0, 0],
            "warrior": [0, 0.8, 4.4],
            "ranger": [0, 0.5, 3.0],
            "mage": [0, 0.4, 2.0],
            "priest": [0, 0.5, 2.0],
        },
        "animations": {"idle": idle_anim(), "walk": walk_anim()},
    }


# ---------------------------------------------------------------------------
# 6. LC-AUR-01: Shattered Brass Orrery Ring (tilted counter-rotating armillary aura)
# ---------------------------------------------------------------------------
def build_shattered_brass_orrery():
    nodes = {}
    nodes["root"] = _node(None, (0, 0, 0))
    # Waist-to-chest height so rings frame the silhouette WITHOUT crossing heroes' eyes!
    nodes["orrery_root"] = _node("root", (0, 14.8, 0.0), (0, 0, 0))

    outer_boxes = []
    R1 = 20.0
    # 12 segments: chord = 2*R*sin(15°) = 10.35 -> 11.45 overlaps cleanly with zero corner gaps!
    for i in range(12):
        if i == 4:
            continue  # dramatic ancient fracture gap
        a = math.radians(i * 30.0)
        cx, cz = R1 * math.cos(a), R1 * math.sin(a)
        outer_boxes.append(_box((cx, 0, cz), (1.4, 1.25, 11.45), "iron", (0, -i * 30.0, 0)))
        if i % 3 == 0:
            outer_boxes.append(_box((cx * 1.03, 0, cz * 1.03), (2.1, 1.9, 2.1), "bronze", (0, -i * 30.0, 45)))
    nodes["ring_outer"] = _node("orrery_root", (0, 0, 0), (13, 0, 10), outer_boxes)

    inner_boxes = []
    R2 = 16.5
    # 10 segments: chord = 2*R*sin(18°) = 10.20 -> 11.25 overlaps cleanly!
    for i in range(10):
        if i in (2, 7):
            continue
        a = math.radians(i * 36.0)
        cx, cz = R2 * math.cos(a), R2 * math.sin(a)
        inner_boxes.append(_box((cx, 0, cz), (1.1, 1.0, 11.25), "bronze", (0, -i * 36.0, 0)))
    nodes["ring_inner"] = _node("orrery_root", (0, 0, 0), (-15, 0, -9), inner_boxes)

    # 4 carved slate rune tablets hovering outside the rings
    rune_angles = [35, 132, 222, 315]
    rune_y = [3.8, -1.8, 4.4, -1.2]
    for idx, (ang_d, ry) in enumerate(zip(rune_angles, rune_y)):
        a = math.radians(ang_d)
        rx, rz = 22.8 * math.cos(a), 22.8 * math.sin(a)
        nodes[f"rune_{idx}"] = _node("orrery_root", (rx, ry, rz), (0, -ang_d + 90, 0), [
            _box((0, 0, 0), (2.6, 5.0, 0.9), "slate_rune"),
            _box((0, 2.7, 0), (1.6, 0.85, 1.15), "bronze"),
            _box((0, -2.7, 0), (1.6, 0.85, 1.15), "bronze"),
        ])

    # 2 verdigris glass spheres cradled in brass rings
    for idx, (ox, oy, oz) in enumerate([(18.8, 6.2, -8.5), (-18.6, -4.0, 8.8)]):
        nodes[f"bead_{idx}"] = _node("orrery_root", (ox, oy, oz), (0, 0, 0), [
            _box((0, 0, 0), (2.2, 2.2, 2.2), "teal_glass", (15, 45, 0)),
            _box((0, 0, 0), (3.0, 0.6, 3.0), "bronze", (25, 0, 25)),
        ])

    def idle_anim():
        w = 2 * math.pi / 8.0
        return _sample_clip(8.0, True, {
            ("ring_outer", "rotation"): lambda t: (13, 360.0 * (t / 8.0), 10),
            ("ring_inner", "rotation"): lambda t: (-15, -360.0 * (t / 8.0), -9),
            ("rune_0", "position"): lambda t: (0, 1.6 * math.sin(w * t), 0),
            ("rune_1", "position"): lambda t: (0, 1.6 * math.sin(w * t + 1.57), 0),
            ("rune_2", "position"): lambda t: (0, 1.6 * math.sin(w * t + 3.14), 0),
            ("rune_3", "position"): lambda t: (0, 1.6 * math.sin(w * t + 4.71), 0),
            ("bead_0", "position"): lambda t: (1.4 * math.sin(w * t), 2.0 * math.cos(w * t), 1.4 * math.cos(w * t)),
            ("bead_0", "rotation"): lambda t: (0, 360.0 * (t / 8.0), 0),
            ("bead_1", "position"): lambda t: (-1.4 * math.sin(w * t), -2.0 * math.cos(w * t), -1.4 * math.cos(w * t)),
            ("bead_1", "rotation"): lambda t: (0, -360.0 * (t / 8.0), 0),
        }, samples=25)

    return {
        "id": "shattered_brass_orrery",
        "concept_id": "LC-AUR-01",
        "name_ru": "Орбитальная астролябия руин",
        "category": "aura",
        "rarity": "mythic",
        "socket": "root",
        "animated": True,
        "nodes": nodes,
        "class_offsets": {
            "default": [0, 0, 0],
            "warrior": [0, 0.5, 0],
            "ranger": [0, 0.0, 0],
            "mage": [0, -0.5, 0],
            "priest": [0, 0.5, 0],
        },
        "animations": {"idle": idle_anim()},
    }


# ---------------------------------------------------------------------------
# 7. LC-TRL-01: Dying Hearth Footprints (sequential ember slabs + rising sparks)
# ---------------------------------------------------------------------------
def build_hearth_ember_trail():
    nodes = {}
    nodes["root"] = _node(None, (0, 0, 0))
    nodes["trail_root"] = _node("root", (0, 0.0, 0.0))

    # 5 alternating scorched stone footprint slabs behind hero (+Z)
    steps = [
        (-3.2, 8.5, -8),
        (3.4, 15.0, 7),
        (-3.0, 21.8, -6),
        (3.1, 28.5, 9),
        (-2.6, 35.0, -4),
    ]
    for i, (sx, sz, ry) in enumerate(steps):
        nodes[f"step_{i}"] = _node("trail_root", (sx, 0.40, sz), (0, ry, 0), [
            # Heel + forefoot cracked charcoal slabs with amber crack inlays proud by 0.14u (zero z-fight)
            _box((0, 0, -1.7), (4.2, 0.78, 4.3), "charred_stone"),
            _box((0, 0, 2.0), (3.2, 0.74, 2.6), "charred_stone"),
            _box((-0.65, 0.44, -1.5), (1.0, 0.18, 3.0), "ember_crack", (0, 16, 0)),
            _box((0.9, 0.44, -2.0), (0.78, 0.18, 2.2), "ember_crack", (0, -24, 0)),
            _box((0.0, 0.42, 2.0), (1.6, 0.17, 0.9), "ember_crack", (0, 8, 0)),
            # Outer ash rim chunks for crisp 3D read
            _box((-2.25, -0.05, -0.4), (0.9, 0.5, 1.5), "obsidian", (0, 25, 0)),
            _box((2.2, -0.05, -2.6), (0.85, 0.45, 1.25), "obsidian", (0, -18, 0)),
        ])

    # 6 floating diamond ember sparks rising and twisting
    spark_pos = [
        (-2.8, 2.4, 9.2), (3.6, 3.8, 14.5), (-3.5, 5.2, 20.8),
        (2.5, 3.0, 23.0), (3.0, 6.2, 28.0), (-2.2, 4.4, 34.0),
    ]
    for i, (px, py, pz) in enumerate(spark_pos):
        nodes[f"spark_{i}"] = _node("trail_root", (px, py, pz), (25, i * 40, 35), [
            _box((0, 0, 0), (1.15, 1.15, 1.15), "ember_glass" if i % 2 == 0 else "ember_crack"),
        ])

    def _step_fn(idx):
        def fn_scale(t):
            # Travelling wave along steps 0..4 over 2.8s loop
            phase = ((t / 2.8) - idx * 0.18) % 1.0
            if phase < 0.15:
                s = 0.25 + 0.75 * (phase / 0.15)
            elif phase < 0.55:
                s = 1.0
            else:
                s = 1.0 - 0.75 * ((phase - 0.55) / 0.45)
            return (s, max(0.3, s), s)
        return fn_scale

    def _spark_pos(idx):
        def fn(t):
            p = ((t / 2.8) + idx * 0.167) % 1.0
            return (0.9 * math.sin(p * 2 * math.pi + idx), p * 7.5 - 2.0, 0.6 * math.cos(p * 2 * math.pi))
        return fn

    def _spark_scale(idx):
        def fn(t):
            p = ((t / 2.8) + idx * 0.167) % 1.0
            s = math.sin(p * math.pi)
            return (0.15 + 1.1 * s, 0.15 + 1.1 * s, 0.15 + 1.1 * s)
        return fn

    bf = {}
    for i in range(5):
        bf[(f"step_{i}", "scale")] = _step_fn(i)
    for i in range(6):
        bf[(f"spark_{i}", "position")] = _spark_pos(i)
        bf[(f"spark_{i}", "scale")] = _spark_scale(i)
        bf[(f"spark_{i}", "rotation")] = lambda t, k=i: (t * 128.57 + k * 25, t * 257.14, 35)

    return {
        "id": "hearth_ember_trail",
        "concept_id": "LC-TRL-01",
        "name_ru": "Угли угасшего очага",
        "category": "trail",
        "rarity": "rare",
        "socket": "root",
        "animated": True,
        "nodes": nodes,
        "class_offsets": {"default": [0, 0, 0], "warrior": [0, 0, 0], "ranger": [0, 0, 0], "mage": [0, 0, 0], "priest": [0, 0, 0]},
        "animations": {"idle": _sample_clip(2.8, True, bf, samples=29)},
    }


# ---------------------------------------------------------------------------
# 8. LC-CMP-01: Clockwork Lantern Raven (mythic mechanical raven companion)
# ---------------------------------------------------------------------------
def build_clockwork_lantern_raven():
    nodes = {}
    nodes["root"] = _node(None, (0, 0, 0))
    # Floating beside & behind hero's right shoulder (clear of Mage wide brim!)
    nodes["raven_body"] = _node("root", (-15.5, 32.5, 3.8), (6, -18, 0), [
        # Faceted iron & feather torso
        _box((0, 0, 0), (4.0, 3.6, 5.8), "blued_steel"),
        _box((0, 0.7, 0.5), (4.5, 2.3, 4.9), "raven_feather"),
        _box((0, -0.5, -2.1), (3.4, 2.8, 2.0), "iron"),  # armored chest
        # Ornate side clockwork gear dial & winding key on right flank
        _box((-2.2, 0.1, 0.1), (0.65, 2.1, 2.1), "clock_dial"),
        _box((-2.75, 0.1, 0.1), (0.65, 0.65, 0.65), "bronze"),
        _box((-3.25, 0.1, 0.1), (0.45, 2.4, 0.9), "brass_beak", (35, 0, 0)),
        # Tucked bronze talons holding lantern ring
        _box((-1.0, -2.2, -0.4), (0.8, 1.5, 0.9), "bronze"),
        _box((1.0, -2.2, -0.4), (0.8, 1.5, 0.9), "bronze"),
    ])
    # Articulated head with brass hooked beak, crest & glowing teal rivet eyes
    nodes["raven_head"] = _node("raven_body", (0, 1.8, -3.1), (-8, 10, 0), [
        _box((0, 0.4, -0.8), (3.1, 2.8, 3.1), "raven_feather"),
        _box((0, 1.9, -0.1), (1.3, 1.4, 2.2), "iron", (-18, 0, 0)),  # crest plate
        _box((0, 0.0, -3.0), (1.2, 1.15, 2.2), "brass_beak"),  # upper beak
        _box((0, -0.35, -4.15), (0.85, 0.9, 0.95), "brass_beak", (26, 0, 0)),  # hooked tip
        _box((-1.62, 0.55, -1.35), (0.3, 0.72, 0.72), "teal_glass"),
        _box((1.62, 0.55, -1.35), (0.3, 0.72, 0.72), "teal_glass"),
    ])
    # Stepped tail fan
    nodes["raven_tail"] = _node("raven_body", (0, 0.2, 2.9), (-14, 0, 0), [
        _box((0, 0.0, 2.4), (1.8, 0.55, 5.2), "raven_feather"),
        _box((-1.5, -0.1, 1.8), (1.4, 0.5, 4.0), "iron", (0, 16, 0)),
        _box((1.5, -0.1, 1.8), (1.4, 0.5, 4.0), "iron", (0, -16, 0)),
    ])
    # Two-segment articulated mechanical wings (inner + outer tip)
    for side, sgn in (("l", 1.0), ("r", -1.0)):
        nodes[f"wing_{side}_in"] = _node("raven_body", (sgn * 2.1, 1.1, -0.4), (0, 0, sgn * 10), [
            _box((sgn * 2.6, 0.2, -0.4), (5.4, 0.75, 1.3), "bronze"),  # leading hinge bar
            _box((sgn * 2.6, -0.1, 1.3), (5.0, 0.55, 3.6), "raven_feather"),
        ])
        nodes[f"wing_{side}_tip"] = _node(f"wing_{side}_in", (sgn * 5.2, 0.1, 0.0), (0, 0, sgn * -8), [
            _box((sgn * 2.8, 0.0, -0.2), (5.8, 0.6, 1.0), "blued_steel"),
            _box((sgn * 2.6, -0.1, 1.4), (5.2, 0.45, 3.2), "raven_feather", (0, sgn * -8, 0)),
            _box((sgn * 5.3, -0.1, 1.8), (2.2, 0.4, 2.2), "iron", (0, sgn * -18, 0)),
        ])
    # Tiny dangling spirit lantern hanging beneath the raven's talons
    nodes["mini_lantern"] = _node("raven_body", (0, -2.8, -0.4), (0, 0, 0), [
        _box((0, -0.7, 0), (0.45, 1.5, 0.45), "bronze"),
        _box((0, -1.7, 0), (2.4, 0.75, 2.4), "verdigris"),
        _box((0, -3.1, 0), (1.7, 2.2, 1.7), "teal_glass"),
        _box((0, -4.4, 0), (2.1, 0.65, 2.1), "iron"),
    ])

    def idle_anim():
        w = 2 * math.pi / 3.2
        wf = w * 4.0  # 4 wingbeats per 3.2s loop
        return _sample_clip(3.2, True, {
            ("raven_body", "position"): lambda t: (1.6 * math.sin(w * t), 2.1 * math.sin(w * t * 2), 1.0 * math.cos(w * t)),
            ("raven_body", "rotation"): lambda t: (6 + 5.0 * math.sin(wf * t - 0.5), -18 + 10.0 * math.cos(w * t), 5.0 * math.sin(w * t)),
            ("raven_head", "rotation"): lambda t: (-8 + 8.0 * math.sin(w * t * 2), 12 + 16.0 * math.sin(w * t), 6.0 * math.sin(w * t + 0.6)),
            ("raven_tail", "rotation"): lambda t: (-14 + 10.0 * math.sin(wf * t - 0.8), 0, 0),
            ("wing_l_in", "rotation"): lambda t: (0, 0, 10 + 34.0 * math.sin(wf * t)),
            ("wing_r_in", "rotation"): lambda t: (0, 0, -10 - 34.0 * math.sin(wf * t)),
            ("wing_l_tip", "rotation"): lambda t: (0, 0, -8 + 24.0 * math.sin(wf * t - 0.8)),
            ("wing_r_tip", "rotation"): lambda t: (0, 0, 8 - 24.0 * math.sin(wf * t - 0.8)),
            ("mini_lantern", "rotation"): lambda t: (10.0 * math.sin(wf * t - 1.1), 0, 12.0 * math.cos(w * t * 2 - 0.5)),
        }, samples=33)

    return {
        "id": "clockwork_lantern_raven",
        "concept_id": "LC-CMP-01",
        "name_ru": "Железный Ворон-Фонарщик",
        "category": "companion",
        "rarity": "mythic",
        "socket": "root",
        "animated": True,
        "nodes": nodes,
        "class_offsets": {
            "default": [0, 0, 0],
            "warrior": [-1.5, 0.8, 1.0],
            "ranger": [0.0, 0.5, 1.0],
            "mage": [-3.0, 4.8, 1.8],
            "priest": [0.0, 1.0, 0.5],
        },
        "animations": {"idle": idle_anim()},
    }


def all_prototypes():
    return [
        build_ashen_watch_cloak(),
        build_fractured_eclipse_halo(),
        build_reliquary_lantern_pack(),
        build_vespers_bell_pauldron(),
        build_ashen_moth_wings(),
        build_shattered_brass_orrery(),
        build_hearth_ember_trail(),
        build_clockwork_lantern_raven(),
    ]
