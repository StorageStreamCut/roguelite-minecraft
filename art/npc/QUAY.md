# У розы ветров · D-R02

[Показ в Minecraft](../../docs/handoff/npc/quay/index.html) · [Каталог ID](../../src/main/resources/assets/lastcitadel/figures/npc/catalog.json) · [Библиотека](../../src/main/resources/assets/lastcitadel/figures/npc/quay.json) · [Атлас](../../src/main/resources/assets/lastcitadel/textures/entity/npc/quay.png) · [Арматуры Blender](quay.blend)

В наборе 12 типов. Три [эталона D-R01](README.md) взяты из `cf38e06` без изменений. Девять новых типов дают 25 комплектов с общей посадкой `quay`. Включая эталоны, доступны 28 внешностей. У каждой есть стабильный `figureId`. Новые костюмы продолжают палитру местных мастерских, башню дозора, потёртую кожу и тканые каймы Прилива.

## Базовые образы и варианты

К коротким ID в таблицах добавлять префикс `lastcitadel:npc/`. Ссылка в первом столбце открывает редактируемую модель основной внешности. Рост в блоках измерен в Blender по верхней точке волос или головного убора в позе показа. Габариты предметов и хитбоксы в это значение не входят.

| Исходник и ID | Чем узнать | Варианты с полным путём после префикса | Рост | Кубоиды |
|---|---|---|---:|---:|
| [guard](guard.bbmodel) | Широкополый шлем, башня на табарде, копьё | D-R01 | 1,966 | 116 |
| [innkeeper](innkeeper.bbmodel) | Рыжие усы, полотенце, кружка | D-R01 | 1,812 | 113 |
| [weaver](weaver.bbmodel) | Коса и рулон сукна | D-R01 | 1,878 | 130 |
| [merchant](merchant.bbmodel) | Торговец в шапероне с весами и книгой счетов за спиной | `merchant/factor`, `merchant/monger`, `merchant/buyer` | 1,970 | 103 |
| [smith](smith.bbmodel) | Кузнец с заплетённой бородой, наплечником, молотом и клещами | `smith/apprentice` | 1,977 | 116 |
| [traveler](traveler.bbmodel) | Путешественница с пером, компасом, посохом и скаткой | `traveler/pilgrim` | 1,961 | 118 |
| [keeper](keeper.bbmodel) | Служитель реликвария в капюшоне, с фонарём и книгой | `keeper/scribe` | 1,980 | 111 |
| [dockworker](dockworker.bbmodel) | Рабочий с бухтой каната, крюком и деревянными башмаками | `dockworker/barge`, `dockworker/carpenter`, `dockworker/stevedore`, `dockworker/skipper` | 1,974 | 108 |
| [citizen](citizen.bbmodel) | Горожанка в венке с корзиной яблок | `citizen/sunday`, `citizen/minstrel` | 1,874 | 104 |
| [herald](herald.bbmodel) | Глашатай в двухцветной ливрее с рожком и указом | `herald/courier` | 1,982 | 105 |
| [tailor](tailor.bbmodel) | Портная с мерной лентой, ножницами и игольницей | `tailor/cutter` | 1,930 | 141 |
| [cook](cook.bbmodel) | Кухарка в завязанном на затылке платке с медным половником | `cook/baker`, `cook/tea_host` | 1,968 | 97 |

## Стыковка F → D → B

