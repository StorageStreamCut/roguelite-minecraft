"""Compile & validate all 240 unique cosmetic concepts into docs/cosmetics/concepts.json."""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

from concepts_a import CAT_01_CLOAKS, CAT_02_WINGS_BACK, CAT_03_MASKS, CAT_04_CROWNS
from concepts_b import CAT_05_PAULDRONS, CAT_06_RELICS_BELT, CAT_07_ORBITALS, CAT_08_AURAS
from concepts_c import CAT_09_TRAILS, CAT_10_PETS, CAT_11_WEAPON_FX, CAT_12_EMOTES_POSES

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs/cosmetics/concepts.json"

CATEGORIES = [
    ("cloaks", "Плащи и мантии", "C01", CAT_01_CLOAKS),
    ("wings_back", "Крылья и спинные конструкции", "C02", CAT_02_WINGS_BACK),
    ("masks", "Маски и забрала", "C03", CAT_03_MASKS),
    ("crowns", "Короны, диадемы и головные украшения", "C04", CAT_04_CROWNS),
    ("pauldrons", "Наплечники и декоративная броня", "C05", CAT_05_PAULDRONS),
    ("relics_belt", "Реликвии, амулеты и украшения пояса", "C06", CAT_06_RELICS_BELT),
    ("orbitals", "Парящие артефакты и орбитальные спутники", "C07", CAT_07_ORBITALS),
    ("auras", "Магические ауры и эффекты вокруг персонажа", "C08", CAT_08_AURAS),
    ("trails", "Следы, частицы шагов и эффекты перемещения", "C09", CAT_09_TRAILS),
    ("pets", "Декоративные питомцы и фамильяры", "C10", CAT_10_PETS),
    ("weapon_fx", "Визуальные украшения оружия", "C11", CAT_11_WEAPON_FX),
    ("emotes_poses", "Анимации эмоций, поз и появления персонажа", "C12", CAT_12_EMOTES_POSES),
]

THEMES = [
    ("cursed_knights", "Проклятые рыцари"),
    ("eclipse", "Затмение"),
    ("ash", "Пепел"),
    ("frost_abyss", "Ледяная бездна"),
    ("ancient_gods", "Древние боги"),
    ("necromancy", "Некромантия"),
    ("forest_spirits", "Лесные духи"),
    ("inquisition", "Инквизиция"),
    ("star_magic", "Звёздная магия"),
    ("sea_legends", "Морские легенды"),
    ("dragons", "Драконы"),
    ("lost_civ", "Забытые цивилизации"),
]

RARITY_TIERS = [
    {"id": "common", "name_ru": "Ремесленный", "accent_hex": "#6F7680",
     "visual_language": "Грубая ткань, промасленная кожа, кованое железо, бечёвка. Сдержанный силуэт без ярких акцентов."},
    {"id": "rare", "name_ru": "Орденский", "accent_hex": "#4B8B8C",
     "visual_language": "Состаренная бронза, вердигри, сукно, кость и сургуч. Асимметрия и спокойное вторичное движение."},
    {"id": "epic", "name_ru": "Реликтовый", "accent_hex": "#8A5CA8",
     "visual_language": "Выразительный многослойный силуэт (витражи, кадила, рельефы), контраст материалов и плавная анимация."},
    {"id": "mythic", "name_ru": "Печать Ночи", "accent_hex": "#C8924C",
     "visual_language": "Центральные образы цитадели: расколотые ореолы, мотыльковые крылья, автоматоны, явления. Сдержанное свечение."},
]

VISUAL_PRINCIPLES = [
    "Сдержанная тёмно-фэнтезийная палитра: сланец, железо, вердигри, патинированная бронза, кость, мох, бордо, пепельный индиго. Золото — только акцент <15%.",
    "Форма важнее VFX: каждый аксессуар читается при выключенных шейдерах и без эмиссивных слоёв.",
    "Асимметрия и следы истории: сколы, рваные подолы, заклёпки, сургуч, окисление меди, сажа, соляной налёт.",
    "Единый масштаб и плотность пикселя с C-R04/C-R05: 16 единиц на блок, атласы 128×128 RGBA с фильтрацией Nearest.",
    "Совместимость со всеми четырьмя классами (меч Воина Z=10.66, колчан Следопыта Z=8.72, шляпа Мага Y=38.29 / X=±13.61, книга и мантия Жреца).",
]


def main():
    concepts = []
    seen_ids = set()
    seen_names = set()
    num = 1
    cat_meta = []
    theme_counts = Counter()
    rarity_counts = Counter()
    proto_count = 0
    anim_proto_count = 0

    for cat_id, cat_ru, prefix, items in CATEGORIES:
        assert len(items) == 20, f"{cat_id} has {len(items)} items (expected 20)"
        cat_meta.append({"id": cat_id, "code": prefix, "name_ru": cat_ru, "count": len(items)})
        for idx, row in enumerate(items, 1):
            (aid, nru, nen, theme, rarity, socket, proto, anim,
             desc, sil, mats, mot, pal, shape) = row
            assert aid not in seen_ids, f"Duplicate asset_id: {aid}"
            assert nru not in seen_names, f"Duplicate name_ru: {nru}"
            seen_ids.add(aid)
            seen_names.add(nru)
            theme_counts[theme] += 1
            rarity_counts[rarity] += 1
            if proto:
                proto_count += 1
                if anim:
                    anim_proto_count += 1
            concepts.append({
                "num": num,
                "code": f"{prefix}-{idx:02d}",
                "asset_id": aid,
                "name_ru": nru,
                "name_en": nen,
                "category": cat_id,
                "category_ru": cat_ru,
                "theme": theme,
                "rarity": rarity,
                "socket": socket,
                "prototype": bool(proto),
                "animated": bool(anim),
                "sketch": f"sketches/{num:03d}.webp",
                "description": desc,
                "silhouette": sil,
                "materials": mats,
                "motion": mot,
                "palette": pal,
                "shape_key": shape,
            })
            num += 1

    data = {
        "collection": "Реликвии Пепла и Клятвы",
        "collection_en": "Relics of Ash and Oath",
        "version": "2.0.0-art",
        "status": "WAITING_FOR_APPROVAL",
        "minecraft_target": "1.21.1 / NeoForge 21.1.269 / Java 21",
        "compatibility_rig": "C-R05 (origin/feature/remaster-3d-props 157528a)",
        "stats": {
            "total_concepts": len(concepts),
            "categories": len(cat_meta),
            "themes": len(THEMES),
            "prototypes": proto_count,
            "animated_prototypes": anim_proto_count,
            "static_prototypes": proto_count - anim_proto_count,
            "by_theme": dict(theme_counts),
            "by_rarity": dict(rarity_counts),
        },
        "notes": [
            "Художественный каталог без магазина, валюты, экипировки, цен и боевых характеристик.",
            "Перекраски одной модели запрещены: каждый из 240 концептов имеет уникальную форму, тему и эскиз.",
        ],
        "visual_principles": VISUAL_PRINCIPLES,
        "rarity_tiers": RARITY_TIERS,
        "themes": [{"id": tid, "name_ru": tru, "count": theme_counts[tid]} for tid, tru in THEMES],
        "categories": cat_meta,
        "concepts": concepts,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"OK: {len(concepts)} concepts | {len(cat_meta)} categories | {len(THEMES)} themes | "
          f"{proto_count} prototypes ({anim_proto_count} animated)")
    print("Themes:", dict(theme_counts))
    print("Rarities:", dict(rarity_counts))


if __name__ == "__main__":
    main()
