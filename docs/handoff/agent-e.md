# Передача от E (подбор и проверка технических модов)

## E-R04 · Финальная сборка тестового профиля v2 (`BASE 7+3` + `I1` + `SDL 2.0.2`, без `ETF` и `Reese's`)

**Статус:** `APPROVED` · **01.01.2027** · **Ветка:** `feature/modpack-research` · **Работа по подбору модов завершена.**

### Итоговые артефакты (передача A/B и тестировщикам)
- **Полный машиночитаемый manifest (`SHA-256`/`SHA-512`, версии, ссылки, лицензии):** [docs/modpack/profile/manifest.json](../modpack/profile/manifest.json)
- **Инструкция установки, запуска и проверки (PowerShell):** [docs/modpack/profile/README.md](../modpack/profile/README.md)
- **Закреплённые конфиги и шаблон `options.txt`:** [config/client](../modpack/profile/config/client), [config/server](../modpack/profile/config/server), [options.txt.template](../modpack/profile/options.txt.template)
- **История исследований и отчётов:** [candidates.md](../modpack/candidates.md) (`6ecd2e1`), [test-profile-report.md](../modpack/test-profile-report.md) (`dec5fb8`), [2-клиентский прогон + `GL_INVALID_OPERATION`](../modpack/profile/README.md) (`05dc9f2`), [immersion-candidates.md](../modpack/immersion-candidates.md) (`c96e8b4`), [immersion-test-report.md](../modpack/immersion-test-report.md) (`8ebc105`, `ea1b56b`).

### Одобренный состав (`Minecraft 1.21.1 / NeoForge 21.1.269 / Java 21`, шейдеры выкл. по умолчанию)
- **Выделенный сервер (3 мода + `lastcitadel-0.1.0.jar`):** `FerriteCore 7.0.3-neoforge`, `ModernFix 5.29.2+mc1.21.1`, `Lithium mc1.21.1-0.15.4-neoforge`.
- **Клиент (13 модов + `lastcitadel-0.1.0.jar`):**
  - `BASE` (7): `FerriteCore 7.0.3`, `ModernFix 5.29.2`, `Lithium 0.15.4`, `Sodium 0.6.13` *(жёсткая пара!)*, `ImmediatelyFast 1.6.16`, `Entity Culling 1.12.3`, `Iris Shaders 1.8.12` *(`enableShaders=false` по умолчанию)*.
  - `I1` (3): `ItemPhysic Lite 1.6.13`, `CreativeCore 2.13.59`, `Sound Physics Remastered neoforge-1.21.1-1.5.5` (`beta`).
  - `SDL2` (3): `Sodium Dynamic Lights 2.0.2+1.21.1-neoforge`, `Sodium Options API 2.2.1+1.21.1-neoforge`, `TxniLib 2.1.0+1.21.1-neoforge`.
- **Исключены:** `ETF` (нет потребности текущим рендерам), `ItemPhysic Full` (заменён на `Lite`), `Reese's Sodium Options` (не нужен с `SDL 2.0.2`), `GeckoLib`/`AzureLib` (риги `C-R05` работают нативно).

