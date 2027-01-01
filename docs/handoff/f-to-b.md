# Единый итоговый handoff F → B (для реализации `B-R03`)

**Статус:** **`APPROVED`** — все **6** каталогов (`F-R01`…`F-R02.5`) и этот итоговый handoff полностью одобрены владельцем `01.01.2027` (финальная версия `5821b22`). Сценарная работа агента F завершена.
**Ветка F:** `feature/npc-narrative` · **Дата:** `01.01.2027`.
**Проверенные опорные SHA:** `origin/main` `439a594` (ТЗ R1.4, `docs/contracts.md`), `origin/feature/gameplay-content` `f13b4af` (карта `B-R01` `4941b54`, `Residents.java`, `Court.java`), `origin/feature/npc-art` `e16d6b1` (обновлён до `a976ad1`: `D-R01` `cf38e06` `APPROVED`, `D-R02`/`D-R03` `cc58b7e` `APPROVED`, `D-R04` `a976ad1` `IN_PROGRESS`, каталог и `household.json` без изменений).

Этот документ собирает **все 6 сценарных каталогов Последней цитадели** в одну точку входа для `B-R03` (живые NPC, расписания, маршруты, надголовные облачка). Код, карты, модели, UI и экономика здесь не изменяются.

---

## 1. Все 6 каталогов и их SHA

| Этап | Район | Файлы | SHA | Статус | NPC / Зон / Записей |
|---|---|---|---|---|---:|
| `F-R01` | Таверна «Медная звезда» | [scene](../npc-narrative/copper-star-scene.md) · [catalog](../npc-narrative/copper-star-catalog.json) | `76d1418` | `APPROVED` | `6` / `7` / `28` |
| `F-R02.1` | Портовый район и рынок | [scene](../npc-narrative/harbour-market-scene.md) · [catalog](../npc-narrative/harbour-market-catalog.json) | `50472f9` | `APPROVED` | `6` / `7` / `25` |
| `F-R02.2` | Военный квартал | [scene](../npc-narrative/garrison-quarter-scene.md) · [catalog](../npc-narrative/garrison-quarter-catalog.json) | `dcac913` | `APPROVED` | `8` / `9` / `35` |
| `F-R02.3` | Архив и Хранитель реликвий | [scene](../npc-narrative/archive-reliquary-scene.md) · [catalog](../npc-narrative/archive-reliquary-catalog.json) | `d717520` | `APPROVED` | `5` / `8` / `28` |
| `F-R02.4` | Зал порталов и площадь | [scene](../npc-narrative/portal-hall-scene.md) · [catalog](../npc-narrative/portal-hall-catalog.json) | `451226c` | `APPROVED` | `4` / `7` / `26` |
| `F-R02.5` | Квартал портной и ремесленников | [scene](../npc-narrative/tailor-quarter-scene.md) · [catalog](../npc-narrative/tailor-quarter-catalog.json) | `5821b22` | `APPROVED` | `3` / `6` / `22` |

**Итого:** **32 NPC** (`26` новых + `6` переиспользованных жителей `Residents.java` — **все 11/11 маркеров `NPC/*` из `B-R01` закрыты без двойников!**), **44 зоны**, **164 записи**.

---

## 2. Полная таблица привязок NPC (`F` → `B` → `D`)

Привязывать модель **только по `npcId`**, не по отображаемому имени. Для `F-R01` и `F-R02.1` устаревшие `_tbd`-ссылки в старых JSON перекрываются фактическими записями `catalog.bindings` и `catalog.proposedBindings` в `D` (`e16d6b1`).

