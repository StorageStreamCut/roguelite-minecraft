# Handoff — FASHION-R01 (`Archive / Streetwear`)

**Статус:** `APPROVED` (одобрена вся коллекция: `240` концептов, `36` образов, `24` приоритетных дизайна; базовая поставка **`658ed3b`**) · **Дата:** `02.01.2027`
**Фиксация одобрения:** [docs/fashion/approved.json](../fashion/approved.json).
**Ветка:** **`feature/fashion-concepts`** (создана от `origin/main` `0df3a72`; пакет `feature/cosmetic-accessories` `110f241`, ветки `main`/A/B/C/D/E/F, `src/main/java` и экономика **не затрагивались**).
**3D-моделирование:** **НЕ выполнялось** (подготовлены только концепты, объёмные 3D-проекционные эскизы и развороты спереди/сбоку/сзади для отбора владельцем).
**Context Mode:** локальный `context-mode` установлен для Codex; в текущей сессии Antigravity инструменты MCP `ctx_*` не подключены, проверки и сборка выполнены локально без передачи исходников наружу.

## Что поставлено

| Элемент | Фактический результат |
| --- | --- |
| Каталог `catalog.json` | [docs/fashion/catalog.json](../fashion/catalog.json) (`758,6 KiB`): **`240` уникальных концептов** (`16` категорий × `15`), **`36` цельных образов**, **`24` приоритетных дизайна**, проверенные архивные референсы, `pairings` и матрица сочетаемости `16×16`. |
| Автономный HTML-каталог | [docs/fashion/catalog.html](../fashion/catalog.html) (`591,4 KiB`, **`0` сетевых `fetch`-запросов**, работает двойным кликом по `file://`): вкладки `24 приоритетных`, `36 образов`, `Все 240`, `16 листов`, `Матрица 16×16`, `Референсы`, фильтры по стилю/дому/слоту/поиску, чекбоксы отбора в `localStorage`, зум по клику. |
| Объёмные визуальные листы | **`288` компактных WebP (`3,55 MiB` суммарно)** в `docs/handoff/fashion/`: `items/001..240.webp` (3/4 вид на нейтральном Minecraft-манекене в едином масштабе), `turnarounds/<id>.webp` (`24` разворота `Спереди / Сбоку / Сзади`), `sheets/cat_01..16.webp` (`16` листов `5×3`), `outfits/lookbook_1..6.webp` (`36` многослойных образов), `priority_24_sheet_{1,2}.webp`. *(Честная оговорка: это процедурные 3D box-проекционные эскизы из Python, а не готовые Blender/Minecraft-меши.)* |
| Автопроверки | `generate_all.py`: `240` уникальных `code`/`id`/`name_ru`/`name_en`, ровно `16 × 15`, ровно `24` приоритетных, `36` образов со ссылками только на существующие ID, все URL начинаются с `https://`, `0` `.mp4` в Git, `0` правок в `src/main/java`. |
| Визуальная проверка | Проверены листы `priority_24_sheet_1/2.webp`, `lookbook_1.webp`, `lookbook_5.webp`, `cat_01.webp`, `cat_10.webp`, `cat_11.webp`, `cat_16.webp`. Исправлены: выравнивание горизонта пола под обувью, запас над нижней планкой подписи, разведённые глубины слоёв торса (`tees < hoodies < outer < puffers < coats`), заметные 3D-лампасы, замена `★` на `[3D]` (без отсутствующих глифов шрифта), светлый студийный фон для читаемости чёрной одежды. |

## 24 приоритетных дизайна (предложение для первого будущего 3D-пакета)

