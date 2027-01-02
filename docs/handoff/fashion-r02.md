# Handoff — FASHION-R02 (`240` черновых 3D-моделей)

**Статус:** `APPROVED_DRAFT` / `HANDOFF_READY` · **Дата:** `02.01.2027`
**Утверждённый коммит черновиков (пустые манекены):** `815df3c992a595c44703065814ac32816dae441e` (`240/240` заготовок, НЕ финальное качество).
**Правило экипировки:** [cosmetics-equipment-slots.md](cosmetics-equipment-slots.md) · **Итоговый пакет передачи для Дотов:** [dots-handoff-ready.md](dots-handoff-ready.md)
**Ветка:** **`feature/fashion-concepts`** (база одобренных концептов **`d5fbcd6`**; `main`/A/B/D, `src/main/java` и `feature/cosmetic-accessories` `110f241` **не затрагивались**).
**Context Mode:** локальный `context-mode` установлен для Codex; в сессии Antigravity MCP-инструменты `ctx_*` не подключены, все проверки/сборки выполнены локально.

## Фактические итоги (240 / 240 проверены)

| Метрика | Фактическое значение |
| --- | --- |
| Готовых черновых 3D-моделей | **`240 / 240`** (партии `Batch 0`: `24` приоритетных + `F01..F16`: `216` остальных) |
| Суммарный полигонаж | **`22 164` треугольника** |
| Blender 5.2 QA (все 240 `.blend`) | **`0` вырожденных граней · `0` ошибок UV · `0` отрицательных масштабов** |
| Редактируемые `.blend` (сжатые, упак. атлас) | **`240` файлов, `25,45 MiB`** (`art/fashion/sources/*.blend`) |
| Редактируемые `.bbmodel` (Blockbench 4.10) | **`240` файлов, `3,84 MiB`** (`art/fashion/sources/*.bbmodel`) |
| 4-ракурсные рендеры Blender EEVEE | **`240` WebP (`1280×396`), `3,49 MiB`** (`docs/handoff/fashion/renders/*.webp`) |
| Посадка на 4 пустых манекенах классов | **`24` листа** (`docs/handoff/fashion/renders/*_classes.webp`, базовые пропорции без брони/оружия/роб C-R05) |
| Игровые figure JSON + текстуры | `src/main/resources/assets/lastcitadel/{figures,textures/entity}/fashion/*` (`128×128` RGBA Nearest) |
| Машиночитаемый реестр с SHA-256 и коллизиями | [docs/fashion/models_manifest.json](../fashion/models_manifest.json) |
| Обновлённый автономный каталог (`0` `fetch`) | [docs/fashion/catalog.html](../fashion/catalog.html) (показывает реальные рендеры Blender 5.2 EEVEE) |

## Коммиты по партиям (resume-proof)

- **Batch 0 (24 приоритетных + посадка C-R05):** `67ac02c`
- **Batch F01–F16 (все оставшиеся 216 моделей, по 1 категории):** `b1a937b` (`F01`), `088224c` (`F02`), `2d6ee94` (`F03`), `d7f89d3` (`F04`), ..., `5433b83` (`F12`), `8ed830f` (`F13`), `a120e6b` (`F14`), `03444e8` (`F15`), `2979d7a` (`F16`) — полный лог в `git log d5fbcd6..HEAD`.

## Честные ограничения и план полировки для старших 3D-художников

1. **Это черновая блочная 3D-геометрия** (`DRAFT_3D_READY`) с именованными семантическими костями (`waistband`, `leg_l/r`, `sleeve_l/r`, `collar_hood`, `hem_panel_l/r`, `boot_l/r`, `sole_l/r`, `bag_body`, `sculpt_l/r`), **без** финальных анимаций, весов колена/локтя и финального скульпта складок.
2. **Честно зафиксированные коллизии на C-R05** (видны на `*_classes.webp` и перечислены в `models_manifest.json` для каждой позиции):
   - на **Воине** и **Следопыте** походное оружие (`sword_mount Z=10.66`, `quiver Z=8.72`) пересекает объёмные куртки и рюкзаки → при интеграции требуется `hide_back_gear` / `hide_stowed_weapon`;
   - на **Маге** поля шляпы (`X±13.6`) перекрывают шапки и высокие воротники, нижняя мантия закрывает верх брюк;
   - на **Жреце** длинная ряса и парящая книга (`Z=-11.88`) требуют отключения нижних пол рясы при надевании брюк/пальто;
   - для **высокой обуви** (`>Y=6.5`) требуется `skin cull` голеней; для **головных уборов/очков** — `hide_helmet`.
3. **Финальный атлас:** процедурный `128×128` тканевый атлас (`fabric_atlas.py`) уже различает denim/ripstop/leather/tricot/wool/sherpa/plaid/velour/metal/rubber, но требует ручной художественной доводки швов, потёртостей и контрастных деталей под свет Tidewatch.

## Повторная сборка

```bash
python -B tools/fashion/build_fashion_3d.py --batch all --skip-existing
blender --background --factory-startup --python-exit-code 1 --python tools/fashion/blender_batch.py -- --batch all --skip-existing
python -B tools/fashion/stitch_batch.py --batch all --skip-existing
python -B tools/fashion/finalize_fashion_r02.py
```

**Статус:** `FASHION-R02 APPROVED_DRAFT` (`815df3c992a595c44703065814ac32816dae441e`) · `HANDOFF_READY`. Заготовки одобрены к передаче Дотам для поэтапной полировки; магазин, валюта, баланс и `src/main/java` не менялись.