| Этап | `npcId` | Имя | Маркер B (`tidewatch`) | Актуальный `figureId` D | Статус модели D | Особые правила (`d-to-b.md`) |
|---|---|---|---|---|---|---|
| `F-R01` | `copper_star/innkeeper` | **Хольт** | `NPC/innkeeper` | `innkeeper` | `D-R01_APPROVED` | `grip_l → tankard`. Заменить подпись «Яра» в `Residents.java` на **Хольт**! |
| `F-R01` | `copper_star/cook` | **Яра** | `NPC/cook` | `cook` | `D-R02_APPROVED` | `grip_r → ladle` (`hideInNeutral: [ladle]`) |
| `F-R01` | `copper_star/guest` | **Феб** | `NPC/guest` | `dockworker/carpenter` | `D-R02_APPROVED` | `grip_l → stein`, при посадке сдвигать `belt/wedges` |
| `F-R01` | `copper_star/minstrel` | **Даль** | `NPC/minstrel` | `citizen/minstrel` | `D-R02_APPROVED` | При посадке скрывать `back/lute` либо пропускать посадку |
| `F-R01` | `copper_star/watchman` | **Орик** | `NPC/watchman` | `guard` | `D-R01_APPROVED` | Под низкой аркой скрывать `watch_spear` |
| `F-R01` | `copper_star/weaver` | **Стефа** | *маршрут* | `weaver` | `D-R01_APPROVED` | `back/bolt`; ходит пристань ↔ таверна ↔ портная |
| `F-R02.1` | `harbour/stevedore` | **Клим** | *маршрут* | `dockworker/stevedore` | `D-R02_APPROVED` | `D-R02 proposedBindings`; `hideInNeutral: [hook]` |
| `F-R02.1` | `harbour/skipper` | **Валд** | *маршрут* | `dockworker/skipper` | `D-R02_APPROVED` | `D-R02 proposedBindings`; `hideInNeutral: [lantern]` |
| `F-R02.1` | `harbour/monger` | **Нора** | *маршрут* | `merchant/monger` | `D-R02_APPROVED` | `D-R02 proposedBindings`; `hideInNeutral: [scales]` |
| `F-R02.1` | `harbour/buyer` | **Тим** | *маршрут* | `merchant/buyer` | `D-R02_APPROVED` | `D-R02 proposedBindings`; `hideInNeutral: [slate]`, `back/postbag` |
| `F-R02.1` | `harbour/tea_host` | **Сава** | *маршрут* | `cook/tea_host` | `D-R02_APPROVED` | `D-R02 proposedBindings`; `hideInNeutral: [teapot]` |
| `F-R02.1` | `harbour/patrol` | **Кая** | *маршрут* | `guard` | `D-R01_APPROVED` | Под навесами/сходнями скрывать `watch_spear` |
| `F-R02.2` | `garrison/captain` | **Корд** | *маршрут* | `garrison_captain_tbd` | **`NEEDS_MODEL_FROM_D`** | Временный fallback: `lastcitadel:npc/guard` |
| `F-R02.2` | `garrison/sentry` | **Лука** | *маршрут* | `guard` | `D-R01_APPROVED` | Под дверями/навесами скрывать `watch_spear` |
| `F-R02.2` | `garrison/recruit` | **Ян** | *маршрут* | `garrison_recruit_tbd` | **`NEEDS_MODEL_FROM_D`** | Запрос нового лёгкого силуэта (поддоспешник/учебный клинок) |
| `F-R02.2` | `garrison/armourer` | **Грета** | *маршрут* | `smith/apprentice` | `D-R02_APPROVED` (кандидат F) | `hideInNeutral: [mallet]`; по желанию D — отдельный фартук позже |
| `F-R02.2` | `garrison/instructor` | **Арн** | *маршрут* | `garrison_instructor_tbd` | **`NEEDS_MODEL_FROM_D`** | Запрос нового силуэта (стёганка ветерана/трость) |
| `F-R02.2` | `garrison/smith` | **Бран** | `NPC/smith` | `smith` | `D-R02_APPROVED` | Переиспользован `Residents.java#smith`; `hideInNeutral: [hammer]` |
| `F-R02.2` | `garrison/guard_w` | **Мира** | `NPC/guard_w` | `guard` | `D-R01_APPROVED` | Остаётся на `Court.feet`; желателен сдвиг фазы с Торном |
| `F-R02.2` | `garrison/guard_e` | **Торн** | `NPC/guard_e` | `guard` | `D-R01_APPROVED` | Остаётся на `Court.feet`; сдвиг фазы `+7…15 с` |
| `F-R02.3` | `archive/keeper` | **Роан** | `NPC/keeper` | `keeper` | `D-R02_APPROVED` | Переиспользован `Residents.java#keeper`; `hideInNeutral: [lantern, volume]` |
| `F-R02.3` | `archive/scribe` | **Марта** | *маршрут* | `keeper/scribe` | `D-R02_APPROVED` | При посадке скрывать `back/ledger` или пропускать |
| `F-R02.3` | `archive/assessor` | **Ида** | *маршрут* | `merchant/factor` | `D-R02_APPROVED` | `hideInNeutral: [volume]` |
| `F-R02.3` | `archive/visitor` | **Фома** | *маршрут* | `traveler/pilgrim` | `D-R02_APPROVED` | При посадке скрывать `back/postbag` или пропускать |
| `F-R02.3` | `archive/courier` | **Лев** | *маршрут* | `herald/courier` | `D-R02_APPROVED` | При посадке скрывать `back/postbag` или пропускать |
| `F-R02.4` | `portal/herald` | **Глашатай** | `NPC/herald` | `herald` | `D-R02_APPROVED` | Переиспользован `Residents.java#herald`; `hideInNeutral: [decree, horn]` |
| `F-R02.4` | `portal/scout` | **Инга** | *маршрут* | `traveler` | `D-R02_APPROVED` | При посадке скрывать `back/pack` или пропускать |
| `F-R02.4` | `portal/warden` | **Дав** | *маршрут* | `guard` | `D-R01_APPROVED` | Под аркой `eclipse_threshold` скрывать `watch_spear` |
| `F-R02.4` | `portal/townswoman` | **Зоя** | *маршрут* | `citizen/sunday` | `D-R02_APPROVED` | Руки и спина свободны — может сидеть свободно |
| `F-R02.5` | `tailor/master` | **Лея** | `NPC/tailor` | `tailor` | `D-R02_APPROVED` | Переиспользована `Residents.java#tailor`; `back/shears_case` при посадке скрывать |
| `F-R02.5` | `tailor/cutter` | **Поля** | *маршрут* | `tailor/cutter` | `D-R02_APPROVED` | `hideInNeutral: [shears]`; спина свободна |
| `F-R02.5` | `tailor/supplier` | **Осип** | *маршрут* | `merchant` | `D-R02_APPROVED` | `hideInNeutral: [scales]`; `back/ledger` при посадке скрывать |

