# Handoff — Временный арт-агент косметики (`feature/cosmetic-accessories`)

**Статус:** `APPROVED_PACK_HANDOFF` (52 одобренные позиции зафиксированы, работа остановлена по команде владельца) · **Дата:** `02.01.2027`
**Пакет передачи для следующего агента:** [cosmetics-pack-handoff.md](cosmetics-pack-handoff.md) и [approved.json](../cosmetics/approved.json) (`6` готовых 3D + `46` концептов; оставшиеся 46 3D-моделей не запускались).
**База ветки:** `origin/main` (`0df3a72`, уже содержит правила `QA-I03`) · **Ветки A/B/C/D/E/F не затрагивались.**
**Context Mode:** локальный `context-mode` установлен для Codex; в сессии Antigravity инструменты MCP `ctx_*` не подключены, вся работа и проверки выполнены локально без передачи данных во внешние сервисы.

## Что выполнено

| Пункт | Фактический результат |
| --- | --- |
| 1. Референсы и принципы | Сформулированы 5 визуальных правил коллекции «Реликвии Пепла и Клятвы» (материальная сдержанность, форма важнее VFX, асимметрия, пиксельная плотность `128×128` Nearest, совместимость с 4 классами C-R05) + 4 визуальных уровня редкости без цен и статов. |
| 2. Каталог ≥240 концептов | **`240` оригинальных концептов** (`12` категорий × `20`, `12` тем, нумерация `#001–#240` / `C01-01..C12-20`) в [concepts.json](../cosmetics/concepts.json). Автопроверка подтвердила 0 дубликатов `asset_id` и русских названий. |
| 3. Отдельные визуальные эскизы | **`240` индивидуальных WebP-эскизов** (`420×480`, **`3,01 MiB`** суммарно) в `docs/handoff/cosmetics/sketches/001.webp–240.webp`. *(Честная пометка: это процедурные силуэтные drafting-карточки, а не 240 отдельных 3D-рендеров или AI-картинок.)* |
| 4. 24 3D-прототипа (≥12 анимир.) | **`24` оригинальных прототипа** (по 2 в каждой из 12 категорий): **`20` анимированных + `4` статичных скульптурных эталона** (`porcelain_half_mask`, `plague_beak_visor`, `thorns_of_vespers`, `vespers_bell_pauldron`). Каждый имеет: `.bbmodel` (Blockbench 4.10), `.blend` (Blender 5.2 LTS с упакованной текстурой), атлас `128×128` RGBA (+ `_emissive.png`), C-R05 `figures/cosmetics/<id>.json`, NeoForge `idle.json` (у анимированных; у `ashen_watch_cloak`/`reliquary_lantern_pack`/`ashen_moth_wings` также `walk.json`). |
| 5. Проверки QA и посадки | Blender QA: **`0` вырожденных граней, `0` отрицательных масштабов, `0` ошибок UV** на всех 24 моделях. По 4-ракурсному листу и листу посадки на 4 классах C-R05 (48 WebP) + общий ряд `overview_lineup.webp`. По ходу проверки исправлены: `shattered_brass_orrery` (сомкнутые кольца, перенос ниже глаз), `ashen_moth_wings` (запас над полом `+7,01` ед., стык крыльев), `vespers_bell_pauldron` (убраны выступавшие ремни), `ashen_watch_cloak`/`reliquary_lantern_pack` (отступы от оружия), `citadel_kneel_salute`/`eclipse_ascension_spawn` (знаки `Rx` и оценка реальной Blender Action через `scene.frame_set`). |
| 6. Minecraft 1.21.1 + видео | Изолированный dev-стенд `tools/cosmetics/exhibit.gradle` + `CosmeticsExhibit.java` (**без** правок `src/main/java` и без попадания в основной JAR): сняты **все 24 скриншота** (`mc_<id>.webp`), два крупных осветлённых листа 3×4 ([mc_page_1.webp](cosmetics/mc_page_1.webp), [mc_page_2.webp](cosmetics/mc_page_2.webp)), пример 12 эскизов ([sketches_12_sample.webp](cosmetics/sketches_12_sample.webp)) и **40 H.264 видео (`1×` и `0,25×`, `1280×720`, `30 fps`, `29,43 MiB` суммарно)**. |
| 7. GitHub Release Assets (`QA-I03`) | Все **40/40 MP4** загружены в пререлиз [`cosmetics-media-v2`](https://github.com/StorageStreamCut/roguelite-minecraft/releases/tag/cosmetics-media-v2) (`prerelease: true`, `make_latest: false`, вне Git); 6 обновлённых видео (`wyrm_ridge_pauldron`, `eclipse_chain_wrap`, `frostbite_shard_sheath`) заменены. Контрольные суммы: [videos.sha256](cosmetics/videos.sha256), метаданные: [release_assets.json](cosmetics/release_assets.json). |
| 8. Интерактивный каталог | Автономный [catalog.html](../cosmetics/catalog.html) (**`0` вызовов `fetch()`** — данные встроены, работает по `file://` двойным кликом): вкладки 12 категорий, фильтры по теме/редкости/3D/поиску, чекбоксы одобрения в `localStorage`, кнопка копирования выбранных ID, крупные карточки 24 прототипов, `1×`/`0,25×` видео и исходники. |

## Контрольные точки и ограничения

- **Checkpoint 1:** `dfd1e3f` (`447` файлов, `12,55 MiB` — концепты, 240 эскизов, 24 прототипа, 48 листов Blender).
- **Checkpoint 2:** `4c727c0` (24 Minecraft WebP + `mc_overview_24.webp`, 40 Release Asset видео, `videos.sha256`, `release_assets.json`, `README.md`, `catalog.html`, handoff).
- **UX/визуальная правка (текущий коммит):**
  - Исправлен `docs/cosmetics/catalog.html` (переведён на `tools/cosmetics/build_catalog.py` без `fetch()`, убрана блокировка CORS по `file://`).
  - Добавлены крупные осветлённые листы `mc_page_1.webp` (1–12), `mc_page_2.webp` (13–24) и `sketches_12_sample.webp`.
  - Исправлены 4 кадра в Minecraft 1.21.1 (`-Ponly=...`): `porcelain_half_mask` (`ranger` `class_offsets = [0, -0.5, -2.3]`, съёмка на rest-позе — клиппинг с капюшоном устранён), `wyrm_ridge_pauldron` (камера `108–144°` сзади-слева — щит больше не закрывает наплечник), `eclipse_chain_wrap` и `frostbite_shard_sheath` (отдельная съёмка с центровкой на `fx_hub`, без пересечения с оружием героя).
- **В Git не попали:** `.mp4` (`0` файлов), `.tools/`, кэши Gradle, сторонние JAR и копии ассетов C-R05 (риги классов подгружались из локального временного каталога).
- **Игровой код не менялся:** `src/main/java` чист; магазин, валюта, экипировка, цены и баланс отсутствуют.
- **Проверенные ограничения / заметки для интегратора:**
  1. На Воине/Следопыте походные ремни `sword_mount`/`bow_hook` слегка выглядят из-под плащей (`ashen_watch_cloak`, `glacier_pelage_cape`) — при интеграции скрывать/смещать походное снаряжение при надетом косметическом плаще.
  2. `porcelain_half_mask` на Следопыте уже сдвинута до `[0, -0.5, -2.3]` и привязывается к кости `head` (без idle-дрейфа).
  3. `eclipse_chain_wrap` и `frostbite_shard_sheath` отрендерены на демонстрационном клинке; в моде крепятся к кости активного оружия.
  4. `citadel_kneel_salute` и `eclipse_ascension_spawn` показаны на самостоятельных манекенах; в игре ключи применяются напрямую к ригу класса.
  5. Проверены без шейдеров (совместимо с профилем E v2 по умолчанию); работа под Iris/MakeUp, в мультиплеере и с полным боевым циклом не тестировалась.

**Инструменты:** Python 3.12 (`Pillow 12.3.0`, `NumPy 2.5.4`), Blender `5.2.2 LTS` (EEVEE + встроенный FFmpeg H.264), JDK `21`, Minecraft `1.21.1` / NeoForge `21.1.269`.

**Остановка:** `WAITING_FOR_APPROVAL`. Дальнейшее расширение коллекции и интеграция в основной мод не выполняются.
