# LastCitadel — Подбор совместимых технических модов (этап исследования)

- **Агент:** E (подбор и проверка технических зависимостей сборки)
- **Статус:** `WAITING_FOR_APPROVAL` (фактический прогон минимального набора в отдельном тестовом профиле см. в [test-profile-report.md](test-profile-report.md))
- **Ветка:** `feature/modpack-research` (ответвлена от `main` / `de1750b`)
- **Целевая платформа:** Minecraft Java Edition `1.21.1` / NeoForge `21.1.269` / Java `21`
- **Дата проверки источников:** 01.01.2027 (метаданные получены напрямую через официальный API Modrinth v2, репозитории GitHub авторов и документацию)
- **Ограничения этапа:** JAR-файлы не скачивались и не распространяются, `build.gradle` / `gradle.properties` / `neoforge.mods.toml` не изменялись, рабочие сборки A/B не затрагивались. Все проверки в рантайме выполняются только после одобрения владельца в отдельном тестовом профиле.

---

## 1. Учтённый контекст проекта

Перед подбором проверены:
- [AGENTS.md](../../AGENTS.md), [ТЗ ремастера R1.3](../spec/TZ_03_Remaster_After_Playtest.md) (`R-MAP`, `R-UI`, `R-COMBAT`, `R-KING`, `R-ART`, `R-PACKS`, `R-DEPS`, `R-CAMERA` / `A-R08`, `B-R05A`, `B-R05B`, `B-R06A`, `B-R10`), [docs/contracts.md](../contracts.md), [docs/adr/0001-scope.md](../adr/0001-scope.md), [docs/setup.md](../setup.md).
- Текущие зависимости на `main`: только `neoforge [21.1.269]`, `minecraft [1.21.1]`, `loaderVersion [4,)`, ModDevGradle `2.0.152`, Parchment `2024.11.17`, Gradle `9.2.1`, JUnit `5.11.4` (только тесты). Сторонних игровых/рендер-библиотек нет.
- Смежные ветки (только чтение, без изменений):
  - `origin/feature/core-run` (A): добавляет `lastcitadel.mixins.json` с минимальным миксином `PlayerFoodMixin` (`@Mixin(Player.class)`, `@WrapWithCondition` на `Player.heal(F)` внутри `aiStep`). Это важно учитывать при проверке совместимости `Lithium` и `ModernFix`.
  - `origin/feature/remaster-3d-props` (C): 4 класса персонажей (`C-R04`) и 37 анимаций (`C-R05`) уже реализованы **нативным рендером без внешних библиотек** (`ClassFigure.java`, `FigureMesh.java`, `assets/lastcitadel/neoforge/animations/entity/classes/`), а статический 3D-декор (`C-R01..03`) — блочными моделями и NBT-шаблонами.
  - `origin/feature/gameplay-content` (B): ручная сборка лобби и шаблонов уровней с 3D-props и экспортом структур/манифеста v1.
- **Про Context Mode:** локальный `context-mode` установлен в системе для Codex (`D:\Roblox\DeveloperTools\ContextMode\bin\context-mode.ps1`, MCP `context-mode` включён в `codex mcp list`). В текущей среде Antigravity инструменты `ctx_*` не смонтированы как MCP-сервер, поэтому документация и диффы читались локально напрямую, а код и логи проекта ни в какие внешние сервисы анализа не передавались.
- **Что намеренно НЕ подбиралось:** сторонние классы, боевые системы, RPG-прогрессия, генерация данжей, HUD, мобы и чужой художественный контент — это собственные механики LastCitadel.

---

## 2. Минимальный рекомендованный набор (MVP для тестового профиля)

### 2.1. Базовая пользовательская сборка (минимум)

| Сторона | Мод | Точная версия | Зачем в минимуме |
|---|---|---|---|
| **Клиент** | Sodium | `mc1.21.1-0.6.13-neoforge` | База FPS, рендера больших залов и 3D-декора; **зафиксированная пара к стабильному Iris 1.8.12** |
| **Клиент** | Iris Shaders | `1.8.12+1.21.1-neoforge` | Загрузка шейдер-пака LastCitadel (`R-PACKS` / `B-R05B`) без зависимости от закрытого кода |
| **Клиент** | ImmediatelyFast | `1.6.16+1.21.1-neoforge` | Ускорение рендера кастомного HUD (`R-UI`), текста, иконок и сущностей |
| **Клиент** | Entity Culling | `1.12.3` | Отсечение скрытых за стенами NPC/мобов/3D-блочных сущностей в плотных уровнях (`R-COMBAT` / `B-R10`) |
| **Клиент + Сервер** | FerriteCore | `7.0.3-neoforge` | Существенное снижение потребления RAM (особенно при загрузке большого числа моделей и шаблонов) |
| **Клиент + Сервер** | ModernFix | `5.29.2+mc1.21.1` | Ускорение старта, снижение памяти и набор безопасных фиксов движка |
| **Клиент + Сервер** | Lithium | `mc1.21.1-0.15.4-neoforge` | Оптимизация логики тиков, AI и коллизий при высокой плотности мобов (`B-R10`) |

> **Критично про пару Sodium + Iris (version lock):**
> Iris жёстко привязывается к конкретным внутренним классам Sodium (`version_id` на Modrinth). Обновлять их по отдельности **нельзя** — это приводит к немедленному крашу миксинов при старте.
> - **Рекомендуемая стабильная пара:** `Sodium mc1.21.1-0.6.13-neoforge` (`Pb3OXVqC`) + `Iris 1.8.12+1.21.1-neoforge` (`t3ruzodq`).
> - **Альтернативная новая пара (beta Iris, только для отдельного сравнения):** `Sodium mc1.21.1-0.8.13-neoforge` (`uMOpc5uV`) + `Iris 1.8.14-beta.1+1.21.1-neoforge` (`KduFYu4t`). **НЕ ставить `Sodium 0.8.15` с `Iris 1.8.14-beta.1`!**

