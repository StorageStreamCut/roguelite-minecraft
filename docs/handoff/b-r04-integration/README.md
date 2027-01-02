# B-R04 · Тренировочный двор Tidewatch

**APPROVED** · Интеграция A · [Код fd7bf588](https://github.com/StorageStreamCut/roguelite-minecraft/commit/fd7bf5883e7b660a2c0cabbed8ba09a9304bc16a) · 02.01.2027

[Два игрока рядом · 7,13 с](https://github.com/StorageStreamCut/roguelite-minecraft/releases/download/b-r04-integration-fd7bf588/B-R04-fd7bf588-04-duet.mp4) · [Проход по двору · 21 с](https://github.com/StorageStreamCut/roguelite-minecraft/releases/download/b-r04-integration-fd7bf588/B-R04-fd7bf588-01-yard.mp4) · [Протокол](checks.md) · [Все материалы](https://github.com/StorageStreamCut/roguelite-minecraft/releases/tag/b-r04-integration-fd7bf588)

Воин и Маг атакуют одну фигуру. У Воина одно попадание и **1,4 DPS**, у Мага два попадания и **2,8 DPS**. В конце записи Воин нажимает **Shift + ПКМ**. У него все значения становятся нулевыми, у Мага остаются 14 урона и два попадания.

| Воин · CitadelQA | Маг · CitadelQB |
|---|---|
| ![Воин до сброса, 7 урона](frames/08-pair-warrior.webp) | ![Маг до сброса, 14 урона](frames/09-pair-mage.webp) |
| ![Воин после своего сброса, 0 урона](frames/10-reset-warrior.webp) | ![Маг после сброса Воина, 14 урона](frames/11-kept-mage.webp) |

[Исходная запись Воина · 7,30 с](https://github.com/StorageStreamCut/roguelite-minecraft/releases/download/b-r04-integration-fd7bf588/B-R04-fd7bf588-02-warrior.mp4) · [Исходная запись Мага · 7,13 с](https://github.com/StorageStreamCut/roguelite-minecraft/releases/download/b-r04-integration-fd7bf588/B-R04-fd7bf588-03-mage.mp4)

## Как работает двор

Все три фигуры стоят в прежних местах. Пока класс не выбран, игрок сохраняет вещи лобби. С выбранным классом он получает временный комплект при входе в зону. Над целью появляется только текст. Указателя двора, фона, тени и рамки нет.

![Вид на три фигуры до выбора класса](frames/01-yard.webp)

| Момент в [записи прохода](https://github.com/StorageStreamCut/roguelite-minecraft/releases/download/b-r04-integration-fd7bf588/B-R04-fd7bf588-01-yard.mp4) | Что видно |
|---|---|
| 0:00–0:03 | Во время движения изумруд и факел сменяются посохом. |
| 0:06,40 | Первый удар даёт 7 урона и 1,4 DPS. |
| 0:09,80–0:10,80 | Четыре попадания, 32 урона и 6,4 DPS. Shift раскрывает вклад посоха, «Метеора» и «Перегрузки». |
| 0:14,10 | За последние 100 тиков попаданий нет. [DPS равен нулю](frames/06-timer.webp), сумма 32 сохранена. |
| 0:19,47 | После Shift + ПКМ [обнулились все три показателя](frames/07-reset.webp). |

## Четыре класса

| Воин · меч и щит | Следопыт · короткий лук и кинжал |
|---|---|
| ![Удар после блока, 10,5 урона](frames/02-warrior.webp) | ![Пять попаданий, 25,4 урона](frames/03-ranger.webp) |
| Удар после блока дал 7 урона от меча и 3,5 от «Закалённого». | После пяти попаданий Следопыт перешёл на кинжал. Шестой удар довёл урон до 29,4. |
| **Жрец · жезл** | **Маг · посох** |
| ![Учебное лечение и источники урона Жреца](frames/04-priest.webp) | ![Урон посоха, Метеора и Перегрузки](frames/05-mage.webp) |
| Жезл и «Кара» дали 22 урона. Учебное лечение +10 показано отдельно. | Посох 14, «Метеор» 14, «Перегрузка» 4. Два эффекта контроля. |

## От двора до своего мира

Воин подошёл к Вратам прилива, пока Маг оставался во дворе. На старте сервер отозвал временные предметы обоих игроков. В первом зале каждый получил один боевой комплект. Для проверки возврата сценарий нанёс обоим смертельный урон. На экране результата инвентари лобби уже были пусты. После «В свой мир» вернулись исходные предметы, выбранный слот, 123 XP и прежние профили.

| До старта | После контрольного поражения |
|---|---|
| ![Воин и Маг готовы у Врат прилива](frames/12-gate.webp) | ![Отряд вернулся в цитадель](frames/13-return.webp) |

[39 исходных PNG](https://github.com/StorageStreamCut/roguelite-minecraft/releases/download/b-r04-integration-fd7bf588/B-R04-fd7bf588-screens.zip) · [Серверные события и действия клиентов](https://github.com/StorageStreamCut/roguelite-minecraft/releases/download/b-r04-integration-fd7bf588/B-R04-fd7bf588-manifest.json) · [SHA-256 файлов релиза](SHA256SUMS) · [SHA-256 кадров Git](frames.sha256)

В [протоколе](checks.md) указаны точные версии, условия проверки, ограничения съёмки и данные для повторной сверки. Владелец одобрил [показ 1d99b91f](https://github.com/StorageStreamCut/roguelite-minecraft/commit/1d99b91fe4b148a5fe14b93288a7fad42b394438) на коде [fd7bf588](https://github.com/StorageStreamCut/roguelite-minecraft/commit/fd7bf5883e7b660a2c0cabbed8ba09a9304bc16a) 02.01.2027.