*(Префикс всех `npcId` и `figureId`: `lastcitadel:npc/`.)*

---

## 3. Маршруты и охранные зоны (`B-R01`, не блокировать!)

Все 44 зоны опираются на чертежи `art/tidewatch/drawings/01`–`25`, `art/copper_star/manifest.json` и `art/tidewatch/manifest.json` (`world = template + (-72, 74, -143)`).

**Неприкосновенные игровые точки и коридоры:**
- **`SPAWN`** `(0, 83, -24)` и **`EXIT/home`** `(0, 83, -17)` — держать свободными.
- **`PORTAL/kingdom`** `(0, 90, -104)` — свободный радиус `≥ 3` блоков и вся центральная ось нефа `x=-3..3, z=-98..-107`.
- **`CHALLENGES/challenges`** `(22, 83, -28)` — подход с площади открыт.
- **`TRAINING/training`** `(-37, 83, -30)` и **`Court.TARGETS`** `(x=-41, y=84, z=-32..-28)` — **Арн** и **Ян** не входят в зону ударов манекенов.
- **`RELICS/relics`** `(42, 87, -87)`, **`NPC/keeper`** `(42, 87, -90)` и **`Court.TROPHY`** `(45, 90, -85)` — свободные оба обхода рабочего стола.
- **`TAILOR/tailor`** `(41, 83, -45)` и **`NPC/tailor`** `(43, 83, -45)` — свободная западная арка и прилавок.
- **Проём `eclipse_threshold`** (`x=-4..4, z=-76..-75`), **большая лестница** (`x=-6..6, z=-64..-68`) и **дверь таверны/кузницы** — проходные.

