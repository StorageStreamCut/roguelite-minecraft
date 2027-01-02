# Handoff — Единый пакет передачи косметики и моды для Дотов (`HANDOFF_READY`)

**Статус:** `HANDOFF_READY` · **Дата:** `02.01.2027`
**Назначение:** передача всех одобренных черновых 3D-заготовок (`APPROVED_DRAFT`, не финальное качество) и 6 ранее одобренных готовых прототипов (`APPROVED_FINAL`) команде полировки (Дотам) после завершения NPC.

## Исходные ветки и зафиксированные SHA

| Коллекция | Ветка | Утверждённый SHA | Кол-во | Статус |
| --- | --- | --- | ---: | --- |
| **FASHION-R02** (Archive / Streetwear) | `feature/fashion-concepts` | `815df3c992a595c44703065814ac32816dae441e` | **240** | `APPROVED_DRAFT` |
| **COSMETICS-3D-DRAFT** (`C1` 19 / `C2` 9 / `C3` 18) | `feature/cosmetics-3d-draft` | `832201f67f67b73df0713f5103cd2928c2139f68` | **46** | `APPROVED_DRAFT` |
| **Готовые фэнтези-прототипы** (`110f241`, побайтно) | `feature/cosmetic-accessories` | `110f24127e15d069a976baf899388be7824c51e6` | **6** | `APPROVED_FINAL` |
| Невыбранные прототипы (только референс) | `feature/cosmetic-accessories` | `110f24127e15d069a976baf899388be7824c51e6` | 18 | `REFERENCE_ONLY` |

- **Активных уникальных ID:** **`292`** (`240 + 46 + 6`) + `18` `REFERENCE_ONLY`.
- **Новые модели не создавались**, `286` одобренных заготовок **не переделывались**, ветка `feature/cosmetic-accessories` (`110f241`), `main`/A/B/D, `src/main/java` и экономика **не изменялись**.

## Локальный офлайн-пакет и архив (не коммитятся в Git согласно `QA-I03`)

- **Папка:** `D:\LastCitadel-Cosmetics-Handoff` (`52,15 MiB`, `1 573` файла)
- **Автономный каталог:** `D:\LastCitadel-Cosmetics-Handoff\index.html` (`0` сетевых `fetch()`, фильтры по коллекции, категории, слоту, статусу, режиму замены и поиску, крупные превью)
- **Манифест и контрольные суммы:** `manifest.json`, `SHA256SUMS` (`1 572` файла)
- **Архив:** `D:\LastCitadel-Cosmetics-Handoff.zip` (`47 173 822` байт / `44,99 MiB`)
- **SHA-256 архива:** `07e41fbbfcaab06e07a7c02606c0adcdc13b428e0f90bd10113bb75e32ae16d2` (продублирован в `D:\LastCitadel-Cosmetics-Handoff.zip.sha256`)

Внутри пакета: все `286` исходников `.blend`/`.bbmodel`, текстуры `PNG`, экспортные JSON / спецификации следов и частиц, `4`-ракурсные рендеры на пустых манекенах, `24` листа посадки на пустых базовых пропорциях 4 классов, `6` lookbook-листов (`36` fashion-образов), `6` `APPROVED_FINAL` моделей со ссылками на Release Assets (`cosmetics-media-v2`), `18` `REFERENCE_ONLY` референсов и [cosmetics-equipment-slots.md](cosmetics-equipment-slots.md).

## Правило экипировки и замены классовой одежды

- Подробная схема и таблица по реальным C-R05 костям 4 классов: [cosmetics-equipment-slots.md](cosmetics-equipment-slots.md).
- В манифесты `docs/fashion/models_manifest.json` и `docs/cosmetics/draft_manifest.json` для каждого ассета записаны `equip_rule` (`mode`: `replace` / `hide_and_replace` / `overlay`, `equip_slot`, `replaces_class_parts`, `layer_conflicts`, `restore_on_unequip: true`).
- Робы Мага и Жреца (`robe_l`, `robe_r`) размечены как независимые скрываемые части; оригинальные C-R04/C-R05 ресурсы сохраняются без удаления, runtime не реализован.

## Ограничения

- `context-mode` MCP `ctx_*` не подключены в сессии Antigravity; проверки выполнены локально.
- Тяжёлый ZIP-архив хранится локально на `D:\` (при необходимости может быть загружен как GitHub Release Asset без коммита в Git).
- Все `286` черновиков требуют полировки Дотами (складки, веса суставов, финальные атласы, анимации; split `head` → `head_base` + `head_helmet/hood/mitre` при интеграции).
