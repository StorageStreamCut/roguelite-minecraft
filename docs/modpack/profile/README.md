# Воспроизводимый тестовый профиль LastCitadel v2 (13 клиент / 3 сервер)

- **Платформа:** Minecraft `1.21.1` · NeoForge `21.1.269` · Java `21` (Eclipse Temurin `21.0.13.1+2`)
- **Шейдеры по умолчанию:** **ВЫКЛ** (`enableShaders=false` в `config/client/iris.properties`)
- **Манифест версий, ссылок и `SHA-256`/`SHA-512`:** [manifest.json](manifest.json)
- **Статус:** `APPROVED` (финальный тестовый профиль v2; не production; работа по подбору модов завершена; чужие JAR и шейдеры в Git не хранятся)

---

## 1. Состав профиля

| Группа | Мод | Версия | Сторона | `SHA-256` (первые 12) | Ссылка |
|---|---|---|---|---|---|
| BASE_A | FerriteCore | `7.0.3-neoforge` | Клиент + Сервер | `d87ea2826271...` | [Modrinth](https://modrinth.com/mod/ferrite-core/version/x7kQWVju) |
| BASE_A | ModernFix | `5.29.2+mc1.21.1` | Клиент + Сервер | `6158bb73d1bd...` | [Modrinth](https://modrinth.com/mod/modernfix/version/sKWZJdbL) |
| BASE_A | Lithium | `mc1.21.1-0.15.4-neoforge` | Клиент + Сервер | `488f33216030...` | [Modrinth](https://modrinth.com/mod/lithium/version/DDUrRVCA) |
| BASE_B | Sodium | `mc1.21.1-0.6.13-neoforge` | Только клиент | `7acd7af2ef75...` | [Modrinth](https://modrinth.com/mod/sodium/version/Pb3OXVqC) |
| BASE_B | ImmediatelyFast | `1.6.16+1.21.1-neoforge` | Только клиент | `ba544000076d...` | [Modrinth](https://modrinth.com/mod/immediatelyfast/version/I578nxbz) |
| BASE_B | Entity Culling | `1.12.3` | Только клиент | `a56939ac00f8...` | [Modrinth](https://modrinth.com/mod/entityculling/version/pp9lpd91) |
| BASE_C | Iris Shaders | `1.8.12+1.21.1-neoforge` | Только клиент | `3e3f94d2d5cd...` | [Modrinth](https://modrinth.com/mod/iris/version/t3ruzodq) |
| I1 | ItemPhysic Lite | `1.6.13` | Только клиент | `6c062b12319d...` | [Modrinth](https://modrinth.com/mod/itemphysic-lite/version/KyZkwHoQ) |
| I1 | CreativeCore | `2.13.59` | Только клиент | `680848c92889...` | [Modrinth](https://modrinth.com/mod/creativecore/version/Z1K0Wxbf) |
| I1 | Sound Physics Remastered | `neoforge-1.21.1-1.5.5` (`beta`) | Только клиент | `b3c3e6b55b07...` | [Modrinth](https://modrinth.com/mod/sound-physics-remastered/version/FzWntP3D) |
| SDL2 | Sodium Dynamic Lights | `2.0.2+1.21.1-neoforge` | Только клиент | `9a8804982bf2...` | [Modrinth](https://modrinth.com/mod/sodium-dynamic-lights/version/4cI3bWuZ) |
| SDL2 | Sodium Options API | `2.2.1+1.21.1-neoforge` | Только клиент | `f7d9bf04eabb...` | [Modrinth](https://modrinth.com/mod/sodium-options-api/version/EmO1J3rE) |
| SDL2 | TxniLib | `2.1.0+1.21.1-neoforge` | Только клиент* | `2fd805fd2c7f...` | [Modrinth](https://modrinth.com/mod/txnilib/version/fqFbbxlH) |

> **Почему `SDL 2.0.2` вместо `1.0.10`:** у `sodiumoptionsapi-1.0.10` внутри JAR оказалась обязательная зависимость на `reeses_sodium_options *`, а у `reeses-sodium-options-1.8.0-beta.4` жёсткие диапазоны `minecraft [1.20.4,1.21.1)` и `sodium [0.6.0-beta.2,0.6.0)` (ветка `2.x` требует `sodium >= 0.8.12`). Ветка **`SDL 2.0.2 + Sodium Options API 2.2.1 + TxniLib 2.1.0`** убрала зависимость от `Reese's`, уменьшила `TxniLib` (`6.28 MB → 718 KB`) и содержит проверенные в байткоде миксины под `net.caffeinemc.mods.sodium.*` (**работает прямо на `Sodium 0.6.13` без обновления Sodium/Iris!**).
> *\*Примечание по серверу:* на странице Modrinth у `TxniLib 2.1.0` указан `server=required`, однако фактический запуск и вход на чистый 3-модовый сервер прошли без ошибок; если позже задействуются кастомные server-side пакеты SDL, может потребоваться установка `TxniLib` на сервер.
> **Исключены:** `ETF` (нет потребности текущим рендерам), `ItemPhysic Full` (заменён на `Lite`), `Reese's Sodium Options` (не нужен).
> `modernfix-mixins.properties` (дефолт, `SHA-256: cec9e2eefcda...`) и `sound_rates.properties` (62 KB дефолт, `SHA-256: 5162786fefb9...`) не дублируются в Git — генерируются автоматически.

---

## 2. Короткая инструкция запуска (PowerShell, Windows)

### Шаг 1. Скачать и проверить все 13 JAR по манифесту

```powershell
$prof = "docs\modpack\profile"
$dest = "C:\LC-TestProfile\mods-all"
New-Item -ItemType Directory -Force -Path $dest | Out-Null
$m = Get-Content "$prof\manifest.json" -Raw | ConvertFrom-Json
foreach ($mod in $m.mods) {
    $out = Join-Path $dest $mod.filename
    Invoke-WebRequest -Uri $mod.download_url -OutFile $out
    $h512 = (Get-FileHash $out -Algorithm SHA512).Hash.ToLower()
    $h256 = (Get-FileHash $out -Algorithm SHA256).Hash.ToLower()
    if ($h512 -ne $mod.sha512 -or $h256 -ne $mod.sha256) {
        throw "Hash mismatch: $($mod.filename)"
    }
    Write-Host "OK: $($mod.filename)"
}
```

### Шаг 2. Выделенный сервер (строго 3 мода `BASE_A` + `lastcitadel-0.1.0.jar`)

1. Установить [NeoForge 21.1.269](https://maven.neoforged.net/releases/net/neoforged/neoforge/21.1.269/neoforge-21.1.269-installer.jar) (`SHA-256: 055acc0e97ab089923f47359a3d1395e11a5e571fe152ace0af1f27745d3696c`) командой `java -jar neoforge-21.1.269-installer.jar --installServer`.
2. Скопировать в `server\mods\`: `lastcitadel-0.1.0.jar` + **только 3** файла `BASE_A` (`ferritecore`, `modernfix`, `lithium`).
3. Скопировать [config/server](config/server) → `server\config\`, `server.properties.example` → `server\server.properties`.
4. Принять [Minecraft EULA](https://aka.ms/MinecraftEULA) в `server\eula.txt` (`eula=true`).
5. В `user_jvm_args.txt`: `-Xmx2G`, `-Xms1G`. Запуск: `.\run.bat`, остановка: `stop`.

### Шаг 3. Клиент (все 13 модов + `lastcitadel-0.1.0.jar`)

1. Отдельный профиль `1.21.1 / NeoForge 21.1.269 / Java 21` (не поверх `run-client` A/B).
2. В `<instance>\mods\`: тот же `lastcitadel-0.1.0.jar` + все **13** JAR из `C:\LC-TestProfile\mods-all`.
3. В `<instance>\config\`: содержимое [config/client](config/client) (`iris.properties`: `enableShaders=false`, `sodiumdynamiclights-client.toml`: `mode = "REALTIME"`, `self = true`, `entities = false`).
4. В `<instance>\options.txt` (для чистого профиля): [options.txt.template](options.txt.template) (`simulationDistance:6`).

---

## 3. Короткая визуальная и звуковая проверка тестировщиками

1. Войти двумя клиентами на сервер → `G` → «Войти в цитадель» (`lastcitadel:tidewatch`).
2. **Dynamic Lights (шейдеры выкл.):** взять факел или фонарь в руку в тёмном помещении — проверить свечение вокруг игрока и отсутствие белых полос/мерцания. (При желании включить `entities = true` в `sodiumdynamiclights-client.toml` для света от горящих мобов.)
3. **Sound Physics Remastered:** проверить эхо/акустику в закрытых залах и таверне, отсутствие искажений или заиканий звука.
4. **ItemPhysic Lite:** выбросить предмет — проверить, что лежит естественно, не проваливается и не мигает с `Entity Culling`, подбор работает штатно.
5. **База:** читаемость `PartyScreen`/`CombatHud` (`ImmediatelyFast`), голод внутри Цитадели (`PlayerFoodMixin`).

---

## 4. Известные особенности и ограничения

- **Безвредные `WARN` `SDL 2.0.2`:** при старте выводятся `ClassNotFoundException` для старых пакетов `me.jellysquid.mods.sodium.*` (Embeddium/Sodium 0.5). Целевые классы `net.caffeinemc.mods.sodium.*` в `Sodium 0.6.13` присутствуют и подтверждены.
- **Безвредный `WARN` `ModernFix` ↔ `Lithium`:** `Method overwrite conflict for getTemperature` (ModernFix сам пропускает дублирующий миксин).
- **Шейдеры по умолчанию выключены:** при включении шейдеров на `Iris 1.8.12 + Sodium 0.6.13` + NVIDIA `621.40` ранее фиксировался однократный `GlDebug id=1282` (`GL_INVALID_OPERATION`) на сторонних шейдер-паках; перепроверить позже на собственном шейдер-паке `B-R05B`.
- **Интерактивные пиксели и звук:** в неинтерактивной агентной сессии Windows не снимаются скриншоты (`CopyFromScreen`: `The handle is invalid`), поэтому финальный визуальный/слуховой осмотр выполняют тестировщики.