[Каталог F, 76d1418](https://github.com/StorageStreamCut/roguelite-minecraft/blob/76d1418c44911769420789584ba291f414fe47d7/docs/npc-narrative/copper-star-catalog.json) · [Карта B, a3c5c3e](https://github.com/StorageStreamCut/roguelite-minecraft/blob/a3c5c3e807fbf1dec62249067cc5b5699a5cbf83/art/tidewatch/manifest.json)

В `catalog.json → bindings` приведены полные значения. `npcId` обозначает человека у F, `figureId` — внешний вид у D, `markerTag` — tag маркера типа NPC у B. Имя не участвует в выборе модели. Для трёх временных ссылок F с суффиксом `_tbd` использовать таблицу по `npcId`. В каталоге D ID с таким суффиксом нет.

| npcId F | Маркер B | figureId D | Крепление |
|---|---|---|---|
| `copper_star/innkeeper` | `NPC/innkeeper` | `innkeeper` | `grip_l → tankard` |
| `copper_star/cook` | `NPC/cook` | `cook` | `grip_r → ladle` |
| `copper_star/guest` | `NPC/guest` | `dockworker/carpenter` | `belt → wedges`, `grip_l → stein` |
| `copper_star/minstrel` | `NPC/minstrel` | `citizen/minstrel` | `back → lute` |
| `copper_star/watchman` | `NPC/watchman` | `guard` | Скрывать `watch_spear` под аркой |
| `copper_star/weaver` | `null` | `weaver` | `back → bolt`. Маршрут решает B |

Закреплённое у F распределение Хольт → innkeeper и Яра → cook сохранено. Старый текст в `Residents.java` меняет B при интеграции. Другие существующие теги — `guard_w` и `guard_e` для `guard`, одноимённые `smith`, `keeper`, `herald` и `tailor`. Маркеры к свободным типам не добавлялись. Ткачиха и портная остаются разными персонажами. Торговец на площади не регистрирует магазин и не заменяет сцену MERCHANT.

### Предложение для порта и рынка

[Каталог F-R02, 50472f9](https://github.com/StorageStreamCut/roguelite-minecraft/blob/50472f935037ba9e42734fb067019aec2f3fc69a/docs/npc-narrative/harbour-market-catalog.json) на момент сверки ожидает одобрения. Поле `proposedBindings` отдельно от таверны связывает ID с доступными комплектами D. Все шесть `markerTag` равны `null`. Зоны сценария не являются маркерами NPC.

| npcId F | figureId D | Детали |
|---|---|---|
| `harbour/stevedore` | `dockworker/stevedore` | Холст, рабочие перчатки, бухта на спине |
| `harbour/skipper` | `dockworker/skipper` | Тёмная фуражка, смоляной плащ, фонарь |
| `harbour/monger` | `merchant/monger` | Клеёнчатый фартук, весы |
| `harbour/buyer` | `merchant/buyer` | Кафтан с петлицами, кошель, счётная дощечка |
| `harbour/tea_host` | `cook/tea_host` | Сливовый передник, жестянки, медный чайник |
| `harbour/patrol` | `guard` | Одобренный стражник, у навесов снять копьё |

## Чтение ресурсов

1. Открыть `lastcitadel:figures/npc/catalog.json`. У трёх исходных записей `figures[].id` сразу обозначает внешность. Загрузить готовую `geometry` с собственным атласом по [контракту D-R01](README.md#контракт-подключения-d--b). Полные данные об их креплениях лежат в `legacyManifest`.
2. У остальных записей выбрать `variants[].figureId` по полному совпадению. Для основной внешности `key = default` и `figureId = figures[].id`. Числовые индексы и порядок записей не использовать для сохранения. Сценарий может выбрать комплект, не меняя личность.
3. Один раз прочитать `library`. Взять словарь общих костей `nodes` и добавить в него узлы из `modules[ссылка]` для каждого значения `parts`. Библиотека доступна только для чтения. Узлы в одном комплекте уникальны. При сборке не дублировать массивы кубоидов и UV. Повторно использовать буферы одинаковых модулей. Для сброса кэша учитывать перезагрузку ресурсов.
4. На корне единожды применить `scale / 16` для перевода в блоки. Оси, углы, порядок преобразований, UV и родительские связи совпадают с `lastcitadel:npc/humanoid_v1`. Кости с отсутствующим углом получают [0,0,0]. Для стойки `neutral` обнулить все повороты костей и скрыть поддеревья из `hideInNeutral`. Для `presentation` включить их и применить разреженную карту углов из рецепта. Локальные повороты самих кубоидов сохранять в обеих позах.
5. [Quay.java](../../tools/npc/exhibit/Quay.java) читает каталог, [HarbourView](../../tools/npc/exhibit/HarbourView.java) отрисовывает фигуры. Это пример для клиентского стенда. Регистрация, выбор конкретного комплекта в мире, поведение, движение и сетевое состояние остаются у B.

### Что можно менять

В библиотеке 93 модуля. Лица (12) включают уши, нос, шею и кисти в тон кожи. Волосы и бороды (12), уборы (13), одежда (21) и обувь (6) меняются целыми группами. Ещё 29 модулей занимают `back` (6), `belt` (6), `grip_r` (11) и `grip_l` (6). Убрать предмет можно отключением дочернего узла крепления. Перенос в другую руку потребует подгонки хвата и углов. При сборке предпочитать показанные рецепты. Произвольные пары вроде объёмной причёски и капюшона могут пересекаться. Посадки трёх эталонов отдельные.

В одном новом комплекте 83–141 кубоид, до 846 четырёхугольников до отсечения. Общий PNG 1024×512 требует 2 МиБ RGBA8 без mip-уровней. Готовые варианты хранят только ссылки на детали, масштаб и позу. В ресурсы мода добавлены ровно три файла. Проверка толпы и анимаций сюда не входит.

## Мастерская и повтор показа

В [quay.blend](quay.blend) девять редактируемых арматур с упакованным атласом. Каждая коллекция содержит кости и меши одного базового комплекта. В Blockbench открыть соответствующий `.bbmodel`. Предметы в ладонях скрыты в исходной стойке. Включить нужную группу и её кубоиды для правки. Исходные костюмы заданы в [quay_parts.py](../../tools/npc/quay_parts.py), портреты и орнаменты в [quay_paint.py](../../tools/npc/quay_paint.py), выбор и позы в [quay.py](../../tools/npc/quay.py). Геометрия и пиксельные рисунки D оригинальные. Применяются [условия проекта и инструменты D-R01](README.md#права-на-материалы).

Из корня D в Python 3.12 с Pillow, затем Blender 4.3.2 выполнить команды ниже. Сохранить ручные правки отдельно до генерации. Обратного импорта из редакторов нет. Пересобираются только файлы D-R02.

```sh
python -B tools/npc/quay.py
blender -b --factory-startup --python-exit-code 1 --python tools/npc/quay_rig.py
```

Для съёмки требуется локальный Git-объект карты B-R01 `4941b54`. Из корня D в Bash с JDK 21 и доступным дисплеем запустить отдельный профиль. Не использовать рабочее сохранение.

```sh
npc_tools="$PWD/tools/npc"
stage=$(mktemp -d)
git archive 4941b540f05b6a282775808e392d04c1a16eec25 \
    src art/tidewatch/world gradle gradlew build.gradle settings.gradle gradle.properties \
    | tar -x -C "$stage"
cd "$stage"
./gradlew --no-configuration-cache -I "$npc_tools/exhibit.gradle" \
    -PnpcTools="$npc_tools" -PclientDir=.tools/d-r02/show1 \
    -Pprobe=npc-quay -Pplayer=CitadelD -Pfixture=false runClient
```

Профиль должен быть новым. При запуске стенд сам откроет копию мира, снимет 12 пар PNG в `.tools/d-r02/show1` и закроет клиент. В панораме игрок в центре, на остальных кадрах справа. Ракурсы меняются поворотом фигур на площадке. Позиции показа не записываются в исходный мир.