### 2.2. Профиль сервера (выделенный сервер, без клиентских модов)

Минимальный набор: `FerriteCore`, `ModernFix`, `Lithium`.
Дополнительно для QA/профилирования (`B-R10`): `spark` (`1.10.124-neoforge`).
Графические моды (`Sodium`, `Iris`, `ImmediatelyFast`, `Entity Culling`, камера, динамический свет) **не ставятся** на выделенный сервер — соблюдается требование `R-PACKS` / `R-CAMERA`.

### 2.3. Отложенный слот `A-R08` (не включать до отдельного разрешения владельца)

- **Shoulder Surfing Reloaded** `1.21.1-5.4.0+neoforge` (только клиент) — главный кандидат под `R-CAMERA`.

### 2.4. Профиль разработчика / строителя (строго отдельно от сборки игроков)

- **WorldEdit** `7.3.8` — ручное строительство и редактирование карт (`R-MAP`).
- **Forgematica** `0.4.3+mc1.21.1` (+ **MaFgLib** `0.4.3+mc1.21.1`) — наложение/сверка схем при ручном монтаже.
- **Freecam** `1.3.0+mc1.21.1` — облёт для скриншотов приёмки.
- **spark** `1.10.124-neoforge` — профилирование TPS/FPS/памяти.

---

## 3. Полная таблица кандидатов по категориям

> **Примечание о совместимости с `NeoForge 21.1.269`:** у всех кандидатов со статусом, отличным от `отклонённый`, подтверждена нативная сборка под `Minecraft 1.21.1` + `NeoForge` на официальной странице Modrinth. Поскольку минорная версия `21.1.269` свежая и не все авторы фиксируют верхнюю границу `versionRange` в публичном описании, фактическая проверка запуска именно на `NeoForge 21.1.269` / `Java 21` обязательна на следующем этапе в отдельном тестовом профиле.

---

### Категория 1. Оптимизация FPS, памяти, загрузки чанков и сервера