**Межрайонные мосты (связывают город в единую живую сеть):**
- **Стефа** (`F-R01`): `harbour` (`F-R02.1`) ↔ `copper_star` (`F-R01`) ↔ `tailor_quarter` (`F-R02.5`).
- **Феб** (`F-R01`): `copper_star` ↔ `cutter_berth` (`F-R02.1`).
- **Орик** (`F-R01`): `copper_star` ↔ `harbour_mole` (`F-R02.1`) ↔ `garrison_promenade` (`F-R02.2`).
- **Кая** (`F-R02.1`): `harbour` ↔ `garrison_promenade` (`F-R02.2`).
- **Тим** (`F-R02.1`): `east_market` ↔ `moon_terrace_stair` (`F-R02.3`) ↔ `silk_stall_court` (`F-R02.5`).
- **Грета** (`F-R02.2`): `armory_hall` ↔ `archive_west_bridge` (`F-R02.3`).
- **Корд** (`F-R02.2`): `barracks` ↔ `ascent_stair` (`F-R02.4`).
- **Мира** (`F-R02.2`): `gate_arcade_watch` ↔ `compass_plaza` (`F-R02.4`).
- **Даль** (`F-R01`): `copper_star` ↔ `archive_reliquary_east` (`F-R02.3`).
- **Фома** (`F-R02.3`): `archive` ↔ `choir_aisles` (`F-R02.4`).
- **Лев** (`F-R02.3`): `archive` ↔ `compass_plaza` (`F-R02.4`).
- **Зоя**, **Инга** (`F-R02.4`): `portal_hall` ↔ `tailor_fitting_corner` (`F-R02.5`).

---

## 4. Единые правила расписаний и антиспама (для `B-R03`)

- **Постоянная ночь (`R-LOBBY-NIGHT`, ТЗ R1.4):** все расписания работают по **внутреннему таймеру NPC**, **не** по замороженному `dayTime` Minecraft.
- **Асинхронность (`independent_per_npc_jittered`):** у каждого NPC собственные `initialOffsetSecRange`, некратные `dwellSecRange`, `jitterSecRange` и вероятностные `branchRoutes` (общий синхронный 5-минутный круг запрещён). Для `F-R01` и `F-R02.1`, описанных с примерной длительностью цикла (`~240 с` / `~300 с`), при реализации в `B-R03` добавить индивидуальные стартовые смещения и джиттер в тех же рамках (`±8…15 с`).
- **Надголовные реплики:**
  - `maxCharsPerLine: 64` (фактический максимум во всех 6 каталогах — **`49`** символов, 1 короткая строка);
  - `displayDurationSec: [2.8, 4.0]`, `dialogueTurnGapSec: [1.4, 2.6]`;
  - `listenRadiusBlocks: 7.5–8.0`, `playerGreetRadiusBlocks: 4.2–4.5`, **`requireLineOfSight: true`**;
  - **`maxConcurrentBubblesInRadius: 2`** в радиусе **`10` блоков**, `npcGlobalCooldownSec: 8`;
  - запрет повторять одну фразу дважды подряд (`noImmediateRepeatVariant: true`), индивидуальные `cooldownSec` у каждой записи;
  - **`player_ignore`:** `defaultNoReactionChance: 0.35–0.45`, во время активного диалога или работы — **`0.85–0.88`**;
  - **`player_unfriendly`:** редкие (`weight: 0.22–0.25`, `cooldownSec: 120–185`), строго по месту/таймеру триггера, **`hostileInSafeLobby: false`**;
  - никаких принудительных кат-сцен, подмены UI, квестов, наград или всеведения.

---

## 5. Требования к анимациям D

