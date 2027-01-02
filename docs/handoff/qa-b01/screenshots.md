# QA-B01 · Снимки из Minecraft

**QA-B01 · APPROVED · 02.01.2027** · [Передача A](README.md) · [Журнал съёмки](client.txt) · [SHA-256](frames.sha256) · [Как повторить](../../../tools/qa_b01/README.md#съёмка-в-minecraft)

**Проверен вход в боевой узел. Полный бой, кооператив, выбор награды и прохождение маршрута не проверены.** Только первые два кадра относятся к игровому забегу. Остальные показывают отдельную проверку геометрии и мастерскую.

Minecraft Java 1.21.1 · NeoForge 21.1.269 · Java 21. В изолированном dev-клиенте загружены классы и ресурсы из JAR, BR01 1.0 и Streets 1.1. Состав `main` без упаковочного `MANIFEST.MF` сверен побайтно. Камера работала только в `dev`. Моды профиля E и шейдеры не загружались. Текстуры, геометрия, освещение мира и интерфейс игры не редактировались. Все 31 WebP занимают 1 693 102 байта. Нажмите на кадр для просмотра.

## Первый боевой узел

Одиночный забег в lastcitadel:arena. На HUD видны первый этап и «Зачистка» 0/3. Клиент подтвердил ACTIVE_NODE, четыре блока Заставы и поворот на 90°. Бой остановлен на старте.

Через ClientBridge отправлены ENTER, SELECT_CLASS (Воин), READY и START. Тестовый сценарий перенёс игрока к порталу в лобби. Переход на арену и выбор комнат выполнило ядро. `fixture=false`, `shortRun=false`. Сервер и клиент зафиксировали один UUID `a312f8ee-6dfb-4e4a-95ca-64396d5f457e`.

`node=0 kind=BATTLE seed=1820669185832680755 slot=1 rooms=4 entry=NODE` · `lastcitadel:clearance` · `knell_customs@1`.

Клиент прочёл четыре блока на арене. В центре стояли `knell_sett` (1051, 87, 27) и `knell_stone` (1051, 86, 27), у телеги — `ash_tumbril` (1036, 88, 19) и `ash_shafts` (1035, 88, 19). Второй ракурс снят в той же точке после поворота камеры.

| Вход на арену | Поворот к улице |
|---|---|
| [![Момент входа](frames/live-spawn.webp)](frames/live-spawn.webp)<br>**Момент входа**<br>Исходный ракурс игрока · (1031.5, 88, 27.5) | [![Застава солеваров](frames/live-street.webp)](frames/live-street.webp)<br>**Застава солеваров**<br>Вид вдоль улицы после поворота камеры |

## Шесть улиц

Обзор в отдельном мире той же сборки через Plans.dungeon и RoomLease. При seed 15 выпало семь комнат. Стекольный ряд встретился дважды. Стекольный ряд и его переходы сняты с первого размещения.

Порядок комнат и повороты по часовой стрелке в четвертях оборота из [журнала](client.txt) — `customs@1 → glass@1 → spillway@1 → scales@1 → glass@2 → dyers@2 → belfry@2`.

| Улица | Соседний вид |
|---|---|
| [![Застава солеваров](frames/customs-square.webp)](frames/customs-square.webp)<br>**Застава солеваров**<br>knell_customs · START | [![Стекольный ряд](frames/glass.webp)](frames/glass.webp)<br>**Стекольный ряд**<br>knell_glass · BATTLE |
| [![Сухой водосброс](frames/spillway.webp)](frames/spillway.webp)<br>**Сухой водосброс**<br>knell_spillway · CONNECTOR | [![Перепад в четыре блока](frames/spillway-rise.webp)](frames/spillway-rise.webp)<br>**Перепад в четыре блока**<br>С верхней площадки к нижней |
| [![Площадь весов](frames/scales.webp)](frames/scales.webp)<br>**Площадь весов**<br>knell_scales · BATTLE | [![Двор красильщиков](frames/dyers.webp)](frames/dyers.webp)<br>**Двор красильщиков**<br>knell_dyers · BATTLE |
| [![Площадь Глухого звона](frames/belfry.webp)](frames/belfry.webp)<br>**Площадь Глухого звона**<br>knell_belfry · OBJECTIVE | [![Разлом у колокольни](frames/belfry-rift.webp)](frames/belfry-rift.webp)<br>**Разлом у колокольни**<br>Центр целевой комнаты |

## Десять дверных проёмов

Камера смотрит из каждой комнаты наружу. Стороны света указаны по шаблону до поворота. Y обозначает высоту ног в размещённом плане. Во всех десяти проёмах ширина 7 блоков, высота 4.

| Проём | Встречный вид или соседний проход |
|---|---|
| [![Застава → Стекольный ряд](frames/customs-north.webp)](frames/customs-north.webp)<br>**Застава → Стекольный ряд**<br>Север · Y 88 | [![Стекольный ряд → Застава](frames/glass-south.webp)](frames/glass-south.webp)<br>**Стекольный ряд → Застава**<br>Юг · Y 88 |
| [![Стекольный ряд → Водосброс](frames/glass-west.webp)](frames/glass-west.webp)<br>**Стекольный ряд → Водосброс**<br>Запад · Y 88 | [![Водосброс → Стекольный ряд](frames/spillway-east.webp)](frames/spillway-east.webp)<br>**Водосброс → Стекольный ряд**<br>Восток · верх · Y 88 |
| [![Водосброс → Площадь весов](frames/spillway-west.webp)](frames/spillway-west.webp)<br>**Водосброс → Площадь весов**<br>Запад · низ · Y 84 | [![Площадь весов → Водосброс](frames/scales-east.webp)](frames/scales-east.webp)<br>**Площадь весов → Водосброс**<br>Восток · Y 84 |
| [![Площадь весов → второй Стекольный ряд](frames/scales-south.webp)](frames/scales-south.webp)<br>**Площадь весов → второй Стекольный ряд**<br>Юг · Y 84 | [![Красильщики → второй Стекольный ряд](frames/dyers-north.webp)](frames/dyers-north.webp)<br>**Красильщики → второй Стекольный ряд**<br>Север · Y 84 |
| [![Красильщики → Глухой звон](frames/dyers-west.webp)](frames/dyers-west.webp)<br>**Красильщики → Глухой звон**<br>Запад · Y 84 | [![Глухой звон → Красильщики](frames/belfry-east.webp)](frames/belfry-east.webp)<br>**Глухой звон → Красильщики**<br>Восток · Y 84 |

## Четыре двора

Каждый двор размещён отдельно через Plans.approach и RoomLease с seed 11. В каждой паре сначала показан внутренний проход от точки появления, затем путь к станции. У дворов нет внешних дверей. Снята геометрия без активации станций, охраны и наград.

| Проход | Площадь |
|---|---|
| [![Медный оттиск](frames/mint-gate.webp)](frames/mint-gate.webp)<br>**Медный оттиск**<br>knell_mint · внутренние ворота | [![Двор бронзового сундука](frames/mint.webp)](frames/mint.webp)<br>**Двор бронзового сундука**<br>Площадь и лестница |
| [![Расколотые весы](frames/assay-gate.webp)](frames/assay-gate.webp)<br>**Расколотые весы**<br>knell_assay · внутренние ворота | [![Двор серебряного сундука](frames/assay.webp)](frames/assay.webp)<br>**Двор серебряного сундука**<br>Площадь и лестница |
| [![Венец регента](frames/regalia-gate.webp)](frames/regalia-gate.webp)<br>**Венец регента**<br>knell_regalia · внутренние ворота | [![Двор золотого сундука](frames/regalia.webp)](frames/regalia.webp)<br>**Двор золотого сундука**<br>Площадь и лестница |
| [![Приют под килем](frames/keel-gate.webp)](frames/keel-gate.webp)<br>**Приют под килем**<br>knell_keel · внутренние ворота | [![Двор лавки](frames/keel.webp)](frames/keel.webp)<br>**Двор лавки**<br>Подход к торговой площадке |

## Отдельный мир Tidewatch

Копия Tidewatch.zip открыта в Creative с исходным модом coop.1. Все три кадра сняты в minecraft:overworld без перехода через G. Внешняя мастерская сохраняет правки. Старый загрузчик в lastcitadel:tidewatch повторно ставит остров при перезапуске и может затереть изменения.

[![Остров со стороны гавани](frames/harbour.webp)](frames/harbour.webp)<br>**Остров со стороны гавани**<br>Отдельное сохранение · вид с высоты

| Площадь | Портал |
|---|---|
| [![Площадь прибытия](frames/arrival.webp)](frames/arrival.webp)<br>**Площадь прибытия**<br>Точка появления · (0.5, 83, −23.5) | [![Портал цитадели](frames/portal.webp)](frames/portal.webp)<br>**Портал цитадели**<br>Вид из мастерской · (0.5, 88, −97.3) |
