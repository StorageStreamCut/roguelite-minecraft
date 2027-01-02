"""16 additional original 3D cosmetic prototypes completing 24 total (2 per each of 12 categories)."""
from __future__ import annotations

import math
from specs import _box, _node, _sample_clip


# 9. C01-02: Glacier Pelage Cape (cloaks, frost_abyss, animated)
def build_glacier_pelage_cape():
    nodes = {}
    nodes["root"] = _node(None, (0, 0, 0))
    nodes["fur_collar"] = _node("root", (0, 23.0, 0.0), (0, 0, 0), [
        # Thick stepped frost-wolf fur shoulders draping over both sides
        _box((0, 1.4, 4.6), (12.6, 3.6, 3.6), "frost_fur", (-8, 0, 0)),
        _box((-5.8, 0.8, 1.6), (4.2, 3.0, 8.6), "frost_fur", (0, 12, -10)),
        _box((5.8, 0.8, 1.6), (4.2, 3.0, 8.6), "frost_fur", (0, -12, 10)),
        _box((0, 2.8, 5.2), (10.4, 1.9, 2.2), "bone_trim", (-12, 0, 0)),
        # Silver clasp & frost crystal brooch at front collar
        _box((-3.8, -0.1, -5.0), (2.2, 2.2, 0.9), "silver_dull"),
        _box((3.8, -0.1, -5.0), (2.2, 2.2, 0.9), "silver_dull"),
        _box((0, -0.5, -5.3), (2.6, 2.6, 0.95), "ice_crystal", (0, 0, 45)),
        _box((-1.9, -0.4, -5.1), (2.0, 0.45, 0.4), "silver_dull"),
        _box((1.9, -0.4, -5.1), (2.0, 0.45, 0.4), "silver_dull"),
    ])
    nodes["cape_upper"] = _node("fur_collar", (0, 0.2, 6.4), (12, 0, 0), [
        _box((0, -3.8, 0.35), (13.4, 8.0, 1.1), "frost_wool", (0, 0, 0), {"north": "frost_fur"}),
        _box((-5.2, -0.8, 0.95), (2.8, 2.4, 1.0), "frost_fur"),
        _box((5.2, -0.8, 0.95), (2.8, 2.4, 1.0), "frost_fur"),
        _box((0, -0.9, 1.0), (8.2, 1.8, 0.85), "frost_fur"),
    ])
    nodes["cape_mid"] = _node("cape_upper", (0, -7.2, 0.3), (6, 0, 0), [
        _box((0, -3.6, 0.0), (14.6, 7.6, 0.95), "frost_wool"),
        _box((-4.4, -2.8, 0.62), (4.6, 5.2, 0.55), "frost_fur", (0, 0, -4)),
        _box((4.4, -2.8, 0.62), (4.6, 5.2, 0.55), "frost_fur", (0, 0, 4)),
    ])
    # Jagged icicle-tipped hanging flaps
    for nm, ox, w, h, dz in [("icicle_l", 4.6, 4.4, 5.8, 0), ("icicle_c", 0.0, 4.0, 6.8, 0.2), ("icicle_r", -4.6, 4.4, 5.2, 0)]:
        nodes[nm] = _node("cape_mid", (ox, -7.1, dz), (4, 0, 0), [
            _box((0, -h * 0.45, 0), (w, h, 0.8), "frost_wool"),
            _box((0, -h - 1.2, 0.2), (1.3, 3.2, 1.1), "ice_crystal", (0, 45, 0)),
            _box((w * 0.3, -h - 0.5, 0.1), (0.85, 2.0, 0.85), "ice_matte", (0, 45, 0)),
        ])

    w = 2 * math.pi / 4.2
    idle = _sample_clip(4.2, True, {
        ("cape_upper", "rotation"): lambda t: (2.8 * math.sin(w * t), 0, 0),
        ("cape_mid", "rotation"): lambda t: (5.2 * math.sin(w * t - 0.8), 1.8 * math.sin(w * t), 0),
        ("icicle_l", "rotation"): lambda t: (8.5 * math.sin(w * t - 1.5), 0, 3.0 * math.sin(w * t - 1.0)),
        ("icicle_c", "rotation"): lambda t: (9.2 * math.sin(w * t - 1.6), 0, 1.5 * math.cos(w * t)),
        ("icicle_r", "rotation"): lambda t: (8.0 * math.sin(w * t - 1.7), 0, -3.0 * math.sin(w * t - 1.1)),
    }, samples=25)
    return {
        "id": "glacier_pelage_cape", "concept_id": "C01-02", "name_ru": "Пелерина Ледяного Дозора",
        "category": "cloaks", "rarity": "epic", "socket": "back", "animated": True, "nodes": nodes,
        "class_offsets": {"default": [0, 0, 0], "warrior": [0, 0.8, 5.2], "ranger": [0, 0.5, 4.0], "mage": [0, 0.3, 2.5], "priest": [0, 0.5, 2.6]},
        "animations": {"idle": idle},
    }


