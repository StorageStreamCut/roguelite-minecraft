# B-R06 · Проверка исправленного меню

[Обзор](README.md) · [Видео](https://github.com/StorageStreamCut/roguelite-minecraft/releases/download/media-b-r06-ui/LastCitadel-B-R06-Holt-UI.mp4) · [Один клиент](ui.txt) · [Два клиента](loopback.txt) · [Суммы файлов ревью](SHA256SUMS)

**APPROVED · 02.01.2027.** Владелец одобрил исправленное меню Хольта по [показу `c75a2b97`](https://github.com/StorageStreamCut/roguelite-minecraft/commit/c75a2b974c0a6d70f489cf0af7b7766d37ebd8dc). Решение относится к меню на стенде B. Интеграция в основную сборку остаётся за A.

## Исходники и стенд

В начале проверки HEAD ветки `feature/gameplay-content`, `origin/feature/gameplay-content`, удалённая ветка и тег [media-b-r06-ui](https://github.com/StorageStreamCut/roguelite-minecraft/releases/tag/media-b-r06-ui) совпали с [`a7adc13af28610ed1c54fba8b920a85f039effac`](https://github.com/StorageStreamCut/roguelite-minecraft/commit/a7adc13af28610ed1c54fba8b920a85f039effac). Дерево было чистым. Тег обозначает проверенный интерфейс. Отчёт и кадры добавлены позже.

- База стенда — A `a2a228817c4aba51031a6200b2f4deb994f53dde` и B `8aff0c7cad0497844c117046ee19d8a34dc2be93` с пробным исключением старой станции. [stage.py](https://github.com/StorageStreamCut/roguelite-minecraft/blob/a7adc13af28610ed1c54fba8b920a85f039effac/tools/copper_star/br06/stage.py) сверил `HoltScreen`, `PatronFocus` и `HoltReview` с рабочей копией. Сводный SHA-256 по 1 980 входным файлам — `1c639e2f6a2bff9ad62ddda5e1b532882a8f2aceb35b360d3d052dea154773ad`. После обратной подстановки базовых файлов совпала и сумма 1 979 входов `accept03`, `3ca9b54be6082f035096ba4213a10d9673cda728f65bf82b4535af7049c488e3`.
- Все девять классов из `stage-classes.zip` побайтово совпали со сборкой стенда. Восемь общих классов совпали и со сборкой B. `HoltReview` компилируется только на стенде. [Суммы исходников](sources.sha256) даны от корня проекта с переводами строк LF. В этом списке 29 файлов из тега и исправленный тест двух клиентов.
- От B `8aff0c7c` до `a7adc13a` в `src` менялись только [HoltScreen](https://github.com/StorageStreamCut/roguelite-minecraft/blob/a7adc13af28610ed1c54fba8b920a85f039effac/src/dev/java/dev/lastcitadel/client/combat/tavern/HoltScreen.java) и [PatronFocus](https://github.com/StorageStreamCut/roguelite-minecraft/blob/a7adc13af28610ed1c54fba8b920a85f039effac/src/main/java/dev/lastcitadel/client/combat/tavern/PatronFocus.java). `Meal`, `TavernVisit`, `TrialCounter`, `TrialOrders`, каталог диалогов и все значения бонусов совпадают. Экран игнорирует приветствие, добавляет три виджета для ввода и рисует подписи с `drawString(..., false)`. Отдельного рендера фона и кнопок нет. Фразу о Фебе выводит `PatronRenderer.bubble` по сцене `chore_innkeeper_idle`.
- На ПК владельца исходные журналы `build-b`, `fresh-b` и `stage-build` в `.tools/br06/ux` завершились с кодом 0. Первый XML содержал три `MealTest`. При повторной адресной проверке на Temurin 21.0.13.1+2 в B и в `stage-ui` прошли одни и те же 10 JUnit. В каждом прогоне `CopperStarTest` × 3, `MealTest` × 3, `PersonalTalkTest` × 4, по XML ноль ошибок, падений и пропусков. Полный набор JUnit и GameTest в этой проверке не запускали.

| JAR | Классы | SHA-256 |
| --- | ---: | --- |
| B | 267 | `240a7c5b8cfb4e6952faabd2b3e7d410765fbf26aaa7acbaa9f46cff5362827d` |
| stage-ui | 357 | `41ee816000089c2f61b92ad3bc70b18b32ba208ce9ec93fb3ebde90ae0710b30` |

Оба JAR прошли `tools/verify_jar.py`. В них нет классов `HoltScreen`, `TrialCounter`, `TrialOrders`, `HoltReview` и `HoltChecks`. Для запуска проверки классы стенда добавлены отдельно.

## Соответствие MP4 исходным PNG

[Release Asset 990384667](https://github.com/StorageStreamCut/roguelite-minecraft/releases/download/media-b-r06-ui/LastCitadel-B-R06-Holt-UI.mp4) скачан с HTTP 200. Релиз `507758162` опубликован как предварительный. Локальный файл, три проверенные части передачи из `ux/xfer`, значение GitHub и повторно скачанное видео совпадают. Размер 2 914 991 байт, [SHA-256](media.sha256) `3352a5d99f32907df3882ed1210d90217b4356d28321b005c1009a437f07e5e2`.

[240 оригиналов](record.sha256) идут без разрывов с `0000.png` по `0239.png`. Все 240 SHA-256 различаются. Суммарный размер PNG 289 476 612 байт. Кадры RGBA 1920 × 1080, альфа 255. Для сверки перенесены пиксели без потерь, на принимающей стороне совпали все 240 покадровых сумм RGBA. Поток из 1 990 656 000 байт имеет SHA-256 `2c5f863065ceca44cc6efeede301cf78f29022d68364c6af165c1f42d1faa997`.

Из этого потока восстановлен MP4 с теми же параметрами кодирования. **Побайтовое сравнение `cmp` с Release Asset прошло.** Проверочный файл служил только для сравнения. Использованы FFmpeg 7.1.5, libx264 core 164 r3108, четыре потока. Другие сборки кодировщика могут давать иной двоичный результат.

```sh
ffmpeg -framerate 30 -start_number 0 -i 'originals/raw/%04d.png' -frames:v 240 -pix_fmt rgba -f rawvideo raw.rgba
ffmpeg -f rawvideo -pixel_format rgba -video_size 1920x1080 -framerate 30 -i raw.rgba \
  -an -filter_threads 1 -vf 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p' \
  -c:v libx264 -preset slow -crf 15 -threads 4 -colorspace bt709 -color_range tv \
  -movflags +faststart check.mp4
cmp check.mp4 LastCitadel-B-R06-Holt-UI.mp4
```

H.264, 1920 × 1080, 30 кадров/с, ровно 8 с, без аудиодорожки. Декодированы все кадры. Время кадра `n` равно `n / 30` с. Сценарий вызывает Use после сохранения кадра 0030. На 0034 уже видны все три строки и подсказка, на 0038 они полностью проявились. Подсветка переходит на похлёбку с 0069, на взвар с 0109, исчезает с 0146, переходит на пирог с 0157. После сохранения кадра 0202 сценарий нажимает Esc. К 0206 список исчезает. Семь WebP в `frames/` получены из исходных пикселей выбранных кадров, весь кадр уменьшен до 1280 × 720.

## Проверка на скрытых клиентах

В исходных журналах есть результаты сборок. Проверки меню проведены отдельно в Linux на виртуальных дисплеях Xvfb, Minecraft 1.21.1, NeoForge 21.1.269, OpenJDK 21.0.13. Стенд с пробной станцией, seed 606, `lastcitadel.probe=copper-star`. Без захвата рабочего стола и физического ввода. В автономном прогоне не загрузились внешние данные профилей и ключи чата. При проверке использовались локальные игроки.

**Один клиент.** [HoltReview](https://github.com/StorageStreamCut/roguelite-minecraft/blob/a7adc13af28610ed1c54fba8b920a85f039effac/tools/copper_star/br06/HoltReview.java) в режиме `frames` завершился с кодом 0. В [выдержке журнала](ui.txt) 33 отметки PASS, три взаимодействия основной рукой. Первый ПКМ открыл три строки. На клиенте и сервере совпала последовательность `пусто@0 → STEW@1 → BREW@2 → пусто@3 → PIE@4`. После закрытия, поворота камеры и щелчка вне списка заказ сохранился. Delete снял его, Tab и Enter выбрали пирог повторно. При отходе за пределы досягаемости меню закрылось с обеих сторон, `PIE@6` остался.

В шести контрольных точках 0018, 0043, 0088, 0129, 0180 и 0223 сопоставлены позиции пикселей текста между оригиналами и отдельным прогоном. В области `485 ≤ x < 814, 350 ≤ y < 552` маски трёх цветов совпали без расхождений. В четырёх открытых состояниях совпало по 5 192 пикселя с учётом подсказки. В двух закрытых — ноль. Сама сцена за текстом динамическая.

**За пределами ролика.** При повороте камеры первая строка сместилась с x=199 на x=240 в координатах интерфейса. После ухода прицела с Хольта меню осталось открытым. При смене масштаба 3 → 4 [список перешёл вправо](control/edge-scale4.webp), все строки остались в кадре. На таком ракурсе светлая надпись «Взвар» частично сливается с огнём свечи.

**Два клиента.** [HoltChecks](https://github.com/StorageStreamCut/roguelite-minecraft/blob/feature/gameplay-content/tools/copper_star/br06/HoltChecks.java) скомпилирован отдельно для двух JVM. Проверка шла через `127.0.0.1:25641`, на двух отдельных дисплеях 960 × 540. Два игрока вошли в один Tidewatch, каждый в своей группе из одного человека.

В первом прогоне пары второй клиент не дождался подтверждения пирога. Когда встреча истекла, проверка обратилась к уже закрытому экрану. Диагностика показала, что клиентский тик может прийти до первого `AFTER_LEVEL`. До первой проекции ширина строк равна нулю, а `mouseClicked` возвращает `true` без отправки выбора. В тесте добавлено ожидание ненулевой ширины строк. Тайм-аут, проверка трёх предложений и проверки серверных ответов сохранены. [Манифест](sources.sha256) содержит итоговый `HoltChecks.java` с SHA-256 `e3ab39ef4ead83428e03726826021acc64e69343584c159b6833ab9b0a0abb2b`. В теге ролика этот файл имел сумму `d6ffa20ba1c3a3c19a80016e8705d4fd18380c4c4d660af45ab1ab7d1d56f3e7`. Драйвер двух клиентов в записи не участвует.

[Итоговый прогон](loopback.txt) завершился с кодом 0 на обоих клиентах. В консоли первого клиента и встроенного сервера 38 отметок PASS, в консоли второго — 5. В каждом случае штатный Use на живом Хольте сразу открыл три строки. Оба повторили первый запрос. После замены у первого остался взвар `BREW@2`, у второго пирог `PIE@1`. Сервер отказал издалека, за опорой, при обращении к чужой встрече, повторе, устаревшей ревизии, неизвестном индексе и второй замене. При имитации старта каждый заказ списан один раз, показатели игроков в лобби не изменились.

В [ui.txt](ui.txt) и [loopback.txt](loopback.txt) сохранены строки проверок из консолей. Полные журналы и технические кадры лежат отдельно от видео в папке `build/BR06-UI/checks` на ПК владельца. Это проверки стенда. Рабочий запуск забега, получение и снятие эффектов в первом бою остаются за A.

## Повторная сверка без клиента

Команды из корня B на ПК владельца, JDK 21. Второй запуск Gradle выполняется в копии стенда.

```powershell
python tools/copper_star/br06/stage.py .tools/br06/ux/stage-ui --review --verify-only
.\gradlew.bat --offline --max-workers=2 --console=plain devClasses jar test --tests 'dev.lastcitadel.gameplay.tavern.*' --rerun
python tools/verify_jar.py
Push-Location .tools/br06/ux/stage-ui
try {
    .\gradlew.bat --offline --max-workers=2 --console=plain devClasses jar test --tests 'dev.lastcitadel.gameplay.tavern.*' --rerun
    python tools/verify_jar.py
} finally {
    Pop-Location
}
```

Контрольные суммы `SHA256SUMS`, `record.sha256` и `media.sha256` проверяются из `build/BR06-UI`. Исходные PNG и MP4 в Git не входят. Для `sources.sha256` использовать байты из Git от корня репозитория без преобразования в CRLF.
