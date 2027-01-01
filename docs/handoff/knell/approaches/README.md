# Серый полдень · Боевые подходы

**B-R02 · Боевые подходы · WAITING_FOR_APPROVAL** · B-R02 в целом остаётся `IN_PROGRESS`.

На ПК B откройте `D:\LastCitadel-B\build\BR02-Approaches.html` двойным щелчком. Весь альбом работает без сети. Рядом лежит `D:\LastCitadel-B\build\BR02-Approaches.zip` с Creative, JAR показа, ванильной копией, NBT, схемами, паком и отдельными кадрами. [Как открыть мир](../../../../art/knell/approaches/kit.txt) · [Памятка A-R06](../../../../art/knell/approaches/A-R06.txt).

**Владельцу.** Видно ли от ворот, куда идти? Различаются ли подходы к бронзе, серебру, золоту и прилавку? Оцените пространство для отряда, укрытия и место каждой станции. Это постановочные кадры Minecraft. Выдачу наград, торговлю и переход после боя не разыгрывали.

В «Все дворы» собраны четыре пары. Клавиши 1–4 меняют двор, сохраняя ракурс. Стрелки листают снимки, F открывает крупный план. На плане можно отключить линии маршрута и позиции из манифеста. Пункт «Камера» показывает команду телепортации и FOV.

[Сохранение и передача A](../../../../art/knell/approaches/README.md) · [Manifest v1](../../../../art/knell/approaches/manifest.json) · [Снимки и параметры](sources.json) · [SHA-256 исходных PNG](originals.sha256)

Кадры Minecraft Java 1.21.1, NeoForge 21.1.269, Java 21. Снято с утверждёнными материалами Streets 1.1 и шейдером Grey Noon 0.2. На часах мира 8400. Каждый опубликованный кадр целиком перекодирован из PNG клиента в WebP без обрезки, ретуши и изменения разрешения.

| Двор | Расстановка перед боем | Станция | Этап / seed |
|---|---|---|---|
| Медный оттиск | [4 стража](frames/wide_guard_mint.webp) | [Бронза](frames/wide_prize_mint.webp) | 1 / 1229 |
| Расколотые весы | [6 стражей](frames/wide_guard_assay.webp) | [Серебро](frames/wide_prize_assay.webp) | 2 / 1217 |
| Венец регента | [8 стражей](frames/wide_guard_regalia.webp) | [Золото](frames/wide_prize_regalia.webp) | 4 / 1237 |
| Приют под килем | [5 стражей](frames/wide_guard_keel.webp) | [Прилавок](frames/wide_hall.webp) | 2 / 1243 |

## Медный оттиск

| До боя | Бронзовый сундук |
|---|---|
| [![Медный оттиск с охраной](frames/wide_guard_mint.webp)](frames/wide_guard_mint.webp) | [![Бронзовый сундук](frames/wide_prize_mint.webp)](frames/wide_prize_mint.webp) |

[Подъёмник](frames/mint_crane.webp) · [Лестница к печати](frames/mint_step.webp) · [Точка сундука](frames/wide_prize_mint.webp) · [План сверху](frames/atlas_mint.webp)

## Расколотые весы

| До боя | Серебряный сундук |
|---|---|
| [![Серебряное хранилище с охраной](frames/wide_guard_assay.webp)](frames/wide_guard_assay.webp) | [![Серебряный сундук](frames/wide_prize_assay.webp)](frames/wide_prize_assay.webp) |

[Весы](frames/wide_assay.webp) · [Левая лестница](frames/assay_stairs.webp) · [Точка сундука](frames/wide_prize_assay.webp) · [План сверху](frames/atlas_assay.webp)

## Венец регента

| До боя | Золотой сундук |
|---|---|
| [![Золотое хранилище с охраной](frames/wide_guard_regalia.webp)](frames/wide_guard_regalia.webp) | [![Золотой сундук](frames/wide_prize_regalia.webp)](frames/wide_prize_regalia.webp) |

[Венец](frames/regalia_square.webp) · [Укрытие](frames/regalia_left.webp) · [Точка сундука](frames/wide_prize_regalia.webp) · [План сверху](frames/atlas_regalia.webp)

## Приют под килем

| До боя | Прилавок без NPC |
|---|---|
| [![Укрытие торговца с охраной](frames/wide_guard_keel.webp)](frames/wide_guard_keel.webp) | [![Прилавок без NPC](frames/wide_hall.webp)](frames/wide_hall.webp) |

[Корабль](frames/wide_anchor.webp) · [Настил](frames/keel_lane.webp) · [Прилавок](frames/wide_hall.webp) · [План сверху](frames/atlas_keel.webp)

## Повторить упаковку альбома

Из корня репозитория запустите `python docs/handoff/knell/approaches/album.py build/BR02-Approaches-review.html`. Нужны Python 3.12 и свободное имя файла. [Сборщик](album.py) использует [подписи и маршруты](story.json), параметры камер и исходные WebP. HTML включает их без перекодирования. Разметка планов проецируется поверх вида сверху по координатам блоков. Её можно скрыть, чтобы увидеть исходный кадр. [Сборка комплекта целиком](../../../../art/knell/approaches/README.md#комплект-для-владельца) также создаёт этот альбом.

## Как сняты кадры

В сессии `mintmaster01` работала мастерская Creative. Она сохранила четыре NBT и 48 видов. Один дополнительный ракурс `mint_bay` упёрся в стену. Он пропущен и исключён из списка камер. При съёмке `mintcast02` использованы четыре повторно загруженных шаблона, [фоторежим для dev](../../../../art/knell/approaches/posing) и [отдельный список камер](../../../../art/knell/approaches/posing/stills.shots).

Планировщик A выбрал сцены. В первой серии `Clearance.init` разместил на них настоящие модели B. Стражи неподвижны и повёрнуты к входу. Состав на скриншотах — пример для одного игрока на Normal. Во второй серии после удаления охраны отдельно вызван `Treasure.init`. Затем модели сундуков убраны. В лавке показана свободная площадка. В этих сериях нет игры за отряд, имитации смертей или выдачи награды. В редактируемом мире стражи, сундуки и торговец отсутствуют.

Для новой съёмки повторите [инструкции мастерской](../../../../art/knell/approaches/README.md#мастерская) в отдельной копии. Скрипт `collect.py` принимает имена двух завершённых сессий Creative и с моделями. Он проверяет выбранные ракурсы и не заменяет существующий каталог `frames`.
