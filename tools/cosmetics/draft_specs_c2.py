"""COSMETICS-3D-DRAFT Batch C2: 9 complex 3D draft specs (7 pets + 1 weapon FX + 1 pose figurine)."""
from __future__ import annotations

import math


def _b(c, s, mat, r=(0, 0, 0)):
    return {"center": list(c), "size": list(s), "rotation": list(r), "mat": mat}


def _n(parent, off, rot=(0, 0, 0), boxes=None):
    return {"parent": parent, "offset": list(off), "rotation": list(rot), "boxes": boxes or []}


def batch_c2_specs() -> list[dict]:
    return [
        # 1. C10-06 frost_owl_automaton
        {"id": "frost_owl_automaton", "code": "C10-06", "name_ru": "Серебряный филин стужи", "category": "pets", "socket": "root",
         "class_offsets": {"default": [0, 0, 0], "warrior": [2, 1, 0], "ranger": [0, 0.5, 0], "mage": [3, 4, 0], "priest": [1, 1, 0]},
         "nodes": {
             "root": _n(None, (0, 0, 0)),
             "body": _n("root", (15.5, 31.0, 2.0), (0, -18, 0), [
                 _b((0, 0, 0), (6.0, 7.6, 5.2), "silver_dull"),
                 _b((0, 3.2, -1.8), (5.2, 2.8, 2.4), "frost_fur"),
                 _b((-1.6, 3.4, -3.1), (2.2, 2.2, 0.9), "ice_crystal"),
                 _b((1.6, 3.4, -3.1), (2.2, 2.2, 0.9), "ice_crystal"),
                 _b((0, 2.4, -3.0), (1.0, 1.4, 1.0), "iron"),
                 _b((-2.4, 5.0, -0.6), (1.6, 2.4, 1.4), "silver_dull", (0, 0, 18)),
                 _b((2.4, 5.0, -0.6), (1.6, 2.4, 1.4), "silver_dull", (0, 0, -18)),
                 _b((0, -3.8, 2.4), (3.8, 1.6, 3.4), "frost_wool", (-18, 0, 0)),
             ]),
             "wing_l": _n("body", (3.4, 1.4, 0), (0, -12, 18), [_b((4.2, 0, 0), (8.4, 4.4, 0.9), "frost_wool"), _b((7.6, -1.0, 0), (3.6, 2.8, 0.7), "ice_matte")]),
             "wing_r": _n("body", (-3.4, 1.4, 0), (0, 12, -18), [_b((-4.2, 0, 0), (8.4, 4.4, 0.9), "frost_wool"), _b((-7.6, -1.0, 0), (3.6, 2.8, 0.7), "ice_matte")]),
         }},
        # 2. C10-07 bone_moth_familiar
        {"id": "bone_moth_familiar", "code": "C10-07", "name_ru": "Мотылёк склепа", "category": "pets", "socket": "root",
         "class_offsets": {"default": [0, 0, 0], "warrior": [2, 1, 0], "ranger": [0, 0.5, 0], "mage": [3, 4, 0], "priest": [1, 1, 0]},
         "nodes": {
             "root": _n(None, (0, 0, 0)),
             "body": _n("root", (-15.0, 30.5, 2.5), (14, 22, 0), [
                 _b((0, 0, 0), (2.2, 6.2, 2.2), "obsidian"),
                 _b((0, 3.4, -0.6), (1.8, 1.8, 1.8), "bone_trim"),
                 _b((-1.0, 4.8, -1.2), (0.6, 2.8, 0.6), "bone_trim", (0, 0, 22)),
                 _b((1.0, 4.8, -1.2), (0.6, 2.8, 0.6), "bone_trim", (0, 0, -22)),
             ]),
             "wing_l": _n("body", (1.2, 1.2, 0), (0, -14, 10), [
                 _b((4.6, 1.4, 0), (9.2, 5.4, 0.6), "parchment"),
                 _b((4.8, 1.4, -0.35), (2.4, 2.4, 0.3), "moth_eye"),
                 _b((3.4, -2.6, 0.1), (6.4, 3.6, 0.5), "moth_wing"),
             ]),
             "wing_r": _n("body", (-1.2, 1.2, 0), (0, 14, -10), [
                 _b((-4.6, 1.4, 0), (9.2, 5.4, 0.6), "parchment"),
                 _b((-4.8, 1.4, -0.35), (2.4, 2.4, 0.3), "moth_eye"),
                 _b((-3.4, -2.6, 0.1), (6.4, 3.6, 0.5), "moth_wing"),
             ]),
         }},
        # 3. C10-10 eclipse_eye_orb
        {"id": "eclipse_eye_orb", "code": "C10-10", "name_ru": "Дремлющий шар затмения", "category": "pets", "socket": "root",
         "class_offsets": {"default": [0, 0, 0], "warrior": [2, 1, 0], "ranger": [0, 0.5, 0], "mage": [3, 4, 0], "priest": [1, 1, 0]},
         "nodes": {
             "root": _n(None, (0, 0, 0)),
             "orb": _n("root", (15.0, 29.0, 1.5), (0, -12, 0), [
                 _b((0, 0, 0), (5.8, 5.8, 5.8), "obsidian"),
                 _b((0, 0, -3.0), (4.6, 1.1, 0.6), "ember_glass"),
                 _b((0, 0, 0), (8.6, 0.8, 8.6), "bronze", (28, 0, 18)),
             ]),
             "ring_b": _n("orb", (0, 0, 0), (-34, 20, -24), [
                 _b((4.6 * math.cos(math.radians(i * 45)), 0, 4.6 * math.sin(math.radians(i * 45))), (0.7, 0.7, 3.6), "iron", (0, -i * 45, 0))
                 for i in range(8)
             ]),
         }},
        # 4. C10-11 sand_scarab_drone
        {"id": "sand_scarab_drone", "code": "C10-11", "name_ru": "Крылатый скарабей руин", "category": "pets", "socket": "root",
         "class_offsets": {"default": [0, 0, 0], "warrior": [2, 1, 0], "ranger": [0, 0.5, 0], "mage": [3, 4, 0], "priest": [1, 1, 0]},
         "nodes": {
             "root": _n(None, (0, 0, 0)),
             "shell": _n("root", (14.5, 29.5, 0.5), (18, -15, 0), [
                 _b((0, 0, 0), (4.8, 2.8, 6.2), "bronze"),
                 _b((0, 1.6, 0.2), (3.8, 1.2, 4.6), "verdigris"),
                 _b((0, -0.4, -3.4), (2.4, 1.6, 1.8), "obsidian"),
                 _b((-1.0, 0.0, -4.4), (0.8, 0.8, 0.8), "flame_amber"),
                 _b((1.0, 0.0, -4.4), (0.8, 0.8, 0.8), "flame_amber"),
             ]),
             "wings": _n("shell", (0, 1.2, 0.4), (0, 0, 0), [
                 _b((-5.0, 0.4, 0.8), (6.4, 0.5, 2.8), "parchment", (0, 18, -14)),
                 _b((5.0, 0.4, 0.8), (6.4, 0.5, 2.8), "parchment", (0, -18, 14)),
             ]),
         }},
        # 5. C10-14 stone_glyph_tablet
        {"id": "stone_glyph_tablet", "code": "C10-14", "name_ru": "Древний камень-наблюдатель", "category": "pets", "socket": "root",
         "class_offsets": {"default": [0, 0, 0], "warrior": [2, 1, 0], "ranger": [0, 0.5, 0], "mage": [3, 4, 0], "priest": [1, 1, 0]},
         "nodes": {
             "root": _n(None, (0, 0, 0)),
             "tablet": _n("root", (-15.0, 29.0, 2.0), (0, 16, 4), [
                 _b((0, 0, 0), (5.2, 8.8, 1.4), "slate_rune"),
                 _b((0, 5.2, 0), (2.8, 2.2, 1.4), "charred_stone", (0, 0, 45)),
                 _b((0, -5.2, 0), (2.8, 2.2, 1.4), "charred_stone", (0, 0, 45)),
                 _b((-4.4, 1.6, 1.0), (1.4, 2.0, 1.0), "slate_rune"),
                 _b((4.6, -2.0, -0.8), (1.2, 1.6, 1.0), "bronze"),
             ]),
         }},
        # 6. C10-15 armored_bat_courier
        {"id": "armored_bat_courier", "code": "C10-15", "name_ru": "Латная летучая мышь", "category": "pets", "socket": "root",
         "class_offsets": {"default": [0, 0, 0], "warrior": [2, 1, 0], "ranger": [0, 0.5, 0], "mage": [3, 4, 0], "priest": [1, 1, 0]},
         "nodes": {
             "root": _n(None, (0, 0, 0)),
             "torso": _n("root", (15.0, 31.5, 2.5), (16, -20, 0), [
                 _b((0, 0, 0), (3.4, 4.8, 3.0), "blued_steel"),
                 _b((-1.2, 3.0, -0.4), (1.2, 2.2, 1.0), "iron", (0, 0, 14)),
                 _b((1.2, 3.0, -0.4), (1.2, 2.2, 1.0), "iron", (0, 0, -14)),
                 _b((0, -2.8, -0.6), (2.6, 1.8, 2.0), "parchment"),  # courier scroll pouch
             ]),
             "wing_l": _n("torso", (1.8, 1.4, 0), (0, -16, 12), [
                 _b((4.8, 1.8, 0), (9.6, 1.0, 0.8), "iron", (0, 0, 18)),
                 _b((5.2, -0.8, 0.1), (9.0, 4.6, 0.55), "charcoal_silk"),
             ]),
             "wing_r": _n("torso", (-1.8, 1.4, 0), (0, 16, -12), [
                 _b((-4.8, 1.8, 0), (9.6, 1.0, 0.8), "iron", (0, 0, -18)),
                 _b((-5.2, -0.8, 0.1), (9.0, 4.6, 0.55), "charcoal_silk"),
             ]),
         }},
        # 7. C10-16 sea_shell_sprite
        {"id": "sea_shell_sprite", "code": "C10-16", "name_ru": "Раковина-жемчужина", "category": "pets", "socket": "root",
         "class_offsets": {"default": [0, 0, 0], "warrior": [2, 1, 0], "ranger": [0, 0.5, 0], "mage": [3, 4, 0], "priest": [1, 1, 0]},
         "nodes": {
             "root": _n(None, (0, 0, 0)),
             "shell": _n("root", (-14.5, 29.0, 1.5), (0, 22, 0), [
                 _b((0, 0.8, 1.2), (6.4, 6.0, 1.8), "salt_prism", (-26, 0, 0)),
                 _b((0, -2.0, -0.6), (6.2, 2.0, 5.2), "tide_moss", (10, 0, 0)),
                 _b((0, -0.4, -0.2), (2.4, 2.4, 2.4), "teal_glass"),  # glowing pearl
             ]),
         }},
        # 8. C11-05 inquisitor_wax_wrap (weapon FX on reference hilt)
        {"id": "inquisitor_wax_wrap", "code": "C11-05", "name_ru": "Опечатанная рукоять", "category": "weapon_fx", "socket": "weapon",
         "class_offsets": {"default": [0, 0, 0], "warrior": [-1, 2, -2], "ranger": [0.8, 0.5, -1], "mage": [0.5, 3, -2], "priest": [1, 0.8, -1.5]},
         "nodes": {
             "root": _n(None, (0, 0, 0)),
             "hilt": _n("root", (-12.5, 20.0, -7.0), (22, 0, -24), [
                 _b((0, 0, 0), (1.3, 18.0, 0.6), "blade_steel"),
                 _b((0, -9.0, 0), (5.2, 1.2, 1.2), "iron"),
                 _b((0, -12.0, 0), (1.3, 5.6, 1.3), "parchment"),
                 _b((0, -9.8, -0.9), (2.2, 2.2, 0.7), "wax_seal"),
                 _b((0.4, -12.6, -0.8), (1.3, 5.2, 0.45), "crimson_trim", (0, 0, -12)),
                 _b((-0.6, -12.8, 0.8), (1.2, 4.4, 0.45), "parchment", (0, 0, 14)),
             ]),
         }},
        # 9. C12-12 lost_seal_stamp (pose figurine)
        {"id": "lost_seal_stamp", "code": "C12-12", "name_ru": "Печать древнего зала", "category": "emotes_poses", "socket": "root",
         "class_offsets": {"default": [0, 0, 0], "warrior": [0, 0, 0], "ranger": [0, 0, 0], "mage": [0, 0, 0], "priest": [0, 0, 0]},
         "nodes": {
             "root": _n(None, (0, 0, 0)),
             "seal_ring": _n("root", (0, 0.3, -2.0), (0, 0, 0), [
                 _b((12.0 * math.cos(math.radians(i * 45)), 0, 12.0 * math.sin(math.radians(i * 45))), (1.3, 0.5, 9.6), "bronze" if i % 2 == 0 else "slate_rune", (0, -i * 45, 0))
                 for i in range(8)
             ]),
             "pelvis": _n("root", (0, 9.2, 0), (0, 0, 0), [_b((0, 0.8, 0), (8.2, 2.6, 5.2), "leather")]),
             "torso": _n("pelvis", (0, 1.8, 0), (-26, 0, 0), [_b((0, 4.6, 0), (9.0, 9.0, 5.4), "charred_stone")]),
             "head": _n("torso", (0, 9.6, 0), (-18, 0, 0), [_b((0, 3.4, 0), (7.6, 7.2, 7.4), "bronze")]),
             "arm_r": _n("torso", (-6.2, 8.2, 0), (54, 0, 12), [_b((0, -4.6, 0), (3.4, 9.6, 3.6), "iron"), _b((0, -10.2, -0.4), (3.0, 1.8, 3.0), "slate_rune")]),
             "arm_l": _n("torso", (6.2, 8.2, 0), (14, 0, -28), [_b((0, -4.4, 0), (3.4, 9.2, 3.6), "iron")]),
             "leg_r": _n("pelvis", (-2.4, 0, 0), (54, 0, 0), [_b((0, -5.0, 0), (3.8, 10.0, 4.2), "charred_stone")]),
             "leg_l": _n("pelvis", (2.4, 0, 0), (-32, 0, 0), [_b((0, -5.0, 0), (3.8, 10.0, 4.2), "charred_stone")]),
         }},
    ]
