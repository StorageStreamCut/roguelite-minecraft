# «Четыре клятвы» · движение

32 клипа для [четырёх одобренных моделей](../classes). C-R05 сохраняет ID персонажей и [атласы C-R04](../../src/main/resources/assets/lastcitadel/textures/entity/classes). Риги в [figures/motion](../../src/main/resources/assets/lastcitadel/figures/motion) выделяют из исходной геометрии дополнительные подвижные части. Статические модели, карточки и боевые параметры сохранены.

| Класс | Проект Blender | Minecraft | Экспорт для NeoForge |
| --- | --- | --- | --- |
| Воин | [warrior.blend](warrior.blend) | [Меч и щит](../../docs/handoff/motion/warrior.mp4) | [8 клипов](../../src/main/resources/assets/lastcitadel/neoforge/animations/entity/classes/warrior) |
| Следопыт | [ranger.blend](ranger.blend) | [Лук и кинжал](../../docs/handoff/motion/ranger.mp4) | [8 клипов](../../src/main/resources/assets/lastcitadel/neoforge/animations/entity/classes/ranger) |
| Маг | [mage.blend](mage.blend) | [Посох и заклинание](../../docs/handoff/motion/mage.mp4) | [7 клипов](../../src/main/resources/assets/lastcitadel/neoforge/animations/entity/classes/mage) |
| Жрец | [priest.blend](priest.blend) | [Книга и призыв](../../docs/handoff/motion/priest.mp4) | [9 клипов](../../src/main/resources/assets/lastcitadel/neoforge/animations/entity/classes/priest) |

## Движение и время

Время в секундах. Полный цикл шага включает обе ноги. [Машиночитаемая таблица](clips.json) содержит длительности, флаги повтора и наложения, долю опоры и длину шага в блоках. Это авторский ритм показа. В матче темп подстраивается под уже пройденное персонажем расстояние и фактическую длительность действия.

| ID | Ожидание `idle` | Ходьба `walk` | Бег `run` | Прыжок `jump` | Урон `hurt` |
| --- | ---: | ---: | ---: | ---: | ---: |
| `warrior` | 3,40 | 1,16 | 0,76 | 1,29 | 0,67 |
| `ranger` | 2,80 | 0,84 | 0,60 | 1,04 | 0,54 |
| `mage` | 3,80 | 1,10 | 0,74 | 1,21 | 0,77 |
| `priest` | 4,40 | 1,26 | 0,80 | 1,34 | 0,72 |

### Основные действия

Доли ниже относятся к локальному времени конкретного клипа. Отметки контакта помогают совместить видимую позу с событием B. Они не инициируют попадание, снаряд, блок или способность.

| Класс | Клип | Секунды | Характер движения и ориентир |
| --- | --- | ---: | --- |
| Воин | `sweep` | 1,54 | Перенос веса на опорную ногу, поворот корпуса, широкий удар на 56%, инерция плаща |
| | `cleave` | 1,85 | Шаг вперёд, замах над шлемом, опускание клинка на 65–70%, тяжёлое возвращение |
| | `guard` | 1,68 | Вынос щита к 24,5%, приём удара на 40,6%, опускание после 70% |
| Следопыт | `draw` | 1,57 | Кинжал к поясу, руки к луку, натяжение обеих половин тетивы, изгиб плеч |
| | `loose` | 1,11 | Старт из последнего ключа `draw`, отпускание на 1–9%, отдача кисти, возвращение кинжала |
| | `stab` | 0,94 | Приседание, выпад с кинжалом на 46%, лук уходит в сторону, отшаг |
| Маг | `staff` | 1,47 | Замах, выход с опорой на переднюю ногу, кристалл впереди на 53% |
| | `cast` | 2,43 | Кисть у лица, круговое движение, раскрытие пальцев и посыл на 65% |
| Жрец | `hover` | 3,62 | Зацикленное парение над ладонью, запаздывание обложки относительно кисти |
| | `turn` | 1,24 | Отдельный лист вращается вокруг прошитого края и возвращается внутри корешка |
| | `invoke` | 1,48 | Взгляд на книгу, ладонь от груди вперёд, призыв на 59% |
| | `blessing` | 2,53 | Поклон, подъём книги и разведение рук, раскрытие на 57–69% |

## Подключение B

Все вызовы выполняются в клиентском потоке отрисовки. [ClassFigure](../../src/main/java/dev/lastcitadel/client/animation/ClassFigure.java) использует штатный `HierarchicalModel`. [FigureMesh](../../src/main/java/dev/lastcitadel/client/animation/FigureMesh.java) один раз подготавливает грани с независимыми UV. Интерполяцию, время повтора и взвешенное применение каналов выполняет `KeyframeAnimations.animate`. NeoForge обновляет `AnimationHolder` при перезагрузке ресурсов.

