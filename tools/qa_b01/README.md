# QA-B01 · Выпуск карт

Исходники остаются на своих местах в [мастерской Tidewatch](../../art/tidewatch), на [улицах](../../art/knell/noon) и [во дворах](../../art/knell/approaches). Для выпуска нужны Python 3.12, nbtlib 2.0.4 с NumPy и исходная папка `0.1.0-coop.1`. Для игры Python и WorldEdit не требуются. Код не правит рабочие копии A или B, установленный клиент и существующие миры.

## Воспроизведение на ПК B

PowerShell из `D:\LastCitadel-B`. Выбирайте новую выходную папку, чтобы сохранить предыдущий результат.

```powershell
$env:PYTHONPATH = (Resolve-Path .tools\tidewatch\polish\python).Path
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:PYTHONUTF8 = '1'
python tools\qa_b01\export.py D:\LastCitadel-Coop-Ready-0.1.0-coop.1 build\QA-B01-review
$out = (Resolve-Path build\QA-B01-review).Path
python tools\verify_jar.py "$out\Run\mods\lastcitadel-0.1.0.jar"
python "$out\Combat\verify_maps.py" "$out\Run\mods\lastcitadel-0.1.0.jar" --slot 1
```

`export.py` принимает только исходный клиент и сервер с одинаковым JAR проверенного SHA. Он сверяет полный список контрольных сумм ресурсов, читает оба утверждённых манифеста, проверяет NBT, схемы Sponge v3 и сохранения Creative. Для каждой комнаты `battle.py` проверяет четыре поворота, площадки 3×3, входы, выходы, внутренние проходы и путь по полу до целей. `tidewatch.py` читает 180 чанков Anvil и сравнивает каждый блок с утверждённым островом с учётом трёх слоёв моря. Записанные архивы читаются повторно.

- `QA-B01-Combat.zip` — [интеграция для A](COMBAT.txt), кошелёк, сеть и код игры не меняются. Точные действия есть в `changes.json`. `stage_maps.py` собирает полный каталог ресурсов из проверенной раскладки A после `combine()` в новой папке. `verify_maps.py` проверяет результат на выходе сборки без nbtlib.
- `QA-B01-Run.zip` — [контрольная сборка](RUN.txt) только для одноразового мира на старом A-R03. Все классы взяты из исходного JAR побайтно. Геометрия лобби вынесена из JAR. Датапак совместимости требуется именно для старого способа размещения A.
- `Tidewatch.zip` — [самостоятельное сохранение](TIDEWATCH.txt). `Tidewatch-A.zip` — [альтернативные регионы](DIMENSION.txt) для нового загрузчика A в выделенном измерении. Способ установки выбирается один.

## Проверка с кодом A

Используйте **отдельную копию** объединённой рабочей сборки A+B на `332ad64` и `9898d1b` с четырьмя дворами, исходными регистрациями и Gradle 9.2.1. На ПК это копия `D:\LastCitadel\.tools\coop-p1\.tools\rc1\ab` без каталогов `build`, `run-*` и `.gradle`. Не запускайте проверку в каталоге сервера владельца. `smoke.gradle` на время вызова подаёт в `processResources` проверяемый JAR и изолирует dev-классы. Сверьте байты `build/classes/java/main` с проверяемым JAR. Пробные классы не должны в него попасть.

```powershell
$env:JAVA_HOME = (Resolve-Path 'D:\LastCitadel\.tools\jdk-21.0.13.1+2').Path
$env:Path = "$env:JAVA_HOME\bin;$env:Path"
$qa = 'D:\LastCitadel-B\tools\qa_b01'
$jar = 'D:\LastCitadel-B\build\QA-B01\Run\mods\lastcitadel-0.1.0.jar'
.\gradlew.bat --offline --no-configuration-cache --max-workers=2 -I "$qa\smoke.gradle" "-PmapTests=$qa\smoke" "-PmapJar=$jar" -Pfixture=false runGameTestServer
```

`MapExportTests` проверяет 2 048 планов, берёт реальные варианты маршрутов, ставит их через RoomLease, проверяет маркеры, высоты, повороты и состояния декора, затем дожидается снятия билетов. Для повторного запуска после прерванного теста используйте новый тестовый мир. В NBT отсутствует воздух. Блоки старой незавершённой расстановки могут перекрыть проход.

`MapTiming` измеряет тайм-аут в серверных тиках. GameTestServer выполняет тики ускоренно во время асинхронной загрузки чанков. Для замера нужен уже настроенный тестовый dedicated с EULA, в `run-server/server.properties` задайте `server-ip=127.0.0.1`, `server-port=0`, `white-list=true` и `level-name=QA_B01_Timing`. Применяется только к пустому локальному миру. Установите `Run/datapacks/QA-B01-test-only.zip` в `run-server/QA_B01_Timing/datapacks/` до запуска. Вместо последнего аргумента команды укажите `-PmapRealtime=true runServer`. Проверка последовательно размещает узлы с seed 2 и 10 в `lastcitadel:arena`, проверяет предел `rules.prepareTimeout()`, после освобождения обоих участков штатно завершает тестовый сервер.

