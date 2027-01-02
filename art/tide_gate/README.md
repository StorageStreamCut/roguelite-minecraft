# Врата прилива · QA-B02

Эта дельта подходит для двух закрытых копий [Tidewatch из QA-B01](../../tools/qa_b01/README.md). Фиксация исходного экспорта — `02c81ec39778750861f79bd0f9a74f10a4997410`. Игровая сборка использует новые блоки и клиентский рендер в том же моде `lastcitadel`. [Координаты и подключение ПКМ для A](INTEGRATION.md).

## Как получить мир из Git

Нужны JDK 21, Minecraft 1.21.1 и NeoForge 21.1.269. Для сборки копии на B использованы Python 3.12.10, nbtlib 2.0.4, NumPy 2.5.4 и zlib 1.3.1. В чистом окружении Python установите `nbtlib==2.0.4` и `numpy==2.5.4`. Если они уже лежат в `.tools/tidewatch/polish/python`, PowerShell принимает `$env:PYTHONPATH = (Resolve-Path .tools/tidewatch/polish/python).Path`. Команды выполняются из корня B с новыми выходными каталогами. Запускать игру для экспорта не нужно.

```powershell
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:PYTHONUTF8 = '1'
python tools/qa_b01/world_from_git.py --out build/QA-B02/from-git/Tidewatch
python tools/qa_b01/world_from_git.py --dimension --out build/QA-B02/from-git/Tidewatch-A
python art/tide_gate/apply_gate.py build/QA-B02/from-git/Tidewatch build/QA-B02/Tidewatch
python art/tide_gate/apply_gate.py build/QA-B02/from-git/Tidewatch-A build/QA-B02/Tidewatch-A
```

- **Tidewatch** — редактируемая мастерская Creative с `level.dat`, паком BR01 и `region/`. Открывать в копии клиентом с кодом QA-B02. Ресурсы старой мозаики сохранены для прочих карт.
- **Tidewatch-A** — альтернативный комплект для A под `dimensions/lastcitadel/tidewatch/region/` без `level.dat`. Биом и метаданные берутся из варианта QA-B01 для A. Эти файлы не устанавливают измерение и не меняют загрузчик.
- [apply_gate.py](apply_gate.py) сверяет каждый файл с [описью QA-B01](../../docs/handoff/qa-b01/delivery.sha256) и принимает только исходные 49 плиток в правильном порядке. Отдельно проверяются `PORTAL/kingdom` и начало координат. Структурное сравнение 180 чанков нормализует палитры секций с изменениями и исключает ровно одну добавленную запись блочной сущности. Остальные теги и состояния обязаны совпасть.
- [delta.json](delta.json) фиксирует две пары изменённых регионов, неизменные регионы и SHA-256 до и после. После записи скрипт повторно читает все файлы. Существующий выходной каталог, второе наложение и изменённый вход отклоняются. Не копируйте регионы в действующий мир. Для отката достаточно отбросить тестовую копию.

## Игровые исходники

| Путь | Назначение |
|---|---|
| [GameplayBootstrap](../../src/main/java/dev/lastcitadel/gameplay/GameplayBootstrap.java) и [TideGate](../../src/main/java/dev/lastcitadel/gameplay/TideGate.java) | Регистрация двух блоков, одной блочной сущности без тикера и проверка луча |
| [Astrolabe.java](../../src/main/java/dev/lastcitadel/client/combat/gate/Astrolabe.java) и [GateMesh.java](../../src/main/java/dev/lastcitadel/client/combat/gate/GateMesh.java) | 20 секторов, фаски, рельсы, пазы, инкрустация, огранка кристаллов. Геометрия постоянных деталей строится при создании рендера |
| [Beyond.java](../../src/main/java/dev/lastcitadel/client/combat/gate/Beyond.java) | Заглублённая сцена с принудительной перспективой. 15 ступеней, четыре пары опор, отмели, вода и туман |
| [Undertow.java](../../src/main/java/dev/lastcitadel/client/combat/gate/Undertow.java) | 13 колец по 80 секторов, 11 встречных лент, световая кромка, ореол и частицы с разными фазами |
| [TideGateRenderer.java](../../src/main/java/dev/lastcitadel/client/combat/gate/TideGateRenderer.java) | Только физический клиент. Глубина отсекает скрытые фрагменты. Часы мира с интерполяцией. Локальные эффекты не создают серверные сущности |
| [materials.mjs](materials.mjs) | Авторский детерминированный генератор пиксельных материалов, масок, знаков, модели задника и двух blockstates |

Готовые PNG и JSON хранятся в `src/main/resources/assets/lastcitadel/`. Из корня `node art/tide_gate/materials.mjs` пересобирает только эти семь файлов. Проверено на Node 26.13.0 без внешних пакетов. Текстуры используют `textures/entity/tide_gate/{current,inlay,spray}.png` и `textures/block/tide_gate/slate.png`. Исходные текстуры BR01 не подменяются. В шейдере и без него геометрия одна и та же.

## Художественное решение

Опорой для рамы стали компас, медные пояса и звёздные светильники самого зала. Между двумя направляющими проходит световой блик. У замкового камня он исчезает, оставляя знак полумесяца. Вода меняет отражения независимо от течения в арке. При движении камеры ступени перекрывают основание дальних опор, а боковой противовес выходит перед потоком.