### Закреплённые ограничения и передача QA
1. **Не обновлять `Sodium 0.6.13` и `Iris 1.8.12` по отдельности** (жёсткий version lock).
2. **Не хранить чужие JAR/шейдеры в Git** — устанавливать строго по официальным ссылкам из `manifest.json` со сверкой `SHA-256`/`SHA-512` (`Sodium`: `PolyForm-Shield-1.0.0`, `Entity Culling`: `tr7zw Protective License`).
3. **`TxniLib 2.1.0`:** на Modrinth указано `server=required`, но в фактическом тесте на чистом 3-модовом сервере клиент вошёл без ошибок. При появлении server-side пакетов SDL перепроверить необходимость установки на сервер.
4. **Штатные некритичные `WARN`:** `SDL 2.0.2` проверяет старые пакеты `me.jellysquid.mods.sodium.*` (актуальные `net.caffeinemc.mods.sodium.*` подтверждены по байткоду); `ModernFix` ↔ `Lithium` `getTemperature` (ModernFix сам пропускает дубликат).
5. **Шейдеры:** при включённых шейдерах на `Iris 1.8.12 + Sodium 0.6.13` + NVIDIA `621.40` ранее фиксировался однократный `GlDebug id=1282` на сторонних шейдер-паках — перепроверить на собственном шейдер-паке `B-R05B`.
6. **Визуальный и звуковой осмотр:** неинтерактивная сессия Windows не снимает скриншоты (`CopyFromScreen`: `The handle is invalid`), поэтому финальный осмотр карты, 3D-декора, HUD, свечения факела, звука эха, лежащих предметов и голода внутри `lastcitadel:tidewatch` выполняется двумя тестировщиками по чек-листу из [profile/README.md](../modpack/profile/README.md).
7. **Граница роли:** `build.gradle`, `neoforge.mods.toml`, `main` и рабочие ветки A/B/C не изменялись. Интеграция манифеста в итоговую упаковку остаётся за этапом `A-R07`.

**Итог:** работа агента E по подбору и проверке модов **завершена** (`APPROVED`).

---

## E-R03 · Проверка групп `I1` и `I2` на копии одобренной базы (без изменения `profile/`)

**Статус:** `APPROVED` (`I1` принят, `ETF` исключён, для `SDL` выбран вариант A) · **01.01.2027** · **Ветка:** `feature/modpack-research`

- **Отчёт и отдельный manifest:** [docs/modpack/immersion-test-report.md](../modpack/immersion-test-report.md), [docs/modpack/immersion-test-manifest.json](../modpack/immersion-test-manifest.json)
- **Одобренная база [profile/](../modpack/profile/README.md) не изменялась.** Опциональные моды не добавлялись.
- **`I1` (`ItemPhysic Lite 1.6.13` + `CreativeCore 2.13.59` + `Sound Physics Remastered 1.5.5`):** **`PASS`** (клиент-онли, сервер остался на 3 одобренных модах; `OpenAL EFX ready`, `Aux slot 1..4 created`; `0` реальных ошибок; `ClientPeakMB: 1587.8 MB`; `20.000 TPS`).
- **`I2` (`SDL 1.0.10` + `Sodium Options API 1.0.10` + `TxniLib 1.0.24` + `ETF 7.2.11`):** **`BLOCKED`** — в `META-INF/neoforge.mods.toml` у `sodiumoptionsapi-1.0.10` обнаружена недокументированная на Modrinth обязательная зависимость **`reeses_sodium_options` (`*`)**. Без одобрения владельца `Reese's` не ставился.
- **Аудит `ETF`:** `0` `optifine/`/`cem/`/`ctm/`/`cit/`/`.properties` и `0` entity-emissive текстур в JAR `A+B` и `C` (единственный `_e.png` — грань блока `compass_e.png`); кастомные рендеры используют `RenderType.entityCutoutNoCull` напрямую → реальной пользы сейчас нет.
- **Остановка:** `WAITING_FOR_APPROVAL` (решение по включению `I1`, отказу от `ETF` и выбору A/B для `Sodium Dynamic Lights`).

---

## E-R02 · Подбор группы погружения и качества игры (поверх одобренной базы E-R01)

**Статус:** `APPROVED` (в части `ItemPhysic Lite` и теста `I1`/`I2` без опциональных модов) · **01.01.2027** · **Ветка:** `feature/modpack-research`

