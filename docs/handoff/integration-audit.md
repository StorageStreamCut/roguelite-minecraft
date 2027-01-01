# Технический аудит интеграции LastCitadel (`0.1.0-coop.1`)

**Статус:** `WAITING_FOR_APPROVAL` · **Дата:** `02.01.2027` · **Ветка:** `feature/integration-audit` (от `origin/main` `439a594`)
**Тип работы:** исключительно read-only аудит (код, модели, карты, UI, зависимости, настройки и чужие ветки не изменялись; новая сборка не собиралась).
**Context Mode:** локальный `context-mode` установлен для Codex; в текущей сессии Antigravity MCP `ctx_*` не подключены, весь разбор выполнен локально через Git, Python `zipfile`/парсер constant pool и `hashlib` без отправки файлов во внешние сервисы.

---

## 1. Объект аудита и сверка версий Git

- **Архив:** `D:\LastCitadel\build\LastCitadel-Coop-Test-0.1.0-coop.1.zip` (`53 716 636` байт, SHA-256 `2f92b7942058997200c11df9b503f2cd885c413383e3bb1415ff7331b91c56e0`, совпадает с `.zip.sha256`).
- **Целостность архива:** `files.sha256` — **33/33 OK** (`0` расхождений); `resources.sha256` — **2 636/2 636 OK** (`0` расхождений).
- **Игровой JAR (`client/mods/` == `server/mods/`):** `lastcitadel-0.1.0.jar`, `23 497 312` байт, **`3 030`** записей, **`318`** классов, SHA-256 **`3abe99f1cdb5951eeb775de803c13bc1cfb233d8f24dfa6989ac570453f6ad1a`**.
- **Манифест JAR (`META-INF/MANIFEST.MF`):** `Core: 332ad64`, `Gameplay: 9898d1b`, `Courts: d8c332e`, `Profile: 01b385c`, `Playtest: 0.1.0-coop.1`.
- **Неотправленные / локальные входы из `BUILDINFO.txt`:** коммит **`56d8b61a2c0e2b1989ef83a284dd058834284c11`** (`NOT IN ORIGIN`), а также локальные архивы `BR031-to-A.zip` (`8e5a16a9...`), `A+B до добавления дворов` (`4ed16418...`) и `BR02-Approaches.zip` (`934adf95...`). **Сборка `0.1.0-coop.1` не воспроизводится целиком из текущих веток Git.**

### Свежие SHA на `origin` (отделено от содержимого сборки)

| Ветка | SHA на `origin` | Что в `coop.1` | Разрыв |
|---|---|---|---|
| `main` (ТЗ R1.4, `contracts.md`) | `439a594` | База | — |
| `feature/core-run` (A) | `332ad64` | `332ad64` (+ лок. `56d8b61`) | `56d8b61` отсутствует в `origin`; `rooms.json` в Git не совпадает с JAR |
| `feature/gameplay-content` (B) | `b03deee` | `9898d1b` (+ лок. `d8c332e` дворы) | `9898d1b..b03deee` — только handoff; **6 NBT улиц `knell_*` есть в `b03deee`, но нет в JAR** |
| `feature/remaster-3d-props` (C) | `157528a` | `C-R03` (`8eee823`), `C-R04` (`6dbf73e`) | `C-R04` не подключён; **37 клипов `C-R05` (`157528a`) отсутствуют** |
| `feature/npc-art` (D) | `a6ad1a7` | `D-R01` + `D-R02` + `D-R03` (`cc58b7e`) | **`D-R04` (`a6ad1a7`, `harbour.json`, 9 клипов) отсутствует** |
| `feature/modpack-research` (E) | `01b385c` | `01b385c` | Побайтовое совпадение `manifest.json` и 17 конфигов |
| `feature/npc-narrative` (F) | `a91b53e` | `F-R01` (`76d1418`) | **`F-R02.1`–`F-R02.5` (5 каталогов, 26 новых NPC) отсутствуют** |

---

## 2. Сводная ведомость интеграции

Статусы строго ограничены: **`ПОДКЛЮЧЕНО`** / **`ФАЙЛЫ ЕСТЬ, НО НЕ ПОДКЛЮЧЕНЫ`** / **`ОТСУТСТВУЕТ`** / **`НЕ ПРОВЕРЕНО`**. Наличие JSON/NBT/PNG в JAR **не** приравнивается к работе в игре; статический аудит отделён от живой проверки.

