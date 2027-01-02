"""COSMETICS-3D-DRAFT Batch C1: 19 unique wearable dark-fantasy 3D draft specs (no overwrite of approved 6!)."""
from __future__ import annotations


def _b(c, s, mat, r=(0, 0, 0)):
    return {"center": list(c), "size": list(s), "rotation": list(r), "mat": mat}


def _n(parent, off, rot=(0, 0, 0), boxes=None):
    return {"parent": parent, "offset": list(off), "rotation": list(rot), "boxes": boxes or []}


def batch_c1_specs() -> list[dict]:
    return [
        # 1. C01-03 corvid_feather_mantle
        {"id": "corvid_feather_mantle", "code": "C01-03", "name_ru": "Воронья пелерина-чешуя", "category": "cloaks", "socket": "back",
         "class_offsets": {"default": [0, 0, 0], "warrior": [0, 0.5, 4.4], "ranger": [0, 0.3, 3.4], "mage": [0, 0.2, 2.0], "priest": [0, 0.4, 2.2]},
         "nodes": {
             "root": _n(None, (0, 0, 0)),
             "collar": _n("root", (0, 23.4, 3.6), (0, 0, 0), [
                 _b((0, 0.8, 0), (12.8, 2.4, 4.2), "raven_feather"),
                 _b((-4.8, 0.2, -3.6), (2.2, 2.0, 4.4), "raven_feather", (0, 12, -8)),
                 _b((4.8, 0.2, -3.6), (2.2, 2.0, 4.4), "raven_feather", (0, -12, 8)),
             ]),
             "tier_1": _n("collar", (0, -1.8, 1.8), (12, 0, 0), [
                 _b((-4.2, -1.5, 0), (3.4, 4.2, 0.8), "raven_feather", (0, 0, 8)),
                 _b((-1.2, -1.8, 0.2), (3.4, 4.6, 0.8), "charcoal_silk"),
                 _b((1.8, -1.7, 0.1), (3.4, 4.4, 0.8), "raven_feather"),
                 _b((4.6, -1.2, 0), (3.0, 3.6, 0.8), "raven_feather", (0, 0, -10)),
             ]),
             "tier_2": _n("tier_1", (0, -3.8, 0.4), (6, 0, 0), [
                 _b((-3.6, -1.8, 0), (3.6, 4.8, 0.75), "raven_feather", (0, 0, 10)),
                 _b((0.0, -2.2, 0.15), (4.0, 5.4, 0.75), "charcoal_silk"),
                 _b((3.4, -1.0, 0), (3.2, 3.2, 0.75), "raven_feather", (0, 0, -12)),  # asymmetric right cut!
             ]),
         }},
        # 2. C01-04 banner_shroud
        {"id": "banner_shroud", "code": "C01-04", "name_ru": "Рваный саван знаменосца", "category": "cloaks", "socket": "back",
         "class_offsets": {"default": [0, 0, 0], "warrior": [0, 0.6, 4.6], "ranger": [0, 0.4, 3.6], "mage": [0, 0.2, 2.2], "priest": [0, 0.4, 2.4]},
         "nodes": {
             "root": _n(None, (0, 0, 0)),
             "bar": _n("root", (0, 24.4, 4.8), (0, 0, 0), [
                 _b((0, 0, 0), (11.6, 1.3, 1.3), "iron"),
                 _b((-5.9, 0, 0), (1.0, 2.0, 1.6), "bronze"),
                 _b((5.9, 0, 0), (1.0, 2.0, 1.6), "bronze"),
             ]),
             "strip_l": _n("bar", (-2.6, -1.0, 0.3), (8, 0, 0), [
                 _b((0, -9.0, 0), (4.4, 18.0, 0.7), "crimson_trim"),
                 _b((0, -19.2, 0), (1.8, 3.2, 0.65), "charcoal_silk"),
             ]),
             "strip_r": _n("bar", (2.6, -1.0, 0.5), (10, 0, 0), [
                 _b((0, -7.8, 0), (4.2, 15.6, 0.7), "crimson_trim"),
                 _b((-1.0, -16.8, 0), (1.8, 3.4, 0.65), "charcoal_silk"),
                 _b((1.2, -16.2, 0), (1.4, 2.4, 0.65), "charcoal_silk"),
             ]),
         }},
        # 3. C01-05 pelt_strap_cape
        {"id": "pelt_strap_cape", "code": "C01-05", "name_ru": "Пелерина охотника на ремнях", "category": "cloaks", "socket": "back",
         "class_offsets": {"default": [0, 0, 0], "warrior": [0, 0.5, 4.2], "ranger": [0, 0.3, 3.2], "mage": [0, 0.2, 1.8], "priest": [0, 0.3, 2.0]},
         "nodes": {
             "root": _n(None, (0, 0, 0)),
             "pelt": _n("root", (0.8, 22.8, 3.8), (12, 0, -18), [
                 _b((0, 0, 0), (12.4, 4.6, 2.6), "frost_fur"),
                 _b((-2.4, -4.4, 1.2), (8.2, 6.2, 1.2), "leather", (8, 0, 12)),
                 _b((3.4, -2.0, -2.8), (3.8, 3.2, 6.2), "frost_fur"),
             ]),
             "straps": _n("root", (0, 19.6, 0), (0, 0, 0), [
                 _b((0, 0, -2.9), (10.4, 1.2, 0.6), "leather", (0, 0, -22)),
                 _b((0, 0, -3.2), (1.8, 1.8, 0.55), "bronze"),
             ]),
         }},
        # 4. C01-08 inquisitor_scapular
        {"id": "inquisitor_scapular", "code": "C01-08", "name_ru": "Мантия суда и печати", "category": "cloaks", "socket": "back",
         "class_offsets": {"default": [0, 0, 0], "warrior": [0, 0.5, 4.4], "ranger": [0, 0.4, 3.2], "mage": [0, 0.3, 2.0], "priest": [0, 0.4, 2.2]},
         "nodes": {
             "root": _n(None, (0, 0, 0)),
             "mantle": _n("root", (0, 23.6, 0.2), (0, 0, 0), [
                 _b((0, 0.4, 3.2), (13.6, 3.2, 3.4), "charcoal_silk"),
                 _b((0, 0.6, -2.8), (11.2, 2.0, 2.2), "charcoal_silk"),
             ]),
             "stole": _n("mantle", (0, -0.6, 4.6), (6, 0, 0), [
                 _b((0, -9.5, 0), (6.0, 19.0, 0.8), "oxblood_lthr"),
                 _b((0, -6.0, 0.55), (2.2, 2.2, 0.45), "wax_seal"),
                 _b((0, -14.0, 0.55), (2.0, 2.0, 0.45), "wax_seal"),
                 _b((0, -18.5, 0.1), (6.6, 1.4, 0.9), "bronze"),
             ]),
         }},
        # 5. C01-11 moss_draped_poncho
        {"id": "moss_draped_poncho", "code": "C01-11", "name_ru": "Пончо лесного погоста", "category": "cloaks", "socket": "back",
         "class_offsets": {"default": [0, 0, 0], "warrior": [0, 0.6, 4.0], "ranger": [0, 0.3, 3.0], "mage": [0, 0.2, 1.6], "priest": [0, 0.3, 1.8]},
         "nodes": {
             "root": _n(None, (0, 0, 0)),
             "poncho": _n("root", (0, 22.8, 0.4), (0, 0, 0), [
                 _b((0, 0, 0), (14.4, 3.2, 10.6), "tide_moss"),
                 _b((0, -4.6, 4.2), (10.6, 7.6, 1.1), "tide_moss", (10, 0, 0)),
                 _b((0, -9.2, 4.8), (6.2, 4.2, 1.0), "leather", (12, 0, 0)),
                 _b((0, -4.2, -4.1), (8.4, 6.2, 1.0), "tide_moss", (-8, 0, 0)),
             ]),
             "twig": _n("poncho", (6.2, 2.4, -0.6), (12, 0, -24), [
                 _b((0, 1.8, 0), (0.8, 4.8, 0.8), "leather"),
                 _b((1.2, 3.2, 0.4), (0.6, 2.6, 0.6), "leather", (0, 0, -35)),
             ]),
         }},
        # 6. C01-12 pharaoh_linen_stole
        {"id": "pharaoh_linen_stole", "code": "C01-12", "name_ru": "Ленты забытой династии", "category": "cloaks", "socket": "back",
         "class_offsets": {"default": [0, 0, 0], "warrior": [0, 0.5, 4.4], "ranger": [0, 0.3, 3.4], "mage": [0, 0.2, 2.0], "priest": [0, 0.3, 2.2]},
         "nodes": {
             "root": _n(None, (0, 0, 0)),
             "yoke": _n("root", (0, 23.4, 4.2), (0, 0, 0), [
                 _b((0, 0, 0), (12.0, 2.0, 1.8), "bronze"),
             ]),
             "ribbons": _n("yoke", (0, -0.8, 0.4), (10, 0, 0), [
                 _b((-4.6, -9.5, 0), (1.9, 19.0, 0.55), "parchment", (0, 0, 6)),
                 _b((-1.6, -10.8, 0.2), (1.9, 21.6, 0.55), "parchment", (0, 0, 2)),
                 _b((1.6, -10.2, 0.2), (1.9, 20.4, 0.55), "parchment", (0, 0, -2)),
                 _b((4.6, -8.8, 0), (1.9, 17.6, 0.55), "parchment", (0, 0, -6)),
                 _b((-1.6, -18.0, 0.3), (2.1, 1.8, 0.65), "verdigris"),
                 _b((1.6, -17.0, 0.3), (2.1, 1.8, 0.65), "verdigris"),
             ]),
         }},
        # 7. C01-18 ashfall_scarf_cloak
        {"id": "ashfall_scarf_cloak", "code": "C01-18", "name_ru": "Длинный шарф пепельного странника", "category": "cloaks", "socket": "back",
         "class_offsets": {"default": [0, 0, 0], "warrior": [0, 0.5, 4.2], "ranger": [0, 0.3, 3.2], "mage": [0, 0.2, 1.8], "priest": [0, 0.4, 2.0]},
         "nodes": {
             "root": _n(None, (0, 0, 0)),
             "wrap": _n("root", (0, 24.4, 0.2), (0, 0, 0), [
                 _b((0, 0.2, 0), (11.8, 3.6, 8.6), "charred_stone"),
                 _b((0, -0.6, -4.4), (9.8, 2.8, 1.4), "frost_wool"),
             ]),
             "tails": _n("wrap", (0, -0.8, 4.2), (12, 0, 0), [
                 _b((-2.8, -9.8, 0), (3.4, 19.6, 0.8), "frost_wool", (0, 0, 4)),
                 _b((2.6, -7.4, 0.3), (3.0, 14.8, 0.8), "charred_stone", (0, 0, -8)),
             ]),
         }},
        # 8. C02-12 inquisitor_cross_rack
        {"id": "inquisitor_cross_rack", "code": "C02-12", "name_ru": "Походный крест дознавателя", "category": "wings_back", "socket": "back",
         "class_offsets": {"default": [0, 0, 0], "warrior": [0, 0.6, 5.2], "ranger": [0, 0.4, 3.8], "mage": [0, 0.3, 2.2], "priest": [0, 0.5, 2.6]},
         "nodes": {
             "root": _n(None, (0, 0, 0)),
             "cross": _n("root", (0, 22.0, 6.2), (0, 0, 6), [
                 _b((0, 0, 0), (2.4, 28.0, 1.8), "iron"),
                 _b((0, 6.2, 0), (15.6, 2.2, 1.7), "iron"),
                 _b((0, 6.2, 0.9), (3.8, 3.8, 0.7), "bronze"),
                 _b((0, 6.2, 1.3), (1.8, 1.8, 0.6), "wax_seal"),
                 _b((-6.8, 6.2, 0), (1.4, 3.0, 2.0), "bronze"),
                 _b((6.8, 6.2, 0), (1.4, 3.0, 2.0), "bronze"),
             ]),
         }},
        # 9. C02-14 sunken_anchor_rig
        {"id": "sunken_anchor_rig", "code": "C02-14", "name_ru": "Разломанный якорь матроса", "category": "wings_back", "socket": "back",
         "class_offsets": {"default": [0, 0, 0], "warrior": [0, 0.6, 5.4], "ranger": [0, 0.4, 4.0], "mage": [0, 0.2, 2.4], "priest": [0, 0.4, 2.6]},
         "nodes": {
             "root": _n(None, (0, 0, 0)),
             "anchor": _n("root", (1.2, 21.6, 6.6), (0, 0, -28), [
                 _b((0, 0, 0), (2.6, 22.0, 2.2), "verdigris"),
                 _b((0, 7.6, 0), (11.2, 2.0, 2.0), "iron"),
                 _b((0, 11.4, 0), (3.8, 3.8, 1.4), "iron"),
                 _b((-4.6, -8.8, 0), (9.2, 2.4, 2.2), "iron", (0, 0, -32)),
                 _b((4.6, -8.8, 0), (9.2, 2.4, 2.2), "verdigris", (0, 0, 32)),
                 _b((-8.6, -5.6, 0), (2.8, 4.4, 2.4), "bronze", (0, 0, 18)),
             ]),
         }},
        # 10. C02-20 coffin_lid_shield
        {"id": "coffin_lid_shield", "code": "C02-20", "name_ru": "Крышка фамильного саркофага", "category": "wings_back", "socket": "back",
         "class_offsets": {"default": [0, 0, 0], "warrior": [0, 0.6, 5.6], "ranger": [0, 0.4, 4.2], "mage": [0, 0.3, 2.6], "priest": [0, 0.5, 2.8]},
         "nodes": {
             "root": _n(None, (0, 0, 0)),
             "lid": _n("root", (0, 20.8, 6.6), (0, 0, 4), [
                 _b((0, 1.0, 0), (10.6, 20.0, 2.0), "charred_stone"),
                 _b((0, 11.4, 0), (7.6, 4.2, 2.0), "charred_stone"),
                 _b((0, -9.8, 0), (7.8, 3.6, 2.0), "charred_stone"),
                 _b((-4.6, 4.0, 1.15), (2.4, 1.6, 0.7), "iron"),
                 _b((4.6, 4.0, 1.15), (2.4, 1.6, 0.7), "iron"),
                 _b((-4.6, -4.0, 1.15), (2.4, 1.6, 0.7), "iron"),
                 _b((0.8, 1.8, 1.05), (0.8, 14.2, 0.45), "obsidian", (0, 0, -14)),  # deep crack
             ]),
         }},
        # 11. C03-05 ash_cloth_wrap
        {"id": "ash_cloth_wrap", "code": "C03-05", "name_ru": "Бинты пепельной клятвы", "category": "masks", "socket": "head",
         "class_offsets": {"default": [0, 0, 0], "warrior": [0, 0.2, -1.7], "ranger": [0, -0.4, -2.3], "mage": [0, -1.8, 0.2], "priest": [0, 0.3, -1.1]},
         "nodes": {
             "root": _n(None, (0, 0, 0)),
             "wrap": _n("root", (0, 25.4, -4.8), (0, 0, 0), [
                 _b((0, 0.8, -0.2), (8.8, 1.5, 1.4), "parchment", (0, 0, 4)),
                 _b((0, -0.6, -0.3), (8.6, 1.6, 1.4), "frost_wool", (0, 0, -5)),
                 _b((0, -1.8, -0.1), (8.0, 1.4, 1.3), "parchment", (0, 0, 3)),
                 _b((-4.4, -0.2, 2.2), (0.7, 2.8, 4.8), "frost_wool"),
                 _b((4.4, -0.2, 2.2), (0.7, 2.8, 4.8), "frost_wool"),
             ]),
         }},
        # 12. C03-07 carved_wood_stag
        {"id": "carved_wood_stag", "code": "C03-07", "name_ru": "Деревянная личина лесного оленя", "category": "masks", "socket": "head",
         "class_offsets": {"default": [0, 0, 0], "warrior": [0, 0.3, -1.8], "ranger": [0, -0.3, -2.4], "mage": [0, -1.6, 0.2], "priest": [0, 0.4, -1.2]},
         "nodes": {
             "root": _n(None, (0, 0, 0)),
             "face": _n("root", (0, 27.6, -5.1), (0, 0, 0), [
                 _b((0, 1.0, -0.3), (7.6, 3.6, 1.2), "leather"),
                 _b((0, -1.6, -0.5), (5.2, 3.0, 1.4), "leather"),
                 _b((0, -3.4, -0.6), (2.8, 1.8, 1.4), "bone_trim"),
                 _b((-1.9, 0.5, -0.9), (1.6, 1.0, 0.4), "obsidian"),
                 _b((1.9, 0.5, -0.9), (1.6, 1.0, 0.4), "obsidian"),
                 _b((2.6, 4.2, -0.2), (1.1, 4.8, 1.0), "bone_trim", (0, 0, -22)),
                 _b((4.0, 5.4, 0.2), (0.8, 2.8, 0.8), "bone_trim", (0, 0, -48)),
                 _b((-2.4, 3.0, -0.2), (1.0, 2.2, 1.0), "bone_trim", (0, 0, 18)),
             ]),
         }},
        # 13. C03-09 skull_jaw_guard
        {"id": "skull_jaw_guard", "code": "C03-09", "name_ru": "Костяное забрало жнеца", "category": "masks", "socket": "head",
         "class_offsets": {"default": [0, 0, 0], "warrior": [0, 0.2, -1.7], "ranger": [0, -0.4, -2.3], "mage": [0, -1.8, 0.2], "priest": [0, 0.3, -1.1]},
         "nodes": {
             "root": _n(None, (0, 0, 0)),
             "jaw": _n("root", (0, 25.0, -5.0), (0, 0, 0), [
                 _b((0, 0.2, -0.4), (7.8, 2.6, 1.5), "bone_trim"),
                 _b((0, -1.5, -0.6), (6.0, 1.8, 1.7), "bone_trim"),
                 _b((-2.2, 0.2, -1.2), (0.6, 2.2, 0.45), "iron"),
                 _b((-0.7, 0.2, -1.2), (0.6, 2.2, 0.45), "iron"),
                 _b((0.7, 0.2, -1.2), (0.6, 2.2, 0.45), "iron"),
                 _b((2.2, 0.2, -1.2), (0.6, 2.2, 0.45), "iron"),
                 _b((-4.2, 0.6, 2.0), (0.6, 1.0, 4.6), "iron"),
                 _b((4.2, 0.6, 2.0), (0.6, 1.0, 4.6), "iron"),
             ]),
         }},
        # 14. C03-15 iron_cage_muzzle
        {"id": "iron_cage_muzzle", "code": "C03-15", "name_ru": "Решётка немого покаяния", "category": "masks", "socket": "head",
         "class_offsets": {"default": [0, 0, 0], "warrior": [0, 0.2, -1.8], "ranger": [0, -0.4, -2.4], "mage": [0, -1.8, 0.2], "priest": [0, 0.3, -1.1]},
         "nodes": {
             "root": _n(None, (0, 0, 0)),
             "cage": _n("root", (0, 25.4, -5.6), (0, 0, 0), [
                 _b((0, 1.4, -0.6), (8.2, 0.65, 2.6), "iron"),
                 _b((0, -1.6, -0.6), (7.6, 0.65, 2.6), "iron"),
                 _b((-2.8, -0.1, -1.6), (0.6, 3.2, 0.6), "iron"),
                 _b((-1.0, -0.1, -1.6), (0.6, 3.2, 0.6), "iron"),
                 _b((1.0, -0.1, -1.6), (0.6, 3.2, 0.6), "iron"),
                 _b((2.8, -0.1, -1.6), (0.6, 3.2, 0.6), "iron"),
                 _b((0, -2.4, -1.4), (1.8, 1.8, 1.0), "bronze"),  # chin padlock
             ]),
         }},
        # 15. C05-03 cursed_tome_guard
        {"id": "cursed_tome_guard", "code": "C05-03", "name_ru": "Наплечник прикованной книги", "category": "pauldrons", "socket": "torso",
         "class_offsets": {"default": [0, 0, 0], "warrior": [1.8, 1.6, 0], "ranger": [-1.2, 0, 0], "mage": [-1.0, 0, 0], "priest": [0.2, 0.4, 0]},
         "nodes": {
             "root": _n(None, (0, 0, 0)),
             "plate": _n("root", (8.2, 23.2, 0.0), (0, 0, 18), [
                 _b((0, 0, 0), (5.6, 3.2, 7.6), "iron"),
                 _b((1.2, 1.8, -0.2), (4.6, 5.4, 3.6), "tome_leather", (12, 0, -24)),
                 _b((1.2, 1.8, -0.2), (4.8, 0.8, 3.8), "bronze", (12, 0, -24)),
                 _b((2.6, 1.8, 0.4), (0.7, 5.2, 3.0), "parchment", (12, 0, -24)),
             ]),
         }},
        # 16. C05-04 frost_horn_spaulders
        {"id": "frost_horn_spaulders", "code": "C05-04", "name_ru": "Плечи ледяного клыка", "category": "pauldrons", "socket": "torso",
         "class_offsets": {"default": [0, 0, 0], "warrior": [1.8, 1.6, 0], "ranger": [-1.2, 0, 0], "mage": [-1.0, 0, 0], "priest": [0.2, 0.4, 0]},
         "nodes": {
             "root": _n(None, (0, 0, 0)),
             "left": _n("root", (8.4, 23.2, 0), (0, 0, 16), [
                 _b((0, 0, 0), (5.8, 3.2, 7.8), "frost_wool"),
                 _b((0.8, 3.8, -0.4), (2.2, 6.2, 2.2), "ice_crystal", (10, 0, -24)),
                 _b((1.8, 7.2, -0.8), (1.3, 3.2, 1.3), "ice_matte", (16, 0, -34)),
             ]),
             "right": _n("root", (-8.4, 22.8, 0), (0, 0, -14), [
                 _b((0, 0, 0), (5.2, 2.8, 7.0), "frost_fur"),
             ]),
         }},
        # 17. C05-10 inquisitor_spike_rail
        {"id": "inquisitor_spike_rail", "code": "C05-10", "name_ru": "Шипастая дуга покаяния", "category": "pauldrons", "socket": "torso",
         "class_offsets": {"default": [0, 0, 0], "warrior": [1.8, 1.6, 0], "ranger": [-1.2, 0, 0], "mage": [-1.0, 0, 0], "priest": [0.2, 0.4, 0]},
         "nodes": {
             "root": _n(None, (0, 0, 0)),
             "rail": _n("root", (8.6, 23.4, 0), (0, 0, 18), [
                 _b((0, 0, 0), (5.4, 2.6, 8.2), "iron"),
                 _b((1.6, 2.2, -2.4), (1.0, 3.6, 1.0), "blued_steel"),
                 _b((1.8, 2.6, 0.0), (1.0, 4.4, 1.0), "blued_steel"),
                 _b((1.6, 2.2, 2.4), (1.0, 3.6, 1.0), "blued_steel"),
                 _b((2.8, -3.6, 0), (1.8, 6.2, 0.7), "crimson_trim"),
             ]),
         }},
        # 18. C05-16 ash_bandage_guard
        {"id": "ash_bandage_guard", "code": "C05-16", "name_ru": "Обожжённые обмотки и пряжки", "category": "pauldrons", "socket": "torso",
         "class_offsets": {"default": [0, 0, 0], "warrior": [1.6, 1.4, 0], "ranger": [-1.0, 0, 0], "mage": [-0.8, 0, 0], "priest": [0.2, 0.3, 0]},
         "nodes": {
             "root": _n(None, (0, 0, 0)),
             "guard": _n("root", (-7.8, 22.8, 0), (0, 0, -14), [
                 _b((0, 0.8, 0), (5.2, 2.0, 6.8), "charred_stone"),
                 _b((0, -0.8, 0), (5.0, 1.6, 6.6), "parchment"),
                 _b((0, -2.2, 0), (4.6, 1.4, 6.2), "leather"),
                 _b((-2.6, -0.4, -1.6), (0.6, 1.8, 1.8), "bronze"),
             ]),
         }},
        # 19. C06-05 eclipse_hourglass
        {"id": "eclipse_hourglass", "code": "C06-05", "name_ru": "Песочные часы затмения", "category": "relics_belt", "socket": "belt",
         "class_offsets": {"default": [0, 0, 0], "warrior": [1.6, 0.4, 0], "ranger": [-0.2, 0, 0], "mage": [0.4, 0, 0], "priest": [1.2, 0, 0]},
         "nodes": {
             "root": _n(None, (0, 0, 0)),
             "belt": _n("root", (0, 13.4, 0), (0, 0, 0), [
                 _b((0, 0, 0), (11.2, 1.3, 7.6), "leather"),
             ]),
             "hourglass": _n("belt", (6.8, -3.2, -1.2), (0, 0, 8), [
                 _b((0, 3.2, 0), (3.4, 0.8, 3.4), "bronze"),
                 _b((0, 1.6, 0), (2.4, 2.4, 2.4), "obsidian"),
                 _b((0, 0.0, 0), (0.8, 1.2, 0.8), "ember_glass"),
                 _b((0, -1.6, 0), (2.4, 2.4, 2.4), "ember_glass"),
                 _b((0, -3.2, 0), (3.4, 0.8, 3.4), "bronze"),
                 _b((-1.5, 0, 0), (0.5, 6.4, 0.5), "iron"),
                 _b((1.5, 0, 0), (0.5, 6.4, 0.5), "iron"),
             ]),
         }},
    ]