# 10. C02-02: Stained-Glass Pinions (wings_back, inquisition, animated)
def build_stained_glass_pinions():
    nodes = {}
    nodes["root"] = _node(None, (0, 0, 0))
    nodes["arch_hub"] = _node("root", (0, 22.8, 7.2), (0, 0, 0), [
        _box((0, 0, 0.2), (6.0, 7.4, 1.4), "lead_frame"),
        _box((0, 0.8, 1.1), (2.8, 5.6, 0.7), "bronze"),
        _box((0, 0.8, 1.55), (1.4, 3.2, 0.5), "glass_ruby"),
    ])
    for side, sgn in (("l", 1.0), ("r", -1.0)):
        # Upper gothic cathedral window-frame wings
        nodes[f"wing_u_{side}"] = _node("arch_hub", (sgn * 2.8, 1.8, 0.9), (0, sgn * -20, 0), [
            _box((sgn * 8.2, 4.8, 0.2), (17.0, 1.2, 1.1), "lead_frame", (0, 0, sgn * 24)),
            _box((sgn * 16.5, 8.2, 0.2), (1.2, 10.5, 1.0), "lead_frame", (0, 0, sgn * -14)),
            _box((sgn * 8.0, 0.8, 0.0), (13.6, 1.0, 0.95), "lead_frame", (0, 0, sgn * 4)),
            # Inner stained glass lancet panes
            _box((sgn * 5.2, 2.2, 0.0), (5.0, 5.6, 0.45), "glass_blue", (0, 0, sgn * 18)),
            _box((sgn * 10.2, 3.4, 0.0), (5.2, 7.4, 0.45), "glass_moss", (0, 0, sgn * 14)),
            _box((sgn * 14.4, 4.8, 0.0), (3.8, 6.2, 0.45), "glass_ruby", (0, 0, sgn * 10)),
            # Lead mullions separating panes
            _box((sgn * 7.8, 2.6, 0.25), (0.85, 7.0, 0.72), "bronze", (0, 0, sgn * 16)),
            _box((sgn * 12.6, 3.9, 0.25), (0.85, 7.2, 0.72), "lead_frame", (0, 0, sgn * 12)),
        ])
        # Lower pointed gothic pane
        nodes[f"wing_d_{side}"] = _node(f"wing_u_{side}", (sgn * 1.4, -1.2, -0.2), (0, sgn * -4, 0), [
            _box((sgn * 6.0, -4.4, 0.0), (10.0, 5.6, 0.45), "glass_blue", (0, 0, sgn * -18)),
            _box((sgn * 11.2, -6.4, 0.0), (5.6, 4.4, 0.45), "glass_ruby", (0, 0, sgn * -28)),
            _box((sgn * 7.2, -5.0, 0.22), (11.8, 0.9, 0.7), "lead_frame", (0, 0, sgn * -24)),
        ])
    w = 2 * math.pi / 4.8
    idle = _sample_clip(4.8, True, {
        ("wing_u_l", "rotation"): lambda t: (2.5 * math.sin(w * t), -20 + 13 * math.sin(w * t), 3.0 * math.sin(w * t)),
        ("wing_u_r", "rotation"): lambda t: (2.5 * math.sin(w * t), 20 - 13 * math.sin(w * t), -3.0 * math.sin(w * t)),
        ("wing_d_l", "rotation"): lambda t: (4.0 * math.sin(w * t - 0.6), -4 + 8 * math.sin(w * t - 0.5), 0),
        ("wing_d_r", "rotation"): lambda t: (4.0 * math.sin(w * t - 0.6), 4 - 8 * math.sin(w * t - 0.5), 0),
    }, samples=25)
    return {
        "id": "stained_glass_pinions", "concept_id": "C02-02", "name_ru": "Витражные крылья часовни",
        "category": "wings_back", "rarity": "mythic", "socket": "back", "animated": True, "nodes": nodes,
        "class_offsets": {"default": [0, 0, 0], "warrior": [0, 0.6, 4.6], "ranger": [0, 0.5, 3.2], "mage": [0, 0.4, 2.0], "priest": [0, 0.5, 2.2]},
        "animations": {"idle": idle},
    }


# 11. C03-01: Cracked Porcelain Half-Mask (masks, ancient_gods, STATIC sculptural)
def build_porcelain_half_mask():
    nodes = {}
    nodes["root"] = _node(None, (0, 0, 0))
    nodes["mask"] = _node("root", (0, 27.6, -5.2), (0, 0, 0), [
        # Upper porcelain curved shell across eyes & brow
        _box((0, 1.4, -0.4), (8.6, 1.9, 1.0), "porcelain"),
        _box((-3.2, -0.4, -0.3), (2.5, 2.1, 1.0), "porcelain"),
        _box((3.2, -0.4, -0.3), (2.5, 2.1, 1.0), "porcelain"),
        _box((0, -0.6, -0.7), (1.7, 2.7, 1.15), "porcelain"),  # sculpted nose bridge
        _box((-2.2, -1.7, -0.2), (3.4, 1.1, 0.85), "porcelain", (0, 0, -14)),
        _box((2.4, -1.5, -0.2), (3.1, 0.9, 0.85), "porcelain", (0, 0, 20)),  # asymmetric chip!
        # Subtle hairline fissure + stitched bronze staple
        _box((-1.6, 0.9, -0.95), (0.35, 2.2, 0.35), "iron", (0, 0, 12)),
        _box((-1.5, 1.3, -1.05), (1.1, 0.35, 0.3), "bronze"),
        _box((-1.4, 0.3, -1.05), (1.1, 0.35, 0.3), "bronze"),
        # Recessed dark hollow eye sockets rimmed in tarnished bronze
        _box((-2.1, -0.1, -0.82), (1.8, 0.95, 0.35), "obsidian"),
        _box((2.1, -0.1, -0.82), (1.8, 0.95, 0.35), "obsidian"),
        _box((2.2, -0.9, -0.85), (0.45, 1.4, 0.3), "verdigris"),  # teardrop patina line
        # Temple straps wrapping back around head
        _box((-4.7, 0.3, 2.4), (0.6, 0.9, 5.4), "leather"),
        _box((4.7, 0.3, 2.4), (0.6, 0.9, 5.4), "leather"),
        _box((0, 1.9, -0.8), (1.2, 1.2, 0.45), "bronze", (0, 0, 45)),
    ])
    return {
        "id": "porcelain_half_mask", "concept_id": "C03-01", "name_ru": "Полумаска фарфорового пилигрима",
        "category": "masks", "rarity": "rare", "socket": "head", "animated": False, "nodes": nodes,
        "class_offsets": {"default": [0, 0, 0], "warrior": [0, 0.2, -1.7], "ranger": [0, -0.5, -2.3], "mage": [0, -1.6, 0.4], "priest": [0, 0.4, -1.0]},
        "animations": {},
    }


