# Воспроизводимый тестовый профиль LastCitadel (7 клиент / 3 сервер)

- **Платформа:** Minecraft `1.21.1` · NeoForge `21.1.269` · Java `21` (Eclipse Temurin `21.0.13.1+2`)
- **Манифест версий, ссылок и `SHA-256`/`SHA-512`:** [manifest.json](manifest.json)
- **Статус:** `APPROVED` — зафиксированная воспроизводимая база (шейдеры выключены по умолчанию; не production; чужие JAR и шейдеры в Git не хранятся)

---

## 1. Состав профиля

| Группа | Мод | Версия | Сторона | `SHA-256` (первые 12 символов) | Официальная ссылка |
|---|---|---|---|---|---|
| A | FerriteCore | `7.0.3-neoforge` | Клиент + Сервер | `d87ea2826271...` | [Modrinth](https://modrinth.com/mod/ferrite-core/version/x7kQWVju) |
| A | ModernFix | `5.29.2+mc1.21.1` | Клиент + Сервер | `6158bb73d1bd...` | [Modrinth](https://modrinth.com/mod/modernfix/version/sKWZJdbL) |
| A | Lithium | `mc1.21.1-0.15.4-neoforge` | Клиент + Сервер | `488f33216030...` | [Modrinth](https://modrinth.com/mod/lithium/version/DDUrRVCA) |
| B | Sodium | `mc1.21.1-0.6.13-neoforge` | Только клиент | `7acd7af2ef75...` | [Modrinth](https://modrinth.com/mod/sodium/version/Pb3OXVqC) |
| B | ImmediatelyFast | `1.6.16+1.21.1-neoforge` | Только клиент | `ba544000076d...` | [Modrinth](https://modrinth.com/mod/immediatelyfast/version/I578nxbz) |
| B | Entity Culling | `1.12.3` | Только клиент | `a56939ac00f8...` | [Modrinth](https://modrinth.com/mod/entityculling/version/pp9lpd91) |
| C | Iris Shaders | `1.8.12+1.21.1-neoforge` | Только клиент | `3e3f94d2d5cd...` | [Modrinth](https://modrinth.com/mod/iris/version/t3ruzodq) |

Полные `SHA-256`, `SHA-512`, размеры, лицензии и прямые `cdn.modrinth.com` URL находятся в [manifest.json](manifest.json).

> **Жёсткая связка версий:** `Sodium 0.6.13` + `Iris 1.8.12` — **не обновлять по отдельности**.
> `modernfix-mixins.properties` не дублируется в Git (дефолт: 87 опций, 0 оверрайдов, проверенный `SHA-256: cec9e2eefcda1c8225c9143157b9a7646630e6a70e045509172190f74b912371`).

---

## 2. Короткая инструкция запуска (PowerShell, Windows)

### Шаг 1. Скачать и проверить 7 JAR по манифесту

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

### Шаг 2. Выделенный сервер (только 3 мода группы A + `lastcitadel-0.1.0.jar`)

1. Скачать официальный установщик [NeoForge 21.1.269](https://maven.neoforged.net/releases/net/neoforged/neoforge/21.1.269/neoforge-21.1.269-installer.jar) (`SHA-256: 055acc0e97ab089923f47359a3d1395e11a5e571fe152ace0af1f27745d3696c`).
2. Установить в пустую папку `C:\LC-TestProfile\server`:
   ```powershell
   java -jar neoforge-21.1.269-installer.jar --installServer
   ```
3. Скопировать в `server\mods\`:
   - актуальный `lastcitadel-0.1.0.jar` (сборка A+B);
   - только 3 мода группы A: `ferritecore-7.0.3-neoforge.jar`, `modernfix-neoforge-5.29.2+mc1.21.1.jar`, `lithium-neoforge-0.15.4+mc1.21.1.jar`.
4. Скопировать [config/server](config/server) в `server\config\`, а `server.properties.example` → `server\server.properties` (для локального теста `127.0.0.1:25670` можно временно указать `online-mode=false`, **не открывать порт наружу**).
5. Прочитать и принять [Minecraft EULA](https://aka.ms/MinecraftEULA) в `server\eula.txt` (`eula=true`).
6. Задать в `user_jvm_args.txt`: `-Xmx2G` и `-Xms1G`, затем запустить `.\run.bat`. Остановка — командой `stop`.

### Шаг 3. Клиент (все 7 модов + `lastcitadel-0.1.0.jar`)

1. Создать отдельный профиль `1.21.1 / NeoForge 21.1.269 / Java 21` в вашем лаунчере (не поверх рабочих `run-client` A/B).
2. Скопировать в `<instance>\mods\`:
   - **тот же** `lastcitadel-0.1.0.jar`;
   - все **7** JAR из `C:\LC-TestProfile\mods-all`.
3. Скопировать [config/client](config/client) в `<instance>\config\` (`iris.properties` по умолчанию: `enableShaders=false`).
4. При чистом профиле скопировать [options.txt.template](options.txt.template) → `<instance>\options.txt` (`simulationDistance:6` — не ставить `4`, минимум клиента `[5:33]`).
5. Для проверки шейдеров скачать временную тестовую фикстуру в `<instance>\shaderpacks\` (ссылки и хэши в `shader_fixtures_test_only` файла [manifest.json](manifest.json)) и переключить шейдер в меню `Iris` (позже заменить на собственный шейдер-пак `B-R05B`).

---

## 3. Короткая проверка двумя тестировщиками (без полного плейтеста)

1. Оба клиента (`Игрок 1` — шейдеры **ВКЛ**, `Игрок 2` — шейдеры **ВЫКЛ**) подключаются к одному выделенному серверу.
2. Открыть `G` → «Войти в цитадель» → проверить:
   - отображение карты `lastcitadel:tidewatch`, 3D-декора и NPC **у обоих игроков**;
   - отсутствие артефактов шрифтов, рамок и прозрачности в `PartyScreen` / `CombatHud` (`ImmediatelyFast`);
   - отсутствие пропадания моделей/крупных силуэтов при повороте камеры (`Entity Culling`);
   - поведение голода внутри Цитадели и возврат в обычный мир (`PlayerFoodMixin`);
   - есть ли заметные визуальные дефекты при активном шейдер-паке (включая проверку после появления `GlDebug id=1282` в логе).

---

## 4. Оставшиеся ограничения

- **Однократный `GlDebug id=1282` при включённых шейдерах (`Iris 1.8.12 + Sodium 0.6.13` на NVIDIA `OpenGL 4.6.0 / 621.40`):**
  воспроизводится **и** на `MakeUp-UltraFast-9.6c.zip`, **и** на `ComplementaryReimagined_r5.10.1.zip` (ровно 1 раз при инициализации рендера), **не** воспроизводится при `enableShaders=false`. Влияние на реальные пиксели требует визуальной проверки в интерактивном окне; также перепроверить позже на собственном шейдер-паке `B-R05B` (и при желании в отдельной итерации сравнить со связкой `Sodium 0.8.13 + Iris 1.8.14-beta.1`).
- **Некритичный `WARN` `ModernFix` ↔ `Lithium`:** `Method overwrite conflict for getTemperature` (ModernFix сам пропускает свой дублирующий миксин в пользу Lithium).
- **Нет пиксельных скриншотов из агентной сессии:** оболочка неинтерактивна (`CopyFromScreen`: `The handle is invalid`, синтетические `F2`/`G` не доходят до GLFW), поэтому визуальный осмотр карты, HUD, моделей и входа через `G` передаётся тестировщикам.
- **Проверка `C-R05` отдельно от A+B:** 37 нативных анимаций подтверждены на копии JAR ветки C (`stage3_c_rigs`), но в текущем тестовом JAR A+B (`73dd15fb...`) анимаций ещё нет (`Loaded 0 entity animations`).
- **Тестовые шейдер-паки не входят в сборку:** `ComplementaryReimagined` имеет `LicenseRef-Custom` (не перезаливать в Git); свой шейдер-пак проекта — задача `B-R05B`.