| Результат | Ожидаемый SHA | Фактический SHA / файл | Статус | Доказательство (статически vs в игре) | Конкретное действие | Отв. |
|---|---|---|---|---|---|---|
| Лобби `citadel/tidewatch` (`B-R01`) | `4941b54` | `tidewatch.nbt` (`8443462a239f`) == `4941b54` | **ПОДКЛЮЧЕНО** | `TidewatchLobby.class` читает `gameplay/tidewatch.json` и `citadel/tidewatch`; B-R03.1 log: 21 маркер, 130 чанков. *Игра вдвоём в coop.1: НЕ ПРОВЕРЕНО.* | Оставить; выровнять время суток ниже | A |
| Постоянная ночь в лобби (`R-LOBBY-NIGHT`) | ТЗ R1.4 `439a594` | `dimension_type/tidewatch.json`: **`fixed_time: 12600`** | **ОТСУТСТВУЕТ** | В JAR сумерки/закат, не ночь; `BUILDINFO.txt` стр. 50 прямо пишет «Ночь … не добавлены». | Отдельная задача `A-R-NIGHT` после одобрения | A |
| Старое лобби `kingdom/court.nbt` | — | `court.nbt` (`a5134e612c4f`), `rooms.json` (запись `court`) | **ФАЙЛЫ ЕСТЬ, НО НЕ ПОДКЛЮЧЕНЫ** | `TidewatchLobby` подменяет `LOBBY` на `tidewatch`, но `court` остаётся в `rooms.json` и `Court.java`. | Почистить ссылки или явно задокументировать legacy | A / B |
| 6 жителей таверны «Медная звезда» (`B-R03.1` + `F-R01` + `D-R03`) | `9898d1b` / `76d1418` / `cc58b7e` | `copper-star-catalog.json` == `76d1418`, `household.json` (`c70cad8e7a03`), `PatronRenderer`, `DialogueBook` | **ПОДКЛЮЧЕНО** | Байткод: `PatronRenderer → catalog.json + household.json`, `DialogueBook → /data/lastcitadel/gameplay/copper-star-catalog.json`, `Residents`: `Хольт · трактирщик`. *Видимость у 2 живых клиентов: НЕ ПРОВЕРЕНО.* | Проверить вдвоём в `coop.1`; не ломать при слиянии | B / A |
| Остальные 6 жителей `B-R01` (`Бран`, `Мира`, `Торн`, `Роан`, `Лея`, `Глашатай`) + `dummy`/`circlet`/`waygate` | `4941b54` / `a91b53e` | `CourtRenderer.class`, `Residents.class` | **ФАЙЛЫ ЕСТЬ, НО НЕ ПОДКЛЮЧЕНЫ** | **`CourtRenderer.java:117`** выходит, если измерение != `lastcitadel:arena`! `Residents.tick()` в `tidewatch` пропускает всех кроме `innkeeper`! | Перевести на `Patron`/единый рендер по `f-to-b.md` в `B-R03` | B |
| 24 старые комнаты забега (`gate..coronation`) | `332ad64` | `rooms.json` + `structure/kingdom/*.nbt` | **ПОДКЛЮЧЕНО** | Все 24 NBT есть и присутствуют в `rooms.json`. *Полный забег вдвоём: НЕ ПРОВЕРЕНО.* | Сохранить до замены на `B-R02` | A / B |
| 4 двора подходов `B-R02` (`knell_mint`, `knell_assay`, `knell_regalia`, `knell_keel`) | `d8c332e` | `59273bf73cac`, `cdfb85148831`, `12da08e2ad32`, `7b5a5b445cb7` == `d8c332e` | **ПОДКЛЮЧЕНО** | Есть в JAR и в `coop.1/rooms.json` (охрана 4/6/8/5). **НО их нет в `A 332ad64` и `B b03deee`!** | Зафиксировать 4 NBT и обновлённый `rooms.json` в Git A/B | A / B |
| 5 старых комнат сундуков/торговца (`bronze`, `silver`, `gold`, `market`, `caravan`) | — | 5 `.nbt` в JAR | **ФАЙЛЫ ЕСТЬ, НО НЕ ПОДКЛЮЧЕНЫ** | NBT лежат в JAR, но удалены из `coop.1/rooms.json` (в Git `A`/`B` они всё ещё активны в 30-записном `rooms.json`!). | Синхронизировать `rooms.json` с Git; удалить мёртвые ссылки позже | A / B |
| 6 комнат «Разрушенные улицы» (`knell_belfry`, `customs`, `dyers`, `glass`, `scales`, `spillway`) | `b03deee` | Отсутствуют в JAR и `rooms.json` | **ОТСУТСТВУЕТ** | Проверено по `jar_entries_3abe99f1.txt` и `rooms.json` (`0/6`). В `b03deee` NBT есть, в `rooms.json` их тоже нет. | Подключить отдельным шагом `B-R02` после приёмки | B / A |
| Купол неба `KnellSky` / `knell_overcast.png` / биом `knell_ash` | `ab70d4b` | `KnellSky.class` в JAR; PNG **нет** в JAR (есть в `BR02-Streets-1.1.zip`) | **ФАЙЛЫ ЕСТЬ, НО НЕ ПОДКЛЮЧЕНЫ** | В JAR нет `knell_ash` и `knell_overcast.png` (`dimension/biome` содержит только `tidewatch` и `arena`). | Определить, нужен ли `knell_ash` вне превью `B` | B / A |
| 4 класса `C-R04` (статич. фигуры, атласы, портреты) | `6dbf73e` | `figures/classes/{warrior,ranger,mage,priest}.json`, `textures/entity/classes/*.png`, `textures/gui/classes/*.png` == `6dbf73e` | **ФАЙЛЫ ЕСТЬ, НО НЕ ПОДКЛЮЧЕНЫ** | **0 ссылок в байткоде** всех 318 классов на `figures/classes`, `textures/entity/classes` и `textures/gui/classes`! `ClassScreen` рисует старые `textures/gui/{hero}.png` (`e442d375` != `21ff400c`) и `WeaponPreview`. | Подключить портреты и замену модели игрока после/вместе с `C-R05` | B / A |
| **37 анимаций `C-R05`** (`warrior:8`, `ranger:13`, `mage:7`, `priest:9`) | `157528a` | В JAR нет `figures/motion/*.json` и кода проигрывателя | **ОТСУТСТВУЕТ** | `0/4` файлов в `assets/lastcitadel/figures/motion/`, `0` ссылок в байткоде на `figures/motion` и `clips.json`. | Портировать `motion/*.json` из `157528a` и написать клиентский слой анимаций игрока по `c-to-ab-classes.md` | B / A |
| 6 внешностей `D` таверны + 13 клипов `D-R03` (`household.json`) | `cc58b7e` / `a6ad1a7` | `catalog.json`, `quay.json`, `guard/innkeeper/weaver.json`, `household.json` == `a6ad1a7` | **ПОДКЛЮЧЕНО** | `TavernFigure` → `catalog.json` → `library` (`quay.json`); `Household` → `household.json` (13 клипов). | — | B |
| Остальные 22 из 28 внешностей `D-R02` | `cc58b7e` / `a6ad1a7` | `quay.json` (`b26036155720`), `quay.png` (`12ab829f5a54`) == `a6ad1a7` | **ФАЙЛЫ ЕСТЬ, НО НЕ ПОДКЛЮЧЕНЫ** | `TavernFigure` и `Role` разворачивают только 6 привязок `copper_star`. | Расширить загрузчик на `F-R02.1`–`F-R02.5` (таблица в `f-to-b.md`) | B / D |
| 9 клипов `D-R04` «Ночная смена» (`harbour.json`) | `a6ad1a7` | Нет в JAR (`412 084` байт в `a6ad1a7`) | **ОТСУТСТВУЕТ** | `0` файлов `harbour.json`, `0` ссылок в байткоде. В `a6ad1a7` `D-R04` уже **`APPROVED`**. | Скопировать `harbour.json` из `a6ad1a7` при реализации `F-R02.1` | B |
| 5 каталогов диалогов `F-R02.1`–`F-R02.5` (26 новых NPC, 136 записей) | `a91b53e` | Нет в JAR | **ОТСУТСТВУЕТ** | `DialogueBook` жёстко читает только `/data/lastcitadel/gameplay/copper-star-catalog.json` (`copper_star_evening`). | Расширить `DialogueBook`/маршруты на 5 JSON из `a91b53e:docs/npc-narrative/` | B |
| HUD, экраны (`ClassScreen`, `PartyScreen`, `RouteScreen`, `ChoicesScreen`, `RewardScreen`, `OutcomeScreen`, `StationScreen`, `WeaponPreview`), `PlayerFoodMixin` | `332ad64` / `9898d1b` | Скомпилированы в JAR (`318` классов, `textures/gui/themes/night/*`) | **ПОДКЛЮЧЕНО** | Статически присутствуют и связаны; `lastcitadel.mixins.json` содержит `PlayerFoodMixin`. *Живой проход вдвоём в coop.1: НЕ ПРОВЕРЕНО.* | Проверить вдвоём в `coop.1` | A / B |
| RPG-камера от 3-го лица (`A-R08`) | отложено | Нет в JAR | **ОТСУТСТВУЕТ** | `BUILDINFO.txt` стр. 50; отложена по ТЗ R1.4. | Ждать отдельного разрешения | A |
| Ресурс-пак `LastCitadel-BR01-1.0.zip` | `4941b54` | `329bfbd7...`, `pack_format: 34`, `227` файлов | **ПОДКЛЮЧЕНО** | Включён в `client/options.txt` (`215` совп., `5` отличающихся PNG света + `5` `.mcmeta`). *Визуал у игроков: НЕ ПРОВЕРЕНО.* | Проверить визуал света/опала | B / A |
| Ресурс-пак `LastCitadel-BR02-Streets-1.1.zip` | `ab70d4b` | `cc2a5998...`, `pack_format: 34`, `309` файлов | **ПОДКЛЮЧЕНО** | Включён в `client/options.txt` поверх `BR01`. **Внимание:** `129` файлов перекрывают JAR (`lang/{en_us,ru_ru}.json`, `textures/block/*`). *Побочные эффекты в `tidewatch`: НЕ ПРОВЕРЕНО.* | Сверить, нет ли регрессий текста/блоков вне `knell` | B / A |
| Шейдер-пак `LastCitadel-GreyNoon-0.2.zip` | `ab70d4b` | `a86aeb86...`, `356` файлов (`profile.grey_noon`) | **ФАЙЛЫ ЕСТЬ, НО НЕ ПОДКЛЮЧЕНЫ** | `client/config/iris.properties`: `enableShaders=false`, `shaderPack=` (намеренно по решению E/владельца). *При ручном включении: НЕ ПРОВЕРЕНО.* | Оставить OFF по умолчанию; тестировать отдельно | A / B |
| Зависимости E (13 клиентских + 3 серверных + 17 конфигов) | `01b385c` | `manifest.json` (`843e514c...`) + все 14 client / 3 server конфига == `01b385c` | **ПОДКЛЮЧЕНО** *(через загрузчик)* | Сторонние JAR не вложены (правильно), скачиваются `Setup.ps1` с SHA-256/SHA-512. *Фактическая установка на ПК тестировщиков: НЕ ПРОВЕРЕНО.* | См. разбор Sodium/Iris ниже | A |