# 12. C03-02: Brass-Bound Rook Visor (masks, inquisition, STATIC sculptural)
def build_plague_beak_visor():
    nodes = {}
    nodes["root"] = _node(None, (0, 0, 0))
    nodes["beak"] = _node("root", (0, 26.8, -5.0), (0, 0, 0), [
        # Leather face cowl plate & brow strap
        _box((0, 1.8, 0.0), (8.6, 2.2, 1.2), "leather"),
        _box((0, -0.8, 0.1), (8.0, 3.6, 1.1), "leather"),
        # Hammered brass curved rook beak tapering forward in 3 steps
        _box((0, -0.6, -1.8), (3.4, 2.9, 3.0), "bronze", (10, 0, 0)),
        _box((0, -1.2, -4.1), (2.4, 2.1, 2.8), "bronze", (18, 0, 0)),
        _box((0, -2.0, -6.1), (1.45, 1.35, 2.4), "iron", (28, 0, 0)),
        # Brass spine ridge along beak + rivets
        _box((0, 0.4, -2.8), (0.6, 0.65, 5.0), "brass_beak", (16, 0, 0)),
        # Round mossy-green glass lenses in heavy bronze bezels
        _box((-2.25, 0.55, -0.8), (2.3, 2.3, 0.9), "bronze"),
        _box((-2.25, 0.55, -1.3), (1.5, 1.5, 0.4), "brass_lens"),
        _box((2.25, 0.55, -0.8), (2.3, 2.3, 0.9), "bronze"),
        _box((2.25, 0.55, -1.3), (1.5, 1.5, 0.4), "brass_lens"),
        # Side buckles & leather harness straps
        _box((-4.5, 0.8, 2.6), (0.65, 1.1, 5.4), "leather"),
        _box((4.5, 0.8, 2.6), (0.65, 1.1, 5.4), "leather"),
        _box((0, 2.7, -0.5), (1.8, 0.8, 0.6), "wax_seal"),
    ])
    return {
        "id": "plague_beak_visor", "concept_id": "C03-02", "name_ru": "Латунный клюв дознавателя",
        "category": "masks", "rarity": "epic", "socket": "head", "animated": False, "nodes": nodes,
        "class_offsets": {"default": [0, 0, 0], "warrior": [0, 0.2, -1.6], "ranger": [0, -0.1, -1.4], "mage": [0, -1.6, 0.2], "priest": [0, 0.3, -1.0]},
        "animations": {},
    }


# 13. C04-02: Thorns of Vespers Crown (crowns, inquisition, STATIC sculptural)
def build_thorns_of_vespers():
    nodes = {}
    nodes["root"] = _node(None, (0, 0, 0))
    boxes = []
    R = 5.4
    for i in range(10):
        a = math.radians(i * 36.0)
        cx, cz = R * math.cos(a), R * math.sin(a)
        boxes.append(_box((cx, 0, cz), (0.95, 1.05, 4.1), "iron", (0, -i * 36.0, 0)))
        if i % 2 == 0:
            boxes.append(_box((cx * 1.14, 1.35, cz * 1.14), (0.65, 2.7, 0.65), "iron", (12 * math.sin(a), -i * 36.0, -12 * math.cos(a))))
    # 3 blackened brass drip pans + melted taper candles
    for ox, oz, h in [(0, -4.9, 5.2), (-4.4, -2.0, 3.6), (4.4, -2.0, 4.3)]:
        boxes.append(_box((ox, 0.7, oz), (1.9, 0.55, 1.9), "bronze"))
        boxes.append(_box((ox, 0.95 + h * 0.5, oz), (0.95, h, 0.95), "candle_wax"))
        boxes.append(_box((ox, 1.3 + h, oz), (0.65, 1.25, 0.65), "flame_amber", (0, 45, 0)))
    nodes["crown"] = _node("root", (0, 33.4, 0.0), (0, 0, 0), boxes)
    return {
        "id": "thorns_of_vespers", "concept_id": "C04-02", "name_ru": "Венец железных шипов и свечей",
        "category": "crowns", "rarity": "epic", "socket": "head", "animated": False, "nodes": nodes,
        "class_offsets": {"default": [0, 0, 0], "warrior": [0, 0.4, 0], "ranger": [0, 0.7, 0], "mage": [0, 5.4, 0], "priest": [0, 0.5, 0]},
        "animations": {},
    }


# 14. C05-02: Wyrm-Ridge Pauldron (pauldrons, dragons, animated)
def build_wyrm_ridge_pauldron():
    nodes = {}
    nodes["root"] = _node(None, (0, 0, 0))
    nodes["guard"] = _node("root", (8.8, 22.8, 0.0), (0, 0, 0), [
        _box((-0.6, 0.0, 0.0), (5.0, 2.2, 6.8), "leather", (0, 0, 12)),
        _box((0.2, 1.0, 0.0), (6.0, 2.3, 7.8), "wyrm_obsidian", (0, 0, 16)),
        _box((1.5, -1.2, 0.0), (5.2, 2.4, 7.2), "wyrm_copper", (0, 0, 26)),
        _box((2.5, -3.5, 0.0), (4.5, 2.2, 6.2), "wyrm_obsidian", (0, 0, 34)),
        # Dramatic curved dragon ridge spikes
        _box((0.6, 3.6, 0.0), (1.8, 4.8, 1.6), "wyrm_obsidian", (0, 0, -18)),
        _box((1.8, 2.8, 2.2), (1.3, 4.2, 1.3), "wyrm_copper", (12, 0, -24)),
        _box((1.8, 2.8, -2.2), (1.3, 4.2, 1.3), "wyrm_copper", (-12, 0, -24)),
        _box((0.8, 6.2, 0.0), (0.95, 2.2, 0.95), "bone_trim", (0, 0, -26)),
        # Glowing ember vent seam tucked under main plate
        _box((2.6, 0.1, 0.0), (1.1, 0.85, 5.2), "ember_glass", (0, 0, 20)),
        _box((3.2, -2.2, 0.0), (0.9, 0.65, 4.4), "ember_crack", (0, 0, 28)),
    ])
    nodes["ember_plume"] = _node("guard", (2.6, 4.2, 0.0), (0, 0, 0), [
        _box((0, 0, 0), (1.0, 1.0, 1.0), "ember_glass", (20, 45, 20)),
        _box((0.6, 1.8, -0.5), (0.75, 0.75, 0.75), "flame_amber", (0, 25, 45)),
    ])
    w = 2 * math.pi / 2.6
    idle = _sample_clip(2.6, True, {
        ("ember_plume", "position"): lambda t: (0.4 * math.sin(w * t), 2.4 * ((t / 2.6) % 1.0), 0.3 * math.cos(w * t)),
        ("ember_plume", "scale"): lambda t: tuple([0.4 + 0.7 * math.sin(math.pi * ((t / 2.6) % 1.0))] * 3),
        ("ember_plume", "rotation"): lambda t: (t * 90, t * 138.46, 0),
    }, samples=19)
    return {
        "id": "wyrm_ridge_pauldron", "concept_id": "C05-02", "name_ru": "Наплечник драконьего гребня",
        "category": "pauldrons", "rarity": "mythic", "socket": "torso", "animated": True, "nodes": nodes,
        "class_offsets": {"default": [0, 0, 0], "warrior": [1.8, 2.0, 0.0], "ranger": [-1.4, -0.2, 0.0], "mage": [-1.2, -0.2, 0.0], "priest": [0.0, 0.4, 0.0]},
        "animations": {"idle": idle},
    }


