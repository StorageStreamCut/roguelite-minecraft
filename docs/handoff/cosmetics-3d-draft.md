# Handoff — COSMETICS-3D-DRAFT (`46` новых черновых ассетов)

**Статус:** `APPROVED_DRAFT` / `HANDOFF_READY` · **Дата:** `02.01.2027`
**Утверждённый коммит черновиков (пустые манекены):** `832201f67f67b73df0713f5103cd2928c2139f68` (`46/46` заготовок, НЕ финальное качество).
**Правило экипировки:** [cosmetics-equipment-slots.md](cosmetics-equipment-slots.md) · **Итоговый пакет передачи для Дотов:** [dots-handoff-ready.md](dots-handoff-ready.md)
**Ветка:** **`feature/cosmetics-3d-draft`** (создана от **`feature/cosmetic-accessories` `110f241`**).
**Неприкосновенность базы:**
- Все **`6` ранее одобренных прототипов** (`plague_beak_visor`, `wyrm_ridge_pauldron`, `astral_quill_tome`, `hearth_ember_trail`, `clockwork_lantern_raven`, `eclipse_ascension_spawn`) проверены по **SHA-256 (`53` файла)** — **совпадение побайтно `100%`**.
- `18` невыбранных 3D-прототипов сохранены как референс без изменений.
- `src/main/java`, `main`/A/B/D и `feature/cosmetic-accessories` **не затрагивались (`0` запрещённых путей в `git diff 110f241..HEAD`)**.
- **Context Mode:** в сессии Antigravity MCP `ctx_*` не подключены, все проверки выполнены локально.

## Итог по всем 46 позициям

| Партия | Кол-во | Коммит | Состав / тип носителя |
| --- | ---: | --- | --- |
| **C1 (`batch_1_wearables`)** | **19** | `ac633f7` | `7` плащей, `3` спины/крылья, `4` маски, `4` наплечника, `1` пояс — **`mesh_draft`** |
| **C2 (`batch_2_complex`)** | **9** | `73393a1` | `7` питомцев/фамильяров, `1` украшение оружия (`inquisitor_wax_wrap`), `1` поза (`lost_seal_stamp`) — **`mesh_draft`** |
| **C3 (`batch_3_trails`)** | **18** | `69aee67` | **`7` `decal_draft`** (плоские альфа-декали `64×64` + JSON) · **`8` `particle_draft`** (спрайт-листы `2×2` `128×128` + emitter JSON) · **`3` `mesh_draft`** (`frost_shatter_print`, `dragon_scorch_claw`, `vine_thorn_echo`) |
| **Итого** | **`46 / 46`** | — | `.blend` **`4,47 MiB`** · `.bbmodel` **`0,32 MiB`** · WebP-рендеры **`0,61 MiB`** |

## Пути и манифест

- Манифест со всеми путями, `medium`, обоснованием `why` и SHA-256: [docs/cosmetics/draft_manifest.json](../cosmetics/draft_manifest.json)
- Редактируемые `.blend` и `.bbmodel`: `art/cosmetics/drafts/*`
- Игровые figure JSON / текстуры (`31` mesh-ассет): `src/main/resources/assets/lastcitadel/{figures,textures/entity}/cosmetics_drafts/*`
- Декали и частицы (`15` эффектов следов): `src/main/resources/assets/lastcitadel/{cosmetics_drafts/trails,textures/particle/cosmetics_drafts}/*`
- 4-ракурсные рендеры Blender 5.2 EEVEE: `docs/handoff/cosmetics_drafts/*.webp`

## Честные ограничения для полировки («Доты»)

1. Все `46` ассетов — **черновые редактируемые заготовки** без финальных анимаций, интеграции в `src/main/java`, магазина и баланса.
2. У `lost_seal_stamp` (`C12-12`) стоящий манекен `REF_Mannequin` скрыт на рендере и во вьюпорте; у всех `18` следов `C09` ракурсы переведены на `СЗАДИ / СПРАВА / СЛЕВА / СВЕРХУ`, чтобы ноги манекена не перекрывали эффект.
3. `15` эффектов следов (`7` декалей + `8` частиц) требуют подключения рендерера декалей/частиц на этапе интеграции; нецелесообразные объёмные меши для пыли/искр/лепестков не создавались.
4. Для `inquisitor_wax_wrap` показана посадка на референсной рукояти; при интеграции привязывать к кости активного оружия.

**Статус:** `COSMETICS-3D-DRAFT APPROVED_DRAFT` (`832201f67f67b73df0713f5103cd2928c2139f68`) · `HANDOFF_READY`. Заготовки одобрены к передаче Дотам для поэтапной полировки.
