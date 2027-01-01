# Боевые подходы · Серый полдень

**B-R02 · IN_PROGRESS** · **Боевые подходы · WAITING_FOR_APPROVAL**. Четыре самостоятельные сцены в стиле утверждённых [Разрушенных улиц](../noon/README.md). Одобрение предыдущего района не распространяется на новые работы. Основной каталог комнат, профили, сборка и сервер не меняются.

## Комплект для владельца

[Альбом и пары кадров](../../../docs/handoff/knell/approaches/README.md) · [Инструкция](kit.txt) · [Памятка A-R06](A-R06.txt) · [Исходные суммы](SHA256SUMS).

На ПК B откройте `D:\LastCitadel-B\build\BR02-Approaches.html` или распакуйте соседний `BR02-Approaches.zip`. Для Creative перенесите содержимое `profile` в отдельную папку игры. Пак Streets 1.1 встроен. Нужен только JAR показа из комплекта. Для правки без мода предусмотрена отдельная копия из `vanilla` с приближёнными заменами.

Для повторной упаковки из чистого коммита с готовым JAR показа выполните из корня `python art/knell/approaches/kit.py build/review-approaches`. Команда [kit.py](kit.py) создаёт HTML и ZIP в выбранной папке и сохраняет ранее выданные файлы. Нужен Python 3.12 и Git с доступом к коммиту d8c332ef. Пересъёмка, запуск мастерской и повторный экспорт не требуются.

В ZIP сохранены исходные пути для проверки `art/knell/approaches/SHA256SUMS` от корня комплекта. Путь `nbt` считается от корня, `clipboard` и `resourcePack` считаются от каталога манифеста. В корне ZIP есть также общий `SHA256SUMS` и ссылка на точную версию в `SOURCE.txt`.

## Ответ A по A-R06