- **Список кандидатов и приоритеты (`взять` / `опционально` / `не нужен`):** [docs/modpack/immersion-candidates.md](../modpack/immersion-candidates.md)
- **Одобренная база (`E-R01` → `APPROVED`, шейдеры выключены по умолчанию):** [docs/modpack/profile/README.md](../modpack/profile/README.md), [manifest.json](../modpack/profile/manifest.json)
- **Проверены через официальный Modrinth API v2** (без загрузки JAR и без повторения прошлых тестов):
  - **Взять:** `ItemPhysic Lite 1.6.13` (+ `CreativeCore 2.13.59`, **клиент-онли** — безопаснее `ItemPhysic Full 1.8.19`), `Sodium Dynamic Lights neoforge-1.21.1-1.0.10` (+ `Sodium Options API 1.0.10`, `TxniLib 1.0.24` — ветка под `Sodium 0.6.13`!), `Sound Physics Remastered neoforge-1.21.1-1.5.5` (beta), `[ETF] Entity Texture Features 7.2.11-neoforge-1.21`.
  - **Опционально:** `Sodium Extra 0.6.0`, `Fusion (Connected Textures) 1.3.20` (нативный NeoForge, `All Rights Reserved`), `[EMF] 3.3.17`, `Reese's Sodium Options 1.8.0-beta.4`, `Crash Assistant 1.11.12` (только QA), `spark 1.10.124` (только QA).
  - **Не нужен:** `ItemPhysic Full 1.8.19`, `Presence Footsteps` (нет NeoForge 1.21.1), `AmbientSounds 6`, `RyoamicLights`, `Sodium Dynamic Lights 2.0.2` (под новую ветку/`TxniLib 2.x`).
- **Context Mode:** локальный `context-mode` установлен в системе для Codex, но в текущей сессии Antigravity MCP `ctx_*` недоступны; чтение файлов и проверка метаданных выполнены локально без передачи кода/логов во внешние сервисы анализа.
- **Остановка:** `WAITING_FOR_APPROVAL`. Никакие новые моды не устанавливались до одобрения владельца.

---

## E-R01 · Минимальный профиль (7 клиент / 3 сервер), разбор `GL_INVALID_OPERATION` и совместный вход 2 клиентов

**Статус:** `APPROVED` (шейдеры выключены по умолчанию — воспроизводимая база v1) · **01.01.2027** · **Ветка:** `feature/modpack-research`

### Артефакты и ссылки
- Подбор и таблица кандидатов: [docs/modpack/candidates.md](../modpack/candidates.md) (`6ecd2e1`)
- Поэтапные прогоны `stage0–stage3` + `stage3_c_rigs`: [docs/modpack/test-profile-report.md](../modpack/test-profile-report.md) (`dec5fb8`)
- Воспроизводимый профиль (без JAR): [docs/modpack/profile/README.md](../modpack/profile/README.md), [manifest.json](../modpack/profile/manifest.json), [config/client](../modpack/profile/config/client), [config/server](../modpack/profile/config/server), [options.txt.template](../modpack/profile/options.txt.template)
- Примечание: базовый коммит до текущего checkpoint — `dec5fb8`; хэш коммита этой передачи смотри в `git log -n 1` на ветке `feature/modpack-research`.

### Что сделано в этом шаге (без повторения `stage0–stage3`)

1. **Диагностика `GL_INVALID_OPERATION` при `MakeUp-UltraFast-9.6c.zip`:**
   - Проверен контекст ошибки в `stage3_groupC_on/client/logs/latest.log` и `debug.log`: однократный вызов `GlDebug id=1282, source=API, type=ERROR, severity=HIGH, message='GL_INVALID_OPERATION error generated. <texture> is not a valid texture name.'` на `Thread-8` сразу после перезапуска `ChunkBuilder` и сообщения `Lithium Cached BlockState Flags are disabled!`.
   - Загружена и проверена по `SHA-512` альтернатива `ComplementaryReimagined_r5.10.1.zip` (`567 666` B, `SHA-256: f40440916515ce17ce51f86a974b3fcbf40b29a776138ab2d31d3a2a6cc5a928`, тестовая фикстура, не часть сборки).
   - **Ключевой вывод (подтверждён в `coop_2p`):** `ComplementaryReimagined_r5.10.1.zip` выдал **точно такой же однократный `GlDebug id=1282`**, тогда как `CitadelP2` (те же 7 модов, `enableShaders=false`) завершился с **`0` ошибок OpenGL**. Значит, проблема **не** специфична для `MakeUp-UltraFast-9.6c.zip`, а возникает один раз при старте шейдерного пайплайна `Iris 1.8.12 + Sodium 0.6.13` на NVIDIA `OpenGL 4.6.0` (драйвер `621.40`).
   - Профиль оставлен с безопасным дефолтом **`enableShaders=false`** в [iris.properties](../modpack/profile/config/client/iris.properties); наличие/отсутствие видимых пиксельных дефектов передано на визуальную проверку тестировщикам (и на перепроверку с будущим собственным шейдер-паком `B-R05B`).

