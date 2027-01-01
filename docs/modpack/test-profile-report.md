# LastCitadel — Отчёт фактической проверки минимального тестового профиля

- **Агент:** E
- **Статус:** `WAITING_FOR_APPROVAL` (дополнение: разбор `GL_INVALID_OPERATION`, совместный вход 2 клиентов и воспроизводимый профиль — см. [profile/README.md](profile/README.md) и [agent-e.md](../handoff/agent-e.md))
- **Ветка:** `feature/modpack-research`
- **Назначение:** отдельный тестовый профиль (не production, Gradle и рабочие сборки A/B не менялись, чужие JAR в Git не добавляются)
- **Стенд:** Windows 10 (amd64) · Eclipse Temurin `OpenJDK 21.0.13.1+2` · Intel Core `i5-9600K` (6 ядер) · `NVIDIA GeForce GTX 1660` (OpenGL `4.6.0 NVIDIA 621.40`) · Minecraft `1.21.1` · NeoForge `21.1.269` (официальный установщик сервера `SHA-256: 055acc0e97ab089923f47359a3d1395e11a5e571fe152ace0af1f27745d3696c`)
- **Дата прогона:** 01.01.2027

---

## 1. Зафиксированный состав и контрольные суммы (manifest тестового профиля)

### 1.1. Одобренные моды (Modrinth API v2, `SHA-512` сверен при загрузке)

