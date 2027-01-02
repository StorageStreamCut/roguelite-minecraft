"""COSMETICS-3D-DRAFT Batch C3: 18 trail effects classified honestly by optimal engine medium:
  - decal_draft (7): crisp flat ground decals (Blender quad + alpha PNG + decal spec JSON)
  - particle_draft (8): particle sprite sheets PNG + emitter spec JSON + lightweight Blender showcase
  - mesh_draft (3): real 3D ground relief meshes (frost_shatter_print, dragon_scorch_claw, vine_thorn_echo)
"""
from __future__ import annotations


TRAIL_SPECS = [
    # 7 ground decals
    {"id": "archive_ink_steps", "code": "C09-03", "name_ru": "Всплески чёрных чернил", "medium": "decal_draft", "base": "#1E222E", "accent": "#4D5875", "pattern": "ink_splat", "why": "Плоские чернильные пятна под стопой — декаль дешевле и чище 3D-меша."},
    {"id": "eclipse_crescent_wake", "code": "C09-06", "name_ru": "Серповидные тени шагов", "medium": "decal_draft", "base": "#1E1929", "accent": "#D4883C", "pattern": "crescent", "why": "Чёткий плоский отпечаток серпа на камне пола."},
    {"id": "ancient_sand_glyphs", "code": "C09-10", "name_ru": "Песчаные печати прошлого", "medium": "decal_draft", "base": "#B39B72", "accent": "#5A4730", "pattern": "glyph_sq", "why": "Геометрический штамп ровно под подошвой."},
    {"id": "inquisitor_wax_drops", "code": "C09-11", "name_ru": "Капли красного сургуча", "medium": "decal_draft", "base": "#85282D", "accent": "#4A1216", "pattern": "wax_drops", "why": "Плоские асимметричные кружки капель без объёмных боксов."},
    {"id": "lost_tile_echoes", "code": "C09-12", "name_ru": "Фантомные плиты мозаики", "medium": "decal_draft", "base": "#667A8C", "accent": "#CFD8E0", "pattern": "tile", "why": "Квадратная мозаика под каждым шагом — идеальная декаль."},
    {"id": "bone_dust_rings", "code": "C09-14", "name_ru": "Кольца могильной пыли", "medium": "decal_draft", "base": "#BEB49C", "accent": "#6E6555", "pattern": "ring", "why": "Тонкое расширяющееся кольцо у поверхности."},
    {"id": "rune_chain_glow", "code": "C09-18", "name_ru": "Короткие звенья огня", "medium": "decal_draft", "base": "#D98A3A", "accent": "#6E2E14", "pattern": "chain_link", "why": "Вытянутый отпечаток звена цепи прямо на полу."},

    # 8 particle sprite emitters
    {"id": "scattered_feather_wake", "code": "C09-04", "name_ru": "Сухие вороньи перья", "medium": "particle_draft", "base": "#2A3242", "accent": "#5C6D8A", "pattern": "feather", "why": "Диагональное падение перьев — естественная частица, а не статичный куб."},
    {"id": "moss_sprout_steps", "code": "C09-07", "name_ru": "Ростки лесного мха", "medium": "particle_draft", "base": "#44735D", "accent": "#85B89A", "pattern": "leaf_puff", "why": "Едва заметные пыльца и мелкие листки у земли."},
    {"id": "star_dust_pips", "code": "C09-08", "name_ru": "Пунктир падающих звёзд", "medium": "particle_draft", "base": "#85B3E0", "accent": "#E6F0FA", "pattern": "spark_star", "why": "Парящие звёздочки в воздухе требуют billboarding-частиц."},
    {"id": "ash_drift_ribbons", "code": "C09-13", "name_ru": "Низкие ленты пепла", "medium": "particle_draft", "base": "#666260", "accent": "#B3AAA2", "pattern": "ash_streak", "why": "Рассеивающиеся тонкие шлейфы пепла на уровне щиколоток."},
    {"id": "iron_spark_scrape", "code": "C09-15", "name_ru": "Искры кованых сапог", "medium": "particle_draft", "base": "#E09C4A", "accent": "#FFD98C", "pattern": "spark_shard", "why": "Короткие острые искры с затуханием и скоростью."},
    {"id": "sea_foam_curl", "code": "C09-16", "name_ru": "Барашки морской пены", "medium": "particle_draft", "base": "#7EB8B5", "accent": "#DDF0EE", "pattern": "foam_dots", "why": "Воздушные пузырьки и завитки пены."},
    {"id": "petal_ash_mix", "code": "C09-17", "name_ru": "Чёрно-алые лепестки", "medium": "particle_draft", "base": "#7A2830", "accent": "#262228", "pattern": "petals", "why": "Свободно парящие плоские лепестки с вращением."},
    {"id": "moon_silver_dust", "code": "C09-19", "name_ru": "Серебряные росинки", "medium": "particle_draft", "base": "#B3C2D4", "accent": "#EEF4FA", "pattern": "dew_dots", "why": "Деликатный звёздный пунктир, идеально для particle sprite."},

    # 3 real 3D relief meshes
    {"id": "frost_shatter_print", "code": "C09-05", "name_ru": "Следы треснувшего льда", "medium": "mesh_draft", "base": "ice_crystal", "accent": "ice_matte", "pattern": "ice_cracks", "why": "Зубчатые ледяные осколки читаются сильнее в реальном 3D-рельефе."},
    {"id": "dragon_scorch_claw", "code": "C09-09", "name_ru": "Следы когтей и жара", "medium": "mesh_draft", "base": "charred_stone", "accent": "ember_crack", "pattern": "claw_gash", "why": "Тройные борозды когтей с окалиной дают чёткий объём."},
    {"id": "vine_thorn_echo", "code": "C09-20", "name_ru": "Шипы следового терна", "medium": "mesh_draft", "base": "tide_moss", "accent": "leather", "pattern": "thorns", "why": "Острые вылезающие шипы терновника требуют 3D-геометрии."},
]