| Название | Точная версия (дата / тип) | Официальная ссылка | Сторона | Зависимости | Лицензия | Известные конфликты / риски | Зачем LastCitadel | Статус |
|---|---|---|---|---|---|---|---|---|
| **Sodium** | `mc1.21.1-0.6.13-neoforge` (2025-04-04, release) — **база**;<br>альт.: `mc1.21.1-0.8.13-neoforge` (2026-08-28, release) | [Modrinth](https://modrinth.com/mod/sodium/version/Pb3OXVqC) · [альт. 0.8.13](https://modrinth.com/mod/sodium/version/uMOpc5uV) · [GitHub](https://github.com/CaffeineMC/sodium) | Клиент (`required` / `unsupported`) | Нет (требуется matched-пара с Iris) | `PolyForm-Shield-1.0.0` (модпак-установка через Modrinth/CurseForge разрешена; форки/конкурирующие продукты запрещены) | Жёсткая связка с версией Iris; несовместим с Embeddium/Rubidium. Версия `0.8.15` не соответствует зафиксированной зависимости `Iris 1.8.14-beta.1` (`0.8.13`). Проверить отрисовку кастомных `FigureMesh`/3D-блоков. | Высокий FPS в просторном лобби, тронном зале и густых боевых аренах (`R-MAP`, `R-COMBAT`); основа для шейдеров `Iris`. | **обязательный** |
| **Lithium** | `mc1.21.1-0.15.4-neoforge` (2026-06-27, release) | [Modrinth](https://modrinth.com/mod/lithium/version/DDUrRVCA) · [GitHub](https://github.com/caffeinemc/lithium-fabric) | Клиент и сервер (`optional` / `optional`) | Нет | `LGPL-3.0-only` | Не конфликтует с Sodium/Iris/ModernFix. Нужно адресное тестирование миксина `PlayerFoodMixin` (`A-R04`) и AI/коллизий босса `R-KING` (крупный хитбокс ≥ 5 блоков). | Снижение нагрузки тиков сервера и AI при большом числе активных мобов (`B-R10`) и коопе 1–4 игроков. | **обязательный** |
| **FerriteCore** | `7.0.3-neoforge` (2026-01-25, release) | [Modrinth](https://modrinth.com/mod/ferrite-core) · [GitHub](https://github.com/malte0811/FerriteCore) | Клиент и сервер (`optional` / `optional`) | Нет | `MIT` | Минимальный риск конфликтов (только оптимизация структур данных BlockState/моделей). | Снижает RAM на клиенте и сервере при загрузке большого количества авторских NBT-шаблонов и 3D-декора (`C-R01..03`). | **обязательный** |
| **ModernFix** | `5.29.2+mc1.21.1` (2026-12-26, release) | [Modrinth](https://modrinth.com/mod/modernfix/version/sKWZJdbL) · [GitHub](https://github.com/embeddedt/ModernFix) | Клиент и сервер (`optional` / `optional`) | Нет | `LGPL-3.0-only` | Обычно дружит с Sodium/Lithium/FerriteCore. Проверить динамическую перезагрузку ресурсов (`B-R05A`), совместимость с `PlayerFoodMixin` и отсутствием пропусков текстур при входе. | Ускоряет запуск клиента/сервера QA-тестировщиков и уменьшает пики памяти. | **обязательный** |
| **ImmediatelyFast** | `1.6.16+1.21.1-neoforge` (2026-12-27, release) | [Modrinth](https://modrinth.com/mod/immediatelyfast/version/I578nxbz) · [GitHub](https://github.com/RaphiMC/ImmediatelyFast) | Клиент (`required` / `unsupported`) | Нет | `LGPL-3.0-or-later` | На старых версиях возможны баги теней текста/HUD с Sodium или кастомными матрицами проекции — обязательно проверить с новым HUD (`R-UI` / `B-R07`) и надголовными диалогами NPC (`R-NPC`). | Заметный прирост FPS на кастомном HUD в духе Elden Ring, полосах здоровья, шрифтах и большом количестве сущностей/частиц. | **обязательный** |
| **Entity Culling** | `1.12.3` (2026-12-08, release) | [Modrinth](https://modrinth.com/mod/entityculling/version/pp9lpd91) · [GitHub](https://github.com/tr7zw/EntityCulling) | Клиент (`required` / `unsupported`) | Нет | `tr7zw Protective License` (разрешено в модпаках Modrinth/CurseForge; **нельзя перезаливать JAR** на сторонние хостинги/репозитории) | Возможен преждевременный culling нестандартных крупных сущностей (Проклятый король ≥ 5 блоков, длинный меч) или 3D-декора — при необходимости добавить ID в whitelist конфига. | Разгружает клиент в многоуровневой цитадели, подвалах и коридорах, где много NPC/мобов вне прямой видимости. | **обязательный** |
| **BadOptimizations** | `3.0.3` (2026-12-29, release) | [Modrinth](https://modrinth.com/mod/badoptimizations/version/W4WjnUi6) · [GitHub](https://github.com/imthosea/BadOptimizations/) | Клиент (`required` / `unsupported`) | Нет | `ISC` | Небольшой риск конфликтов с кастомным кэшированием лайтмап/тумана при использовании шейдеров Iris — проверять отдельно. | Дополнительные микро-оптимизации тика клиента (lightmap, sky color, debug, entities) без изменения геймплея. | **опциональный** |
| **More Culling** | `1.0.11` (2026-11-01, release) | [Modrinth](https://modrinth.com/mod/moreculling/version/ucyxnpWe) · [GitHub](https://github.com/fxmorin/moreculling) | Клиент (`required` / `unsupported`) | **Required:** `Cloth Config API` (`15.0.166+neoforge`) | `GPL-3.0-only` | Агрессивное отсечение граней моделей/рамок/block entity может скрывать тонкие 3D-props (`C-R01..03`) — нужна проверка и настройка исключений. | Полезен только если замеры покажут просадки от большого числа 3D-моделей декора и листвы. | **опциональный** |
| **Dynamic FPS** | `3.11.4` (2026-01-29, release) | [Modrinth](https://modrinth.com/mod/dynamic-fps/version/T238FZpQ) · [Source](https://go.lostluma.net/dynamic-fps-source) | Клиент (`required` / `unsupported`) | Optional: `Cloth Config API` | `MIT` | Не ставить активным на dev-пробах с фоновым рендером (`-PprobeBackground=true`), иначе занизит FPS при снятии кадров. | Снижает нагрев GPU/CPU, когда клиент свёрнут во время ожидания группы. | **опциональный** |
| **ScalableLux** | `0.3.0-alpha.0.8+1.21.1` (2026-08-16, alpha) | [Modrinth](https://modrinth.com/mod/scalablelux/version/9KuFoPhC) · [GitHub](https://github.com/RelativityMC/ScalableLux) | Клиент и сервер (`optional` / `optional`) | Нет | `LGPL-3.0-only` | Статус `alpha`; возможны артефакты освещения при вставке больших NBT-комнат с поворотом. | Ускоряет пересчёт света при размещении/очистке больших процедурных комнат — только если `spark` покажет узкое место в `LightEngine`. | **опциональный** |
| **Embeddium** | `1.0.15+mc1.21.1` (2025-01-24, release) | [Modrinth](https://modrinth.com/mod/embeddium/version/J7b96IEd) · [GitHub](https://github.com/FiniteReality/embeddium) | Клиент (`required` / `unsupported`) | Нет | `LGPL-3.0-only` | Несовместим с Sodium, Veil и актуальным Iris 1.8.x (на Modrinth **нет** Oculus для NeoForge 1.21.1). Релиз не обновлялся с января 2025. | Устаревшая ветка относительно связки Sodium + Iris на NeoForge 1.21.1. | **отклонённый** |
| **C2ME (NeoForge)** | `0.4.0-alpha.0.124+1.21.1` (2026-10-27, alpha) | [Modrinth](https://modrinth.com/mod/c2me-neoforge/version/VACgDPOc) · [GitHub](https://github.com/RelativityMC/C2ME-neoforge) | Сервер (`optional` / `required`) | Нет | `LGPL-3.0-only` | `alpha`-статус, многопоточная генерация чанков — избыточный риск нестабильности и гонок. | LastCitadel использует **одно пустое предзарегистрированное измерение** и вставляет авторские NBT-структуры (`ADR 0001`), ванильная генерация ландшафта практически не задействована. | **отклонённый** |

---

### Категория 2. Поддержка шейдеров, ресурс-паков, освещения и атмосферных эффектов

| Название | Точная версия (дата / тип) | Официальная ссылка | Сторона | Зависимости | Лицензия | Известные конфликты / риски | Зачем LastCitadel | Статус |
|---|---|---|---|---|---|---|---|---|
| **Iris Shaders** | `1.8.12+1.21.1-neoforge` (2025-06-17, release) — **база**;<br>альт.: `1.8.14-beta.1+1.21.1-neoforge` (2026-06-13, release/beta) | [Modrinth 1.8.12](https://modrinth.com/mod/iris/version/t3ruzodq) · [альт. 1.8.14-beta.1](https://modrinth.com/mod/iris/version/KduFYu4t) · [GitHub](https://github.com/IrisShaders/Iris) | Клиент (`required` / `unsupported`) | **Required (exact):** `Sodium 0.6.13` для `1.8.12`, либо `Sodium 0.8.13` для `1.8.14-beta.1` | `LGPL-3.0-only` | Жёсткая привязка к версии Sodium; конфликтует с `Veil` без отдельного `Iris Veil Compat`; при `Shoulder Surfing` нужна настройка `adjust_player_transparency = false` (или актуальный патч). Проверить видимость боевых телеграфов и теней босса `R-KING`. | Прямое требование `R-PACKS` / `B-R05B`: загрузка отдельного шейдер-пака LastCitadel с производительным и выразительным пресетами. | **обязательный** |
| **Sodium Dynamic Lights** | Для **Sodium 0.6.13:** `neoforge-1.21.1-1.0.10` (2025-01-02);<br>для **Sodium 0.8.x:** `2.0.2+1.21.1-neoforge` (2026-12-18) | [Modrinth 1.0.10](https://modrinth.com/mod/sodium-dynamic-lights/version/XI0WLXdn) · [Modrinth 2.0.2](https://modrinth.com/mod/sodium-dynamic-lights/version/4cI3bWuZ) · [GitHub](https://github.com/txnimc/SodiumDynamicLights) | Клиент (`required` / `unsupported`) | **Required:** `Sodium Options API` (`1.0.10` / `2.2.1`) + `TxniLib` (`1.0.24` / `2.1.0`) | `MIT` (сам мод и `TxniLib`); `GPL-3.0-only` (`Sodium Options API`) | Несовместим с `LambDynamicLights` и `RyoamicLights`. Проверить производительность с включёнными шейдерами при большом числе снарядов/факелов и читаемость телеграфов. | Нативный динамический свет для NeoForge (факелы, фонари, магия, огненные эффекты в таверне и тёмных подземельях). | **опциональный** |
| **[ETF] Entity Texture Features** | `7.2.11-neoforge-1.21` (2026-12-20, release) | [Modrinth](https://modrinth.com/mod/entitytexturefeatures/version/B3V6gc0V) · [GitHub](https://github.com/Traben-0/Entity_Texture_Features) | Клиент (`required` / `unsupported`) | Нет | `LGPL-3.0-only` | Необязателен, если текстуры `B-R05A` делаются в чистом ванильном/NeoForge формате; проверить с шейдерами (emissive layers). | Позволяет светящиеся (emissive) и вариативные текстуры глаз/брони/мобов в стиле OptiFine для ресурс-пака `B-R05A`. | **опциональный** |
| **[EMF] Entity Model Features** | `3.3.17-neoforge-1.21` (2026-12-20, release) | [Modrinth](https://modrinth.com/mod/entity-model-features/version/u8G9bycc) · [GitHub](https://github.com/Traben-0/Entity_Model_Features) | Клиент (`required` / `unsupported`) | **Required:** `ETF` | `LGPL-3.0-only` | Не заменяет собственные риги C-R05 (`ClassFigure`); нужен только если ресурс-пак `B-R05A` будет использовать `.jem` (CEM) для ванильных сущностей. | Поддержка OptiFine CEM в ресурс-паке, если художник B решит использовать его для декоративных/вторичных мобов. | **опциональный** |
| **Sound Physics Remastered** | `neoforge-1.21.1-1.5.5` (2026-12-08, beta) | [Modrinth](https://modrinth.com/mod/sound-physics-remastered/version/FzWntP3D) · [GitHub](https://github.com/henkelmax/sound-physics-remastered) | Клиент (`required` / `optional` на сервере) | Optional: `Cloth Config API` | `GPL-3.0-only` | Статус `beta` (для 1.21.1 NeoForge на Modrinth нет `release`-тега); добавляет нагрузку на CPU при большом числе звуков одновременно в густом бою (`B-R10`). | Реверберация и окклюзия звука в тронном зале, соборе, подвалах и таверне (`R-MAP`) без чужих аудио-ассетов. | **опциональный** |
| **Oculus** | — (`NONE` для NeoForge 1.21.1) | [Modrinth](https://modrinth.com/mod/oculus) | Клиент | Embeddium | `LGPL-3.0-only` | Нет сборки для NeoForge 1.21.1; заменён нативным `Iris Shaders`. | Неприменим. | **отклонённый** |
| **LambDynamicLights** | `4.8.12+1.21.1` (2026-12-07, EOL для 1.21) | [Modrinth](https://modrinth.com/mod/lambdynamiclights) · [GitHub](https://github.com/LambdAurora/LambDynamicLights) | Клиент | **Required:** `Fabric API` (на NeoForge потребовал бы Connector/Forgified Fabric API) | `Lambda License` (ограничивающая) | Несовместим с `Sodium Dynamic Lights`; EOL-обновление для 1.21; лишняя зависимость от Fabric-слоя. | На NeoForge чище использовать нативный `Sodium Dynamic Lights`. | **отклонённый** |
| **Continuity** | `3.0.0+1.21.neoforge` (2024-12-10, release) | [Modrinth](https://modrinth.com/mod/continuity/version/eXGUs5sy) · [GitHub](https://github.com/PepperCode1/Continuity) | Клиент | **Required:** `Sinytra Connector` + `Forgified Fabric API` | `LGPL-3.0-only` | Тянет весь слой `Sinytra Connector` ради CTM; высокий риск побочных конфликтов с рендером Sodium/Iris/мода. | Если `B-R05A` реально потребует CTM-текстуры, лучше оценить нативный вариант или вернуться к вопросу отдельно. | **отклонённый** |

---

### Категория 3. RPG-камера от третьего лица (для будущего `A-R08` / `R-CAMERA`)

> Напоминание из `TZ_03` (`R-CAMERA`): **не начинать и не подключать в базовую сборку до отдельного разрешения владельца.**

| Название | Точная версия (дата / тип) | Официальная ссылка | Сторона | Зависимости | Лицензия | Известные конфликты / риски | Зачем LastCitadel | Статус |
|---|---|---|---|---|---|---|---|---|
| **Shoulder Surfing Reloaded** | `1.21.1-5.4.0+neoforge` (2026-12-12, release) | [Modrinth](https://modrinth.com/mod/shoulder-surfing-reloaded/version/3WHToFgZ) · [GitHub](https://github.com/Exopandora/ShoulderSurfing) | Клиент (`required` / `unsupported`) | Нет | `MIT` | Несовместим с `Better Third Person`, `CameraUtils`, `Nimble`, `YDM's Custom Camera View`. С шейдерами Iris раньше возникала проблема прозрачности игрока — проверить `adjust_player_transparency = false` (и встроенные патчи 5.x). Привязка к лучу прицеливания может требовать настройки под быстрый лук Следопыта и AOE-скиллы без изменения серверной логики попаданий. | Лучшее готовое соответствие `R-CAMERA`: вид за плечо, свободное вращение, смещение/дистанция, коллизия со стенами в узких проходах, переключение обратно в 1-е лицо, клиент-онли, разрешительная лицензия MIT (можно как подключить готовый, так и адаптировать интеграцию). | **опциональный** *(отложено до `A-R08`)* |
| **Better Third Person** | `1.9.0` (2024-10-22, release) | [Modrinth](https://modrinth.com/mod/better-third-person/version/aG5y4JUQ) · [CurseForge](https://www.curseforge.com/minecraft/mc-mods/better-third-person) | Клиент (`required` / `unsupported`) | Нет | `All Rights Reserved` | Жёстко несовместим с `Shoulder Surfing Reloaded`; нет переключения за плечо с прицельным выравниванием уровня action-RPG; исходный код закрыт; не обновлялся с октября 2024. | Не закрывает требования `R-CAMERA` по боевому прицеливанию и настройке за плечо. | **отклонённый** |

---

### Категория 4. Библиотеки рендера, 3D-моделей и анимаций

> **Важный вывод по результатам проверки `origin/feature/remaster-3d-props`:**
> Агент C уже довёл до `APPROVED` (`C-R04` + `C-R05`) 4 классовых рига и 37 анимаций на **собственном нативном рендере** (`ClassFigure` / `FigureMesh` + `assets/lastcitadel/neoforge/animations/entity/classes/`) **без единой внешней библиотеки**. Поэтому на текущий момент обязательных сторонних библиотек анимации **нет**.

| Название | Точная версия (дата / тип) | Официальная ссылка | Сторона | Зависимости | Лицензия | Известные конфликты / риски | Зачем LastCitadel | Статус |
|---|---|---|---|---|---|---|---|---|
| **GeckoLib** | `4.9.6` (2026-11-30, release) | [Modrinth](https://modrinth.com/mod/geckolib/version/k7D9pAsm) · [GitHub](https://github.com/bernie-g/geckolib) | Клиент (`required`), сервер (`optional`) | Нет | `MIT` | Возможны артефакты теней/PBR на сущностях при включённых шейдерах Iris (требует отдельной проверки с пресетами `B-R05B`). Добавляет runtime-зависимость для всех игроков. | **Сейчас не требуется** (у C-R05 уже нативный формат). Имеет смысл подключить **только** если B-R06A (Проклятый король ≥ 5 блоков, трон, сложные многофазные анимации) или B-R06 сознательно выберут `.geo.json`/`.animation.json` из Blockbench вместо нативного рига. | **опциональный** *(по решению B-R06A)* |
| **AzureLib** | `3.2.17` (2026-12-28, release) | [Modrinth](https://modrinth.com/mod/azurelib/version/ZptEB9xT) · [GitHub](https://github.com/AzureDoom/AzureLib) | Клиент и сервер (`required` / `required`) | Нет | `MIT` | Аналогичные GeckoLib риски с шейдерами; плюс обязательна **на обеих сторонах**. Не стоит дублировать вместе с GeckoLib. | Альтернатива GeckoLib — выбирать максимум **одну** библиотеку, и только если нативный конвейер C-R05 окажется недостаточен. | **опциональный** *(альтернатива GeckoLib, не вместе)* |
| **playerAnimator** | `2.0.4+1.21.1-forge` (2025-12-28, beta) | [Modrinth](https://modrinth.com/mod/playeranimator/version/HJZB6bmA) · [GitHub](https://github.com/KosmX/fabricPlayerAnimation) | Клиент и сервер (`required` / `required`) | Optional: `bendy-lib` | `MIT` | `beta`-версия; ориентирован на анимацию ванильной модели игрока, тогда как у LastCitadel собственные классовые риги `ClassFigure` (`C-R05`). | Нужен только если A/B решат анимировать **ванильного** игрока (например, жесты от первого/третьего лица); при текущем подходе избыточен. | **отклонённый** *(на текущем этапе)* |
| **Veil** | `4.6.2` (2026-12-28, release) | [Modrinth](https://modrinth.com/mod/veil/version/3ihpPo6I) · [GitHub](https://github.com/FoundryMC/Veil) | Клиент (`required`), сервер (`optional`) | Нет | `LGPL-3.0-only` | **Прямой конфликт с шейдерами Iris** (требуется альфа-мост [Iris Veil Compat](https://modrinth.com/mod/iris-veil-compat/version/hWItkPzn) `1.21.1+0.4.0-alpha`); несовместим с Embeddium/Rubidium. | Избыточная тяжеловесная система deferred-рендера/фреймбуферов, конфликтующая с основным путём `R-PACKS` (Iris). | **отклонённый** |

---

### Категория 5. Инструменты строительства и редактирования карт (строго отдельно от сборки игроков!)

| Название | Точная версия (дата / тип) | Официальная ссылка | Сторона | Зависимости | Лицензия | Известные конфликты / риски | Зачем LastCitadel | Статус |
|---|---|---|---|---|---|---|---|---|
| **WorldEdit** | `7.3.8` (2024-10-21, release) | [Modrinth](https://modrinth.com/mod/worldedit/version/WTAFvuRx) · [CurseForge](https://www.curseforge.com/minecraft/mc-mods/worldedit) · [GitHub](https://github.com/EngineHub/WorldEdit/) | Одиночный мир / сервер (не обязателен клиентам при серверном запуске) | Нет | `GPL-3.0-only` | Не включать в пользовательский пакет и `neoforge.mods.toml` (`R-MAP`). На Modrinth поля side указаны как `unknown`, фактически ставится в dev-мир или на строй-сервер. | Официально упомянут в `R-MAP` для ускорения ручной сборки лобби и шаблонов комнат (`B-R01`, `B-R02`). | **инструмент разработчика** |
| **Forgematica** (+ **MaFgLib**) | `0.4.3+mc1.21.1` (2026-10-13, release) | [Modrinth](https://modrinth.com/mod/forgematica/version/PFUOWUDF) · [MaFgLib](https://modrinth.com/mod/mafglib/version/CgDQ0u0Q) · [GitHub](https://github.com/ThinkingStudios/Litematica-Forge) | Клиент (`required` / `unsupported`) | **Required:** `MaFgLib 0.4.3+mc1.21.1` | `LGPL-3.0-only` | Не для игроков; не использовать как замену формату `data/lastcitadel/structure/*.nbt` из `contracts.md`. | Удобный визуальный оверлей при ручной сборке, переносе и проверке повторяющихся модулей архитектуры (`B-R02`). | **инструмент разработчика** |
| **Freecam** | `1.3.0+mc1.21.1` (2025-03-26, release; зеркало с GitHub) | [Modrinth](https://modrinth.com/mod/freecam/version/ROfcbxxe) · [GitHub](https://github.com/MinecraftFreecam/Freecam) | Клиент (`required` / `unsupported`) | Embedded: `Cloth Config API` | `MIT` | Не допускать в публичный клиент (преимущество обзора сквозь стены — нарушает `R-CAMERA`). | Снятие обзорных скриншотов карт, интерьера таверны, тронного зала и проверки стыков (`B-R01`, `B-R02`, `B-R06A`). | **инструмент разработчика** |
| **Effortless Building** | `4.4` (2026-12-27, release) | [Modrinth](https://modrinth.com/mod/effortless-building/version/SbiENHbF) · [GitHub](https://github.com/Requios/effortless-building-multi) | Клиент и сервер (`required` / `required`) | Optional: `Fabric API` (не нужен на NeoForge) | `LGPL-3.0-only` | Требуется на обеих сторонах строй-профиля; строго исключать из релизного пака. | Опциональный помощник строителя (зеркало, арки, массивы) для ускорения `B-R01` / `B-R02`, если WorldEdit недостаточно удобен. | **инструмент разработчика** |
| **Axiom** | — (`NONE` для нативного NeoForge 1.21.1) | [Modrinth](https://modrinth.com/mod/axiom) | Fabric-only | Для NeoForge нужен `Sinytra Connector` (нестабильно: ImGui / чёрный экран) | `All Rights Reserved` | **Нет нативного порта NeoForge**; на Connector ненадёжен и имеет закрытую лицензию. | При необходимости строитель может использовать отдельный чистый Fabric-профиль для редактирования ванильного каркаса (но без кастомных 3D-блоков LastCitadel). В сборке NeoForge — отклонить. | **отклонённый** |
| **Flashback** | — (`NONE` для нативного NeoForge 1.21.1) | [Modrinth](https://modrinth.com/mod/flashback) | Fabric-only | Для NeoForge нужен `Sinytra Connector` + сторонние патчи | `All Rights Reserved` | Нет нативного порта NeoForge; нестабильность с кастомными пакетами/сущностями мода. | Для записи видео приёмки (`A-R08`, `B-R06A`) безопаснее OBS или нативный захват, как уже делает агент C (`C-R05`). | **отклонённый** |
| **Chunky** | `1.4.23` (2025-04-04, release) | [Modrinth](https://modrinth.com/mod/chunky/version/LuFhm4eU) | Сервер/клиент (`optional` / `optional`) | Нет | `GPL-3.0-only` | Бессмысленно для пустого измерения LastCitadel, но безопасно для обычных миров. | Может пригодиться только если владелец решит хранить отдельный открытый мир для строительства. | **инструмент разработчика** *(низкий приоритет)* |

---

### Категория 6. Дополнительные технические улучшения (диагностика, UI настроек, сеть)

| Название | Точная версия (дата / тип) | Официальная ссылка | Сторона | Зависимости | Лицензия | Известные конфликты / риски | Зачем LastCitadel | Статус |
|---|---|---|---|---|---|---|---|---|
| **spark** | `1.10.124-neoforge` (2025-02-23, release) | [Modrinth](https://modrinth.com/mod/spark/version/v5qtqRQi) · [GitHub](https://github.com/lucko/spark) | Клиент и сервер (`optional` / `optional`) | Нет | `GPL-3.0-only` | Минимальный оверхед при неактивном профайлере. | Незаменим для реальных замеров TPS, памяти, нагрузки `LightEngine` и кадров перед утверждением оптимизаций и плотности мобов (`B-R10`, `B-R05B`). | **инструмент разработчика** *(рекомендуется и для QA-профиля)* |
| **Sodium Extra** | Для **Sodium 0.6.13:** `mc1.21.1-0.6.0+neoforge` (2024-11-17);<br>для **Sodium 0.8.13:** `mc1.21.1-0.9.4+neoforge` (2026-09-16) | [Modrinth 0.6.0](https://modrinth.com/mod/sodium-extra/version/pFmw1eci) · [Modrinth 0.9.4](https://modrinth.com/mod/sodium-extra/version/ufpcXU9c) | Клиент (`required` / `unsupported`) | **Required:** `Sodium` (соответствующая ветка); optional: `Iris`, `Reese's Sodium Options` | `LGPL-3.0-only` | Обязательно согласовать ветку (`0.6.x` vs `0.8.x/0.9.x`) с Sodium! Следить, чтобы отключение частиц/тумана игроком не скрывало боевые телеграфы (`R-KING`, `R-ART`). | Тонкая настройка графики и FPS на слабых ПК тестировщиков (анимации, туман, частицы). | **опциональный** |
| **Reese's Sodium Options** | Для **Sodium 0.6.13:** `mc1.21.1-1.8.0-beta.4+neoforge` (2024-09-21);<br>для **Sodium 0.8.13:** `mc1.21.1-2.2.4+neoforge` (2026-09-16) | [Modrinth 1.8.0-beta.4](https://modrinth.com/mod/reeses-sodium-options/version/orx6Yu4G) · [Modrinth 2.2.4](https://modrinth.com/mod/reeses-sodium-options/version/XjF2IkL8) | Клиент (`required` / `unsupported`) | **Required:** `Sodium` (соответствующая ветка); optional: `Iris`, `Sodium Extra` | `MIT` | Для ветки Sodium `0.6.x` на Modrinth для `1.21.1` есть только `beta`-версия — на `0.8.13` уже релизная `2.2.4`. | Удобное компактное меню настроек видео вместо перегруженных вкладок. | **опциональный** |
| **Crash Assistant** | `1.11.12` (2026-08-13, release) | [Modrinth](https://modrinth.com/mod/crash-assistant/version/18SR4EJw) · [GitHub](https://github.com/KostromDan/Crash-Assistant) | Клиент (`required` / `unsupported`) | Нет | `KostromDan-MML-1.1.3` (ознакомиться перед включением в публичный релиз) | Не влияет на игровой процесс; следить, чтобы тестировщики **не** отправляли логи проекта во внешние публичные сервисы анализа (`AGENTS.md`). | Помогает двум тестировщикам быстро собирать локальный отчёт о падении, списке модов и конфликтах миксинов. | **опциональный** *(QA-профиль)* |
| **Packet Fixer** | `3.3.1` (2025-11-14, release) | [Modrinth](https://modrinth.com/mod/packet-fixer/version/2C41Q8WX) · [GitHub](https://github.com/TonimatasDEV/PacketFixer) | Клиент и сервер (`optional` / `optional`) | Нет | `MIT` | Снимает ванильные лимиты пакетов — не должен подменять лимиты безопасности LastCitadel (`docs/contracts.md`: 4 участника, 96 узлов, 64 варианта). | Не нужен при текущем контракте v1; держать в резерве только если появятся реальные ошибки размера пакетов от сторонних инструментов. | **опциональный** *(резерв)* |
| **KryptonFoxified** | `0.1.0+mc1.21` (2024-09-05, alpha) | [Modrinth](https://modrinth.com/mod/krypton-foxified/version/TFGMCLED) · [GitHub](https://github.com/ThinkingStudios/KryptonFoxified) | Клиент и сервер (`optional` / `optional`) | Нет | `LGPL-3.0-or-later` | Ранний `alpha` без обновлений больше двух лет; риск сетевых сбоев Netty с кастомными payload'ами `lastcitadel:intent`/`view`. | Выигрыш для партии из 1–4 игроков ничтожен по сравнению с риском сетевых багов. | **отклонённый** |
| **Sinytra Connector** | `2.0.0-beta.17+1.21.1` (2026-08-15, beta) | [Modrinth](https://modrinth.com/mod/connector/version/IITF0PRC) · [GitHub](https://github.com/Sinytra/Connector) | Клиент и сервер (`optional` / `optional`) | **Required:** `Forgified Fabric API` | `MIT` | `beta`-слой трансляции Fabric → NeoForge; резко увеличивает сложность отладки миксинов и крашей. | На данный момент ни один обязательный мод LastCitadel не требует Fabric. | **отклонённый** |

---

## 4. Общие вспомогательные библиотеки (только если понадобятся опциональные моды)

| Библиотека | Точная версия | Ссылка | Лицензия | Нужна только для |
|---|---|---|---|---|
| **Cloth Config API** | `15.0.166+neoforge` (2026-12-13) | [Modrinth](https://modrinth.com/mod/cloth-config/version/hKRoaPL6) | `LGPL-3.0-only` | `More Culling` (обязательно), `Dynamic FPS` / `Sound Physics` (опц.); в `Freecam` уже встроена |
| **Sodium Options API** | `neoforge-1.21.1-1.0.10` *(для 0.6.13)* / `2.2.1+1.21.1-neoforge` *(для 0.8.x)* | [Modrinth 1.0.10](https://modrinth.com/mod/sodium-options-api/version/lrsX3TMS) · [Modrinth 2.2.1](https://modrinth.com/mod/sodium-options-api/version/EmO1J3rE) | `GPL-3.0-only` | `Sodium Dynamic Lights` |
| **TxniLib** | `neoforge-1.21.1-1.0.24` *(для 0.6.13)* / `2.1.0+1.21.1-neoforge` *(для 0.8.x)* | [Modrinth 1.0.24](https://modrinth.com/mod/txnilib/version/M1CyD3Uu) · [Modrinth 2.1.0](https://modrinth.com/mod/txnilib/version/fqFbbxlH) | `MIT` | `Sodium Dynamic Lights` |
| **MaFgLib** | `0.4.3+mc1.21.1` (2026-01-20) | [Modrinth](https://modrinth.com/mod/mafglib/version/CgDQ0u0Q) | `LGPL-3.0-only` | `Forgematica` (только профиль разработчика) |

---

## 5. Правила распространения и лицензий

- **Никаких чужих JAR в Git-репозитории LastCitadel.** В будущем релизном манифесте (`A-R07`) фиксируются только точные ID, версии, SHA-256/SHA-512 и официальные ссылки Modrinth/CurseForge.
- **Особые лицензии:**
  - `Sodium` (`PolyForm-Shield-1.0.0`): допустимо включать в неконкурирующую сборку/модпак через официальные каналы.
  - `Entity Culling` (`tr7zw Protective License`): допустимо в модпаках Modrinth/CurseForge; **нельзя** перезаливать JAR отдельно на сторонние файлообменники или напрямую в GitHub-релизы без разрешения автора.
  - `Crash Assistant` (`KostromDan-MML-1.1.3`): проверить условия перед возможным публичным распространением.
  - `MIT` / `ISC` / `LGPL-3.0` / `GPL-3.0`: без изменений исходников используются как внешние зависимости со ссылками на авторов.

---

## 6. План проверки в отдельном тестовом профиле (после одобрения)

1. Создать отдельный тестовый профиль `Minecraft 1.21.1 / NeoForge 21.1.269 / Java 21` (не затрагивать `run-client`/`run-server` рабочих веток A и B).
2. Проверить чистый старт **минимального набора** (`Sodium 0.6.13 + Iris 1.8.12 + ImmediatelyFast + Entity Culling + FerriteCore + ModernFix + Lithium`) + актуальный JAR LastCitadel.
3. При необходимости отдельно сравнить новую пару `Sodium 0.8.13 + Iris 1.8.14-beta.1` (в том числе с шейдерами `B-R05B`).
4. Целевые проверки совместимости с механиками LastCitadel:
   - `PlayerFoodMixin` (`A-R04`) не конфликтует с `Lithium` и `ModernFix` (голод не убывает, мирная регенерация заблокирована).
   - Собственные модели/анимации `ClassFigure` / `FigureMesh` (`C-R04`/`C-R05`) и 3D-декор (`C-R01..03`) корректно рисуются с `Sodium`, `Iris` (шейдеры вкл./выкл.) и не исчезают из-за `Entity Culling` (особенно крупные силуэты ≥ 5 блоков).
   - Новый HUD (`R-UI`) и надголовные реплики NPC (`R-NPC`) без артефактов шрифтов/прозрачности при включённом `ImmediatelyFast`.
   - Замер профилем `spark` в просторном лобби и густой арене (`B-R10`) **до и после** включения модов.
   - Проверка выделенного сервера **без** клиентских модов (только `FerriteCore`, `ModernFix`, `Lithium`, при тесте `spark`).
   - Проверить отсутствие случайных dev-модов (`WorldEdit`, `Forgematica`, `Freecam`, `Effortless Building`) в пользовательском манифесте.

---

## 7. Что нужно решить владельцу (`WAITING_FOR_APPROVAL`)

1. Одобряете ли **минимальный рекомендованный набор** (7 модов на клиенте, 3 на сервере) для проверки в отдельном тестовом профиле?
2. Выбрать для первичного теста **стабильную пару `Sodium 0.6.13 + Iris 1.8.12`** (рекомендуется) или сразу сравнить с **`Sodium 0.8.13 + Iris 1.8.14-beta.1`**?
3. Нужны ли в первом тестовом прогоне опциональные моды: **`Sodium Dynamic Lights`**, **`ETF`**, **`Sound Physics Remastered`**, **`Sodium Extra` + `Reese's Sodium Options`**, **`Crash Assistant`**?
4. Подтвердить, что **`GeckoLib`/`AzureLib`** пока **не** включаем (так как `C-R05` уже работает нативно), и вернуться к вопросу только если потребуется для `B-R06A` (Проклятый король).
5. Подтвердить список инструментов разработчика (`WorldEdit`, `Forgematica` + `MaFgLib`, `Freecam`, `spark`) отдельно от клиентской сборки.

**Остановка:** `WAITING_FOR_APPROVAL`. Никакие моды не скачиваются и не устанавливаются до явного ответа владельца.
