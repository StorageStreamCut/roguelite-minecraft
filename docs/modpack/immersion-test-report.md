# LastCitadel — Отчёт проверки групп погружения `I1` и `I2`

- **Агент:** E (`E-R03`)
- **Статус:** `WAITING_FOR_APPROVAL`
- **Ветка:** `feature/modpack-research`
- **Базовый профиль:** [profile/README.md](profile/README.md) (`APPROVED`, **не изменён**)
- **Отдельный manifest с `SHA-256`/`SHA-512` и хэшами конфигов:** [immersion-test-manifest.json](immersion-test-manifest.json)
- **Опциональные моды:** не добавлялись.

---

## 1. Группа `I1` — `PASS` (копия базы + 3 клиентских мода, сервер без изменений)

Состав (клиент): approved 7 модов (`enableShaders=false`) +
- `ItemPhysic Lite` `1.6.13` (`KyZkwHoQ`, `SHA-256: 6c062b12319daf72d156623b36b6acf4a9e0c999884b9301c7e2ffabd8d6b847`, `LGPL-2.1-only`)
- `CreativeCore` `2.13.59` (`Z1K0Wxbf`, `SHA-256: 680848c9288935d4458524b98bff0114dd46827e0938734dcb64190bb1b204cf`, `LGPL-3.0-only`)
- `Sound Physics Remastered` `neoforge-1.21.1-1.5.5` (`FzWntP3D`, `beta`, `SHA-256: b3c3e6b55b0783eb3f7adeabdc87c44454bf86b849fb9c0e2062952702c86b14`, `GPL-3.0-only`)

Сервер: **строго 3 одобренных мода** (`FerriteCore`, `ModernFix`, `Lithium`) + `lastcitadel-0.1.0.jar` — ни один мод `I1` на сервере **не требуется**.

### Фактические результаты `I1`
- Старт сервера: `22.52 с`, пик RAM `1308.6 MB`, `lastcitadel:tidewatch` готов (`markers=21 chunks=130`).
- Клиент вошёл, получил `Last Citadel snapshot ACK protocol=1 result=OK partySize=1`, пик RAM `1587.8 MB` (`Game took 29.008 s`).
- Игровая сцена на сервере: выдана `minecraft:torch`, заспавнен выпавший `minecraft:iron_sword`, воспроизведён `minecraft:block.anvil.land`.
- TPS сервера: `Overall: 20.000 TPS (22.062 ms/tick)`, `lastcitadel:tidewatch: 20.000 TPS (1.714 ms/tick)`.
- **Ошибки:** **`0` реальных** на клиенте и сервере (кроме ванильного `WARN` про `goat_horn.play` и `Connection reset` при закрытии окна), `0` `MixinApplyError`, `0` `GL_INVALID_OPERATION`.
- **Sound Physics Remastered (подтверждённый OpenAL EFX):**
  - `Reloading reverb parameters`
  - `OpenAL initialized on device OpenAL Soft on Головной телефон (EarPods)`
  - `EFX Extension recognized` → `Max auxiliary sends: 4` → `Aux slot 1..4 created` → **`EFX ready`**.
- **Сгенерированные конфиги (дефолт, хэши в `immersion-test-manifest.json`):**
  - `creativecore-client.json` (`23 B`): `{"maxGuiScale": 10}`
  - `itemphysiclite-client.json` (`308 B`): `rotateSpeed: 1.0`, `blockRequireOffset: snow, soul_sand, mud`
  - `sound_physics_remastered/`: `soundphysics.properties` (`enabled=true`, `attenuation_factor=1.0`, `reverb_gain=1.0`, `reverb_brightness=1.0`, `reverb_distance=1.5`, `block_absorption=1.0`, `occlusion_variation=0.35`), `occlusion.properties`, `reflectivity.properties`, `sound_rates.properties`.
  - *Важная деталь из конфига:* параметр `attenuation_factor` работает только в singleplayer или при установке `Sound Physics` на сервер; **реверберация, окклюзия и эхо работают только на клиенте.**
- **Не проверено вживую (из-за неинтерактивной сессии):** субъективное звучание эха в ушах и визуальное положение лежащего `iron_sword` на полу (и нет ли мигания от `Entity Culling`) — передать на 2-минутную проверку тестировщикам.

---

## 2. Группа `I2` — `BLOCKED` (недокументированная зависимость) + аудит `ETF`

Состав (клиент): approved 7 модов (`enableShaders=false`) +
- `Sodium Dynamic Lights` `neoforge-1.21.1-1.0.10` (`XI0WLXdn`, `SHA-256: d78002d50865db928fbf2c17c716ffcbbd6d33bff88aa1f0f3a04152a2665e25`)
- `Sodium Options API` `neoforge-1.21.1-1.0.10` (`lrsX3TMS`, `SHA-256: a6b9114615e2fff97e1a99fbf9fae17b87baacb26b69dde2f423867b5932bc02`)
- `TxniLib` `neoforge-1.21.1-1.0.24` (`M1CyD3Uu`, `SHA-256: 411e811a6a53a63c2716dbf71cd1167e3a98d000b884458759d6192720be3e18`, **6.28 MB**)
- `[ETF] Entity Texture Features` `7.2.11-neoforge-1.21` (`B3V6gc0V`, `SHA-256: 3fd1006be1b25f2d604f2bc4fba8defb3dfa2f40944503be719cd024d8d00553`)

### Что фактически остановило запуск `I2`
- Внутри **`sodiumoptionsapi-neoforge-1.0.10-1.21.1.jar`** (`META-INF/neoforge.mods.toml`) прописана **обязательная** зависимость, не указанная в Modrinth API:
  ```toml
  [[dependencies."sodiumoptionsapi"]]
  modId="reeses_sodium_options"
  mandatory=true
  versionRange="*"
  ```