# 15. C06-02: Ossuary Censer Belt (relics_belt, necromancy, animated)
def build_ossuary_censer_belt():
    nodes = {}
    nodes["root"] = _node(None, (0, 0, 0))
    nodes["belt_mount"] = _node("root", (5.8, 13.4, 0.0), (0, 0, 0), [
        _box((-5.8, 0.2, 0.0), (11.6, 1.35, 8.2), "leather"),  # wrap hint
        _box((0.8, 0.2, -1.6), (1.8, 1.9, 1.4), "bronze"),  # hook buckle
        _box((0.9, -0.8, 2.0), (2.2, 2.0, 4.6), "parchment", (16, 0, 0)),  # scroll tube
        _box((0.9, -0.2, 4.0), (2.4, 2.2, 0.7), "wax_seal", (16, 0, 0)),
        _box((0.9, -1.4, 0.0), (2.4, 2.2, 0.7), "bronze", (16, 0, 0)),
    ])
    nodes["censer_chain"] = _node("belt_mount", (1.4, -0.4, -1.6), (0, 0, 0), [
        _box((0, -1.8, 0), (0.55, 3.6, 0.55), "iron"),
    ])
    nodes["censer_ball"] = _node("censer_chain", (0, -3.6, 0), (0, 0, 0), [
        _box((0, -0.8, 0), (2.6, 0.9, 2.6), "bronze"),
        _box((0, -2.3, 0), (3.4, 2.2, 3.4), "bronze", (0, 45, 0)),
        _box((0, -2.3, 0), (2.4, 1.5, 2.4), "necrotic_fire"),
        _box((0, -3.7, 0), (2.4, 0.9, 2.4), "iron"),
        _box((0, -4.6, 0), (0.85, 1.5, 0.85), "bronze"),
    ])
    w = 2 * math.pi / 3.2
    idle = _sample_clip(3.2, True, {
        ("censer_chain", "rotation"): lambda t: (8.5 * math.sin(w * t), 0, 7.0 * math.cos(w * t)),
        ("censer_ball", "rotation"): lambda t: (6.0 * math.sin(w * t - 0.7), 180.0 * math.sin(w * t * 0.5), 5.0 * math.cos(w * t - 0.6)),
    }, samples=25)
    return {
        "id": "ossuary_censer_belt", "concept_id": "C06-02", "name_ru": "Поясная курильница обета",
        "category": "relics_belt", "rarity": "epic", "socket": "belt", "animated": True, "nodes": nodes,
        "class_offsets": {"default": [0, 0, 0], "warrior": [1.8, 0.4, 0.0], "ranger": [-0.2, 0.0, 0.0], "mage": [0.4, -0.2, 0.0], "priest": [1.4, 0.0, 0.0]},
        "animations": {"idle": idle},
    }


# 16. C07-02: Astral Quill & Tome (orbitals, star_magic, animated)
def build_astral_quill_tome():
    nodes = {}
    nodes["root"] = _node(None, (0, 0, 0))
    nodes["tome_orbit"] = _node("root", (16.5, 26.5, -2.5), (14, -28, 8))
    nodes["tome"] = _node("tome_orbit", (0, 0, 0), (0, 0, 0), [
        _box((-2.2, 0, 0), (4.6, 0.7, 6.2), "tome_leather", (0, 0, 14)),
        _box((2.2, 0, 0), (4.6, 0.7, 6.2), "tome_leather", (0, 0, -14)),
        _box((0, -0.35, 0), (1.3, 0.9, 6.4), "bronze"),
        _box((-2.0, 0.55, 0), (3.9, 0.6, 5.4), "parchment", (0, 0, 14)),
        _box((2.0, 0.55, 0), (3.9, 0.6, 5.4), "parchment", (0, 0, -14)),
    ])
    arc = []
    for i in range(8):
        a = math.radians(i * 45.0)
        arc.append(_box((6.2 * math.cos(a), 0.2, 6.2 * math.sin(a)), (0.5, 0.5, 4.9), "bronze", (0, -i * 45.0, 0)))
    nodes["astrolabe_arc"] = _node("tome_orbit", (0, 0.5, 0), (22, 0, -16), arc)
    nodes["quill"] = _node("tome_orbit", (1.4, 3.6, -0.4), (-22, 18, -28), [
        _box((0, -1.6, 0), (0.45, 3.0, 0.45), "bronze"),
        _box((0, 0.6, 0), (1.8, 3.2, 0.4), "sapphire_glow"),
        _box((0.2, 2.5, 0), (1.1, 1.8, 0.35), "porcelain", (0, 0, -14)),
    ])
    w = 2 * math.pi / 4.0
    idle = _sample_clip(4.0, True, {
        ("tome_orbit", "position"): lambda t: (1.2 * math.sin(w * t), 1.8 * math.sin(w * t * 2), 1.0 * math.cos(w * t)),
        ("astrolabe_arc", "rotation"): lambda t: (22, 360.0 * (t / 4.0), -16),
        ("quill", "position"): lambda t: (1.5 * math.cos(w * t * 2), 0.7 * math.sin(w * t * 4), 1.2 * math.sin(w * t * 2)),
        ("quill", "rotation"): lambda t: (-22 + 10 * math.sin(w * t * 2), 18 + 20 * math.cos(w * t), -28),
    }, samples=25)
    return {
        "id": "astral_quill_tome", "concept_id": "C07-02", "name_ru": "Гримуар с пишущим пером",
        "category": "orbitals", "rarity": "mythic", "socket": "root", "animated": True, "nodes": nodes,
        "class_offsets": {"default": [0, 0, 0], "warrior": [2.2, 1.0, 0], "ranger": [0.4, 0.6, 0], "mage": [4.0, 4.0, 0], "priest": [1.8, 1.2, 1.5]},
        "animations": {"idle": idle},
    }


