# B-R05 · мастерская ночи

[Показ](../../docs/handoff/b-r05/README.md) · [Применение в A](../../docs/handoff/b-r05/integration.md) · [Проверки](../../docs/handoff/b-r05/checks.md)

## Проверка готовой поставки без игры

Из корня B запустите `python -B art/tide_night/review/verify.py` (Python 3.10+). Скрипт проверяет контрольные суммы показа, исходников и двух архивов Iris, сверяет таблицу кадров с журналом и проверяет каждый старый файл шейдера. Потребуются файлы репозитория, включая исходный Grey Noon. Для сверки с необработанными PNG на машине B есть отдельная проверка ниже.

[Общий пакет Iris](shaderpacks/LastCitadel-GreyNoon-0.2-TideNight-1.0.zip) совпадает с пакетом из `night-iris`. Он хранится отдельно от JAR и от исходного Grey Noon. Скрипт `pack.py` не перезаписывает существующий ZIP.

## Состав

- [Небо](sky.mjs) генерирует оригинальную сферическую развёртку 4096 × 1152 с зерном `0x4a2966b`, лунным рельефом и звёздами. На отдельной копии `node art/tide_night/sky.mjs` воспроизводит [PNG](../../src/main/resources/assets/lastcitadel/textures/environment/tide_night.png) по пути ресурса. Скрипт записывает файл по пути ресурса. Для проверки готовой поставки запускать его не требуется. Внешних изображений нет.
- [TideNight и NightSky](../../src/main/java/dev/lastcitadel/client/combat/night) регистрируют эффект для клиента. Вход по `effects` и ключу измерения. Луна и звёзды вращаются с направлением взгляда, без параллакса при ходьбе. Карта света остаётся до штатных поправок ночного зрения, темноты и пользовательской яркости.
- [Сборщик Iris](iris/pack.py) принимает только закреплённый Grey Noon 0.2. `python art/tide_night/iris/pack.py build/BR05/shader` создаёт ZIP в новой папке на чистой копии. Меняются копии точек входа внутри `shaders/tidewatch/`, локальные включения и одна запись в таблице измерений. [Условия использования](iris/NOTICE.md).
- [Мастерская](review/) подключается через отдельный Gradle init script. Камеры, временный тип измерения, билеты чанков, маршруты и смена проб освещения существуют только в ней. Не копируйте эту папку в мод или клиент.

## Условия повтора съёмки

Для проверки и просмотра B-R05 повторный запуск клиента не нужен. Следующие команды предназначены для отдельного графического сеанса на dev-стенде. `Screenshot.takeScreenshot` читает framebuffer, но сам `runClient` может открыть окно и забрать фокус. На рабочем столе владельца не запускать без предварительно согласованного окна проверки.

Запуск из корня ветки B на Windows, JDK 21, заполненный кэш Gradle, Python 3.12. Для выпуска кадров дополнительно нужны `Pillow` и `imageio-ffmpeg`. Используйте отдельную рабочую копию со свободным каталогом `build/BR05`. Не запускайте `clean` в рабочей копии с утверждёнными экспортами.

1. В `build/QA-B02` нужны закрытые мастерская `Tidewatch` и внешний `Tidewatch-A` с Вратами из `4a2966b`. Если каталогов нет, [порядок восстановления из Git](../tide_gate/README.md) и [хеши поставки](../../docs/handoff/qa-b02/tidewatch-a.sha256). Для B-R05 оба источника только читаются.
2. Нужны Git-объекты `4a2966b34054ce3561e6a5e370bdf799a012616c` и `f62d3066d036b3899c161942d36c2f1a741d4366`. У A берутся три JSON для локальной фикстуры. Проверка [prepare.py](review/prepare.py) останавливает запуск при несовпадении экспортов или исходных параметров типа.
3. [Манифест E](review/profile.sha256) фиксирует 13 зависимостей, 14 конфигураций, 2 ресурс-пака и архив шейдера из согласованного клиента. Его JAR LastCitadel не копируется. На его месте загружается текущий B через ModDev. В тесте используются отдельные папки `build/BR05/view-<имя>`, при повторном имени подготовка остановится.
4. На Windows в PowerShell 5.1 или новее можно определить следующую функцию. В переменной `$client` укажите каталог эталонного клиента. Команды не пишут в него.

```powershell
$env:PYTHONUTF8 = '1'
$env:PYTHONDONTWRITEBYTECODE = '1'
$client = 'D:\LastCitadel-Coop-Ready-0.1.0-coop.1\client'
function Invoke-TideCapture([string]$name, [string]$profile, [int]$time, [string]$flags) {
    $parts = $flags.Split(' ', [StringSplitOptions]::RemoveEmptyEntries)
    python art/tide_night/review/prepare.py $name --client $client --profile $profile --time $time @parts
    if ($LASTEXITCODE) { throw "prepare $name" }
    $line = ".\gradlew.bat --offline --no-configuration-cache --max-workers=3 " +
        "-I art/tide_night/review/review.gradle -Ptrial=$name -Pprobe=br05 -Pplayer=TideReview " +
        "-Pfixture=false -PclientDir=build/BR05/view-$name runClient > build\BR05\$name.log 2>&1"
    cmd.exe /d /c $line
    if ($LASTEXITCODE) { throw "runClient $name" }
}
```