| № | Код | `id` | Название | Категория / Слот | Основной архивный референс |
| ---: | --- | --- | --- | --- | --- |
| 1 | `F01-01` | `triband_puddle_track` | Широкие треники с тройным кантом | `F01` / `legs` | Adidas Originals (1970s–1990s) |
| 2 | `F01-02` | `breakaway_snap_wide` | Разъёмные треники на кнопках | `F01` / `legs` | Adidas Originals (1990s / Y2K) |
| 3 | `F02-01` | `ultra_baggy_skater` | Ультраширокие скейт-джинсы 90-х | `F02` / `legs` | Vintage 90s/00s Streetwear |
| 4 | `F02-03` | `knee_shred_distressed` | Рваные гранж-джинсы с бахромой | `F02` / `legs` | Raf Simons (AW02 / SS03 / AW14) |
| 5 | `F03-01` | `bellows_8pocket_cargo` | Тяжёлые карго на 8 карманов | `F03` / `legs` | Raf Simons / Vintage 90s |
| 6 | `F03-02` | `paratrooper_balloon` | Широченные парашютные брюки | `F03` / `legs` | Vintage 90s/00s Streetwear |
| 7 | `F03-03` | `modular_sling_tech` | Модульные техвир-брюки с кобурой | `F03` / `legs` | Acronym / Techwear Archive |
| 8 | `F04-01` | `croptop_biker_leather` | Укороченная косуха с высоким воротом | `F04` / `torso_outer` | Rick Owens (FW06–SS24) |
| 9 | `F04-02` | `boxy_detroit_fade` | Вытертая канвасная куртка Detroit | `F04` / `torso_outer` | Vintage 90s / Carhartt |
| 10 | `F04-03` | `cocoon_distressed_denim` | Джинсовка-кокон с опущенным плечом | `F04` / `torso_outer` | Balenciaga (2016–2024) |
| 11 | `F05-01` | `retro_firebird_boxy` | Олимпийка Firebird со стоячим воротом | `F05` / `torso_outer` | Adidas Originals (1970s–1990s) |
| 12 | `F06-01` | `heavy_boxy_zip_hoodie` | Тяжёлый oversized zip-hoodie | `F06` / `torso_inner` | Balenciaga / Raf Simons |
| 13 | `F06-03` | `fullzip_face_balaclava` | Zip-худи с маской до макушки | `F06` / `torso_inner` | Balenciaga / Techwear |
| 14 | `F07-01` | `mesh_cyber_layered_tee` | Сетчатый кибер-лонгслив поверх футболки | `F07` / `torso_inner` | Jean Paul Gaultier (FW95) |
| 15 | `F08-01` | `monolith_wool_overcoat` | Пальто-«дом» Yohji в пол | `F08` / `torso_over` | Yohji Yamamoto (1981–1990s) |
| 16 | `F09-01` | `riot_archive_bomber` | Патчворк-бомбер с нашивками | `F09` / `torso_outer` | Raf Simons (AW2001–02) |
| 17 | `F09-02` | `sculpture_bubble_puffer` | Скульптурный мега-пуховик 4 секции | `F09` / `torso_outer` | Balenciaga / Rick Owens |
| 18 | `F10-01` | `shark_mega_sneaker` | Высокие кроссовки с зубастой подошвой | `F10` / `feet` | Rick Owens (FW06–SS14) |
| 19 | `F10-02` | `tabi_split_platform` | Ботинки с раздвоенным мыском | `F10` / `feet` | Maison Margiela (SS88) |
| 20 | `F11-01` | `rib_knit_balaclava` | Вязаная балаклава с прорезями | `F11` / `head` | Raf Simons / Balenciaga |
| 21 | `F12-01` | `crossbody_utility_rig` | Кроссбоди-подсумок с пряжкой-коброй | `F12` / `back_bag` | Acronym / Techwear Archive |
| 22 | `F14-01` | `wrap_shield_visor` | Сверхширокие изогнутые очки-маска | `F14` / `face_acc` | Balenciaga / Rick Owens |
| 23 | `F15-01` | `diy_studded_crust_vest` | Панк-жилетка «crust» в заплатах и булавках | `F15` / `torso_outer` | Vivienne Westwood / Raf Simons |
| 24 | `F16-01` | `cdg_sculpt_bump_coat` | Скульптурный жакет с объёмными наростами | `F16` / `full_look` | Comme des Garçons (SS97) |

## Проверенные архивные источники

Все ссылки взяты из фактических результатов поиска (без выдуманных глубоких URL): `metmuseum.org` (коллекции Yohji Yamamoto, Comme des Garçons, Maison Martin Margiela, Balenciaga), `moma.org`, `lacma.org`, `maisonmargiela.com`, `balenciaga.com`, `jeanpaulgaultier.com`, `grailed.com`, `highsnobiety.com`, `hypebeast.com`, `voguehk.com`, `dezeen.com`, `lockwood-avenue.com`, `amarcordvintagefashion.com`, `en.wikipedia.org/wiki/Rick_Owens`. Полная таблица привязана к каждому предмету в `catalog.json`.
Брендовые архивы использованы строго для изучения кроя, материалов и пропорций — без обязательного копирования логотипов и чужих принтов.

## Ограничения рига на 4 классах (по габаритам C-R05)

- **Воин:** щит (`X=1.98..17.4`, до `Y=1.97`) и двуручный меч за спиной (`Z=10.66`) требуют скрывать походные ножны при объёмных куртках/рюкзаках и делать сплит-подол для длинных пальто (`F08`).
- **Следопыт:** колчан (`Z=8.72`) конфликтует со спинками и рюкзаками (`hide_back_gear`), глубокий капюшон (`Z=-6.64`) требует смещения очков/масок на `Z=-2.3`.
- **Маг:** поля шляпы (`X±13.6`, `Y=38.3`) заменяются при экипировке шапок/капюшонов (`F11`) и перекрывают высокие воротники; нижняя мантия закрывает верх широких брюк (`F01–F03`).
- **Жрец:** мантия на спине (`Z=7.49`) и парящая книга (`Z=-11.88`) требуют аккуратного контроля Z-выступа на груди и авангардных рукавах (`F16`).

## Повторная сборка

```bash
python -B tools/fashion/generate_all.py
```

**Статус завершения:** `FASHION-R01 APPROVED` — все `240` концептов, `36` образов и список `priority_24_first_3d_pack` зафиксированы для последующей передачи 3D-агенту. 3D-моделирование и интеграция в игру не запускались.