[Результаты и передача A](../../docs/handoff/qa-b01/README.md)

## Восстановление из Git без coop.1

Для боевого набора достаточно Python 3.10+ без пакетов. [from_git.py](from_git.py) сверяет все 996 записей. Результат с `--out` — часть каталога ресурсов. В комплекте 19 NBT, 976 файлов assets и [каталог на 20 записей](../../docs/handoff/qa-b01/rooms.json). Не используйте вместо него старый каталог из `src/main`.

```powershell
python tools\qa_b01\from_git.py --out build\QA-B01-map-input
python tools\qa_b01\from_git.py --jar build\QA-B01\Run\mods\lastcitadel-0.1.0.jar
```

[world_from_git.py](world_from_git.py) использует Python 3.12, nbtlib 2.0.4 и NumPy. Исходные регионы и материалы берутся из Git. [Порядок и даты записей BR01](../../docs/handoff/qa-b01/br01-pack.json) нужны для точного SHA-256 встроенного пака после checkout. Без `--out` выполняется только сверка с [delivery.sha256](../../docs/handoff/qa-b01/delivery.sha256). Для записи используйте новый путь. Существующее сохранение скрипт не заменит.

```powershell
python tools\qa_b01\world_from_git.py --out build\QA-B01-input\Tidewatch
python tools\qa_b01\world_from_git.py --dimension --out build\QA-B01-input\Tidewatch-A
```

Первая команда даёт папку для `saves`. Вторая даёт альтернативные файлы для интеграции A. Не совмещать их в одном мире. Для воспроизведения исходного контрольного JAR по-прежнему требуется уже выпущенный базовый JAR coop.1 из поставки A. В репозитории B сохранены все картографические входы и обе описи JAR. Готовые сборочные архивы остаются локально.

## Съёмка в Minecraft

[Галерея](../../docs/handoff/qa-b01/screenshots.md) · [Фактические команды клиента, координаты и seed](../../docs/handoff/qa-b01/client.txt)

Для повторной съёмки нужны исходный `client` coop.1 и файлы готовой поставки в `build\QA-B01`. Из корня B с Java 21 и настроенным выше Python выберите **один** режим и свободный номер. На компьютере B номера Run 1, Survey 1 и Tidewatch 1–3 уже использованы.

```powershell
$mode = 'Run'    # Run, Survey или Tidewatch
$index = 4
$client = 'D:\LastCitadel-Coop-Ready-0.1.0-coop.1\client'
$qa = (Resolve-Path tools\qa_b01).Path
python "$qa\prepare_camera.py" $mode $index $client
if ($LASTEXITCODE -ne 0) { throw 'Проверьте входные файлы и номер сеанса' }
$jar = (Resolve-Path build\QA-B01\Run\mods\lastcitadel-0.1.0.jar).Path
if ($mode -eq 'Tidewatch') { $jar = "$client\mods\lastcitadel-0.1.0.jar" }
Push-Location build\QA-B01-view
try {
    .\gradlew.bat --offline --no-configuration-cache --max-workers=2 -I "$qa\camera.gradle" "-PcameraDir=$qa\camera" "-PmapJar=$jar" "-Pprobe=$mode" "-PclientDir=view-$mode$index" -Pplayer=MapReviewB -Pfixture=false -PshortRun=false runClient
} finally { Pop-Location }
```

- **Run** отправляет обычные запросы через ClientBridge, перемещает игрока к порталу в лобби и ждёт активного узла. Проверяет четыре блока на клиенте в слоте 1 и снимает HUD. Seed выдаёт игровой сервер. Весь бой не разыгрывается.
- **Survey** снимает детерминированную расстановку в чистом `lastcitadel:arena` через Plans и RoomLease. Применяется seed 15 для улиц и 11 для каждого двора. После съёмки камера дожидается освобождения пяти аренд. Здесь нет прохождения боевых целей.
- **Tidewatch** открывает распакованную копию самостоятельного мира с исходным модом coop.1 и встроенным паком. При первом открытии экспериментального сохранения Minecraft создаёт резервную копию в тестовой папке.

Съёмка 02.01 использовала пустой Gradle-проект с настройками объединённой сборки и размером окна 1280 × 720. Для воспроизведения `prepare_camera.py` копирует только Gradle-файлы B и wrapper в пустую папку при её отсутствии. Настройки размера для B задаёт `camera.gradle`. Файлы `main` поступают из выбранного JAR, за исключением упаковочного MANIFEST.MF. Код камеры компилируется отдельно в `dev`. Папка сеанса — `build/QA-B01-view/view-<режим><номер>`. Проверьте строки `QAB01 PHOTO` и отсутствие ошибок, одного кода завершения Gradle недостаточно. В Git оставляйте только отобранные WebP и контрольные суммы. Сырые PNG остаются под `build/`.
