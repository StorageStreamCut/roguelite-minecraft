# Передача от C к A и B

**C-R05 · WAITING_FOR_APPROVAL · 01.01.2027**

[Игровые ресурсы, исходники и шесть записей · f377c867accb](https://github.com/StorageStreamCut/roguelite-minecraft/commit/f377c867accbe8ca8f10db991cb1915cc15340f6) · [Состояние C](agent-c.md) · [Риги, клипы, редактирование и съёмка](../../art/motion/README.md) · [Локальный видеопросмотр](motion/index.html).

Сборка ветки `feature/remaster-3d-props` фиксирует рабочую копию C. Продолжайте в своих ветках. Изменения в `main`, `feature/core-run` и `feature/gameplay-content` в эту передачу не входят. Применяйте выбранные файлы после ревью. Сетевой контракт v1, обработка ввода, параметры атак и баланс сохранены.

## С чего начать

| Получатель | Действие |
| --- | --- |
| A | В [проверенной версии A](https://github.com/StorageStreamCut/roguelite-minecraft/tree/6d1466535a87dcf5ad86d4b0d43cfbfdca360864) уже есть четыре портрета, статические фигуры и атласы C-R04. Для экранов оставьте `textures/gui/classes/<id>.png`, 720×800 RGBA, 200 нижних строк прозрачны. [Порядок карточек](classes/v3.png) — `warrior`, `ranger`, `mage`, `priest`. |
| B | В [проверенной версии B](https://github.com/StorageStreamCut/roguelite-minecraft/tree/d184b22461b919a30d1e67bedf0fb58aa09d60d0) статические фигуры и атласы совпадают с C. Для движения нужны два клиентских Java-файла, **все четыре** динамических JSON, 37 клипов и соответствующие атласы. Пакеты от `fffce9c` и `a285fb1` устарели. |
| A и B | Установочный результат проекта — один JAR `lastcitadel`. Архив содержит редактируемую копию C и контрольную сборку в `reference/`. Не заменяйте ею свежую сборку A/B и не кладите два экземпляра в `mods`. Сценарий показа вызывается только из среды разработки. |

В архиве откройте `START.html` после полной распаковки. В `START.md` находятся точный адрес снимка и контрольная сумма JAR. В `reference/anchors.csv` перечислены все 166 узлов, их родители, исходные смещения и углы. В `reference/clips.csv` приведены 37 полных ID загрузчика, длительности и флаги слоёв. Список `SHA256SUMS` покрывает каждый файл, кроме самого списка. Архив исключает временные миры, журналы, кэши, Git-историю и старые дубли трёх доработанных классов. Ссылки на предыдущие показы в журнале C ведут к их версии на GitHub. Шесть новых MP4 и три сохранённых показа доступны локально.

### Как взять только клиентскую часть

При работе через Git команды ниже из корня любой ветки создают отдельный ZIP для сравнения. Они не переключают ветку и не перезаписывают рабочие файлы. В едином архиве те же каталоги уже расположены от корня проекта.

```sh
git fetch origin feature/remaster-3d-props
git archive --format=zip -o classes-motion-B-f377c867.zip f377c867accbe8ca8f10db991cb1915cc15340f6 src/main/java/dev/lastcitadel/client/animation src/main/resources/assets/lastcitadel/figures/motion src/main/resources/assets/lastcitadel/neoforge/animations/entity/classes src/main/resources/assets/lastcitadel/textures/entity/classes art/motion/clips.json
```

Сначала сравните с текущей веткой. Переносите `ClassFigure.java` и `FigureMesh.java` вместе с ригами и клипами. Существующие совпадающие атласы можно оставить. Не копируйте поверх своей ветки `GameplayBootstrap`, `api`, `core`, `client/combat`, общие языковые файлы и сборочные настройки из снимка C. `art/motion/clips.json` нужен для сверки длительностей и точек смены. В JAR этот каталог не упаковывается.

## Что лежит в передаче

Пути игровых ресурсов начинаются от [src/main/resources](../../src/main/resources). Пространство имён — `lastcitadel`. Для каждой статической партии указаны редактируемые проекты Blockbench, скрипты геометрии и пиксельных материалов, полный перечень ID с габаритами и шаблоны для строителя.

| Партия | Исходники | Справочник | Игровые шаблоны |
| --- | --- | --- | --- |
| C-R01 · «Медная звезда» | [17 моделей](../../art/props) · [tools/props](../../tools/props) | [ID и опоры](../../art/props/catalog.json) · [установка](../../art/props/README.md) | [21 NBT](../../src/main/resources/data/lastcitadel/structure/props) |
| C-R02 · «Рубеж зари» | [41 модуль](../../art/architecture) · [tools/architecture](../../tools/architecture) | [ID и сборки](../../art/architecture/catalog.json) · [монтаж](../../art/architecture/README.md) | [19 NBT](../../src/main/resources/data/lastcitadel/structure/architecture) |
| C-R03 · «Пепел короны» | [52 модуля](../../art/ruins) · [tools/ruins](../../tools/ruins) | [ID и сборки](../../art/ruins/catalog.json) · [точки крепления](../../art/ruins/README.md) | [36 NBT](../../src/main/resources/data/lastcitadel/structure/ruins) |
| C-R04 · «Четыре клятвы» | [4 BBModel, 4 Blend](../../art/classes) · [tools/classes](../../tools/classes) | [Позы и UV](../../art/classes/README.md) · [портреты](../../src/main/resources/assets/lastcitadel/textures/gui/classes) | [Статические JSON](../../src/main/resources/assets/lastcitadel/figures/classes) · [атласы 512×512](../../src/main/resources/assets/lastcitadel/textures/entity/classes) |
| C-R05 · движения | [4 Blend и ключи](../../art/motion) · [tools/motion](../../tools/motion) | [Все ID и длительности](../../art/motion/clips.json) · [оси и крепления](../../art/motion/README.md#оси-и-крепления) | [4 рига](../../src/main/resources/assets/lastcitadel/figures/motion) · [37 клипов](../../src/main/resources/assets/lastcitadel/neoforge/animations/entity/classes) |

Для C-R01–03 игровые модели находятся в `assets/lastcitadel/models/block/<партия>`, PNG в `textures/block/<партия>` того же пространства, предметы и состояния в `models/item` и `blockstates`. Папки партий — `props`, `architecture` и `ruins`. В `data/lastcitadel/structure/<партия>` — шаблоны для `/place template lastcitadel:<партия>/<имя>`. Сверяйте опору, поворот, занятые ячейки и положение начала шаблона по инструкции набора. Регистрация живёт в `CitadelProps`, `CitadelArchitecture` и `KingdomRuins`. Не регистрируйте уже установленные ID повторно.

Исходные атласы доступны как PNG, текстуры встроены в проекты. Цвета и разметку атласов можно менять через [pigments.py](../../tools/props/pigments.py), [stonepaint.py](../../tools/architecture/stonepaint.py), [patina.py](../../tools/ruins/patina.py) и [masters.py](../../tools/classes/masters.py). Ручные изменения PNG и BBModel сохраните отдельно до процедурного экспорта. Для портретов C-R04 служат [render.py](../../tools/classes/render.py) и [proof.py](../../tools/classes/proof.py). Второй скрипт собирает лист и перерисовывает карточки Следопыта и Жреца. Для изменения только анимации оставьте геометрию, карточки и атласы C-R04 без изменений.

## Как B может подключить движения к бою

Это инструкция по будущей интеграции. Реализация C воспроизводит клипы в изолированном показе и предоставляет модель без подписок на бой. Сервер B по-прежнему управляет экипировкой, попаданиями, перезарядками и способностями.

### Состояние и синхронизация

1. Читайте `ClientBridge.current()`. Найдите участника в `view.party().players()` по `member.id()`, равному UUID **отрисовываемого** игрока. Класс берите через `Hero.find(member.classId())`, активный предмет через `member.combat().weaponId()`. В [ClientBridge](https://github.com/StorageStreamCut/roguelite-minecraft/blob/d184b22461b919a30d1e67bedf0fb58aa09d60d0/src/main/java/dev/lastcitadel/api/ClientBridge.java) только один `onSnapshot`, и он уже занят [CombatHud](https://github.com/StorageStreamCut/roguelite-minecraft/blob/d184b22461b919a30d1e67bedf0fb58aa09d60d0/src/main/java/dev/lastcitadel/client/combat/CombatHud.java). Второй обработчик заменит первый.
2. Храните состояние позы отдельно по игроку, `view.run().runId()` и текущему узлу `view.run().current()`. Отслеживайте `view.revision()` в пределах текущей сессии. Один уже учтённый снимок не должен заново запускать жест на каждом кадре. При входе или восстановлении соединения примите текущие оружие и перезарядки как исходные. При смене класса, забега, узла, смерти, выходе или очистке клиента сбросьте устаревшие действия.
3. Для взмахов, блока и перемещения используйте состояние самой сущности с интерполяцией кадра. `swingTime` и `hurtTime` отслеживайте по началу нового события. Для способностей используйте уже подтверждённое действие B. Изменение `firstCooldown()` или `secondCooldown()` может служить ориентиром только после исходного снимка и с учётом правил конкретной способности. Контракт v1 передаёт состояние и не даёт точного времени каждого попадания. При позднем обновлении переходите к актуальной фазе, пропустив уже завершившиеся действия.
4. Один номинальный игровой тик равен 50 мс. Разовые клипы ограничивайте их длительностью. Для сокращённого окна действия переводите нормированное время события в локальный диапазон клипа. Если известен момент контакта, раздельно масштабируйте подход и возврат вокруг него. Сохраняйте серверный интервал, даже если на полный цикл анимации не хватает времени. Визуальный ключ не наносит урон, не выпускает снаряд и не отправляет команду.

### Выбор действия

| `Hero.key.getPath()` | Активное снаряжение | Визуальное действие |
| --- | --- | --- |
| `warrior` | `sword_shield`, `citadel_shield` во второй руке | По типу уже начавшегося взмаха `sweep` или `cleave`. По `isBlocking()` поднять `guard`, удержать у 30%, при ударе дать отдачу, при снятии перейти к 70% и закончить. |
| `ranger` | `short_bow` | Начало применения сразу даёт `loose`. Для повторов поместить возврат и `draw` в оставшееся окно до следующего выпуска. Фазу читать у `getTicksUsingItem()` и экземпляра `VolleyItem.shotInterval()`. |
| `ranger` | `dagger` | [Таблица переходов](../../art/motion/README.md#смена-оружия-следопыта). Смена на кинжал — `stab` 0–1180 мс, ожидание и перемещение — `dagger_*`, каждый взмах — 1180–2120 мс, обратная смена — 2120–3300 мс. При ударе во время смены использовать `dagger_hurt`. |
| `mage` | `staff` | Применение оружия — `staff`, подтверждённая способность — `cast`. Свободная кисть ведёт заклинание. |
| `priest` | `wand` | Визуальная книга сохраняет предмет `wand`. Для направленного применения подходит `invoke`, для освящения — `blessing`. Непрерывный слой `hover` уже перелистывает страницы. |

[Heroes.startUse и shoot](https://github.com/StorageStreamCut/roguelite-minecraft/blob/d184b22461b919a30d1e67bedf0fb58aa09d60d0/src/main/java/dev/lastcitadel/gameplay/Heroes.java) определяют выстрел на сервере вдоль луча. [WeaponPoses](https://github.com/StorageStreamCut/roguelite-minecraft/blob/d184b22461b919a30d1e67bedf0fb58aa09d60d0/src/main/java/dev/lastcitadel/client/combat/WeaponPoses.java) и [VolleyItem](https://github.com/StorageStreamCut/roguelite-minecraft/blob/d184b22461b919a30d1e67bedf0fb58aa09d60d0/src/main/java/dev/lastcitadel/gameplay/VolleyItem.java) помогают выбрать фазу показа. При быстром повторном нажатии визуальный выпуск не гарантирует попадания. Если B добавит собственную стрелу, скрывайте узел `arrow` при передаче визуализации и явно восстанавливайте его видимость для следующего игрока. У оружия из других наборов нет согласованного соответствия этим ригам. Для него оставляйте стандартное представление.

### Отрисовка на клиенте

[ClassFigure](../../src/main/java/dev/lastcitadel/client/animation/ClassFigure.java) и [FigureMesh](../../src/main/java/dev/lastcitadel/client/animation/FigureMesh.java) используют штатные `HierarchicalModel`, `AnimationHolder` и `KeyframeAnimations`. После загрузки ресурсов создайте по одному экземпляру модели на класс в клиентском потоке. Обновляйте модели при перезагрузке пакетов, чтобы перечитать геометрию. Анимация `lastcitadel:classes/ranger/stab` соответствует `assets/lastcitadel/neoforge/animations/entity/classes/ranger/stab.json`. Не загружайте клиентские типы на выделенном сервере.

Возможная точка рендера в мире — клиентский `RenderPlayerEvent.Pre`. Для живого подключённого участника в забеге передайте `PoseStack` у подошв, с поворотом корпуса и +Y вверх. Адаптер сам меняет направление с −Z на +Z. Учитывайте подписи, экипировку и тени. Отменяйте штатный рендер только при успешной замене, иначе сохраните его. После отмены `Post` не вызывается. Исключите повторное отображение оружия и брони. Вне матча, при невидимости, отсутствии ресурса или неизвестном классе оставляйте обычный путь. Вид от первого лица, ввод и экраны не перехватываются.

Вызывайте `pose` прямо перед рендером каждого актёра. Метод сбрасывает преобразования, но флаги `visible` и `skipDraw` выставляйте явно при использовании. Сумма весов основных поз равна 1. Время слоя неотрицательно, вес в диапазоне 0…1. Добавочные `hurt`, `dagger_hurt` и `hover` имеют собственные часы. `turn` — отдельная альтернатива для плана без `hover`.

Пример для шага и бега Следопыта с кинжалом. `phase` — общая доля полного шага, `sprint` и `hitWeight` — веса типа `float`, `hitMs` — время с момента реакции. Модель создаётся при загрузке ресурсов. Остальные строки выполняются для текущей позы.

```java
ClassFigure figure = ClassFigure.load(resources, hero.key.getPath());

long walkMs = Math.round(1000 * phase * figure.clip("dagger_walk").lengthInSeconds());
long runMs = Math.round(1000 * phase * figure.clip("dagger_run").lengthInSeconds());
figure.pose(new ClassFigure.Layer("dagger_walk", walkMs, 1f - sprint),
            new ClassFigure.Layer("dagger_run", runMs, sprint),
            new ClassFigure.Layer("dagger_hurt", hitMs, hitWeight));
figure.renderToBuffer(stack, buffers.getBuffer(figure.renderType(figure.texture())), light, overlay);
```

Фазу цикла увеличивайте на горизонтальное смещение в блоках, делённое на `strideBlocks`. Сохраняйте фазу при смене скорости. Останавливаясь, плавно возвращайтесь в соответствующую стойку. У `jump` отрыв на 20% и касание на 72%. При неожиданном прыжке начинайте с отрыва, при долгом падении удерживайте предконтактную позу. Высоту даёт сущность. Дугу тестового мира второй раз прибавлять не нужно. Для креплений после `pose` используйте `figure.toBone(stack, name)` внутри отдельной пары `pushPose()` и `popPose()`.

## Зависимости и сборка

| Для чего | Что установить |
| --- | --- |
| Сборка | JDK 21, `JAVA_HOME` на корень JDK, Gradle Wrapper 9.2.1 из проекта. [build.gradle](../../build.gradle) использует ModDevGradle 2.0.152, [gradle.properties](../../gradle.properties) задаёт Minecraft 1.21.1, NeoForge 21.1.269 и Parchment 2024.11.17. Первый запуск требует доступа к репозиториям Gradle и Maven. |
| Игра | Minecraft Java 1.21.1, NeoForge 21.1.269, Java 21. Новых игровых библиотек, модов анимации и пакетов ресурсов не требуется. |
| Правка | Python 3.12. [requirements.txt](../../tools/motion/requirements.txt) закрепляет NumPy 2.3.5 и SciPy 1.17.0. Для статической геометрии, PNG и NBT дополнительно нужны Pillow 13.0.0 и nbtlib 2.0.4. Для проектов используйте Blockbench или Blender 5.2.2 LTS в зависимости от формата. |
| Повтор записи | Графический клиент и FFmpeg с libx264, в показе использован 9.0.2. [Команда и переменные](../../art/motion/README.md#повторить-съёмку-в-клиенте). |

Из корня снимка на Windows выполните `.\gradlew.bat assemble`, на Linux или macOS — `./gradlew assemble`. Если при распаковке утрачен исполняемый бит, используйте `sh gradlew assemble`. Полученный файл — `build/libs/lastcitadel-0.1.0.jar`. Для быстрой проверки состава доступна команда `python tools/verify_jar.py build/libs/lastcitadel-0.1.0.jar`. При подготовленном кэше можно добавить `--offline`. Для интеграционной сборки повторите команду в ветке A/B после выборочного переноса.

Для дальнейшего редактирования создайте отдельное окружение Python в рабочей копии. Команды установки выполняйте в этом окружении.

```sh
python -m pip install -r tools/motion/requirements.txt
python -m pip install Pillow==13.0.0 nbtlib==2.0.4
```

[Порядок правки рига и экспорта одного класса](../../art/motion/README.md#редактирование-и-повторный-экспорт). Пример `python -B tools/motion/export.py ranger` обновляет динамический риг Следопыта, его 13 клипов и раздел в `clips.json`. Для обновления редактируемой сцены выполните `blender --background --factory-startup --python-exit-code 1 --python tools/motion/studio.py -- ranger`. При следующей генерации скрипты перезапишут результаты. Сохраните ручные изменения отдельно.

**Повторная упаковка.** Из Git-копии C на нужном коммите после сборки выполните `python tools/motion/package.py`. Скрипт читает только зафиксированное дерево `HEAD` и контрольный JAR из `build/libs`. Он сохраняет новый ZIP в `build/` и выводит его SHA-256. Существующий архив не перезаписывается. Для другого имени есть `--output`, для контрольной сборки из другого каталога — `--jar`. Первый ZIP уже содержит готовые файлы, для его распаковки Git не требуется.

После будущего подключения B стоит проверить нового участника с уже выбранным кинжалом, быструю обратную смену, повторный выстрел без дополнительной задержки, двух игроков рядом и перезагрузку ресурсов. Эти сценарии матча в показ C не входят. До явного решения владельца статус C-R05 остаётся **WAITING_FOR_APPROVAL**.