Съёмка идёт последовательно. Камера ждёт загрузки геометрии и сверяет позицию, угол, время, состояние Iris и видимость Врат. Взяты настоящие кадры рендера `Screenshot.takeScreenshot`, 1600 × 900. HUD скрыт только для съёмки. Выбор `--study` в одной сессии обновляет палитру A → B → C между проходами по [списку камер](review/cameras.txt). В `--paths` коллизии проверяет [Routes](review/camera/Routes.java), отдельный от полёта камеры тест.

```powershell
$views = 'square street harbour inn hearth patrons yard hall gate moon wharf tavern alley taproom lights'
$control = '--only square harbour yard'
Invoke-TideCapture e-dusk01  e-off  12600 "--paths --only $views"
Invoke-TideCapture e-cloud01 e-grey 12600 "--only $views"
Invoke-TideCapture e-noon01  e-grey 18000 '--only square harbour inn yard hall moon'
Invoke-TideCapture e-dim01   e-off  18000 '--only square harbour inn yard hall moon'
Invoke-TideCapture night-off  e-off  18000 "--night --paths --echo --trip --only $views roofs stairs"
Invoke-TideCapture night-iris e-grey 18000 "--night --routed --paths --echo --trip --only $views roofs stairs"
Invoke-TideCapture night-stock e-grey 18000 '--night --trip --only square harbour gate'
Invoke-TideCapture palettes plain 18000 '--study --only square street harbour tavern hearth yard hall alley'
Invoke-TideCapture control-bare bare 18000 $control
Invoke-TideCapture control-packs plain 18000 $control
Invoke-TideCapture control-iris off 18000 $control
Invoke-TideCapture control-grey grey 18000 $control
```

## Проверка и альбом

Сначала собрать эталонный ZIP в `build/BR05/shader` из раздела «Состав». Выполнять [audit.py](review/audit.py) через локальный `ctx_execute` для обработки журналов. Вызов без `--doc` пишет протокол в каталог показа. Для сверки новой съёмки ниже используется отдельная папка. Фазы NPC, воды и VFX зависят от тика и скорости клиента, поэтому хеши пересъёмки могут отличаться.

```powershell
$review = 'build/BR05/album'
New-Item -ItemType Directory -Path $review
Copy-Item docs/handoff/b-r05/index.html $review
python art/tide_night/review/album.py --doc $review --encode
python art/tide_night/review/audit.py --doc $review --check-album
python art/tide_night/review/album.py --doc $review --standalone build/BR05/TideNight.html
```

Для отдельного HTML из **готовых кадров** достаточно Python без дополнительных библиотек. Из корня репозитория запустите `python art/tide_night/review/album.py --standalone TideNight.html`. Локальный файл работает без сети. Ссылки на WebP в Markdown остаются независимыми от HTML.

## Проверка по файлам стенда

Выполняйте команды, которые читают журналы, в локальном `ctx_execute`. Для уже записанных прогонов с заполненным `build/BR05` можно запустить `python -B art/tide_night/review/audit.py --check-album` из корня B. Скрипт проверяет в том числе SHA-256 исходных PNG, параметры камер, последовательность кадров, возвращение из обычного мира, наборы модов, ресурс-паки, маршруты и соответствие тестовых JSON исходникам A. При успехе он заново записывает `evidence.txt`. Чтобы оставить протокол публикации неизменным, передайте `--doc` с путём к **копии** каталога показа.

Для независимой сверки таблиц маршрутов с Iris 1.8.12 используйте [CheckIris.java](review/CheckIris.java) на JDK 21. Команда берёт библиотеки уже завершившегося прогона и вызывает только разбор таблицы измерений. Игра и окно не запускаются.

```powershell
$dev = 'build/BR05/out/moddev'
$iris = 'build/BR05/view-night-iris/mods/iris-neoforge-1.8.12+mc1.21.1.jar'
$libs = Get-Content -Encoding UTF8 "$dev/clientLegacyClasspath.txt"
$cp = (@($iris) + $libs + @("$dev/artifacts/neoforge-21.1.269.jar")) -join ';'
$grey = 'art/knell/noon/shaderpacks/LastCitadel-GreyNoon-0.2.zip'
$night = 'art/tide_night/shaderpacks/LastCitadel-GreyNoon-0.2-TideNight-1.0.zip'
java '-Djava.awt.headless=true' -cp $cp art/tide_night/review/CheckIris.java $grey $night
```

Метод `ShaderPack.parseDimensionMap` внутренний и проверен на закреплённой версии Iris. Проверка не входит в игру. Результат и границы проверки см. в [протоколе](../../docs/handoff/b-r05/checks.md).