- Клиент остановился в pre-loading phase: `Mod sodiumoptionsapi requires reeses_sodium_options any`.
- **Поскольку опциональные моды запрещено добавлять без одобрения, `Reese's Sodium Options` не устанавливался.**
- Дополнительные несоответствия метаданных внутри JAR:
  - `sodiumdynamiclights-neoforge-1.0.10-1.21.1.jar` внутри `neoforge.mods.toml` указывает `version="1.0.9"` (при имени файла `1.0.10`).
  - `sodiumoptionsapi-neoforge-1.0.10-1.21.1.jar` внутри `neoforge.mods.toml` указывает `license="LGPLv3"` (на Modrinth — `GPL-3.0-only`).
  - `txnilib-neoforge-1.0.24-1.21.1.jar` весит **6.28 MB** (заметно тяжелее самого `Sodium Dynamic Lights` — 299 KB).

### Фактический аудит пользы `ETF` для LastCitadel
Проверены оба тестовых JAR (`A+B` и `C`) и код рендереров:
- `optifine/`, `cem/`, `ctm/`, `cit/`, `.properties`: **`0` файлов** в обоих JAR.
- Единственное совпадение по `*_e.png` — `assets/lastcitadel/textures/block/inn/compass_e.png` (восточная грань **блока**, не emissive-карта сущности).
- Кастомные сущности/NPC/декор (`CourtRenderer`, `EncounterDecor`, `LandmarkRenderer`) рисуются напрямую через `RenderType.entityCutoutNoCull(id("textures/entity/" + name + ".png"))`, без OptiFine-механик и без ванильных `EntityModel`.
- **Вывод:** на текущем этапе **`ETF` НЕ даёт реальной пользы** собственным рендерам и текстурам LastCitadel. Рекомендация — **не включать** в текущий набор; вернуть к рассмотрению только если художник в `B-R05A` намеренно добавит OptiFine-формат `_e.png`/вариативные текстуры сущностей.

---

## 3. Предлагаемые решения (`WAITING_FOR_APPROVAL`)

1. **`I1` (`ItemPhysic Lite 1.6.13` + `CreativeCore 2.13.59` + `Sound Physics Remastered 1.5.5`):** прошёл чисто (`0` реальных ошибок, `EFX ready`, сервер не затронут). Рекомендую принять как **первое дополнение к тестовому профилю** после короткой ручной проверки звука/визуала предметов тестировщиками.
2. **`ETF 7.2.11`:** **отложить / убрать из первой очереди** (нет реальной пользы текущим рендерам LastCitadel).
3. **`Sodium Dynamic Lights 1.0.10`:** выберите один вариант:
   - **Вариант A:** разрешить добавить **`Reese's Sodium Options mc1.21.1-1.8.0-beta.4+neoforge`** (`orx6Yu4G`) только как обязательную зависимость `sodiumoptionsapi-1.0.10` и провести короткий прогон **только** `SDL + Sodium Options API + TxniLib + Reese's`.
   - **Вариант B:** **отказаться от `Sodium Dynamic Lights`** ради лёгкости сборки (без 3 доп. библиотек, beta `Reese's` и 6.28 MB `TxniLib`) и закрыть атмосферное освещение собственным шейдер-паком `B-R05B` / ванильными источниками света.
- **Основной одобренный профиль (`docs/modpack/profile/`) не изменялся** на шаге `E-R03` (обновлён отдельно на финальном шаге `E-R04` после решения владельца).

---

## 4. Финальный результат варианта A (`E-R04`, без обновления `Sodium` и `Iris`)

- **Почему связка `1.0.10` + `Reese's 1.8.0-beta.4` невозможна:** в `META-INF/neoforge.mods.toml` `reeses-sodium-options-1.8.0-beta.4+mc1.21.1.jar` жёстко указано `minecraft [1.20.4,1.21.1)` и `sodium [0.6.0-beta.2,0.6.0)`, а ветка `Reese's 2.x` требует `sodium >= 0.8.12`.
- **Проверенное решение:** актуальная ветка **`Sodium Dynamic Lights 2.0.2+1.21.1-neoforge` + `Sodium Options API 2.2.1+1.21.1-neoforge` + `TxniLib 2.1.0+1.21.1-neoforge`** (718 KB вместо 6.28 MB) убрала жёсткую зависимость от `Reese's` и содержит в байткоде multi-target миксины под `net.caffeinemc.mods.sodium.*` (`ArrayLightDataCache`, `FlatLightPipeline`, `LightDataAccess` — все 3 есть в `Sodium 0.6.13`).
- **Фактический прогон `group_SDL2_on_0613` (`13` клиент / `3` сервер, шейдеры выкл., полночь, факел и фонарь в руках):**
  - Старт сервера `20.27 с`, пик RAM `1305.7 MB`, `20.000 TPS (9.179 ms/tick)`.
  - Клиент вошёл (`Game took 23.442 s`), `ClientPeakMB: 1580.3 MB`, `snapshot ACK protocol=1 result=OK`, `EFX ready`, `TxniLib client ready`, `[LambDynLights] Initializing SodiumDynamicLights...`.
  - **`0` крашей, `0` `MixinApplyError`, `0` `GL_INVALID_OPERATION`, `0` серверных ошибок** (в логе клиента только штатные `WARN` про отсутствующие `me.jellysquid.mods.sodium.*`).
- Обновлённый профиль сохранён в [profile/README.md](profile/README.md) и [profile/manifest.json](profile/manifest.json).
