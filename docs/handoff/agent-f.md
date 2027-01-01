# LastCitadel · Агент F (сценарист NPC)

> **ИТОГОВЫЙ СТАТУС: `APPROVED / ЗАВЕРШЕНО` (`01.01.2027`).** Владелец одобрил все 6 сценарных каталогов (`F-R01` `76d1418`, `F-R02.1` `50472f9`, `F-R02.2` `dcac913`, `F-R02.3` `d717520`, `F-R02.4` `451226c`, `F-R02.5` `5821b22`) и сводный handoff `F→B` ([f-to-b.md](f-to-b.md)). Все 6 `*-catalog.json` и `*-scene.md` сохранены без изменений.

## F-R02.5 · Квартал портной и ремесленников (финальный район F) + итоговый handoff `F→B`

**Статус:** `APPROVED` (фиксация [`5821b22`](https://github.com/StorageStreamCut/roguelite-minecraft/commit/5821b22)) · **01.01.2027** · **Ветка:** `feature/npc-narrative` (от `451226c`; сверено с `origin/main` `439a594` ТЗ **R1.4** и `docs/contracts.md`, `origin/feature/gameplay-content` `f13b4af` / карта `B-R01` `4941b54`, **`origin/feature/npc-art` `e16d6b1` / `a976ad1`** — `D-R02`/`D-R03` `APPROVED`, `D-R04` `IN_PROGRESS`)

### Артефакты
- Единый итоговый handoff `F→B` для `B-R03`: [docs/handoff/f-to-b.md](f-to-b.md)
- Обновлённый индекс: [docs/npc-narrative/README.md](../npc-narrative/README.md)
- Сценарий квартала портной: [docs/npc-narrative/tailor-quarter-scene.md](../npc-narrative/tailor-quarter-scene.md)
- Каталог `F-R02.5` (`schema: 1`, `extendsScenes`, `bindings`): [docs/npc-narrative/tailor-quarter-catalog.json](../npc-narrative/tailor-quarter-catalog.json)

### Что сделано (только финальный квартал портной; все 5 утверждённых каталогов сохранены без изменений!)
- **Переиспользована существующая жительница (без двойника):** **Лея** (`Residents.java#tailor`, `NPC/tailor` мир `[43, 83, -45]`, **`lastcitadel:npc/tailor`** `D-R02_APPROVED`). Все **11/11** маркеров `NPC/*` в `B-R01` теперь закрыты.
- **Всего 2 новых жителя** (без пересечений с 29 существующими именами):
  - **Поля** (`tailor/cutter`, **`lastcitadel:npc/tailor/cutter`** `D-R02_APPROVED`) — закройщица и подмастерье на верхних станках и у красильных чанов;
  - **Осип** (`tailor/supplier`, **`lastcitadel:npc/merchant`** `D-R02_APPROVED`) — лавщик шёлка и поставщик материалов (без экономики в игре).
- **Мосты к соседним утверждённым районам:** **Стефа** (`F-R01`, сухое сукно с пристани), **Тим** (`F-R02.1`, счёт на ленты), **Зоя** и **Инга** (`F-R02.4`, починка платка и рукава).
- **Реальные зоны `B-R01` (6 зон):** `tailor_shop_floor`, `tailor_fitting_corner`, `tailor_upper_loft`, `tailor_dye_yard`, `weavers_guild_street`, `silk_stall_court` — сверены по `art/tidewatch/manifest.json` и `13`–`15_*.draw`.
- **Защита и асинхронность:** `protectTailorStation: true`, `protectChallengesBoard: true`, `protectCosmeticsAndEconomy: true`, `noUiReplacement: true`; `independent_per_npc_jittered`, `defaultNoReactionChance: 0.42` (`0.86` в диалоге/работе), `player_ignore`, по 3 тёплых и 3 нейтральных, 3 редких ситуативных ворчливых (`weight: 0.22`, `cooldownSec: 150–180`, `hostile: false`).
- **Сводный handoff `F→B` ([f-to-b.md](f-to-b.md)):** собраны все 6 каталогов и SHA, полная таблица всех 32 NPC и привязок к `D`, маршруты и охранные зоны, единые правила расписаний и антиспама, требования к анимациям `D`, нерешённые вопросы и порядок внедрения в `B-R03` (1 — живая таверна, 2 — порт/рынок, 3 — архив/порталы, 4 — портная, 5 — военный квартал).

### Проверки
- Совместная валидация **6 каталогов** со сверкой по **`B-R01` (`11/11` маркеров `NPC/*`)** и **`D` (`e16d6b1`: 28 внешностей `D-R02`, 13 клипов `D-R03`)**: **`F-R02.5`** — `3` карточки (`1` переиспользованная **Лея** + `2` новых: **Поля**, **Осип**), `6` зон, `22` записи (`npc_dialogue=8`, `ambient_monologue=2`, `chore_reaction=2`, `player_greeting=3`, `player_neutral=3`, `player_ignore=1`, `player_unfriendly=3`), `64` варианта, макс. длина **49 символов**. Совместно по 6 каталогам: **`32` NPC, `44` зоны, `164` записи, `481` вариант, `maxLen=49` (лимит `≤ 64`), `11/11` маркеров `NPC/*`, `PASS (0 errors)`**, строгий UTF-8 без BOM.
- Игровой код, косметика, экономика, UI, карта, модели и чужие ветки не изменялись.
- **Context Mode:** локальный `context-mode` установлен для Codex, но в текущей сессии Antigravity MCP `ctx_*` не подключены; все ветки читались локально без отправки кода/логов во внешние сервисы.

**Решение владельца:** **`APPROVED`** (`01.01.2027`, фиксация `5821b22`). Сценарная работа агента F полностью завершена и передана в `B-R03` через [f-to-b.md](f-to-b.md).

---

## F-R02.4 · Зал порталов и прилегающая площадь

**Статус:** `APPROVED` (фиксация [`451226c`](https://github.com/StorageStreamCut/roguelite-minecraft/commit/451226c)) · **01.01.2027** · **Ветка:** `feature/npc-narrative` (от `d717520`; сверено с `origin/main` `439a594` ТЗ **R1.4** и `docs/contracts.md`, `origin/feature/gameplay-content` `67db985` / карта `B-R01` `4941b54`, **`origin/feature/npc-art` `70a2b0e`**). Все 4 персонажа, маршруты и диалоги сохранены без изменений.

### Артефакты
- Обновлённый индекс: [docs/npc-narrative/README.md](../npc-narrative/README.md)
- Сценарий зала порталов и площади: [docs/npc-narrative/portal-hall-scene.md](../npc-narrative/portal-hall-scene.md)
- Каталог `F-R02.4` (`schema: 1`, `extendsScenes`, `bindings`): [docs/npc-narrative/portal-hall-catalog.json](../npc-narrative/portal-hall-catalog.json)

### Что сделано (только зал порталов и площадь; все 4 утверждённых каталога сохранены без изменений!)
- **Переиспользован существующий житель (без двойника):** **Глашатай** (`Residents.java#herald`, `NPC/herald` мир `[2, 83, -27]`, **`lastcitadel:npc/herald`** `D-R02_APPROVED`).
- **Всего 3 новых жителя** (без засорения зала и без пересечений с 27 существующими именами):
  - **Инга** (`portal/scout`, **`lastcitadel:npc/traveler`** `D-R02_APPROVED`) — разведчица на сборах;
  - **Дав** (`portal/warden`, **`lastcitadel:npc/guard`** `D-R01_APPROVED`) — караульный порога колоколен и боковых нефов;
  - **Зоя** (`portal/townswoman`, **`lastcitadel:npc/citizen/sunday`** `D-R02_APPROVED`) — связная и провожающая горожанка.
- **Мосты к соседним утверждённым районам:** **Корд** (`F-R02.2`, смена на северной лестнице), **Лев** (`F-R02.3`, донесение на площади), **Фома** (`F-R02.3`, короткий разговор в нефе), **Мира** (`F-R02.2`, сводка с южных ворот).
- **Реальные зоны `B-R01` (7 зон):** `compass_plaza`, `garden_benches`, `ascent_stair`, `eclipse_threshold`, `choir_aisles`, `portal_sanctum` (`PORTAL/kingdom` мир `[0, 90, -104]`), `choir_side_alleys` — сверены по `art/tidewatch/manifest.json` и чертежам `02`–`07`, `25_ways.draw`.
- **Безопасность и честные границы:** `protectPortalInteraction: true`, `protectSpawnAndExit: true`, `protectChallengesBoard: true`, `noUiReplacement: true`, `noRewardsOrQuests: true`, `noOmniscientKnowledge: true`, `noForcedCutscenes: true`.
- **Асинхронная ночь и антиспам:** `schedule.mode = "independent_per_npc_jittered"`, `defaultNoReactionChance: 0.40` (`0.86` в диалоге/дежурстве), `player_ignore`, по 4 тёплых и 4 нейтральных, 4 редких ситуативных ворчливых (`weight: 0.22`, `cooldownSec: 150–185`, `hostile: false`).

### Запросы к `D` и `B`
- **К `D` (`70a2b0e`):** **новых моделей не требуется** (все 4 роли и 4 гостя уже `APPROVED` в `D-R01`/`D-R02`). Клипы `D-R04` (`harbour.json`, 9 клипов) учтены как `IN_PROGRESS` и не помечались как `APPROVED`.
- **К `B` (`B-R03`):**
  1. Поддержать `independent_per_npc_jittered`, `branchRoutes` и `bindings`, держа свободными `PORTAL/kingdom` (радиус ≥ 3 блоков), `SPAWN`, `EXIT/home`, `CHALLENGES/challenges` и центр лестницы/нефа.
  2. Учитывать правила посадки/предметов из `d-to-b.md`: **Дав** — скрывать `watch_spear` под аркой `eclipse_threshold`; **Инга** — скрывать `back/pack` на скамье или пропускать посадку; **Зоя** может сидеть свободно; **Глашатай** — учитывать занятость рук (`decree`, `horn`).
  3. Не изменять UI портала, Доску испытаний, награды и `J`-реплики **Глашатая** в `Residents.java`.

### Проверки
- Совместная валидация **5 каталогов** (`copper-star`, `harbour-market`, `garrison-quarter`, `archive-reliquary`, `portal-hall`) со сверкой по **`D` (`70a2b0e`: 28 внешностей `D-R02`, 13 клипов `D-R03`)**: **`F-R02.4`** — `4` карточки (`1` переиспользованный **Глашатай** + `3` новых: **Инга**, **Дав**, **Зоя**), `7` зон, `26` записей (`npc_dialogue=9`, `ambient_monologue=2`, `chore_reaction=2`, `player_greeting=4`, `player_neutral=4`, `player_ignore=1`, `player_unfriendly=4`), `78` вариантов, макс. длина **44 символа**. Совместно по 5 каталогам: **`29` NPC, `38` зон, `142` записи, `417` вариантов, `maxLen=47` (лимит `≤ 64`), `PASS (0 errors)`** (уникальность ID/имён/зон, отсутствие пересечений с `Лея`, совпадение `figureId`/`hideInNeutral`/`approvedMotionClips` с `D`, веса `branchRoutes`, диапазоны таймеров, строгий UTF-8 без BOM).
- Игровой код, карта, модели, UI и чужие ветки не изменялись.
- **Context Mode:** локальный `context-mode` установлен для Codex, но в текущей сессии Antigravity MCP `ctx_*` не подключены; все ветки читались локально без отправки кода/логов во внешние сервисы.

**Решение владельца:** `APPROVED` (фиксация `451226c`). Все персонажи, маршруты и диалоги зала порталов сохранены без изменений.

---

## F-R02.3 · Архив и район Хранителя реликвий

**Статус:** `APPROVED` (фиксация [`d717520`](https://github.com/StorageStreamCut/roguelite-minecraft/commit/d717520)) · **01.01.2027** · **Ветка:** `feature/npc-narrative` (от `dcac913`; сверено с `origin/main` `439a594` ТЗ **R1.4** и `docs/contracts.md`, `origin/feature/gameplay-content` `67db985` / карта `B-R01` `4941b54`, **`origin/feature/npc-art` `cc58b7e`** — **`D-R02` и `D-R03` `APPROVED`**). Все 5 персонажей, маршруты и диалоги сохранены без изменений.

### Артефакты
- Обновлённый индекс: [docs/npc-narrative/README.md](../npc-narrative/README.md)
- Сценарий спокойной ночной жизни архива: [docs/npc-narrative/archive-reliquary-scene.md](../npc-narrative/archive-reliquary-scene.md)
- Каталог `F-R02.3` (`schema: 1`, `extendsScenes`, `bindings`): [docs/npc-narrative/archive-reliquary-catalog.json](../npc-narrative/archive-reliquary-catalog.json)

### Что сделано (только архив и реликварий; `F-R01`, `F-R02.1` и `F-R02.2` не изменялись!)
- **Переиспользован существующий житель (без двойника):** **Роан** (`Residents.java#keeper`, `NPC/keeper`, готовый **`lastcitadel:npc/keeper`**).
- **4 новых жителя** (без пересечений со всеми 23 существующими именами `Residents.java`, `F-R01`, `F-R02.1`, `F-R02.2`):
  - **Марта** (`archive/scribe`, **`lastcitadel:npc/keeper/scribe`**) — переписчица и хранительница описи;
  - **Ида** (`archive/assessor`, **`lastcitadel:npc/merchant/factor`**) — приёмщица и сортировщица вещей (без экономики и наград);
  - **Фома** (`archive/visitor`, **`lastcitadel:npc/traveler/pilgrim`**) — странник-читатель после забега;
  - **Лев** (`archive/courier`, **`lastcitadel:npc/herald/courier`**) — посыльный со сводками.
- **Мосты к трём утверждённым районам:** **Тим** (`F-R02.1`, сухой воск и бумага на рыночной лестнице), **Грета** (`F-R02.2`, старая пряжка с западного моста), **Даль** (`F-R01`, пара строк куплета без пафоса у реликвария).
- **Реальные зоны `B-R01` (8 зон):** сверены по `art/tidewatch/manifest.json` (`RELICS/relics` `[114, 13, 56]` / мир `[42, 87, -87]`, `NPC/keeper` `[114, 13, 53]` / мир `[42, 87, -90]`), `16_moon_steps.draw` и `17_archive.draw` (`archive_worktop`, `archive_orrery`, `archive_vitrines_n`, `archive_vitrines_s`, `archive_reliquary_east`, `moon_terrace_stair`, `archive_west_bridge`, `seaward_walk`).
- **Атмосфера, антиспам и асинхронность:** живые короткие реплики о чернилах, закладках, бирках и забегах без лекций по лору; `schedule.mode = "independent_per_npc_jittered"`, `defaultNoReactionChance: 0.45` (`0.88` в диалоге/чтении), `player_ignore`, по 5 тёплых и 5 нейтральных реакций, 4 редких ситуативных ворчливых (`weight: 0.22`, `cooldownSec: 150–180`, `hostile: false`), `protectRelicKeeper: true`, `protectEconomy: true`.

### Конкретные запросы к `D` и `B`
- **К `D` (`D-R02`/`D-R03 APPROVED`, `cc58b7e`):** **новых моделей не требуется** — все 5 ролей и 3 гостя привязаны к готовым `figureId` в `catalog.json`. Опционально (не блокер, на будущее): жесты письма пером/перелистывания свитков вне текущих 13 клипов `household.json`.
- **К `B` (`B-R03`):**
  1. Поддержать `independent_per_npc_jittered`, `branchRoutes` и привязки `bindings` из `archive-reliquary-catalog.json`, не перекрывая `RELICS/relics`, `NPC/keeper` и `Court.TROPHY` (`45 90 -85`).
  2. По правилу `d-to-b.md` для посадки на скамьи/табуреты (`archive_reliquary_east`, `archive_worktop`) скрывать `back/ledger` (**Марта**) и `back/postbag` (**Фома**, **Лев**) либо пропускать посадку.
  3. Не изменять функционал Хранителя, экономику и `J`-реплики **Роана** в `Residents.java`.

### Проверки
- Совместная валидация **4 каталогов** (`copper-star`, `harbour-market`, `garrison-quarter`, `archive-reliquary`) со сверкой по **`D-R02` (28 внешностей)** и **`D-R03` (13 клипов `household.json`)** на `cc58b7e`: **`F-R02.3`** — `5` карточек (`1` переиспользованный **Роан** + `4` новых: **Марта**, **Ида**, **Фома**, **Лев**), `8` зон, `28` записей (`npc_dialogue=9`, `ambient_monologue=2`, `chore_reaction=2`, `player_greeting=5`, `player_neutral=5`, `player_ignore=1`, `player_unfriendly=4`), `84` варианта, макс. длина **45 символов**. Совместно по 4 каталогам: **`25` NPC, `31` зона, `116` записей, `339` вариантов, `maxLen=47` (лимит `≤ 64`), `PASS (0 errors)`** (уникальность ID/имён/зон, совпадение всех `figureId`/`hideInNeutral`/`approvedMotionClips` с `D`, корректность весов `branchRoutes`, диапазонов таймеров, строгий UTF-8 без BOM).
- Игровая логика, функционал Хранителя, экономика, карта, модели, AI и **остальные районы** не затрагивались.
- **Context Mode:** локальный `context-mode` установлен для Codex, но в текущей сессии Antigravity MCP `ctx_*` не подключены; все ветки читались локально без передачи кода/логов во внешние сервисы.

**Решение владельца:** `APPROVED` (фиксация `d717520`). Все персонажи, маршруты и диалоги архива сохранены без изменений.

---

## F-R02 (подзадача 2) · Военный квартал цитадели

**Статус:** `APPROVED` (фиксация [`dcac913`](https://github.com/StorageStreamCut/roguelite-minecraft/commit/dcac913)) · **01.01.2027** · **Ветка:** `feature/npc-narrative` (от `50472f9`; сверено с `origin/main` `439a594` ТЗ **R1.4**, `origin/feature/gameplay-content` `944dfd0` / карта `B-R01` `4941b54`, `origin/feature/npc-art` `df2bab3` **`D-R02`** `WAITING_FOR_APPROVAL`). Все 5 новых и 3 переиспользованных персонажа, маршруты и диалоги сохранены без изменений.

### Артефакты
- Обновлённый индекс: [docs/npc-narrative/README.md](../npc-narrative/README.md)
- Сценарий военного квартала (постоянная ночь, асинхронные таймеры): [docs/npc-narrative/garrison-quarter-scene.md](../npc-narrative/garrison-quarter-scene.md)
- Структурированное дополнение к каталогам `F-R01`/`F-R02.1`: [docs/npc-narrative/garrison-quarter-catalog.json](../npc-narrative/garrison-quarter-catalog.json)

### Что сделано (только военный квартал; `F-R01` и `F-R02.1` не изменялись!)
- **5 новых персонажей** (без пересечений со всеми 18 существующими именами `Residents.java`, `F-R01` и `F-R02.1`):
  - **Корд** (`garrison/captain`) — командир караула;
  - **Лука** (`garrison/sentry`, **`D-R01 lastcitadel:npc/guard`**) — стражник-дневальный казарм;
  - **Ян** (`garrison/recruit`) — новобранец на дворе и рубеже лучников;
  - **Грета** (`garrison/armourer`, кандидат `D-R02 lastcitadel:npc/smith/apprentice`) — оружейник;
  - **Арн** (`garrison/instructor`) — инструктор тренировочного двора.
- **3 переиспользованных жителя `Residents.java` (без двойников!):** **Бран** (`NPC/smith`, `D-R02 lastcitadel:npc/smith`), **Мира** (`NPC/guard_w`, `D-R01 guard`), **Торн** (`NPC/guard_e`, `D-R01 guard`).
- **Мосты к одобренным районам:** **Орик** (`F-R01`) и **Кая** (`F-R02.1`) пересекают променад с короткими сводками.
- **Асинхронность (анти-синхронный 5-мин цикл):** `schedule.mode = "independent_per_npc_jittered"` — у каждого NPC собственные `initialOffsetSecRange`, `dwellSecRange`, `jitterSecRange` и вероятностные `branchRoutes`, а у диалогов нерегулярные `cooldownSec` (`130–285 с`). Не зависит от замороженного времени Minecraft (`R-LOBBY-NIGHT`).
- **Безопасность тренировочных манекенов:** `training_circle` и позы `Арна`/`Яна` не перекрывают `TRAINING/training` и `Court.TARGETS` (`world x=-41, y=84, z=-32..-28`).
- **Сценарии и баланс тона:** смена караула, осмотр аркады и стоек, стойка/рубеж лучников, ремонт заклёпок, перерыв на скамьях, редкий рабочий спор (**Бран** ↔ **Арн**, `weight: 0.45`, `cooldownSec: 285`), 8 тёплых + 8 нейтральных + `player_ignore` (`0.40` / `0.85` в диалоге) + 4 редких ситуативных ворчливых (`weight: 0.25`, без атаки).

### Сверка с `D-R02` (`df2bab3`, `WAITING_FOR_APPROVAL`) и `B-R03`
- **D-R02:** `catalog.json` в `origin/feature/npc-art` уже связал все 6 NPC `F-R01` (`bindings`) и предложил привязки для всех 6 NPC `F-R02.1` (`proposedBindings`, без правок в наших одобренных каталогах):
  - `stevedore → dockworker/stevedore`, `skipper → dockworker/skipper`, `monger → merchant/monger`, `buyer → merchant/buyer`, `tea_host → cook/tea_host`, `patrol → guard`.
  - Для **военного квартала**: готовы **`D-R01 guard`** (`Лука`, `Мира`, `Торн`), на согласовании в `D-R02` — **`smith`** (`Бран`) и кандидат **`smith/apprentice`** (`Грета`); потребуются **3** новых силуэта на `humanoid_v1` (`garrison_captain`, `garrison_recruit`, `garrison_instructor`).
- **B (`B-R03`):** поддержать `independent_per_npc_jittered` и `branchRoutes`, скрывать `watch_spear` (`hideInNeutral`) под дверями/навесами, по желанию разнести фазу `Court.feet` у `guard_w` и `guard_e` (`+7–15 с`). Код `Residents.java` и манекенов F не трогает.

### Проверки
- Совместная проверка всех **3** каталогов (`copper-star`, `harbour-market`, `garrison-quarter`): **`F-R02.2`** — `8` карточек (`5` новых + `3` переиспользованных жителя `Residents.java`: **Бран**, **Мира**, **Торн**), `9` зон, `35` записей (`npc_dialogue=10`, `ambient_monologue=2`, `chore_reaction=2`, `player_greeting=8`, `player_neutral=8`, `player_ignore=1`, `player_unfriendly=4`), `102` варианта реплик, самая длинная — **47 символов** (лимит `≤ 64`). Совместно по 3 каталогам: `20` NPC, `23` зоны, `88` записей, `255` вариантов, `maxLen=47`, **`PASS (0 errors)`** (уникальность всех `npcId`/`name`/`zoneId`/`dialogueId`, отсутствие пересечений с `Роан`/`Лея`/`Глашатай`, корректность ссылок и весов `branchRoutes`, `dwellSecRange`/`initialOffsetSecRange`/`jitterSecRange`, строгий UTF-8 без BOM).
- Игровая логика, карта, модели, манекены, сборка модов и **остальные районы** не затрагивались.
- **Context Mode:** локальный `context-mode` установлен для Codex, но в текущей сессии Antigravity MCP `ctx_*` не подключены; все ветки читались локально без отправки кода/логов во внешние сервисы.

**Решение владельца:** `APPROVED` (фиксация `dcac913`). Все персонажи, асинхронный график и диалоги военного квартала сохранены без изменений.

---

## F-R02 (подзадача 1) · Портовый район и рынок

**Статус:** `APPROVED` (фиксация [`50472f9`](https://github.com/StorageStreamCut/roguelite-minecraft/commit/50472f9)) · **01.01.2027** · **Ветка:** `feature/npc-narrative` (от `76d1418`; сверено с `origin/main` `439a594` ТЗ **R1.4**, `origin/feature/gameplay-content` `a3c5c3e` B-R01 и `origin/feature/npc-art` `ddafe60` D-R01). Все 6 персонажей (**Клим**, **Валд**, **Нора**, **Тим**, **Сава**, **Кая**), связи и диалоги сохранены без изменений.

### Артефакты
- Обновлённый индекс: [docs/npc-narrative/README.md](../npc-narrative/README.md)
- Сценарий естественной жизни при постоянной ночи: [docs/npc-narrative/harbour-market-scene.md](../npc-narrative/harbour-market-scene.md)
- Дополнение к структурированному каталогу `F-R01`: [docs/npc-narrative/harbour-market-catalog.json](../npc-narrative/harbour-market-catalog.json)

### Что сделано (только портовый район и рынок; `F-R01` сохранён без изменений!)
- **6 новых персонажей** (без конфликтов имён с `Мира`, `Торн`, `Бран`, `Роан`, `Лея`, `Хольт`, `Яра`, `Феб`, `Даль`, `Орик`, `Стефа`):
  - **Клим** (`stevedore`) — грузчик у крана и сходней;
  - **Валд** (`skipper`) — шкипер «Серебряной стрелы»;
  - **Нора** (`monger`) — торговка рыбой и солью под перламутровыми огнями;
  - **Тим** (`buyer`) — купеческий приказчик;
  - **Сава** (`tea_host`) — хозяин чайного павильона;
  - **Кая** (`patrol`, **`D-R01 lastcitadel:npc/guard`**) — ночная патрульная причала.
- **Связь с таверной `F-R01`:** **Стефа** (`weaver`), **Феб** (`guest`) и **Орик** (`watchman`) участвуют в переходных диалогах по реальным местам `B-R01` (`harbour_mole`, `east_market`, `cutter_berth`, `weavers_quay`, `pier_stair`, `pier_hoist`, `tea_pavilion`).
- **Постоянная ночь (`R-LOBBY-NIGHT`, ТЗ R1.4):** цикл из 4 фаз (`unloading → market_bustle → tea_and_checks → mole_handoff`, ~5 мин) работает по **внутреннему таймеру NPC**, независимо от замороженного времени Minecraft; атмосфера опирается на перламутровые огни рынка, опаловые фонари причала, чайный пар и окна «Медной звезды».
- **Баланс реакций:** у всех 6 персонажей есть тёплые (`player_greeting`) и нейтральные (`player_neutral`) фразы, общее право промолчать (`defaultNoReactionChance: 0.35`, `0.85` во время диалога NPC) и редкие ситуативные ворчливые реплики (`player_unfriendly`: вес `0.25`, `cooldownSec: 120`, без агрессии).

### Согласование с D и B
- **D:** `Кая` переиспользует `D-R01 guard` (скрывать `watch_spear` под навесами/сходнями); при одобрении потребуются **5** новых силуэтов под `lastcitadel:npc/humanoid_v1` (`harbour_stevedore`, `harbour_skipper`, `harbour_monger`, `harbour_buyer`, `harbour_tea_host`).
- **B (`B-R03`):** использовать реальные зоны `B-R01` без изменения карты, внутренний таймер цикла вместо времени суток Minecraft и антиспам-правила `F-R01`.

### Проверки
- Совместная валидация **`copper-star-catalog.json` + `harbour-market-catalog.json`** (уникальность всех `npcId`, `dialogueId`, `zoneId` без пересечений, валидность ссылок включая `externalCharactersReferenced`, ≥ 2 варианта на каждую реплику, длина ≤ 64 символов, строгий UTF-8).
- Игровая логика, карта, модели, сборка модов и **остальные районы** не затрагивались.
- **Context Mode:** локальный `context-mode` установлен в системе для Codex, но в текущей сессии Antigravity MCP `ctx_*` не подключены; все ветки читались локально без передачи кода/логов во внешние сервисы.

**Решение владельца:** `APPROVED` (фиксация `50472f9`). Все 6 персонажей и разговоры сохранены без изменений.

---

## F-R01 · Эталонная сцена живой таверны «Медная звезда»

**Статус:** `APPROVED` (демонстрация [`76d1418`](https://github.com/StorageStreamCut/roguelite-minecraft/commit/76d1418)) · **01.01.2027** · **Ветка:** `feature/npc-narrative` (от `origin/main` / `de1750b`; предыдущий коммит — `c82393f`). Все 6 персонажей (**Хольт**, **Яра**, **Феб**, **Даль**, **Орик**, **Стефа**), их характеры и разговоры сохранены без изменений.

### Внесённые правки (все существующие диалоги NPC и характеры сохранены)
1. **Закреплено владельцем:** **Хольт** → `NPC/innkeeper` (`D-R01 lastcitadel:npc/innkeeper`), **Яра** → `NPC/cook` (сохранено существующее имя из `Residents.java`).
2. **Расширены доброжелательные и нейтральные реакции на игрока:** у всех 6 персонажей есть тёплые приветствия (`player_greeting`: 7 записей) и спокойные нейтральные фразы (`player_neutral`: 6 записей).
3. **Добавлено право NPC промолчать (`player_ignore`):** `defaultNoReactionChance: 0.35`, `noReactionDuringDialogueChance: 0.85` — NPC не обязаны окликать каждого прохожего.
4. **Ворчливые/холодные реплики (`player_unfriendly`: 4 записи) сделаны редкими и строго ситуативными:** вес `0.25`, `cooldownSec: 120`, точные триггеры (`visitCount >= 3`, за спиной у огня, блокировка прохода `>= 4 с`, касание тюка `< 1.5` блока), без агрессии в безопасном лобби.

### Проверка обновлённого каталога
- `docs/npc-narrative/copper-star-catalog.json`: **6** персонажей, **7** зон, **28** записей (`npc_dialogue=7`, `ambient_monologue=2`, `chore_reaction=1`, `player_greeting=7`, `player_neutral=6`, `player_ignore=1`, `player_unfriendly=4`), **79** вариантов реплик, самая длинная — **47 символов** (лимит `≤ 64`), `PASS (0 errors)`.

### Артефакты
- Обзор, правила надголовных реплик и таблица согласования ID с B и D: [docs/npc-narrative/README.md](../npc-narrative/README.md)
- Читаемый сценарий (~4 минуты естественной жизни, связи, распорядок, примеры реакций): [docs/npc-narrative/copper-star-scene.md](../npc-narrative/copper-star-scene.md)
- Структурированный черновой каталог (`schema: 1`): [docs/npc-narrative/copper-star-catalog.json](../npc-narrative/copper-star-catalog.json)

### Прочитанные источники
- [AGENTS.md](../../AGENTS.md), [TZ_03_Remaster_After_Playtest.md](../spec/TZ_03_Remaster_After_Playtest.md) (`R1.3`, `R-NPC`), [TZ_02_Gameplay_Content_HUD.md](../spec/TZ_02_Gameplay_Content_HUD.md) (`B-06`).
- `origin/feature/npc-art` (`ddafe60`): `docs/handoff/agent-d.md`, `art/npc/README.md`, `assets/lastcitadel/figures/npc/manifest.json` (эталонные `D-R01` `APPROVED`: `guard`, `innkeeper`, `weaver`).
- `origin/feature/gameplay-content`: `docs/handoff/agent-b.md`, `docs/handoff/copper-star/README.md`, `art/copper_star/README.md`, `art/copper_star/manifest.json`, `art/tidewatch/manifest.json`, `src/main/java/dev/lastcitadel/client/combat/Residents.java`.

### Что сделано (только `F-R01`)
- **6 персонажей с индивидуальными характерами, профессиями, связями и распорядком по реальным зонам «Медной звезды»:**
  1. **Хольт** — трактирщик (`NPC/innkeeper`, `D-R01 lastcitadel:npc/innkeeper`).
  2. **Яра** — кухарка (`NPC/cook`, новый образ нужен у D).
  3. **Феб** — портовый плотник / постоянный гость (`NPC/guest`, новый образ нужен у D).
  4. **Даль** — менестрель с галереи и стола «Четыре клятвы» (`NPC/minstrel`, новый образ нужен у D).
  5. **Орик** — дозорный на пересменке (`NPC/watchman`, `D-R01 lastcitadel:npc/guard`, под низкой аркой скрывать копьё по правилу D).
  6. **Стефа** — ткачиха с пристани, вечерняя гостья (`D-R01 lastcitadel:npc/weaver`, без блокировки `B-R01` — доп. точка маршрута при согласовании с B).
- Написан 4-минутный нелинейный/повторяемый цикл бытовой жизни (не принудительная кат-сцена): диалоги между NPC, деловые стычки (сырые дрова, сквозняк, сукно и запах трески, расстроенная лютня, краюха хлеба дозорному), тёплые и **недружелюбные/холодные реакции на игрока без атаки в безопасном лобби**, прерывание и возврат к делам.
- Речь живая и бытовая, без пересказа лора.
- В каталоге у каждой записи указаны `speaker`, `addressee`, `trigger`, `zone`, `category`, `priority`, `cooldownSec`, `repeatLimit` и минимум 2 коротких варианта реплики.

### Вопросы для согласования с B и D
1. **B (`Residents.java`):** **утверждено владельцем** — закрепить имя **Хольт** за `innkeeper` (`D-R01 lastcitadel:npc/innkeeper`), имя **Яра** перенести на `NPC/cook`.
2. **B (`B-R03`):** подтвердить добавление маршрутной точки для `weaver` (**Стефа**) и использование правил антиспама (`maxConcurrentBubblesInRadius: 2`, `npcGlobalCooldownSec: 8`, `requireLineOfSight: true`).
3. **D (будущие этапы после одобрения `F-R01`):** 3 новых силуэта под `lastcitadel:npc/humanoid_v1` — `cook` (фартук, половник), `guest` (плотник, пояс с клиньями), `minstrel` (плащ, лютня).

### Проверки и ограничения
- Повторная проверка `docs/npc-narrative/copper-star-catalog.json` подтвердила **6** персонажей, **7** зон, **28** записей и **79** вариантов реплик (`≤ 47` символов), синтаксис/ссылки/уникальность ID — **`PASS (0 errors)`**.
- Игровая логика, карты, модели, анимации, сборка модов и **остальные районы цитадели** не изменялись и не расписывались.
- **Context Mode:** локальный `context-mode` установлен для Codex (`D:\Roblox\DeveloperTools\ContextMode\bin\context-mode.ps1`), но в текущей сессии Antigravity инструменты `ctx_*` не подключены как MCP; все исходники читались локально без передачи во внешние сервисы анализа.

### Что оценить владельцу (`WAITING_FOR_APPROVAL`)
1. Подходит ли состав (6 персонажей) и распределение имён (**Хольт** — трактирщик под `D-R01`, **Яра** — кухарка)?
2. Хорош ли тон диалогов (живая бытовая средневековая речь, доля ворчания и недружелюбия, отсутствие лекций по лору)?
3. Утверждаете ли `F-R01` как эталон для будущей реализации `B-R03` и следующих районов?

**Остановка:** `WAITING_FOR_APPROVAL`. Остальные районы до одобрения не начинать.