# 17. C08-01: Frost-Abyss Spire Ring (auras, frost_abyss, animated)
def build_frost_abyss_spires():
    nodes = {}
    nodes["root"] = _node(None, (0, 0, 0))
    nodes["spires_root"] = _node("root", (0, 0.0, 0.0))
    R = 16.5
    bf = {}
    for i in range(8):
        a = math.radians(i * 45.0)
        sx, sz = R * math.cos(a), R * math.sin(a)
        h = 9.0 if i % 2 == 0 else 6.5
        nodes[f"spire_{i}"] = _node("spires_root", (sx, 0.0, sz), (10 * math.sin(a), -i * 45.0, -10 * math.cos(a)), [
            _box((0, h * 0.45, 0), (2.8, h, 2.8), "ice_matte", (0, 45, 0)),
            _box((0, h + 1.0, 0), (1.5, 3.2, 1.5), "ice_crystal", (0, 45, 0)),
        ])
        bf[(f"spire_{i}", "position")] = lambda t, k=i: (0, 2.6 * math.sin(2 * math.pi * (t / 3.6) + k * 0.785) - 1.2, 0)
        bf[(f"spire_{i}", "scale")] = lambda t, k=i: (1, 0.65 + 0.45 * math.sin(2 * math.pi * (t / 3.6) + k * 0.785), 1)
    bf[("spires_root", "rotation")] = lambda t: (0, 360.0 * (t / 10.8), 0)
    # Use common loop 3.6s (slow 120deg turn seamlessly? No, exact 360° over 3.6s is too fast — use 7.2s!)
    bf = {("spires_root", "rotation"): lambda t: (0, 360.0 * (t / 7.2), 0)}
    for i in range(8):
        bf[(f"spire_{i}", "position")] = lambda t, k=i: (0, 2.5 * math.sin(2 * math.pi * (t / 3.6) + k * 0.785) - 1.0, 0)
        bf[(f"spire_{i}", "scale")] = lambda t, k=i: (1, 0.68 + 0.38 * math.sin(2 * math.pi * (t / 3.6) + k * 0.785), 1)
    idle = _sample_clip(7.2, True, bf, samples=29)
    return {
        "id": "frost_abyss_spires", "concept_id": "C08-01", "name_ru": "Кольцо ледяных монолитов",
        "category": "auras", "rarity": "mythic", "socket": "root", "animated": True, "nodes": nodes,
        "class_offsets": {"default": [0, 0, 0], "warrior": [0, 0, 0], "ranger": [0, 0, 0], "mage": [0, 0, 0], "priest": [0, 0, 0]},
        "animations": {"idle": idle},
    }


# 18. C08-02: Necrotic Brazier Wisp Ring (auras, necromancy, animated)
def build_necrotic_wisp_braziers():
    nodes = {}
    nodes["root"] = _node(None, (0, 0, 0))
    nodes["ring_hub"] = _node("root", (0, 15.5, 0.0))
    bf = {("ring_hub", "rotation"): lambda t: (0, 360.0 * (t / 6.0), 0)}
    for i in range(3):
        a = math.radians(i * 120.0)
        bx, bz = 19.5 * math.cos(a), 19.5 * math.sin(a)
        nodes[f"brazier_{i}"] = _node("ring_hub", (bx, (i - 1) * 2.2, bz), (0, -i * 120.0, 0), [
            _box((0, 0, 0), (3.4, 1.3, 3.4), "iron", (0, 45, 0)),
            _box((0, -1.3, 0), (2.2, 1.5, 2.2), "bone_trim", (0, 45, 0)),
            _box((-1.3, 1.1, -1.3), (0.6, 2.1, 0.6), "iron"),
            _box((1.3, 1.1, -1.3), (0.6, 2.1, 0.6), "iron"),
            _box((-1.3, 1.1, 1.3), (0.6, 2.1, 0.6), "iron"),
            _box((1.3, 1.1, 1.3), (0.6, 2.1, 0.6), "iron"),
            _box((0, 2.1, 0), (1.7, 2.4, 1.7), "necrotic_fire", (0, 45, 0)),
            _box((0, 3.8, 0), (0.95, 1.6, 0.95), "necrotic_fire", (15, 20, 0)),
        ])
        bf[(f"brazier_{i}", "position")] = lambda t, k=i: (0, 1.9 * math.sin(2 * math.pi * (t / 3.0) + k * 2.094), 0)
    idle = _sample_clip(6.0, True, bf, samples=25)
    return {
        "id": "necrotic_wisp_braziers", "concept_id": "C08-02", "name_ru": "Круг железных курильниц",
        "category": "auras", "rarity": "mythic", "socket": "root", "animated": True, "nodes": nodes,
        "class_offsets": {"default": [0, 0, 0], "warrior": [0, 0, 0], "ranger": [0, 0, 0], "mage": [0, 0, 0], "priest": [0, 0, 0]},
        "animations": {"idle": idle},
    }