| Группа | Мод | Версия | Файл JAR | Размер (байт) | `SHA-256` | `SHA-512` сверен | Сторона в тесте | Ссылка |
|---|---|---|---|---:|---|:---:|---|---|
| **A** | FerriteCore | `7.0.3-neoforge` | `ferritecore-7.0.3-neoforge.jar` | 121 559 | `d87ea28262715ebff45b8a82d493e6b468e7a4521bc021df5d88302196d030a8` | ДА | Клиент + Сервер | [Modrinth](https://modrinth.com/mod/ferrite-core/version/x7kQWVju) |
| **A** | ModernFix | `5.29.2+mc1.21.1` | `modernfix-neoforge-5.29.2+mc1.21.1.jar` | 633 044 | `6158bb73d1bd055d8266e577e8e8507cfcb345c2608fee82fab985b9fc69fb2d` | ДА | Клиент + Сервер | [Modrinth](https://modrinth.com/mod/modernfix/version/sKWZJdbL) |
| **A** | Lithium | `mc1.21.1-0.15.4-neoforge` | `lithium-neoforge-0.15.4+mc1.21.1.jar` | 774 220 | `488f33216030c1cb0baa33e59de3d657d08d5795a6c2080c8c8bbbc133fc8757` | ДА | Клиент + Сервер | [Modrinth](https://modrinth.com/mod/lithium/version/DDUrRVCA) |
| **B** | Sodium | `mc1.21.1-0.6.13-neoforge` | `sodium-neoforge-0.6.13+mc1.21.1.jar` | 1 162 994 | `7acd7af2ef75ec883a6872c17494ead65e38025151eb08a1d60e36d34377f403` | ДА | Только клиент | [Modrinth](https://modrinth.com/mod/sodium/version/Pb3OXVqC) |
| **B** | ImmediatelyFast | `1.6.16+1.21.1-neoforge` | `ImmediatelyFast-NeoForge-1.6.16+1.21.1.jar` | 367 825 | `ba544000076d6c142c8a166f9b6319e3344223ca93265538ded6f48d67a98e21` | ДА | Только клиент | [Modrinth](https://modrinth.com/mod/immediatelyfast/version/I578nxbz) |
| **B** | Entity Culling | `1.12.3` | `entityculling-neoforge-1.12.3-mc1.21.1.jar` | 1 526 850 | `a56939ac00f863e561c6e366561ccab75c30456ec35d15ecf754e5a6fa9571c4` | ДА | Только клиент | [Modrinth](https://modrinth.com/mod/entityculling/version/pp9lpd91) |
| **C** | Iris Shaders | `1.8.12+1.21.1-neoforge` | `iris-neoforge-1.8.12+mc1.21.1.jar` | 2 438 548 | `3e3f94d2d5cdcb8145c4385d521974aa2d8669b2cc212351f70cf06488182e83` | ДА | Только клиент | [Modrinth](https://modrinth.com/mod/iris/version/t3ruzodq) |

**Встроенные (Jar-in-Jar) модули, фактически загруженные в рантайме:**
- Внутри `entityculling-neoforge-1.12.3-mc1.21.1.jar`: `transition`, `trender`.
- Внутри `sodium-neoforge-0.6.13+mc1.21.1.jar`: `fabric_renderer_api_v1` (`3.4.0+9c40919e19`), `fabric_api_base`, `fabric_rendering_data_attachment_v1`, `fabric_block_view_api_v2`.

**Опциональные моды, GeckoLib/AzureLib и dev-инструменты:** не устанавливались.

### 1.2. Тестовые сборки LastCitadel и временная фикстура шейдер-пака (только копии в изолированной папке)

| Артефакт | Назначение | Размер (байт) | `SHA-256` | Примечание |
|---|---|---:|---|---|
| `lastcitadel-0.1.0.jar` (A+B, из `D:\LastCitadel\build\libs`) | Основной прогон `stage0..stage3` | 20 649 963 | `73dd15fb798410920e9c629e51c16fa4ddd7fc5e3c03595c11596a2d55e1d67a` | `Core: 3fdd8a8` (A-R04 `PlayerFoodMixin`, A-R05), `Gameplay: 4941b54`, 451 модель блоков, 92 GUI-текстуры |
| `lastcitadel-0.1.0.jar` (C, из `D:\LastCitadel-C\build\libs`) | Проверка анимаций `C-R05` (`stage3_c_rigs`) | 5 334 392 | `2b4f2e453ed45f0d308a72b63dfc3914fda3da2fb623beb23804b50194af9675` | 37 нативных анимаций в `neoforge/animations/entity/classes/` |
| `MakeUp-UltraFast-9.6c.zip` (временная фикстура) | Проверка компиляции Iris | 407 003 | `b1b83cf7a1f9ee2634c7b33da49417375fae14007bd6dd47cc51c0dae8ca23cd` | **Не** входит в сборку; заменится на собственный шейдер-пак `B-R05B`. `SHA-512` сверен с [Modrinth](https://modrinth.com/shader/makeup-ultra-fast-shaders/version/ymrhTBZ7) |

---

## 2. Фактические результаты по этапам (от базы к группам A → B → C)

Идентичные настройки: сервер `127.0.0.1` (`online-mode=false`, loopback, `-Xmx2G -Xms1G`, `view-distance=6`, `simulation-distance=4`, `difficulty=normal`); клиент `1280×720`, `guiScale:2`, `renderDistance:8`, `simulationDistance:6`, `enableVsync:false`, `maxFps:260`, `lang:ru_ru`, `-Xmx3G -Xms1G`.

### 2.1. Изолированный прогон выделенного сервера (без клиентов)

| Этап | Моды на сервере | Старт (общ. / `Done`) | Пик RAM | TPS (пустой) | Ошибки |
|---|---|---:|---:|---|---:|
| `stage0_baseline` | только `lastcitadel` | `20.73 с` / `7.249 с` | `1145.3 MB` | `20.000` (`3.518 ms/t`) | `0` |
| `stage1_groupA` | `lastcitadel` + Group A (3 мода) | `18.02 с` / `5.426 с` | `1299.8 MB` | `20.000` (`5.929 ms/t`) | `0` |

### 2.2. Сквозной прогон клиент + живой выделенный сервер

| Этап | Моды клиента / сервера | Сервер старт / пик RAM | Клиент готов (`Game took`) / пик RAM | Вход `ModpackQA` | Ошибки клиента | Ошибки сервера |
|---|---|---:|---:|:---:|---|---|
| `stage0_baseline` | 0 / 0 | `39.79 с` / `1344.6 MB` | `21.58 с` / `1686.4 MB` | ДА (`overworld`) | `0` | `0` *(кроме `Connection reset` при остановке)* |
| `stage1_groupA` | A (3) / A (3) | `28.41 с` / `1308.3 MB` | `68.28 с` (`53.848 с`) / `1205.3 MB` | ДА (`overworld`) | `0` | `0` |
| `stage2_groupB` | A+B (6) / A (3) | `24.31 с` / `1278.2 MB` | `32.96 с` (`33.967 с`) / `1663.9 MB` | ДА (`overworld`) | `0` | `0` *(кроме `Connection reset` при остановке)* |
| `stage3_groupC_off` | A+B+C (7, шейдеры выкл.) / A (3) | `18.01 с` / `1329.7 MB` | `21.21 с` (`22.236 с`) / `1766.1 MB` | ДА (`overworld`) | `0` реальных *(6 WARN про отсутствующие опциональные моды в Iris)* | `0` *(кроме `Connection reset` при остановке)* |
| `stage3_groupC_on` | A+B+C (7, `MakeUp-UltraFast`) / A (3) | `26.66 с` / `1289.8 MB` | `23.93 с` (`29.254 с`) / `1762.5 MB` | ДА (`overworld`) | **1 OpenGL `GL_INVALID_OPERATION`** *(только с `MakeUp`!)* | `0` *(кроме `Connection reset` при остановке)* |
| `stage3_c_rigs` *(ClientOnly, JAR C)* | A+B+C (7, `MakeUp-UltraFast`) / — | — | `25.17 с` (`28.396 с`) / `1683.8 MB` | n/a (титул + ресурсы) | `0` реальных *(только 6 WARN про опциональные моды в Iris)* | — |

На всех серверных запусках лобби **`lastcitadel:tidewatch`** корректно инициализировалось (`structure=lastcitadel:citadel/tidewatch spawn=Point[x=0, y=83, z=-24] markers=21 chunks=130`), а пустой инстанс `lastcitadel:arena` показал `20.000 TPS` (`0.006–0.013 ms/tick`).

---

## 3. Проверка ключевых зон (факт vs ограничение среды)

### 3.1. Голод (`A-R04` / `PlayerFoodMixin`)
- **Фактически проверено:** по `server/logs/debug.log` во всех серверных этапах (`stage0_baseline`, `stage1_groupA`, `stage3_groupC_on`):
  - `Mixing PlayerFoodMixin from lastcitadel.mixins.json into net.minecraft.world.entity.player.Player`
  - `MixinApplyError` и конфликтов с `Lithium` / `ModernFix` нет.
- **Не проверено в интерактиве:** `ModpackQA` подключался в `minecraft:overworld` (`foodLevel: 20, foodSaturationLevel: 5.0f`), но автоматический клик по кнопке входа в Цитадель (`G` → «Войти в цитадель») не сработал из неинтерактивной сессии PowerShell. Поведенческая проверка (`CitadelFood` внутри `lastcitadel:tidewatch` и возврат в обычный мир) остаётся за ручной проверкой тестировщиком.

### 3.2. Модели и анимации (`C-R04` / `C-R05`)
- **Фактически проверено:**
  - Атласы блоков (`4096×2048`), GUI (`1024×512`), частиц, тримов брони и 451 блочной модели `lastcitadel` собрались без `Missing model` и `Unable to resolve texture` на всех этапах.
  - В `stage3_c_rigs` (копия JAR ветки C) со всеми **7 модами** и активным пайплайном Iris `AnimationLoader` фактически загрузил **37 нативных анимаций** (`Loaded 37 entity animations`) без ошибок.
- **Что держать под контролем при ручной проверке:**
  - `entityculling.json` имеет `hitboxLimit: 50` и `renderNametagsThroughWalls: true` — проверить, что Проклятый король (≥ 5 блоков) и крупные 3D-декорации не исчезают по углам зрения, и при необходимости добавить ID в `entityWhitelist` / `tickCullingWhitelist`.

### 3.3. HUD и рендер (`R-UI` / `ImmediatelyFast` / `Sodium`)
- **Фактически проверено:**
  - `Sodium 0.6.13` успешно поднял контекст `NVIDIA GeForce GTX 1660 / OpenGL 4.6.0 NVIDIA 621.40` (с применением NVIDIA workarounds).
  - `ImmediatelyFast 1.6.16` автоматически определил `Iris 1.8.12` и включил режим совместимости: `Found Iris 1.8.12-snapshot+mc1.21.1-local. Enabling compatibility.`
  - `hud_batching: true` и `font_atlas_resizing: true` работают без крашей.
- **Не проверено визуально:** пиксельные скриншоты `PartyScreen`, боевого HUD `CombatHud`, шрифтов и `F3` FPS **не удалось снять** из-за неинтерактивной сессии Windows (`CopyFromScreen`: `The handle is invalid`, синтетический `F2` не доходит до GLFW). Визуальная приёмка остаётся обязательной в обычном графическом окне.

### 3.4. Шейдеры (`Iris 1.8.12`)
- **Фактически проверено:**
  - Iris определил `OpenGL 4.5+ DSA`, `i5-9600K`, `NVIDIA GeForce GTX 1660`.
  - В `stage3_groupC_off` (`enableShaders=false`) `0` ошибок GL и `0` реальных ошибок Iris.
  - В `stage3_groupC_on` (`enableShaders=true`, `MakeUp-UltraFast-9.6c.zip`, `Profile: medium`) пайплайн создался (`Creating pipeline for dimension minecraft:overworld`), но зафиксирован **1 реальный `OpenGL` error**:
    `id=1282, type=ERROR, severity=HIGH, message='GL_INVALID_OPERATION error generated. <texture> is not a valid texture name.'`
    Эта ошибка **отсутствует** в `stage0`, `stage1`, `stage2` и `stage3_groupC_off` — значит, она вызвана именно связкой с временным шейдер-паком `MakeUp-UltraFast-9.6c.zip`, а не самими модами `Sodium`/`Iris`.
  - Примечание: предупреждение `Shader rendertype_entity_translucent_emissive could not find sampler named Sampler2` есть **во всех** этапах, включая `stage0_baseline` (базовый NeoForge/vanilla).

---

## 4. Найденные реальные предупреждения/замечания совместимости

1. **`ModernFix` ↔ `Lithium` (некритично):**
   `Method overwrite conflict for getTemperature in modernfix-modernfix.mixins.json:perf.remove_biome_temperature_cache.BiomeMixin from mod modernfix, previously written by net.caffeinemc.mods.lithium.mixin.world.temperature_cache.BiomeMixin. Skipping method.`
   ModernFix корректно пропускает дублирующую оптимизацию в пользу Lithium. Для идеально чистого лога в тестовом конфиге можно задать `mixin.perf.remove_biome_temperature_cache=false` в `modernfix-mixins.properties` (пока оставлен дефолт).
2. **`Iris` ↔ `Sodium` (штатно):** `Force-disabling mixin 'features.render.world.sky.*' as rule 'mixin.features.render.world.sky' (added by mods [iris])`.
3. **`Iris` (штатно):** 6 `WARN` о невозможности загрузить необязательные compat-классы отсутствующих модов (`cable_facades`, `justdirethings`, `mekanism`, `immersiveengineering`) — не влияют на запуск.
4. **`FerriteCore` / `EntityCulling` (штатно):** `WARN` о `refmap` в `forgeclientdev`/`dev`-режиме — безвредно.
5. **`MakeUp-UltraFast-9.6c.zip` (тестовая фикстура):** `GL_INVALID_OPERATION` (см. п. 3.4).

---

## 5. Зафиксированные конфиги (`stage3_groupC_on`, значения по умолчанию + `iris.properties`)

| Файл конфига | Размер (байт) | `SHA-256` | Ключевые значения |
|---|---:|---|---|
| `iris.properties` | 307 | `2768ebf304fbe4ca2fe9ff4c52eef52de5d381ab48e91908871e11308899e9c1` | `allowUnknownShaders=false`, `colorSpace=SRGB`, `enableShaders=true`, `maxShadowRenderDistance=12`, `shaderPack=MakeUp-UltraFast-9.6c.zip` |
| `iris-excluded.json` | 31 | `4d3264b58c502afaeca3f44e8d2db0843c54b8ba957afd21a2d450fe10dafefb` | дефолт Iris |
| `sodium-options.json` | 686 | `445a55bccce87dd8467f3265d1572827e8778e873e3bb70290adf0bb8a811e96` | `always_defer_chunk_updates_v2: true`, `use_entity_culling: true`, `use_fog_occlusion: true`, `use_block_face_culling: true`, `use_no_error_g_l_context: true`, `cpu_render_ahead_limit: 3` |
| `sodium-mixins.properties` | 258 | `b627c4456e6fa0bc4b5f85e2f1cd949faedae3cb9afdaf2a5f52e6f3b6ae1f01` | дефолт (без оверрайдов) |
| `immediatelyfast.json` | 1 114 | `a6c9d147a51c9e432c5c74c00285cfc5ba8b6fa4a0c6686051a7168b158d0d7a` | `font_atlas_resizing: true`, `hud_batching: true`, `fast_text_lookup: true`, `fast_buffer_upload: true`, все `experimental_*` = `false` |
| `entityculling.json` | 2 248 | `4a6d510b7e0157027b1cf2022184567fd5387aa09d08db108cb0369ba371ddbe` | `safeMode: true`, `renderNametagsThroughWalls: true`, `tracingDistance: 128`, `hitboxLimit: 50`, `tickCulling: true` |
| `ferritecore-mixin.toml` | 1 603 | `1356f9d52b2dcb2afa5a593e53c286d9c1c3778a6f8b1cf761953b185b7dce78` | дефолт (`compactFastMap=false`, `useSmallThreadingDetector=false`, все дедупликации `true`) |
| `lithium.properties` | 267 | `6cf6f83720071fd1657c8e79b357caf68d40f410ae123e5f922483eb1d1d25be` | дефолт (148 опций, 0 оверрайдов) |
| `modernfix-common.toml` | 105 | `72ca2bcea2a9946a3a54842f14eff6f7b47d8fc96ef497c1b56406643b153fd7` | дефолт |
| `modernfix-mixins.properties` | 25 269 | `cec9e2eefcda1c8225c9143157b9a7646630e6a70e045509172190f74b912371` | дефолт (87 опций, 0 оверрайдов) |
| `transition.json` | 97 | `60420a41571a4658b91babfa2b47d6fefb7c1766eeea969f51ff98ab34c2431c` | дефолт (JiJ от Entity Culling) |
| `trender.json` | 47 | `0a282f3623f7f9443a1d10b5768865f69e58b74e000dcfb4f40399626b7a6124` | дефолт (JiJ от Entity Culling) |

---

## 6. Короткий чек-лист ручной проверки в интерактивном окне (перед переходом к опциональным модам)

Так как текущая агентная сессия неинтерактивна (не снимаются пиксели GPU-окна и не проходят клики по GLFW), для полного закрытия визуальной части владельцу или тестировщикам нужно выполнить 5-минутную проверку в профиле `stage3_groupC_off` / `stage3_groupC_on`:
1. Зайти в `lastcitadel:tidewatch` через `G` → «Войти в цитадель», убедиться, что **голод** не убывает и восстанавливается при выходе.
2. Сравнить **F3 FPS** в лобби и рядом с 3D-декором между `stage0_baseline`, `stage2_groupB` и `stage3_groupC_off`.
3. Проверить визуально `PartyScreen`, `CombatHud`, шрифты и прозрачность с `ImmediatelyFast` (`hud_batching: true`).
4. Покрутить камеру вокруг 3D-моделей/NPC/крупных объектов с `Entity Culling` (нет ли исчезновения геометрии).
5. Включить/выключить шейдеры `Iris` (при тесте `MakeUp-UltraFast` обратить внимание на `GL_INVALID_OPERATION` — позже перепроверить именно на собственном шейдер-паке `B-R05B`).

---

## 7. Статус: `WAITING_FOR_APPROVAL`

Готов по вашему решению:
- **Вариант 1:** принять минимальный набор (7 клиент / 3 сервер) как базовый кандидат тестового профиля после ручного визуального смоука (плюс решить, отключать ли `mixin.perf.remove_biome_temperature_cache` в `modernfix-mixins.properties` для чистого лога).
- **Вариант 2:** перейти к отдельной итерации по **одному** опциональному моду (например, `Sodium Dynamic Lights` + зависимости, либо `ETF`, либо `Sound Physics Remastered`, либо `spark` для замера TPS/FPS).
- Никакие изменения в `build.gradle`, рабочих сборках A/B или `main` не вносились.
