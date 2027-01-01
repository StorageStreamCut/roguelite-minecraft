# Последняя Цитадель · Исходники косметических аксессуаров

**Ветка:** `feature/cosmetic-accessories` · **Статус:** `WAITING_FOR_APPROVAL`
**Целевой стек:** Minecraft Java `1.21.1` / NeoForge `21.1.269` / Java `21` · совместимость с ригами C-R05 (`origin/feature/remaster-3d-props`, `157528a`).

> Это **художественные прототипы и концепты** для будущей системы косметики лобби. Магазин, постоянная валюта, экипировка и боевая логика намеренно **не** реализованы; код в `src/main/java` не менялся.

## Структура файлов

| Путь | Назначение |
| --- | --- |
| `art/cosmetics/sources/<id>.bbmodel` | Редактируемые исходники Blockbench 4.10 (встроенный атлас 128×128, дерево костей) |
| `art/cosmetics/sources/<id>.blend` | Редактируемые проекты Blender 5.2 LTS (упакованная текстура, фильтрация `Closest`, ключи анимации) |
| `src/main/resources/assets/lastcitadel/figures/cosmetics/<id>.json` | Экспорт геометрии в формате C-R05 (`16` ед. на блок, `+Y` вверх, `−Z` вперёд, `socket` привязки) |
| `src/main/resources/assets/lastcitadel/textures/entity/cosmetics/<id>.png` | Оригинальные пиксельные атласы `128×128` RGBA (плюс `<id>_emissive.png` для акцентного свечения) |
| `src/main/resources/assets/lastcitadel/neoforge/animations/entity/cosmetics/<id>/idle.json` | Экспорт анимации в формате `KeyframeAnimations` NeoForge (у анимированных прототипов) |
| `tools/cosmetics/` | Воспроизводимые генераторы геометрии, текстур, экспортёры и изолированный показ |
| `docs/cosmetics/` | Каталог 32 концептов (`concepts.json`), HTML-презентация (`catalog.html`) и сводный обзор (`README.md`) |
| `docs/handoff/cosmetics/` | Компактные WebP/PNG листы приёмки, кадры из Minecraft и контрольные суммы видео |

## Повторная сборка из корня

Требуются Python 3.12 (`Pillow`, `NumPy`) и Blender 5.2.2 LTS.

```powershell
python -B tools/cosmetics/build_assets.py
& 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe' --background --factory-startup --python-exit-code 1 --python tools/cosmetics/blender_pipeline.py
```

Собранные MP4-ролики **не** хранятся в Git (согласно правилам `QA-I03` на `main`): они пишутся в `.tools/cosmetics/videos/` и публикуются как **GitHub Release Assets**.

## Лицензия

Все концепты, 3D-геометрия, текстуры и анимации созданы специально для проекта **LastCitadel** на условиях репозитория. Защищённые модели и текстуры сторонних игр не копировались.