- **Готово и `APPROVED` (`D-R03`, `cc58b7e`, `household.json`, 13 клипов при 40 Гц):** `idle`, `walk`, `stop`, `turn`, `greet`, `talk`, `listen`, `sit_down`, `seated`, `stand_up`, `mug_hold`, `mug_toast`, `mug_sip`. Этого **достаточно** для старта `B-R03` и полной живой таверны!
- **В работе (`D-R04`, `e16d6b1`, `IN_PROGRESS`):** `harbour.json` (9 клипов порта: `cargo_lift`, `cargo_carry`, `cargo_lower`, `moor_tend`, `patrol_about`, `weigh_salt`, `tender_coin`, `pour_tea`, `take_tea`). **Подключать только после `APPROVED` от владельца.**
- **Опционально на будущее (не блокеры):** отдельные бытовые циклы ковки/закалки, письма пером/перелистывания свитков, раскроя/шитья и учебной стойки со спаррингом.

---

## 6. Нерешённые вопросы (согласовать до/во время `B-R03`)

1. **`Residents.java` (`innkeeper`):** заменить старую подпись `«Яра · хозяйка таверны»` на **Хольт** (решение владельца закрепить **Яру** за `NPC/cook`).
2. **3 недостающие модели из `F-R02.2`:** **Корд** (`garrison_captain_tbd`, временно можно использовать `guard`), **Ян** (`garrison_recruit_tbd`), **Арн** (`garrison_instructor_tbd`). Также подтвердить у D, устраивает ли **`smith/apprentice`** для **Греты** на постоянной основе.
3. **`D-R02` → `catalog.bindings`:** перенести `proposedBindings` (6 записей порта) и привязки `F-R02.2`–`F-R02.5` (20 записей) в основной `bindings` D при интеграции, чтобы B читал единый словарь вместо `_tbd` из старых JSON `F-R01`/`F-R02.1`.
4. **Статус `D-R04` (`e16d6b1`):** дождаться съёмки и `APPROVED` владельца для 9 клипов порта перед включением погрузочных/чайных жестов.
5. **Поведение при посадке (`d-to-b.md`):** реализовать автоматическое скрытие грузов `back` (`lute`, `postbag`, `ledger`, `pack`, `shears_case`) или отмену посадки для нагруженных NPC; не ломать походку `guard_e/w` на развороте 180°.
6. **Сдвиг фазы `guard_w` / `guard_e`:** в `Court.feet` **Мира** и **Торн** сейчас ходят зеркально (`tick % 480`); рекомендуется сместить фазу одного на `+7…15 с`.
7. **Существующие `J`-диалоги:** сохранить без изменений реплики взаимодействия в `Residents.java` (кроме имени **Хольта**). Надголовные облачка F — отдельный неблокирующий слой.

---

## 7. Рекомендуемый порядок реализации в `B-R03`

1. **Итерация 1 — Живая таверна «Медная звезда» (`F-R01` + `D-R03`):** все 6 моделей и 13 клипов уже **`APPROVED`**. Здесь обкатываются загрузка `catalog.json` по `npcId`, `household.json`, асинхронные таймеры, правила `sit_down`/`hideInNeutral`, надголовные облачка, антиспам и `player_ignore`, а также правка имени **Хольта**.
2. **Итерация 2 — Порт и рынок (`F-R02.1` + `D-R04` после `APPROVED`):** проверка межрайонных переходов (**Стефа**, **Феб**, **Орик**) и ночного чайного павильона.
3. **Итерация 3 — Архив (`F-R02.3`) и зал порталов (`F-R02.4`):** все модели уже **`APPROVED`**, поэтому можно заселять сразу после таверны, даже до закрытия `D-R04` и 3 моделей гарнизона; строго проверить охрану `PORTAL/kingdom`, `RELICS/relics`, `SPAWN`, `EXIT/home`, `CHALLENGES/challenges`.
4. **Итерация 4 — Квартал портной (`F-R02.5`):** все 3 модели уже **`APPROVED`**, замкнёт связку **Стефа ↔ Лея ↔ Тим ↔ Зоя ↔ Инга** без блокировки `TAILOR/tailor`.
5. **Итерация 5 — Военный квартал (`F-R02.2`):** сначала **Бран**, **Мира**, **Торн**, **Лука**, **Грета** (уже есть модели), затем **Корд**, **Ян**, **Арн** по мере готовности 3 новых силуэтов у D; строго обходить `TRAINING/training` и `Court.TARGETS`.
