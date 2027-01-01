"""Build docs/cosmetics/README.md deterministically from concepts.json, prototypes_manifest.json, and release_assets.json."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
concepts = json.loads((ROOT / "docs/cosmetics/concepts.json").read_bytes())
pman = {p["id"]: p for p in json.loads((ROOT / "docs/cosmetics/prototypes_manifest.json").read_bytes())["prototypes"]}
rel = json.loads((ROOT / "docs/handoff/cosmetics/release_assets.json").read_bytes())
vurl = {a["name"]: a["url"] for a in rel["assets"]}
vsha = {v["file"]: v["sha256"][:12] for v in json.loads((ROOT / "docs/handoff/cosmetics/videos_manifest.json").read_bytes())}

rar_ru = {t["id"]: t["name_ru"] for t in concepts["rarity_tiers"]}
theme_ru = {t["id"]: t["name_ru"] for t in concepts["themes"]}

lines = [
    "# LastCitadel · «Реликвии Пепла и Клятвы» (Косметическая коллекция)",
    "",
    "**Статус:** `WAITING_FOR_APPROVAL` · **Ветка:** `feature/cosmetic-accessories` (от `origin/main` `0df3a72`)",
    "**Стек:** Minecraft Java `1.21.1` / NeoForge `21.1.269` / Java `21` · совместимость с моделями классов C-R05 (`157528a`).",
    "**Объём:** **`240` оригинальных концептов** (`12 категорий × 20`), **`240` отдельных эскизов**, **`24` 3D-прототипа** (`20` анимированных + `4` статичных), **`40` H.264 видео (`1×` и `0,25×`)** из настоящего клиента Minecraft 1.21.1.",
    "",
    "> Это исключительно **художественная база** для будущей системы косметики в лобби. Магазин, постоянная валюта, цены, экипировка, боевые характеристики и изменения `src/main/java` намеренно **не** добавлялись.",
    "",
    "## Быстрый старт для приёмки",
    "",
    "- **Интерактивный каталог с фильтрами и чекбоксами одобрения (`#001–#240`):** [catalog.html](catalog.html) *(открыть локально после распаковки/клонирования; отметки сохраняются в браузере, есть кнопка копирования списка одобренных ID)*.",
    "- **Общий лист всех 24 прототипов в Minecraft 1.21.1 (без шейдеров):** [mc_overview_24.webp](../handoff/cosmetics/mc_overview_24.webp).",
    f"- **Релиз с 40 демонстрационными видео (`H.264 1280×720 30 fps`, вне Git по `QA-I03`):** [{rel['release_tag']}]({rel['release_url']}) · контрольные суммы: [videos.sha256](../handoff/cosmetics/videos.sha256).",
    "- **Структурированные данные:** [concepts.json](concepts.json) · [prototypes_manifest.json](prototypes_manifest.json) · [исходники и пересборка](../../art/cosmetics/README.md).",
    "",
    "## 1. Визуальные принципы коллекции",
    "",
]
for pr in concepts["visual_principles"]:
    lines.append(f"- {pr}")

lines += [
    "",
    "### Уровни визуальной редкости (без влияния на баланс и без цен)",
    "",
    "| Уровень | Акцент | Визуальный язык | Кол-во |",
    "| --- | --- | --- | ---: |",
]
for t in concepts["rarity_tiers"]:
    cnt = concepts["stats"]["by_rarity"].get(t["id"], 0)
    lines.append(f"| **{t['name_ru']}** (`{t['id']}`) | `{t['accent_hex']}` | {t['visual_language']} | {cnt} |")

lines += [
    "",
    "### 12 категорий и 12 тематических направлений",
    "",
    "| Категория | Код | Концептов | 3D-прототипы |",
    "| --- | --- | ---: | ---: |",
]
for c in concepts["categories"]:
    pr_cnt = sum(1 for x in concepts["concepts"] if x["category"] == c["id"] and x["prototype"])
    lines.append(f"| {c['name_ru']} (`{c['id']}`) | `{c['code']}` | {c['count']} | {pr_cnt} |")

lines += [
    "",
    "**Темы:** " + ", ".join(f"{t['name_ru']} ({t['count']})" for t in concepts["themes"]) + ".",
    "",
    "## 2. Таблица 24 готовых 3D-прототипов",
    "",
    "| # / Код | Название | Категория / Тема | Блоки / Трис | Исходники | Blender | Minecraft 1.21.1 | Видео `1×` / `0,25×` |",
    "| --- | --- | --- | ---: | --- | --- | --- | --- |",
]
for c in concepts["concepts"]:
    if not c["prototype"]:
        continue
    aid = c["asset_id"]
    pm = pman[aid]
    src = f"[.bbmodel](../../art/cosmetics/sources/{aid}.bbmodel) · [.blend](../../art/cosmetics/sources/{aid}.blend)"
    bl = f"[4 ракурса](../handoff/cosmetics/{aid}_sheet.webp) · [посадка](../handoff/cosmetics/{aid}_classes.webp)"
    mc = f"[скриншот](../handoff/cosmetics/mc_{aid}.webp)"
    if c["animated"]:
        u1 = vurl[f"{aid}_1x.mp4"]
        u4 = vurl[f"{aid}_025x.mp4"]
        h1 = vsha[f"{aid}_1x.mp4"]
        h4 = vsha[f"{aid}_025x.mp4"]
        vid = f"[1×]({u1}) (`{h1}`) · [0,25×]({u4}) (`{h4}`)"
    else:
        vid = "статичный эталон"
    lines.append(f"| `#{c['num']:03d}` `{c['code']}` | **{c['name_ru']}** (`{aid}`) | {c['category_ru']} · {theme_ru[c['theme']]} | {pm['boxes']} / {pm['tris']} | {src} | {bl} | {mc} | {vid} |")

lines += [
    "",
    "## 3. Честные ограничения и заметки для будущей интеграции",
    "",
    "- **Эскизы vs 3D-модели:** 240 карточек `docs/handoff/cosmetics/sketches/001.webp–240.webp` — это процедурные архитектурные эскизы силуэта, формы и палитры (у каждого уникальные геометрия, цвет, тема и номер), а 24 отобранных прототипа имеют полноценную ручную геометрию, пиксельные атласы `128×128`, `.bbmodel`, `.blend`, экспорт C-R05 и съёмку в Minecraft 1.21.1.",
    "- **Плащи на Воине/Следопыте:** при одевании косметических плащей (`ashen_watch_cloak`, `glacier_pelage_cape`) в бою/лобби стоит скрывать или сдвигать походное крепление `sword_mount` / `bow_hook`, чтобы ремни не проглядывали сзади.",
    "- **Полумаска `porcelain_half_mask` на Следопыте:** из-за глубокого капюшона рекомендуется дополнительный сдвиг `Z -0.8 ед.` при интеграции.",
    "- **Украшения оружия (`eclipse_chain_wrap`, `frostbite_shard_sheath`):** в демонстрации показаны на нейтральном клинке рядом с кистью; в реальном моде привязываются напрямую к кости активного оружия (`sword_shield`, `staff`, `short_bow`).",
    "- **Эмоции/появление (`citadel_kneel_salute`, `eclipse_ascension_spawn`):** сняты на отдельных шарнирных манекенах; в игре ключи `neoforge/animations/entity/cosmetics/<id>/idle.json` применяются к самому ригу класса/игрока.",
    "- **Нет кода игрового мода:** `src/main/java` не изменялся; все ресурсы лежат пассивно и не регистрируются в рантайме.",
    "",
    "**Остановка:** `WAITING_FOR_APPROVAL`. См. отчёт [docs/handoff/cosmetics-agent.md](../handoff/cosmetics-agent.md).",
    "",
]

(ROOT / "docs/cosmetics/README.md").write_text("\n".join(lines), encoding="utf-8")
print("WROTE docs/cosmetics/README.md:", len(lines), "lines")