2. **Один короткий совместный вход двух клиентов (`coop_2p`, `127.0.0.1:25670`):**
   - **Выделенный сервер** (`lastcitadel-0.1.0.jar` A+B + 3 мода группы A): старт `14.34 с` (`Done (1.151s)!`), пик RAM `1265.6 MB`, `Last Citadel lobby ready structure=lastcitadel:citadel/tidewatch spawn=Point[x=0, y=83, z=-24] markers=21 chunks=130`.
   - **Одновременное подключение:** `CitadelP1` (7 модов, шейдеры **ВКЛ** `ComplementaryReimagined_r5.10.1.zip`, пик RAM `1664.4 MB`) и `CitadelP2` (7 модов, шейдеры **ВЫКЛ**, пик RAM `1552.9 MB`) → сервер зафиксировал `There are 2 of a max of 4 players online: CitadelP1, CitadelP2`.
   - **TPS с 2 игроками:** `Overall: 20.000 TPS (17.617 ms/tick)`, `lastcitadel:tidewatch: 20.000 TPS (1.129 ms/tick)`, `lastcitadel:arena: 20.000 TPS (0.019 ms/tick)`.
   - **Обмен LastCitadel:** оба клиента получили `Last Citadel snapshot ACK protocol=1 result=OK partySize=1`; `CitadelP1` увидел `CitadelP2 присоединился к игре`.
   - **Ошибки:** сервер — `0` реальных (только `Connection reset` при закрытии окна при остановке); `CitadelP2` — `0` реальных; `CitadelP1` — `1` однократный `GlDebug id=1282` (см. выше). Попутно исправлен тестовый параметр `simulationDistance:4` → `6` в `options.txt.template` (минимум клиента `[5:33]`).

3. **Воспроизводимый профиль:** сохранены манифест с полными `SHA-256`/`SHA-512` и официальными ссылками Modrinth/Maven, чистые клиентские и серверные конфиги и короткая инструкция запуска для двух тестировщиков. Чужие JAR и шейдер-паки в Git не добавлялись, `build.gradle` и ветки A/B/`main` не затрагивались.

### Про `CONTEXTMODE`
Локальный `context-mode` установлен в системе для Codex (`D:\Roblox\DeveloperTools\ContextMode\bin\context-mode.ps1`), но в текущей сессии Antigravity инструменты `ctx_*` не смонтированы как MCP-сервер. Все файлы и логи читались локально без передачи кода/логов во внешние сервисы анализа.

### Что НЕ проверено (передаётся двум тестировщикам)
- Визуальные пиксели **карты, 3D-декора, HUD (`PartyScreen`/`CombatHud`), шрифтов и шейдеров (ВКЛ/ВЫКЛ)** — неинтерактивная оболочка Windows не даёт снять скриншот (`CopyFromScreen`: `The handle is invalid`) и не передаёт клик `G` → «Войти в цитадель» в GLFW.
- Фактический вход обоих игроков в `lastcitadel:tidewatch` (оба оставались в `minecraft:overworld`) и проверка отсутствия падения голода внутри Цитадели.
- Полный плейтест, замеры FPS и проверка всех способностей (по условиям владельца не выполнялись).

### Статус и следующие решения (`WAITING_FOR_APPROVAL`)
- **Остановка на `WAITING_FOR_APPROVAL`.** Дальнейшие работы (включая опциональные моды, `Sodium 0.8.13 + Iris 1.8.14-beta.1` или интеграцию в `A-R07`) не начинаются до явного ответа владельца после короткой ручной проверки тестировщиками по [profile/README.md](../modpack/profile/README.md).
