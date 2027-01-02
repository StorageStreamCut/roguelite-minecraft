# B-R05 · Тёмная ночь Прилива

**APPROVED** · 02.01.2027 · [Передача A](integration.md) · [Протокол](checks.md) · [Исходники и воспроизведение](../../../art/tide_night/README.md)

[![Точка входа на площадь. Полночь, палитра B, Iris](frames/iris-square.webp)](frames/iris-square.webp)

**Владелец одобрил палитру B «Серебро» с `fixed_time = 18000`** по показу [`adca3a2`](https://github.com/StorageStreamCut/roguelite-minecraft/commit/adca3a2e052538659cb66a48d2cdd1ab480f0739). С площади видны луна между крышами, звёзды и обе стрелки. Свет из окон и от очага остаётся тёплым. В тени различимы край причала, ступени и силуэты персонажей. Дельта Tidewatch-A — **0 блоков и 0 сущностей**. Время и загрузчик A не менялись.

**Код B** — [`ea51607ef2109c0a9516e455dfb487504734400f`](https://github.com/StorageStreamCut/roguelite-minecraft/commit/ea51607ef2109c0a9516e455dfb487504734400f). [Пакет Iris](../../../art/tide_night/shaderpacks/LastCitadel-GreyNoon-0.2-TideNight-1.0.zip) · [Установка и откат](integration.md) · [SHA-256](shader.sha256).

## Как посмотреть

**98 кадров Minecraft, 79 сравнений.** На машине B автономный файл — `D:\LastCitadel-B\build\BR05\LastCitadel-B-R05-Silver.html`. Вариант с отдельными WebP — `D:\LastCitadel-B\docs\handoff\b-r05\index.html`. В копии репозитория [альбом](index.html) работает без сети, рядом нужны `frames.js` и папка `frames`. На GitHub доступны прямые ссылки в таблице ниже.

- **Локации.** В каждом из 12 ракурсов сравните «до» и «после» в одном профиле либо выберите «Итог» для сравнения двух ночных версий. Кнопка «Пополам» совмещает кадры. Передвигайте границу или нажимайте подписи по краям для просмотра целиком.
- **Палитра.** Восемь ракурсов показывают A, B и C в одной сессии без шейдера при времени 18000. По умолчанию справа B.
- **Проверки.** В 19 парах можно отдельно оценить смену времени, ресурс-паки, Iris, шейдер, детали маршрута, движение Врат, выход и возврат.

| Камера | До · 12600 без шейдера | После · 18000 без шейдера | До · 12600 Grey Noon | После · 18000 Iris + TideNight |
|---|---|---|---|---|
| Площадь | [До](frames/dusk-square.webp) | [После](frames/off-square.webp) | [До](frames/grey-square.webp) | [После](frames/iris-square.webp) |
| Улица у оружейной | [До](frames/dusk-alley.webp) | [После](frames/off-alley.webp) | [До](frames/grey-alley.webp) | [После](frames/iris-alley.webp) |
| Восточная улица | [До](frames/dusk-street.webp) | [После](frames/off-street.webp) | [До](frames/grey-street.webp) | [После](frames/iris-street.webp) |
| Гавань | [До](frames/dusk-harbour.webp) | [После](frames/off-harbour.webp) | [До](frames/grey-harbour.webp) | [После](frames/iris-harbour.webp) |
| Таверна снаружи | [До](frames/dusk-tavern.webp) | [После](frames/off-tavern.webp) | [До](frames/grey-tavern.webp) | [После](frames/iris-tavern.webp) |
| Таверна внутри | [До](frames/dusk-hearth.webp) | [После](frames/off-hearth.webp) | [До](frames/grey-hearth.webp) | [После](frames/iris-hearth.webp) |
| Стойка таверны | [До](frames/dusk-patrons.webp) | [После](frames/off-patrons.webp) | [До](frames/grey-patrons.webp) | [После](frames/iris-patrons.webp) |
| Тренировочный двор | [До](frames/dusk-yard.webp) | [После](frames/off-yard.webp) | [До](frames/grey-yard.webp) | [После](frames/iris-yard.webp) |
| Указатели под часами | [До](frames/dusk-lights.webp) | [После](frames/off-lights.webp) | [До](frames/grey-lights.webp) | [После](frames/iris-lights.webp) |
| Зал портала | [До](frames/dusk-hall.webp) | [После](frames/off-hall.webp) | [До](frames/grey-hall.webp) | [После](frames/iris-hall.webp) |
| Врата крупно | [До](frames/dusk-gate.webp) | [После](frames/off-gate.webp) | [До](frames/grey-gate.webp) | [После](frames/iris-gate.webp) |
| Луна и крыши | [До](frames/dusk-moon.webp) | [После](frames/off-moon.webp) | [До](frames/grey-moon.webp) | [После](frames/iris-moon.webp) |

Снимки сделаны в Minecraft Java 1.21.1. У каждой пары совпадают позиция, поворот, наклон и FOV. У NPC, частиц и облаков фазы могут отличаться. Кадры уменьшены с 1600 × 900 до 1120 × 630 и сохранены в WebP. Цветокоррекции снимков нет.

## Почему именно этот вариант

| Вариант | Площадь | Улица | Двор | Наблюдение |
|---|---|---|---|---|
| A · глубокие тени | [Кадр](frames/a-square.webp) | [Кадр](frames/a-alley.webp) | [Кадр](frames/a-yard.webp) | Тёмные крыши и стойки манекенов сильнее сливаются с фоном. |
| **B · Серебро** | [Кадр](frames/b-square.webp) | [Кадр](frames/b-alley.webp) | [Кадр](frames/b-yard.webp) | Отделяет крыши от неба. Сохраняет тень между фонарями, видны указатели и тренировочные мишени. |
| C · тёплый свет | [Кадр](frames/c-square.webp) | [Кадр](frames/c-alley.webp) | [Кадр](frames/c-yard.webp) | Окна и настил светлее. Под навесом и вокруг огней меньше перепадов света. |

Замена одного только времени дала [ночное небо без шейдера](frames/mid-square.webp) и [яркий оранжевый свет с исходным Grey Noon](frames/mid-grey-square.webp). В итоге клиентский эффект отвечает за небо и палитру, а отдельная ветка того же шейдерпака применяет их только в `lastcitadel:tidewatch`. На [обзоре гавани без шейдера](frames/off-roofs.webp) и [с Iris](frames/iris-roofs.webp) видна разница в глубине и отражениях.

## Как проверить выбор шейдера

| Сцена | Исходный Grey Noon 0.2 | Grey Noon 0.2 + TideNight 1.0 |
|---|---|---|
| Площадь · та же ночь B | [Камень под фонарями](frames/stock-square.webp) | [Серебристая мостовая](frames/iris-square.webp) |
| Причал · та же ночь B | [Свет у корабля](frames/stock-harbour.webp) | [Свет у корабля](frames/iris-harbour.webp) |
| Врата · та же ночь B | [Свечение кольца](frames/stock-gate.webp) | [Свечение кольца](frames/iris-gate.webp) |
| Вне лобби · обычный мир стенда | [Серый полдень](frames/stock-outside.webp) | [Серый полдень](frames/iris-outside.webp) |

На обратном пути луна снова видна [без шейдера](frames/off-back.webp) и [с Iris](frames/iris-back.webp). Смена программы происходит по ключу измерения. Внутри общего ZIP прежние программы Grey Noon сохранены побайтно.

**Интеграция.** A предстоит подключить `effects = "lastcitadel:tide_night"` и полночь в типе лобби. Для шейдерного варианта нужен однократный выбор общего пакета совместно с E. При переходах программа выбирается автоматически. [Точные поля, сборка пакета и откат](integration.md).

Съёмка и проверки выполнены на изолированных копиях QA-B02. Реальные сохранения, карты боёв и профиль E остались без изменений. Подключение рабочего загрузчика, проверка после перезапуска, ПКМ и возврат из настоящего забега остаются у A.

[Камеры](../../../art/tide_night/review/cameras.txt) · [Измерения и журнал](evidence.txt) · [SHA-256 исходных PNG](captures.tsv) · [SHA-256 кадров и альбома](SHA256SUMS) · [SHA-256 исходников](sources.sha256) · [SHA-256 пакета Iris](shader.sha256)