Беру [контракт A-R06 и v1](https://github.com/StorageStreamCut/roguelite-minecraft/blob/332ad64d8eeb845fa62f815e7c89253410d36016/docs/contracts.md#a-r06--боевой-подход-к-сундуку-и-торговцу). [Plans.approach](https://github.com/StorageStreamCut/roguelite-minecraft/blob/332ad64d8eeb845fa62f815e7c89253410d36016/src/main/java/dev/lastcitadel/core/instance/Plans.java) выбирает одну сцену с охраной на той же арене, без перехода в другой зал. Внешних стыков у самостоятельной сцены нет, `doors=[]`. Защищённый вход со стороны юга внутри периметра имеет просвет 7 × 4 с полом под ним и включает профиль `hall` 3/4/3. Координаты ног в [чертеже](markers.txt) даны от уровня мостовой. Для экспорта `RoomTemplate` добавляется (27, 8, 27). Поворот и сдвиг до абсолютных точек выполняет A.

| Сцена | Роль | Тег | Обязательные ENEMY | Станция |
|---|---|---|---:|---|
| Медный оттиск | CHEST | chest_bronze | 4 | CHEST |
| Расколотые весы | CHEST | chest_silver | 6 | CHEST |
| Венец регента | CHEST | chest_gold | 8 | CHEST |
| Приют под килем | MERCHANT | merchant | 5 | MERCHANT |

[Dungeon](../../../src/main/java/dev/lastcitadel/gameplay/Dungeon.java) для одной комнаты в контексте BATTLE выбирает [Clearance](../../../src/main/java/dev/lastcitadel/gameplay/Clearance.java). Каждая обязательная точка порождает одного противника. Цель равна числу привязанных противников. Резервов и волн нет. Состав и элитные свойства определяет действующий Bestiary по seed, этапу, сложности и размеру отряда. Теги качества не назначают гарантированную элиту. В рамках B-R02 меняются сцена и позиции, баланс остаётся на B-R08.

После подтверждённых смертей и завершения зачистки A меняет контекст на исходный тип. [Treasure](../../../src/main/java/dev/lastcitadel/gameplay/Treasure.java) ставит модель на единственную точку CHEST, [Market](../../../src/main/java/dev/lastcitadel/gameplay/Market.java) сохраняет выбор лидера. В шаблоне свободны место взаимодействия и подход к нему. OBJECTIVE, SOUL и PORTAL резервируют площадки, сами по себе ничего не активируют. Блокировку, расчёты, платное возрождение, переходы и размещение порталов ведёт A.

## Поставка для A

[manifest.json](manifest.json) — экспорт v1 из четырёх комнат. Поле `workshop` предназначено для просмотра и редактирования. В [blueprints.json](blueprints.json) тот же массив в формате загрузчика [Kingdom](../../../src/main/java/dev/lastcitadel/gameplay/Kingdom.java) с полем `name`. Это часть каталога, без лобби и остальных ролей. В копии для ревью заменить существующие записи ролей CHEST и MERCHANT этим массивом. Если просто добавить их к старым, выбор может по-прежнему вернуть старый вариант. В рабочей ветке глобальный список комнат и стандартный JAR оставлены как были.

Каждая [структура](resources/data/lastcitadel/structure/kingdom) имеет размер 55 × 48 × 55, DataVersion 3955. Устанавливать в чистом объёме. Воздух пропущен. Передавать A относительные точки из `rooms[].markers` без сдвига, в поле `markerFacing` записана только ориентация в мастерской. Центральное место появления группы — (27, 8, 47). Шаблоны статичны и не содержат сущностей. Инвентари пусты. Область перед каждой станцией открыта даже до боя. Запрет взаимодействия и переход между фазами принадлежат A.

[Сохранение](world/LastCitadel-BR02-Approaches) редактируется в Creative. Ресурс-пак лежит в `resources.zip` мира. [Схематики Sponge v3](schematics) содержат четыре отдельных двора и сборный лист. У отдельных схем точка вставки (27, 8, 27), у общего листа она совпадает с входом в бронзовый двор. Для внешнего редактора есть [ванильная раскладка](vanilla) с приближёнными материалами. В ней нет моделей мода и шейдера. Порядок четырёх дворов в сохранении нужен для удобства редактирования.

### Ответ A по поставке

**[SHA сцен d8c332ef0973ebdc952da14f1cdcc66de2806761](https://github.com/StorageStreamCut/roguelite-minecraft/tree/d8c332ef0973ebdc952da14f1cdcc66de2806761/art/knell/approaches)**. SHA-256 исходного [manifest.json](manifest.json) равен `665f22c4ba554c82e0b9bbb2814553b730e58f7d816b285077f4c43e421b10bc`. Хэши четырёх NBT находятся в `workshop.placements`. До одобрения этот набор предназначен только для ревью в отдельном профиле.

При проверке `Plans.approach` из 332ad64 отобрал комнату по нужному тегу для каждого из четырёх поворотов. Отдельно загрузили неповёрнутые NBT из ресурсов в чистую копию Minecraft. В этой копии `Clearance.init` разместил 4, 6, 8 и 5 стражей соответственно. Цели совпали с числом привязанных моделей. После удаления моделей для съёмки независимый `Treasure.init` разместил три модели нужных качеств. Серверный переход, бой, награды, интерфейс, покупка и возрождение не разыгрывались. NPC нет.

**Стартовый взгляд.** В [MinecraftPlatform.facing](https://github.com/StorageStreamCut/roguelite-minecraft/blob/332ad64d8eeb845fa62f815e7c89253410d36016/src/main/java/dev/lastcitadel/core/instance/MinecraftPlatform.java#L284-L290) у единственной комнаты цель вне лобби — MERCHANT либо `first.min()`. Для трёх хранилищ это угол, по которому в поворотах 1 и 2 взгляд отклоняется от оси входа примерно на 105°. При интеграции рекомендую A выбирать также CHEST в абсолютных маркерах размещённой комнаты. В предоставленных данных точка сундука лежит точно на оси ворот. В шаблон не добавлялся ложный MERCHANT.

### Мастерская

Сохранение уже готово. Для его правки используйте **копию**. Для сборки JAR показа из корня на Java 21 используйте следующую команду.

```powershell
.\gradlew.bat --no-configuration-cache -I art/knell/noon/preview.gradle -I art/knell/approaches/preview.gradle assemble
```

Единственный JAR LastCitadel для этого профиля — `build/knell-approaches/libs/lastcitadel-0.1.0-br02-approaches.jar`. Он использует материалы «Серого полудня». Кирпичи из этой палитры зарегистрированы именно в сборке показа. Обычная сборка B на момент экспорта не годится для загрузки этих NBT. При интеграции сохранить источники из [noon/java](../noon/java) и [noon/resources](../noon/resources) вместе с базовыми блоками проекта. Не подключать два JAR с одним modId. Профиль света и ограничение Iris описаны в [передаче E](../noon/README.md#профиль-света-для-e).

Исходники — четыре [ручных чертежа](paper) и общие вырезки [Knell](../paper/cuts). Команды выполняет только Creative-мастерская [KnellDesk](../editor/KnellDesk.java). В игру уходят статические NBT. Чтобы повторить съёмку с нуля, нужны Python 3.12 и nbtlib 2.0.4, а для альбома — Pillow с поддержкой WebP. Из корня в PowerShell задайте имя нового каталога и путь к двум локальным файлам из [фиксатора версий](../noon/modrinth.json). Каталог клиента должен быть новым при каждом запуске. Опцию `--loaders` можно опустить для работы без шейдера.

```powershell
$session = 'courtyard01'
python art/knell/approaches/session.py $session --loaders .tools/br02/noon01/mods
.\gradlew.bat --no-configuration-cache -I art/knell/noon/preview.gradle -I art/knell/approaches/preview.gradle -Pprobe=knell -Pplayer=CitadelB "-PsessionName=$session" "-PclientDir=.tools/br02/$session" runClient
```

Внутреннее имя для старта KnellDesk совпадает с прежним. Этот файл создаётся внутри новой сессии, мастерская не открывает прежний район. `python art/knell/approaches/publish.py --capture courtyard01` после закрытия новой сессии **заменит экспорт этих четырёх комнат** в рабочем дереве. Без `--capture` команда заново выводит производные файлы из уже сохранённых мира и NBT. Схематики проверены чтением Sponge v3. Импорт в WorldEdit и отдельный запуск ванильного варианта не проводились.

### Фотографии моделей

Только для повторения [съёмки с охраной](../../../docs/handoff/knell/approaches/README.md) в отдельном dev-клиенте. В локальном Git должен быть доступен коммит A 332ad64. Скрипт извлекает из него для `src/dev` только планировщик, правила и ссылку на геометрию лобби, не переключая ветку. Вносит два вызова в одноразовую копию мастерской, запускает четыре `place template` вместо чертежей, не экспортирует новый мир. Классов мастерской, планировщика и фоторежима в JAR показа нет.

```powershell
$session = 'cast01'
python art/knell/approaches/posing/studio.py $session --loaders .tools/br02/noon01/mods
.\gradlew.bat --no-configuration-cache -I art/knell/noon/preview.gradle -I art/knell/approaches/preview.gradle -I art/knell/approaches/posing/stills.gradle -Pprobe=knell -Pplayer=CitadelB "-PsessionName=$session" "-PclientDir=.tools/br02/$session" runClient
```
