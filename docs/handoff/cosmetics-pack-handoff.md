# Handoff-пакет одобренной косметики (52 позиции)

**Статус:** `APPROVED_PACK_READY_FOR_HANDOFF` · **Дата:** `02.01.2027`
**Ветка передачи:** **`feature/cosmetic-accessories`** (отдельная ветка от `origin/main` `0df3a72`; ветки A/B/C/D/E/F и `src/main/java` **не изменялись**).
**Машиночитаемый пакет:** [approved.json](../cosmetics/approved.json) (все 52 позиции, пути к файлам, `class_offsets`, видео URL и SHA-256).
**Офлайн-каталог (двойной клик, без `fetch()`):** [catalog.html](../cosmetics/catalog.html).
**GitHub Release с видео (вне Git по `QA-I03`):** [cosmetics-media-v2](https://github.com/StorageStreamCut/roguelite-minecraft/releases/tag/cosmetics-media-v2).

## Итоговая сводка

| Группа | Кол-во | Статус |
| --- | ---: | --- |
| Одобрено владельцем всего | **52** | Зафиксировано в `docs/cosmetics/approved.json` |
| Готовы в 3D (`.bbmodel` + `.blend` + JSON + текстуры + Minecraft + видео) | **6** | Можно забирать в работу сразу (`5` анимир. + `1` статичный) |
| Только концепт + схематичный эскиз (`sketch`) | **46** | Нужен выпуск 3D-моделей/текстур/анимаций |
| Остальные 3D-прототипы из ветки (не выбраны в этот пакет) | **18** | Оставлены в ветке как референс, не удалены |

## 1. Готовые 6 из 52 (проверены в Minecraft 1.21.1)

| # | Код | `asset_id` | Название | Тип | `socket` | Модели / данные | Видео |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 042 | `C03-02` | `plague_beak_visor` | Латунный клюв дознавателя | статич. | `head` | `art/cosmetics/sources/plague_beak_visor.{bbmodel,blend}` · `figures/cosmetics/plague_beak_visor.json` | — |
| 082 | `C05-02` | `wyrm_ridge_pauldron` | Наплечник драконьего гребня | аним. | `torso` | `art/cosmetics/sources/wyrm_ridge_pauldron.{bbmodel,blend}` · `figures/cosmetics/wyrm_ridge_pauldron.json` | `1×` / `0,25×` в `cosmetics-media-v2` |
| 122 | `C07-02` | `astral_quill_tome` | Гримуар с пишущим пером | аним. | `root` | `art/cosmetics/sources/astral_quill_tome.{bbmodel,blend}` · `figures/cosmetics/astral_quill_tome.json` | `1×` / `0,25×` в `cosmetics-media-v2` |
| 161 | `C09-01` | `hearth_ember_trail` | Угли угасшего очага | аним. | `root` | `art/cosmetics/sources/hearth_ember_trail.{bbmodel,blend}` · `figures/cosmetics/hearth_ember_trail.json` | `1×` / `0,25×` в `cosmetics-media-v2` |
| 181 | `C10-01` | `clockwork_lantern_raven` | Железный Ворон-Фонарщик | аним. | `root` | `art/cosmetics/sources/clockwork_lantern_raven.{bbmodel,blend}` · `figures/cosmetics/clockwork_lantern_raven.json` | `1×` / `0,25×` в `cosmetics-media-v2` |
| 222 | `C12-02` | `eclipse_ascension_spawn` | Явление из затмения | аним. | `root` | `art/cosmetics/sources/eclipse_ascension_spawn.{bbmodel,blend}` · `figures/cosmetics/eclipse_ascension_spawn.json` | `1×` / `0,25×` в `cosmetics-media-v2` |

Ресурсы лежат в `src/main/resources/assets/lastcitadel/{figures,textures/entity,neoforge/animations/entity}/cosmetics/`, скриншоты — в `docs/handoff/cosmetics/mc_<asset_id>.webp`, листы Blender/посадки — `<asset_id>_{sheet,classes}.webp`. Контрольные суммы всех 40 видео — [videos.sha256](cosmetics/videos.sha256).

## 2. Оставшиеся 46 концептов (порядок работы для следующего агента)

Полные описания (`silhouette`, `materials`, `motion`, `description`, `sketch`) находятся в [approved.json](../cosmetics/approved.json) → `concept_only`.

### Партия 1 (`batch_1_wearables` — 19 шт., рекомендуется начать с неё)
- **Плащи (`7`):** `#003 C01-03 corvid_feather_mantle`, `#004 C01-04 banner_shroud`, `#005 C01-05 pelt_strap_cape`, `#008 C01-08 inquisitor_scapular`, `#011 C01-11 moss_draped_poncho`, `#012 C01-12 pharaoh_linen_stole`, `#018 C01-18 ashfall_scarf_cloak`
- **Крылья / спина (`3`):** `#032 C02-12 inquisitor_cross_rack`, `#034 C02-14 sunken_anchor_rig`, `#040 C02-20 coffin_lid_shield`
- **Маски (`4`):** `#045 C03-05 ash_cloth_wrap`, `#047 C03-07 carved_wood_stag`, `#049 C03-09 skull_jaw_guard`, `#055 C03-15 iron_cage_muzzle`
- **Наплечники (`4`):** `#083 C05-03 cursed_tome_guard`, `#084 C05-04 frost_horn_spaulders`, `#090 C05-10 inquisitor_spike_rail`, `#096 C05-16 ash_bandage_guard`
- **Реликвии / пояс (`1`):** `#105 C06-05 eclipse_hourglass`

### Партия 2 (`batch_2_complex` — 9 шт.)
- **Питомцы / фамильяры (`7`):** `#186 C10-06 frost_owl_automaton`, `#187 C10-07 bone_moth_familiar`, `#190 C10-10 eclipse_eye_orb`, `#191 C10-11 sand_scarab_drone`, `#194 C10-14 stone_glyph_tablet`, `#195 C10-15 armored_bat_courier`, `#196 C10-16 sea_shell_sprite`
- **Оружие (`1`):** `#205 C11-05 inquisitor_wax_wrap`
- **Эмоции / позы (`1`):** `#232 C12-12 lost_seal_stamp`

### Партия 3 (`batch_3_trails_particle_review` — 18 шт.)
`#163 C09-03` .. `#180 C09-20` (полный список в `approved.json`).
> **Рекомендация:** перед моделированием решить по каждому следу, нужен ли полноценный 3D-меш или легче/красивее реализовать его частицами и простыми декалями при интеграции.

## 3. Инструменты ветки и правила для следующего агента

- **Пайплайн (папка `tools/cosmetics/`):**
  - `build_assets.py` — экспорт атласов `128×128`, `figures/cosmetics/*.json`, NeoForge `animations/*.json`, `.bbmodel` и `prototypes_manifest.json`.
  - `blender_pipeline.py` — сборка `.blend`, Blender QA и 4-ракурсные / 4-классовые листы.
  - `exhibit.gradle` + `exhibit/CosmeticsExhibit.java` — изолированный показ в Minecraft 1.21.1 (`-Pprobe=cosmetics`, поддерживает `-Ponly=id1,id2`).
  - `finalize_mc_media.py` — конвертация WebP, кодировка H.264 через Blender 5.2, расчёт `videos.sha256` (поддерживает `--only`).
  - `publish_release_assets.py` — загрузка/замена видео в GitHub Release Assets (поддерживает `--replace`).
  - `build_catalog.py` / `make_bright_gallery.py` — автономный `catalog.html` без `fetch()` и осветлённые листы обзора.
- **Обязательные ограничения:**
  1. Только косметика: **не добавлять** боевые статы, магазин, валюту, цены или правки `src/main/java` без отдельного задания владельца.
  2. Не трогать ветки A/B/C/D/E/F и `main`.
  3. Не коммитить `.mp4`/`.webm`/`.mov`/`.avi` в Git (`QA-I03` — только GitHub Release Assets + `videos.sha256`).
  4. **Заметки по посадке:** на Воине/Следопыте походные ремни `sword_mount`/`bow_hook` могут слегка выглядывать из-под плащей — учесть при интеграции; `eclipse_ascension_spawn` при интеграции проигрывается на самом риге класса.
  5. Не проверены под Iris/MakeUp, в мультиплеере и с полным боевым циклом (стенд работал без шейдеров, совместимо с профилем E v2 по умолчанию).