---

## 3. Почему расходятся карты (причина)

1. **Два разных `rooms.json` между Git и `coop.1` JAR:**
   - В `coop.1` **`29` записей**: 5 старых комнат (`bronze`, `silver`, `gold`, `market`, `caravan`) **заменены** на 4 двора `B-R02` (`knell_mint`, `knell_assay`, `knell_regalia`, `knell_keel` из локального `BR02-Approaches.zip`).
   - В Git (`A 332ad64`, `B b03deee`) по-прежнему **старый `rooms.json` на `30` записей без `knell_*`**. Любая пересборка из Git без локального архива даст **старые** сундуки/лавку!
2. **6 комнат `B-R02` «Разрушенные улицы» (`knell_belfry`, `knell_customs`, `knell_dyers`, `knell_glass`, `knell_scales`, `knell_spillway`)** лежат в `b03deee:src/main/resources/data/lastcitadel/structure/kingdom/`, но **не попали** в `coop.1` JAR и **не** внесены в `rooms.json`.
3. **Старое лобби `court.nbt` не удалено**, хотя `TidewatchLobby` подменяет его на `citadel/tidewatch` (`144×96×192`). В `D:\LastCitadel\build\` лежат прежние ZIP (`AR02`, `AR04`, `AR05`), где показывался старый двор или старые комнаты — легко перепутать профиль при запуске.
4. **Перекрытие ресурсов `BR02-Streets-1.1.zip` (`129` из `309` файлов отличаются от JAR)** и отсутствие `knell_overcast.png`/`knell_ash` внутри самого JAR. Если у одного тестировщика не подхватился `client/options.txt`, его мир/небо/текстуры будут визуально отличаться от второго.
5. **Разброс `seed` и недобор типов узлов:** `Plans.approach`/`dungeon` выбирают шаблоны по `seed`, а `knell_*` появляются только на узлах `CHEST_*`/`MERCHANT` (не гарантируются в одном забеге).

---

## 4. Почему расходятся клиентские Sodium / Iris у тестировщиков (причина)

1. **Противоречивые метаданные официального Iris `1.8.12` (`t3ruzodq`, SHA-256 `3e3f94d2...`):** прямое чтение `META-INF/neoforge.mods.toml` из кэша E показало:
   - `version = "1.8.12-snapshot+mc1.21.1-local"`
   - `modId = "minecraft"`, **`versionRange = "[1.21,1.21.1)"`** *(верхняя граница `1.21.1` исключена!)*
   - NeoForge 21.1.269 в проверенных dev/prod запусках E это пропускал, но **сторонние лаунчеры/сборщики (Modrinth App, CurseForge, Prism)** и автопроверка обновлений воспринимают файл как несовместимый и подменяют `Iris` или `Sodium`.
2. **Жёсткие несовместимости линеек `Sodium` / `Reese's`:** обновление `Sodium` с `0.6.13` на `0.8.x` (или установка `Reese's 1.8.0-beta.4` / `2.x` / `SDL 1.0.10` / `sodiumoptionsapi 1.0.10`) ломает зафиксированную связку `Sodium 0.6.13 + Iris 1.8.12 + SDL 2.0.2 + SOA 2.2.1 + TxniLib 2.1.0`.
3. **Проверка в `Setup.ps1` работает только на `<unpacked>\client\mods`:**
   - `Install-Client.cmd` не создаёт готовую установку в Minecraft Launcher и не проверяет, куда фактически указывает **«Папка игры»**. Если тестировщик запустил общую `.minecraft` (или свою прежнюю установку NeoForge с другими Sodium/Iris), `Setup.ps1` этого не перехватит, а также потеряются `client/options.txt`, `resourcepacks/` и `config/iris.properties`.
4. **Единственное отличие конфигов `coop.1` от `E` (`01b385c`):** `client/options.txt` добавляет строку `resourcePacks:["vanilla","mod_resources","file/LastCitadel-BR01-1.0.zip","file/LastCitadel-BR02-Streets-1.1.zip"]` — все остальные **17** конфигов и `manifest.json` совпадают побайтово. (Это отличие ожидаемое и правильное.)

---

## 5. Блокеры следующей сборки (в порядке приоритета)

1. **[P0 · Воспроизводимость] Зафиксировать в Git всё, что попало в `coop.1` из локальных архивов:** `56d8b61`, 4 двора `knell_mint/assay/regalia/keel.nbt` (`d8c332e:art/knell/approaches/resources/data/lastcitadel/structure/kingdom/`), актуальный 29-записный `rooms.json` и чистую ветку интеграции без «невидимых» локальных ZIP. *(Отв.: A + B)*
2. **[P0 · Изоляция клиентов] Защита от чужих Sodium/Iris и чужой папки игры:** в инструкции/проверке запуска явно требовать чистый `Game Directory = <распакованный>\client`, запретить автообновление `Sodium 0.6.13`/`Iris 1.8.12` и зафиксировать предупреждение о `Iris t3ruzodq` (`[1.21,1.21.1)`). *(Отв.: A)*
3. **[P1 · 3D-классы и 37 анимаций] Перенести и подключить `C-R04` + `C-R05` (`157528a`):**
   - Источники (уже есть, **пересоздавать не нужно**):
     - `157528a:src/main/resources/assets/lastcitadel/figures/classes/{warrior,ranger,mage,priest}.json` (уже в JAR, нет кода подключения)
     - `157528a:src/main/resources/assets/lastcitadel/textures/entity/classes/*.png` и `textures/gui/classes/*.png` (уже в JAR, нет ссылок в байткоде)
     - `157528a:src/main/resources/assets/lastcitadel/figures/motion/{warrior,ranger,mage,priest}.json` (отсутствуют в JAR)
     - Контракт подключения: `157528a:docs/handoff/c-to-ab-classes.md`
   - *(Отв.: B + A)*
4. **[P1 · Остальные жители `B-R01` и `F-R02.1`–`F-R02.5` + `D-R04`] Убрать слепую зону `CourtRenderer.java:117`:**
   - Сейчас в `tidewatch` видны **только** 6 NPC таверны (`F-R01`). Остальные 6 жителей `B-R01` (`Бран`, `Мира`, `Торн`, `Роан`, `Лея`, `Глашатай`), **22 из 28** уже лежащих в JAR внешностей `D-R02` (`quay.json`), **9 клипов `D-R04`** (`a6ad1a7:src/main/resources/assets/lastcitadel/figures/npc/motion/harbour.json`) и **5 каталогов `F`** (`a91b53e:docs/npc-narrative/{harbour-market,garrison-quarter,archive-reliquary,portal-hall,tailor-quarter}-catalog.json`) не подключены. План поэтапного включения готов в `a91b53e:docs/handoff/f-to-b.md`. *(Отв.: B; 3 модели гарнизона `captain`/`recruit`/`instructor` — D)*
5. **[P2 · `B-R02` улицы и `knell_ash`] Решить судьбу 6 NBT из `b03deee` и неба `KnellSky`:** `knell_belfry/customs/dyers/glass/scales/spillway.nbt` (`b03deee:src/main/resources/data/lastcitadel/structure/kingdom/`) + `knell_overcast.png` / `knell_ash` и аудит `129` перекрываемых файлов `BR02-Streets-1.1.zip`. *(Отв.: B + A)*
6. **[P2 · Постоянная ночь `A-R-NIGHT`] Заменить `fixed_time: 12600` в `dimension_type/tidewatch.json`** на согласованную ночь `R-LOBBY-NIGHT` (по отдельному разрешению владельца). *(Отв.: A)*
7. **[P3 · Отложено] `A-R08` (RPG-камера от 3-го лица):** вне текущей сборки. *(Отв.: A)*

---

## 6. Что проверено фактически и что НЕ проверялось

- **Проверено фактически (статически):** хэши ZIP, `files.sha256` (33/33), `resources.sha256` (2 636/2 636), `MANIFEST.MF`, `rooms.json` vs 34 `kingdom/*.nbt`, сравнение байт-в-байт `D`/`C`/`F`/`E` ресурсов, `META-INF/neoforge.mods.toml` всех вариантов `Iris`/`Sodium`/`SDL`/`SOA`/`TxniLib` из кэша E, парсинг constant pool всех 318 `.class` файлов JAR и чтение исходников `CourtRenderer.java`, `Residents.java`, `TavernFigure.java`, `PatronRenderer.java`, `DialogueBook.java`, `ClassScreen.java`, `Plans.java`, `GameplayBootstrap.java`.
- **НЕ проверялось в игре (остаётся на ручной тест вдвоём):** реальная установка модов через `Install-Client.cmd` на ПК обоих тестировщиков, совместный забег, синхронность облачков таверны, клавиша `J`, звук `Sound Physics`, динамический свет `SDL 2.0.2` и включение `Grey Noon 0.2`.

---

## 7. Передача агенту A

Короткий итог для A: **сборка `0.1.0-coop.1` целостна (`files`/`resources` 0 расхождений) и точно содержит E `01b385c`, `B-R01`, `B-R03.1` (`F-R01` + `D-R03`) и 4 двора `d8c332e`**, однако **собрана с неотправленными локальными входами (`56d8b61`, `BR02-Approaches.zip`)**. Главные причины «пропавших» результатов: **C-R04** лежит в JAR без кода подключения, **37 клипов C-R05**, **9 клипов D-R04**, **5 каталогов F-R02** и **6 улиц B-R02** в JAR отсутствуют, **`CourtRenderer:117`** не рисует остальных 6 жителей `B-R01` в `tidewatch`, **`rooms.json` расходится с Git**, а метаданные официального **`Iris t3ruzodq`** содержат `[1.21,1.21.1)` и `Setup.ps1` проверяет только `<unpacked>\client\mods`.

**Остановка:** `WAITING_FOR_APPROVAL`.