| Изученный пример | На что обратил внимание |
|---|---|
| [Waygates · Elden Ring](https://eldenring.wiki.fextralife.com/Waygates) | Как тёмные уступы камня удерживают свет внутри проёма |
| [Portal · Path of Exile](https://www.poewiki.net/wiki/Portal) | Как яркая подвижная кромка позволяет оставить середину тёмной и читаемой |
| [The Undergarden · Ink Mushroom Bog](https://modrinth.com/mod/the-undergarden/gallery) | Как опереть арку на существующий рельеф и сохранить узнаваемый масштаб блока |
| [Hopo Better Ruined Portals](https://modrinth.com/mod/hopo-better-ruined-portals/gallery) | Как различить силуэт портала среди массивных опор с большого расстояния |
| [Immersive Portals · NeoForge](https://modrinth.com/mod/immersive-portals-neoforge/gallery) | Почему вид сбоку и перекрытие колонной убедительнее одного фронтального кадра |

Использованы только наблюдения. Модели, пиксельные узоры и алгоритмы течения созданы для Tidewatch. Изображения примеров, чужие модели и код порталов в поставку не входят. Для сравнения освещения взят утверждённый профиль Grey Noon 0.2.

## Тесты

```powershell
.\gradlew.bat --no-configuration-cache --max-workers=3 -I art/tide_gate/gametest.gradle -PtestCopy=review build runGameTestServer
python tools/verify_jar.py
```

[JUnit](../../src/test/java/dev/lastcitadel/gameplay/TideGateTest.java) проверяет перенос координат, границы эллипса и отбрасывание неверных попаданий. [GameTest](../../src/dev/java/dev/lastcitadel/gameplay/TideGateTests.java) ставит ключ и один нижний блок на отдельной площадке. Проверяет два доступных направления прицеливания, препятствие, заднюю грань, подмену материала и пропавший ключ. [gametest.gradle](gametest.gradle) выделяет новый каталог `build/QA-B02/server-<testCopy>`. Для повторного запуска задайте новое имя.

## Съёмка

[session.py](session.py) всегда копирует закрытую мастерскую `build/QA-B02/Tidewatch` в новый каталог. [camera.gradle](camera.gradle) подменяет только исходники dev-сеанса. [GateCamera](camera/GateCamera.java) проверяет опору, коллизии и 182 луча в загруженной игре. [GateFilm](camera/GateFilm.java) пишет цветовой буфер этого клиента в локальный FFmpeg. В JAR нет камеры, FFmpeg и тестов. Звук выключен в настройках копии. Видеофайлы не содержат аудиодорожку.

Для видео и упаковки нужен `imageio-ffmpeg`. На B использованы версия 0.8.2 и FFmpeg 9.0.2. Для профиля `noon` укажите каталог с [Iris](https://modrinth.com/mod/iris/version/t3ruzodq) и [Sodium](https://modrinth.com/mod/sodium/version/Pb3OXVqC) из [набора B-R02](../knell/noon/README.md). Сторонние JAR не поставляются. Сценарий копирует Grey Noon 0.2 и его настройки из Git в отдельный тестовый профиль. Профиль `plain` обходится без Iris и Sodium.

```powershell
function Invoke-TideGateCapture([string]$name, [string]$profile, [int]$factor) {
    $prep = @("art/tide_gate/session.py", $name)
    if ($profile -eq 'noon') { $prep += @("--shader", "--mods", ".tools/br02/noon01/mods") }
    python @prep
    if ($LASTEXITCODE) { throw "session $name" }
    $run = @("--no-configuration-cache", "--max-workers=3", "-I", "art/tide_gate/camera.gradle",
              "-PclientDir=build/QA-B02/view-$name", "-Pprobe=tide-gate", "-Pplayer=GateReview", "-Pfixture=false")
    $pack = @("art/tide_gate/media.py", $profile, $name)
    if ($factor) {
        $encoder = python -c "import imageio_ffmpeg as ff;print(ff.get_ffmpeg_exe())"
        $run += @("-Pmovie=$factor", "-Pencoder=$encoder")
        $pack += @("--movie", $factor)
    }
    .\gradlew.bat @run runClient
    if ($LASTEXITCODE) { throw "runClient $name" }
    python @pack
    if ($LASTEXITCODE) { throw "media $name" }
}
Invoke-TideGateCapture p-photo plain 0
Invoke-TideGateCapture n-photo noon 0
Invoke-TideGateCapture p-film plain 1
Invoke-TideGateCapture n-film noon 1
Invoke-TideGateCapture p-slow plain 4
Invoke-TideGateCapture n-slow noon 4
```

Каждый вызов требует нового имени и свободных имён выходных файлов. [media.py](media.py) уменьшает скриншоты до 1120×630 в `build/QA-B02/frames` и кодирует H.264 CRF 26 в `build/QA-B02/release`. Полный проход декодера проверяет размер, частоту и количество кадров. Движение одно и то же по маршруту, но фаза течения зависит от игрового времени. Четвертная скорость достигается 5 TPS только во временном интегрированном мире. Стандартная частота — 20 TPS. Мировой рендер мода не имеет режима записи.