1. Загрузить по одному экземпляру на ID после загрузки ресурсов. При смене пакета пересоздать экземпляры для обновления геометрии. Перед каждым персонажем вызвать `pose`, который сбрасывает предыдущую позу и применяет текущие слои. Время событий определяет вызывающий код.
2. Передать `hero.key.getPath()` из `Hero`. Для `warrior/sweep` путь в ресурсах равен `assets/lastcitadel/neoforge/animations/entity/classes/warrior/sweep.json`, ID загрузчика равен `lastcitadel:classes/warrior/sweep`. `figure.clip("sweep").lengthInSeconds()` возвращает длину загруженного клипа.
3. Подать стек у подошв в мировых осях, +Y вверх, без поворота стандартного гуманоида. Модель смотрит в +Z после преобразования внутри адаптера. В исходных JSON фасад направлен в −Z, 16 единиц на блок. Локальные углы XYZ в градусах, матрица Rz · Ry · Rx. Ключи позиции используют знак Y, принятый в `KeyframeAnimations.posVec`.
4. Ограничить вызов нужным представлением класса. Владелец рендера в B управляет отменой стандартной модели и повторного отображения удерживаемых предметов. Регистрации в `ClientBridge`, изменения камеры игрока, перехвата ввода и сетевых сообщений в поставке C нет.

Пример после загрузки клиентских ресурсов

```java
ClassFigure figure = ClassFigure.load(resources, hero.key.getPath());
```

Пример смешивания ходьбы с бегом и реакцией на урон. `phase` — одна и та же доля полного шага от 0 до 1. `sprint` — плавный вес бега от 0 до 1. `hitMs` начинается с нуля при новом попадании, `hitWeight` равен нулю вне реакции.

```java
long walkMs = Math.round(1000 * phase * figure.clip("walk").lengthInSeconds());
long runMs = Math.round(1000 * phase * figure.clip("run").lengthInSeconds());
figure.pose(new ClassFigure.Layer("walk", walkMs, 1 - sprint),
            new ClassFigure.Layer("run", runMs, sprint),
            new ClassFigure.Layer("hurt", hitMs, hitWeight));
figure.renderToBuffer(stack, buffers.getBuffer(figure.renderType(figure.texture())), light, overlay);
```

Сумма весов основных поз равна 1. На старте и выходе в показе веса меняются плавно за 0,13–0,15 с. Отдельно добавляются `hurt`, а у Жреца ещё `hover` и `turn`. Часы `hover` идут постоянно. Между `draw` и `loose` нет промежуточного сброса к `idle`. [Сценарий показа](../../tools/motion/exhibit/Study.java) содержит готовые примеры смешивания. Дистанцию, высоту прыжка и время события в игре берёт B из состояния сущности.