# 19. C09-02: Salt-Crystal Wake (trails, sea_legends, animated)
def build_salt_crystal_wake():
    nodes = {}
    nodes["root"] = _node(None, (0, 0, 0))
    nodes["wake_root"] = _node("root", (0, 0.0, 0.0))
    steps = [(-3.4, 8.8, -10), (3.5, 15.2, 8), (-3.1, 22.0, -7), (3.2, 28.8, 9), (-2.5, 35.0, -5)]
    bf = {}
    for i, (sx, sz, ry) in enumerate(steps):
        nodes[f"cluster_{i}"] = _node("wake_root", (sx, 0.25, sz), (0, ry, 0), [
            _box((0, 0.35, 0), (4.6, 0.65, 4.6), "tide_moss"),
            _box((-1.0, 1.8, -0.5), (1.4, 3.6, 1.4), "salt_prism", (14, 20, -14)),
            _box((1.2, 1.4, 0.8), (1.2, 2.7, 1.2), "ice_crystal", (-12, 45, 18)),
            _box((0.1, 2.3, -1.2), (1.05, 4.2, 1.05), "salt_prism", (-16, 12, 8)),
        ])
        def _mk_s(idx):
            def fn(t):
                ph = ((t / 2.8) - idx * 0.18) % 1.0
                s = 0.2 + 0.8 * (ph / 0.18) if ph < 0.18 else (1.0 if ph < 0.56 else 1.0 - 0.8 * ((ph - 0.56) / 0.44))
                return (s, max(0.15, s), s)
            return fn
        bf[(f"cluster_{i}", "scale")] = _mk_s(i)
    idle = _sample_clip(2.8, True, bf, samples=29)
    return {
        "id": "salt_crystal_wake", "concept_id": "C09-02", "name_ru": "Кристаллы морского отлива",
        "category": "trails", "rarity": "rare", "socket": "root", "animated": True, "nodes": nodes,
        "class_offsets": {"default": [0, 0, 0], "warrior": [0, 0, 0], "ranger": [0, 0, 0], "mage": [0, 0, 0], "priest": [0, 0, 0]},
        "animations": {"idle": idle},
    }


# 20. C10-02: Abyss Lantern Jellyfish (pets, sea_legends, animated)
def build_lantern_jelly_drifter():
    nodes = {}
    nodes["root"] = _node(None, (0, 0, 0))
    nodes["jelly_bell"] = _node("root", (16.0, 31.0, 4.5), (0, 0, 0), [
        # Ornate bronze crown cap + glowing teal glass bell dome
        _box((0, 3.6, 0), (2.4, 1.2, 2.4), "bronze", (0, 45, 0)),
        _box((0, 2.1, 0), (5.6, 2.2, 5.6), "jelly_bell"),
        _box((0, 0.3, 0), (8.2, 1.8, 8.2), "jelly_bell"),
        _box((0, -0.8, 0), (9.0, 0.85, 9.0), "bronze"),
        _box((0, -0.1, 0), (4.6, 2.8, 4.6), "teal_glass"),  # bright bioluminescent inner bulb
    ])
    tent_pos = [(-2.6, -2.6), (2.6, -2.6), (0.0, 0.0), (-2.6, 2.6), (2.6, 2.6)]
    bf = {
        ("jelly_bell", "position"): lambda t: (1.0 * math.sin(2 * math.pi * t / 3.4), 2.8 * math.sin(2 * math.pi * t / 3.4), 0.8 * math.cos(2 * math.pi * t / 3.4)),
        ("jelly_bell", "scale"): lambda t: (1.0 + 0.08 * math.sin(2 * math.pi * t / 1.7), 1.0 - 0.1 * math.sin(2 * math.pi * t / 1.7), 1.0 + 0.08 * math.sin(2 * math.pi * t / 1.7)),
    }
    for i, (tx, tz) in enumerate(tent_pos):
        h1 = 5.4 if i != 2 else 6.8
        nodes[f"tent_{i}"] = _node("jelly_bell", (tx, -1.1, tz), (0, 0, 0), [
            _box((0, -h1 * 0.5, 0), (0.95, h1, 0.95), "jelly_tent"),
        ])
        nodes[f"tip_{i}"] = _node(f"tent_{i}", (0, -h1, 0), (0, 0, 0), [
            _box((0, -2.6, 0), (0.68, 5.2, 0.68), "teal_glass" if i % 2 == 0 else "jelly_tent"),
        ])
        bf[(f"tent_{i}", "rotation")] = lambda t, k=i: (12 * math.sin(2 * math.pi * t / 3.4 + k * 0.9), 0, 10 * math.cos(2 * math.pi * t / 3.4 + k * 0.7))
        bf[(f"tip_{i}", "rotation")] = lambda t, k=i: (16 * math.sin(2 * math.pi * t / 3.4 + k * 0.9 - 0.9), 0, 14 * math.cos(2 * math.pi * t / 3.4 + k * 0.7 - 0.8))
    idle = _sample_clip(3.4, True, bf, samples=25)
    return {
        "id": "lantern_jelly_drifter", "concept_id": "C10-02", "name_ru": "Призрачная медуза-маяк",
        "category": "pets", "rarity": "mythic", "socket": "root", "animated": True, "nodes": nodes,
        "class_offsets": {"default": [0, 0, 0], "warrior": [2.2, 1.0, 1.0], "ranger": [0.5, 0.8, 1.0], "mage": [3.6, 4.4, 2.0], "priest": [1.5, 1.2, 0.5]},
        "animations": {"idle": idle},
    }


# 21. C11-01: Eclipse Chain Wrap (weapon_fx, eclipse, animated)
# Mounted around a floating showcase blade axis (matches weapon grip zone / preview sword)
def build_eclipse_chain_wrap():
    nodes = {}
    nodes["root"] = _node(None, (0, 0, 0))
    nodes["fx_hub"] = _node("root", (-13.5, 21.0, -7.5), (26, 0, -28))
    # Subtle neutral reference blade (shows exact wrapping fit!)
    nodes["preview_blade"] = _node("fx_hub", (0, 0, 0), (0, 0, 0), [
        _box((0, 0, 0), (1.3, 18.0, 0.55), "blade_steel"),
        _box((0, -9.2, 0), (5.2, 1.1, 1.1), "iron"),
        _box((0, -12.0, 0), (1.1, 5.2, 1.0), "leather"),
    ])
    ring1 = [_box((4.4 * math.cos(math.radians(i * 45)), 0, 4.4 * math.sin(math.radians(i * 45))), (0.85, 0.8, 3.85), "iron" if i % 2 == 0 else "bronze", (0, -i * 45, 0)) for i in range(8) if i != 3]
    nodes["chain_low"] = _node("fx_hub", (0, -2.5, 0), (16, 0, 14), ring1)
    ring2 = [_box((3.8 * math.cos(math.radians(i * 45)), 0, 3.8 * math.sin(math.radians(i * 45))), (0.7, 0.65, 3.35), "ember_glass" if i % 3 == 0 else "obsidian", (0, -i * 45, 0)) for i in range(8) if i != 6]
    nodes["chain_high"] = _node("fx_hub", (0, 4.8, 0), (-18, 0, -12), ring2)
    idle = _sample_clip(4.0, True, {
        ("chain_low", "rotation"): lambda t: (16, 360.0 * (t / 4.0), 14),
        ("chain_high", "rotation"): lambda t: (-18, -360.0 * (t / 4.0), -12),
        ("chain_high", "position"): lambda t: (0, 1.2 * math.sin(2 * math.pi * t / 4.0), 0),
    }, samples=25)
    return {
        "id": "eclipse_chain_wrap", "concept_id": "C11-01", "name_ru": "Оковы затмения на клинке",
        "category": "weapon_fx", "rarity": "mythic", "socket": "weapon", "animated": True, "nodes": nodes,
        "class_offsets": {"default": [0, 0, 0], "warrior": [-1.2, 2.0, -2.0], "ranger": [0.8, 0.5, -1.0], "mage": [0.5, 3.0, -2.0], "priest": [1.0, 0.8, -1.5]},
        "animations": {"idle": idle},
    }


# 22. C11-02: Frostbite Shard Sheath (weapon_fx, frost_abyss, animated)
def build_frostbite_shard_sheath():
    nodes = {}
    nodes["root"] = _node(None, (0, 0, 0))
    nodes["fx_hub"] = _node("root", (-13.5, 21.0, -7.5), (26, 0, -28))
    nodes["preview_blade"] = _node("fx_hub", (0, 0, 0), (0, 0, 0), [
        _box((0, 0, 0), (1.3, 18.0, 0.55), "blade_steel"),
        _box((0, -9.2, 0), (5.2, 1.1, 1.1), "silver_dull"),
        _box((0, -12.0, 0), (1.1, 5.2, 1.0), "leather"),
    ])
    bf = {}
    for i in range(6):
        a = math.radians(i * 60.0)
        nodes[f"fshard_{i}"] = _node("fx_hub", (3.8 * math.cos(a), -1.0 + (i % 3) * 3.4, 3.8 * math.sin(a)), (14 * math.sin(a), -i * 60.0, -14 * math.cos(a)), [
            _box((0, 0, 0), (1.1, 4.4, 1.1), "ice_crystal" if i % 2 == 0 else "ice_matte", (0, 45, 0)),
        ])
        bf[(f"fshard_{i}", "position")] = lambda t, k=i: (0, 1.4 * math.sin(2 * math.pi * t / 3.2 + k * 1.047), 0)
    bf[("fx_hub", "rotation")] = lambda t: (26, 0, -28 + 3.0 * math.sin(2 * math.pi * t / 3.2))
    idle = _sample_clip(3.2, True, bf, samples=25)
    return {
        "id": "frostbite_shard_sheath", "concept_id": "C11-02", "name_ru": "Ледяные осколки острия",
        "category": "weapon_fx", "rarity": "epic", "socket": "weapon", "animated": True, "nodes": nodes,
        "class_offsets": {"default": [0, 0, 0], "warrior": [-1.2, 2.0, -2.0], "ranger": [0.8, 0.5, -1.0], "mage": [0.5, 3.0, -2.0], "priest": [1.0, 0.8, -1.5]},
        "animations": {"idle": idle},
    }


# 23. C12-01: Citadel Oath Kneel (emotes_poses, cursed_knights, animated pose figurine)
# Includes a crisp ground oath-ring + articulated knight mannequin performing the kneel emote!
def build_citadel_kneel_salute():
    nodes = {}
    nodes["root"] = _node(None, (0, 0, 0))
    # Subtle stone sigil ring at feet + articulated armored oath-keeper rig demonstrating emote motion
    sig = [_box((14.0 * math.cos(math.radians(i * 45)), 0.3, 14.0 * math.sin(math.radians(i * 45))), (1.1, 0.5, 11.8), "iron" if i % 2 == 0 else "bronze", (0, -i * 45, 0)) for i in range(8)]
    nodes["oath_ring"] = _node("root", (0, 0, 0), (0, 0, 0), sig)
    nodes["pelvis"] = _node("root", (0, 12.0, 0), (0, 0, 0), [_box((0, 1.0, 0), (8.2, 2.8, 5.2), "leather")])
    nodes["torso"] = _node("pelvis", (0, 2.0, 0), (0, 0, 0), [
        _box((0, 5.0, 0), (9.2, 9.2, 5.6), "blued_steel"),
        _box((0, 5.6, -3.1), (4.6, 5.8, 0.8), "crimson_trim"),
    ])
    nodes["head"] = _node("torso", (0, 10.2, 0), (0, 0, 0), [
        _box((0, 3.6, 0), (7.6, 7.2, 7.4), "blued_steel"),
        _box((0, 3.4, -3.85), (5.8, 1.2, 0.5), "obsidian"),
    ])
    nodes["arm_r"] = _node("torso", (-6.2, 8.6, 0), (0, 0, 0), [
        _box((0, -4.4, 0), (3.4, 9.6, 3.8), "iron"),
        _box((0, -10.0, -3.2), (1.1, 16.0, 0.7), "blade_steel", (22, 0, 0)),  # lowered oath sword
    ])
    nodes["arm_l"] = _node("torso", (6.2, 8.6, 0), (0, 0, 0), [
        _box((0, -4.4, 0), (3.4, 9.6, 3.8), "iron"),
    ])
    nodes["leg_r"] = _node("pelvis", (-2.4, 0, 0), (0, 0, 0), [_box((0, -5.8, 0), (3.8, 11.6, 4.4), "iron")])
    nodes["leg_l"] = _node("pelvis", (2.4, 0, 0), (0, 0, 0), [_box((0, -5.8, 0), (3.8, 11.6, 4.4), "iron")])

    def env(t):
        # 0 -> 1.0 kneel down, 1.0 -> 3.0 hold vigil, 3.0 -> 4.0 stand back up
        if t < 1.0:
            u = t / 1.0
            return u * u * (3 - 2 * u)
        elif t < 3.0:
            return 1.0
        else:
            u = (4.0 - t) / 1.0
            return u * u * (3 - 2 * u)

    idle = _sample_clip(4.0, True, {
        ("pelvis", "position"): lambda t: (0, -4.2 * env(t), 0),
        ("torso", "rotation"): lambda t: (-20.0 * env(t), 0, 0),
        ("head", "rotation"): lambda t: (-24.0 * env(t), 0, 0),
        ("arm_l", "rotation"): lambda t: (48.0 * env(t), 0, -24.0 * env(t)),  # fist to heart
        ("arm_r", "rotation"): lambda t: (22.0 * env(t), 0, 12.0 * env(t)),   # sword planted down
        ("leg_r", "rotation"): lambda t: (68.0 * env(t), 0, 0),
        ("leg_l", "rotation"): lambda t: (-42.0 * env(t), 0, 0),
    }, samples=25)
    return {
        "id": "citadel_kneel_salute", "concept_id": "C12-01", "name_ru": "Коленопреклонённая клятва",
        "category": "emotes_poses", "rarity": "epic", "socket": "root", "animated": True, "nodes": nodes,
        "class_offsets": {"default": [0, 0, 0], "warrior": [0, 0, 0], "ranger": [0, 0, 0], "mage": [0, 0, 0], "priest": [0, 0, 0]},
        "animations": {"idle": idle},
    }