- **Движение.** Делить фактическое смещение на текущую длину цикла из `clips.json`. При смене темпа сохранять фазу. Отрыв в `jump` на 20%, касание на 72%. При неожиданном прыжке начать с отрыва, на затяжном падении удержать предконтактную позу. `hurt` накладывать по фронту `hurtTime`.
- **Воин.** При новом взмахе `swingTime` для `sword_shield` использовать `sweep` или `cleave`. По `isBlocking()` поднять `citadel_shield`. Без попадания удерживать позу у 30%, при контакте дать отдачу, при снятии блока перейти на участок от 70%.
- **Следопыт.** Для `dagger` использовать взмах с `stab`. Для `short_bow` ориентироваться на [WeaponPoses](https://github.com/StorageStreamCut/roguelite-minecraft/blob/7758052fc4cba92d6839369949fdecce2c9e0ed1/src/main/java/dev/lastcitadel/client/combat/WeaponPoses.java). Первая фаза `getTicksUsingItem() % VolleyItem.shotInterval()` уже соответствует выстрелу. Начинать с `loose` без задержки, затем использовать `draw` к следующему выстрелу. В показе сначала видна подготовка. Если B рисует игровой снаряд, скрыть визуальную стрелу `figure.getAnyDescendantWithName("arrow").orElseThrow().visible = false` при выпуске и вернуть видимость перед следующей подготовкой. При переиспользовании модели выставлять видимость для каждого персонажа.
- **Маг и Жрец.** Для обычного применения `staff` и `wand` брать текущую фазу применения. Для расширенных жестов `cast` и `blessing` использовать уже подтверждённое состояние действия. Книга заменяет только визуальное представление жезла. Для привязок есть `figure.toBone(stack, name)` внутри пары `pushPose()/popPose()`. Имена точек — `staff`, `palm_l`, `book_float`, `book_spine`, `folio`, `grip_r`, `grip_l`. Точный перечень зависит от класса.

[Запрос B и передача A/B](../../docs/handoff/c-to-ab-classes.md) · [границы работ и статус](../../docs/handoff/agent-c.md#c-r05).

## Исходники и воспроизведение

[rig.py](../../tools/motion/rig.py) выделяет суставы, голенища, элементы ткани, пальцы, тетиву, стрелу и перелистываемый лист. [locomotion.py](../../tools/motion/locomotion.py) задаёт опору стоп, движение ткани, ходьбу, бег, прыжок и реакцию на удар. [actions.py](../../tools/motion/actions.py) задаёт траектории оружия и рук. Обратная кинематика и сглаживание выполняются один раз при экспорте. [export.py](../../tools/motion/export.py) выбирает непрерывную ветвь углов, прореживает ключи и записывает стандартные каналы `minecraft:position`, `minecraft:rotation`, `minecraft:scale` с линейной интерполяцией.

Выполнить из корня проекта. Обновляются только производные файлы C-R05. Сохраните отдельную копию ручных правок перед генерацией.

```sh
python -m pip install -r tools/motion/requirements.txt
python -B tools/motion/export.py
blender --background --factory-startup --python-exit-code 1 --python tools/motion/studio.py
```

[studio.py](../../tools/motion/studio.py) разворачивает игровые ключи в редактируемые проекты с упакованными текстурами. Маркеры на шкале 60 кадров/с обозначают начало клипа, знак + указывает на добавочный слой. Каждый фрагмент показан отдельно в локальных координатах. Между фрагментами оставлено 12 кадров. В игре эти промежутки отсутствуют. Исходная сборка идёт от Python к JSON и затем к Blender. Ручные правки в Blender автоматически обратно не переносятся.

## Повторить съёмку

Для записи нужен доступный на машине FFmpeg с кодеком libx264. В переменной `LC_FFMPEG` укажите путь к исполняемому файлу. Из корня проекта на JDK 21 выберите новый каталог `.tools/c-r05/takeN`. Клиент создаёт отдельный плоский мир, размещает блоки из наборов C, снимает реальные кадры и сам завершает работу. Повторный запуск в папке с готовым миром запрещён защитой демонстрации.

```powershell
$env:LC_FFMPEG = (Get-Command ffmpeg).Source
$take = '.tools/c-r05/takeN'
New-Item -ItemType Directory -Path $take -ErrorAction Stop | Out-Null
@('version:3955','onboardAccessibility:false','renderDistance:6','simulationDistance:5',
  'enableVsync:false','maxFps:60','pauseOnLostFocus:false','soundCategory_master:0.0',
  'soundCategory_music:0.0','showSubtitles:false') | Set-Content "$take/options.txt" -Encoding ascii
.\gradlew.bat --no-configuration-cache -I tools/motion/exhibit.gradle "-PclientDir=$take" '-Pprobe=motion' '-Pfixture=false' jar runClient
```

[Демонстрационный код](../../tools/motion/exhibit) входит только в этот запуск клиента. Проигрывание идёт по номерам кадров. `Screenshot.takeScreenshot` передаёт изображение основного буфера Minecraft напрямую в FFmpeg. В каталоге запуска остаются четыре немых MP4 H.264, 1600×900, 48 кадров/с. Камера, подписи, атмосферная дымка, вспышки у ладоней и след меча служат для просмотра движений. Они не входят в игровой JAR. Действия задаёт сценарий. Подключение к событиям B в этот показ не входит.

## Инструменты и права

- Игровая часть использует имеющиеся в сборке [Minecraft Java 1.21.1](https://www.minecraft.net/eula) и [NeoForge 21.1.269](https://maven.neoforged.net/releases/net/neoforged/neoforge/21.1.269/) (LGPL-2.1-only). Вызовы загрузки и отрисовки только на клиенте. Новых модов или библиотек в JAR нет.
- Авторские риги, траектории, инструменты и материалы C поставляются по лицензии проекта. Код Minecraft, файлы сторонних библиотек и запись звука не включены. Кадры Minecraft используются для демонстрации работы мода.
- Вне игры использованы [Python 3.12](https://www.python.org/psf/license/) (PSF), [NumPy 2.3.5](https://numpy.org/doc/stable/license.html) и [SciPy 1.17.0](https://scipy.org/) (BSD-3-Clause), [Blender 5.2.2 LTS](https://www.blender.org/about/license/) (GPL) и [FFmpeg 9.0.2](https://ffmpeg.org/legal.html) с libx264 (сборка GPL). Для передачи файлов и воспроизведения клипов в игре эти инструменты не требуются.