# 24. C12-02: Eclipse Ascension Spawn (emotes_poses, eclipse, animated arrival pose)
def build_eclipse_ascension_spawn():
    nodes = {}
    nodes["root"] = _node(None, (0, 0, 0))
    ring_lo = [_box((15.5 * math.cos(math.radians(i * 36)), 0.4, 15.5 * math.sin(math.radians(i * 36))), (1.3, 0.7, 10.6), "obsidian" if i % 2 == 0 else "ember_glass", (0, -i * 36, 0)) for i in range(10)]
    nodes["spawn_ring"] = _node("root", (0, 0, 0), (0, 0, 0), ring_lo)
    nodes["pelvis"] = _node("root", (0, 12.0, 0), (0, 0, 0), [_box((0, 1.0, 0), (8.0, 2.6, 5.0), "charcoal_silk")])
    nodes["torso"] = _node("pelvis", (0, 2.0, 0), (0, 0, 0), [
        _box((0, 5.0, 0), (8.8, 9.2, 5.2), "obsidian"),
        _box((0, 5.6, -2.85), (3.0, 5.0, 0.6), "bronze"),
    ])
    nodes["head"] = _node("torso", (0, 10.2, 0), (0, 0, 0), [
        _box((0, 3.6, 0), (7.4, 7.2, 7.2), "obsidian"),
        _box((0, 3.8, -3.75), (4.6, 1.0, 0.45), "ember_glass"),
    ])
    nodes["arm_r"] = _node("torso", (-6.0, 8.6, 0), (0, 0, 0), [_box((0, -4.4, 0), (3.2, 9.4, 3.6), "charcoal_silk")])
    nodes["arm_l"] = _node("torso", (6.0, 8.6, 0), (0, 0, 0), [_box((0, -4.4, 0), (3.2, 9.4, 3.6), "charcoal_silk")])
    nodes["leg_r"] = _node("pelvis", (-2.2, 0, 0), (0, 0, 0), [_box((0, -5.8, 0), (3.5, 11.6, 4.0), "obsidian")])
    nodes["leg_l"] = _node("pelvis", (2.2, 0, 0), (0, 0, 0), [_box((0, -5.8, 0), (3.5, 11.6, 4.0), "obsidian")])

    def lift(t):
        return 0.5 + 0.5 * math.sin(2 * math.pi * t / 4.2 - math.pi / 2)

    idle = _sample_clip(4.2, True, {
        ("pelvis", "position"): lambda t: (0, 9.5 * lift(t), 0),
        ("torso", "rotation"): lambda t: (14.0 * lift(t), 0, 0),
        ("head", "rotation"): lambda t: (18.0 * lift(t), 0, 0),
        ("arm_r", "rotation"): lambda t: (16.0 * lift(t), 0, -54.0 * lift(t)),
        ("arm_l", "rotation"): lambda t: (16.0 * lift(t), 0, 54.0 * lift(t)),
        ("leg_r", "rotation"): lambda t: (-14.0 * lift(t), 0, -8.0 * lift(t)),
        ("leg_l", "rotation"): lambda t: (-18.0 * lift(t), 0, 8.0 * lift(t)),
        ("spawn_ring", "rotation"): lambda t: (0, 360.0 * (t / 4.2), 0),
        ("spawn_ring", "scale"): lambda t: (0.75 + 0.45 * lift(t), 1.0, 0.75 + 0.45 * lift(t)),
    }, samples=25)
    return {
        "id": "eclipse_ascension_spawn", "concept_id": "C12-02", "name_ru": "Явление из затмения",
        "category": "emotes_poses", "rarity": "mythic", "socket": "root", "animated": True, "nodes": nodes,
        "class_offsets": {"default": [0, 0, 0], "warrior": [0, 0, 0], "ranger": [0, 0, 0], "mage": [0, 0, 0], "priest": [0, 0, 0]},
        "animations": {"idle": idle},
    }


def extra_prototypes():
    return [
        build_glacier_pelage_cape(),
        build_stained_glass_pinions(),
        build_porcelain_half_mask(),
        build_plague_beak_visor(),
        build_thorns_of_vespers(),
        build_wyrm_ridge_pauldron(),
        build_ossuary_censer_belt(),
        build_astral_quill_tome(),
        build_frost_abyss_spires(),
        build_necrotic_wisp_braziers(),
        build_salt_crystal_wake(),
        build_lantern_jelly_drifter(),
        build_eclipse_chain_wrap(),
        build_frostbite_shard_sheath(),
        build_citadel_kneel_salute(),
        build_eclipse_ascension_spawn(),
    ]
