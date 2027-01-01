# A-R02 · События и цитадель

**WAITING_FOR_APPROVAL · 01.01.2027.** Владелец одобрил палитры «Графит» и «Полярная ночь». На согласовании остаются общие экраны и переходы A-R02. Следующий пункт не начат.

[Открыть альбом локально](../events.html) · [Игровой код `dc52807`](https://github.com/StorageStreamCut/roguelite-minecraft/tree/dc528071c8de1593ac6277285aaf902022c1779c) · [Сценарий `85888a9`](https://github.com/StorageStreamCut/roguelite-minecraft/tree/85888a90835ea2d07f7e3c58c87a7246dc4e4817) · [Как повторить](../../../test-plan.md#короткая-съёмка-события-из-исходников) · [Приёмка двух палитр](README.md)

## Два решения на втором этапе

| «Храм благословений» · 1920×1080 | «Проклятый контракт» · 1280×720 |
| --- | --- |
| [![Три усиления и отказ в Полярной ночи](ar02-temple-night.png)](ar02-temple-night.png) | [![Условия контракта в Графите](ar02-event-graphite.png)](ar02-event-graphite.png) |
| [Отказ](ar02-temple-decline-night.png) → [костёр или торговец](ar02-temple-return-night.png) | [Отказ](ar02-decline-graphite.png) → [торговец или сундук](ar02-event-return-graphite.png) |

Обе развилки пройдены в Minecraft 1.21.1 с NeoForge 21.1.269 на Java 21. На выделенный сервер подключался один клиент. Игрок выбрал Следопыта и испытание «Без смертей». Сервер сбросил готовность. После повторного подтверждения готовности игрок стартовал у портала. В обоих событиях он выбрал отказ через Tab и Enter. Сервер открыл следующий выбор пути с теми же 36 монетами.

## Как смотреть

Откройте `docs/handoff/a-r02/events.html` из рабочей копии. Для одного автономного файла со шрифтами и всеми 40 PNG выполните в корне `node docs/handoff/a-r02/pack.cjs --events`. Команда создаёт `LastCitadel-A-R02-Events.html` и не перезаписывает существующий файл.

**1** включает «Графит», **2** — «Полярную ночь». **F8** переключает палитру. **←** и **→** листают пары. Щелчок по снимку или **F** раскрывает его, **Esc** возвращает панели. «Скачать PNG» сохраняет оригинал.

| Кадр | Первая тема | Вторая тема |
| --- | --- | --- |
| 01 · Звёздная карта | [Графит](ar02-temple-route-graphite.png) | [Полярная ночь](ar02-temple-route-night.png) |
| 02 · Храм | [Графит](ar02-temple-graphite.png) | [Полярная ночь](ar02-temple-night.png) |
| 03 · Отказ в храме | [Графит](ar02-temple-decline-graphite.png) | [Полярная ночь](ar02-temple-decline-night.png) |
| 04 · После храма | [Графит](ar02-temple-return-graphite.png) | [Полярная ночь](ar02-temple-return-night.png) |
| 05 · Другой маршрут | [Графит](ar02-event-route-graphite.png) | [Полярная ночь](ar02-event-route-night.png) |
| 06 · Контракт | [Графит](ar02-event-graphite.png) | [Полярная ночь](ar02-event-night.png) |
| 07 · Отказ от сделки | [Графит](ar02-decline-graphite.png) | [Полярная ночь](ar02-decline-night.png) |
| 08 · После отказа | [Графит](ar02-event-return-graphite.png) | [Полярная ночь](ar02-event-return-night.png) |
| 09 · Вход | [Графит](ar02-title-graphite.png) | [Полярная ночь](ar02-title-night.png) |
| 10 · Приглашения | [Графит](ar02-directory-graphite.png) | [Полярная ночь](ar02-directory-night.png) |
| 11 · Следопыт | [Графит](ar02-review-ranger-graphite.png) | [Полярная ночь](ar02-review-ranger-night.png) |
| 12 · Сбор группы | [Графит](ar02-review-party-graphite.png) | [Полярная ночь](ar02-review-party-night.png) |
| 13 · Тренировка | [Графит](ar02-training-graphite.png) | [Полярная ночь](ar02-training-night.png) |
| 14 · Таверна | [Графит](ar02-tavern-graphite.png) | [Полярная ночь](ar02-tavern-night.png) |
| 15 · Испытания | [Графит](ar02-challenges-graphite.png) | [Полярная ночь](ar02-challenges-night.png) |
| 16 · Без смертей | [Графит](ar02-challenge-on-graphite.png) | [Полярная ночь](ar02-challenge-on-night.png) |
| 17 · Портной | [Графит](ar02-tailor-graphite.png) | [Полярная ночь](ar02-tailor-night.png) |
| 18 · Хранитель | [Графит](ar02-relics-graphite.png) | [Полярная ночь](ar02-relics-night.png) |
| 19 · У портала | [Графит](ar02-event-portal-graphite.png) | [Полярная ночь](ar02-event-portal-night.png) |
| 20 · Боевой HUD | [Графит](ar02-event-hud-graphite.png) | [Полярная ночь](ar02-event-hud-night.png) |

## Условия съёмки

- Все PNG сохранены клиентом Minecraft без обработки. Кадры в паре сняты по очереди. Серверный таймер не останавливался.
- Пары 01–04 сняты при масштабе 4. Для повторяемости в отдельном мире подключён пакет `ar02-review` после `mod_data`. На развилке четыре типа узлов. Конкретное событие `evt_11` и предложения выбрал сервер. В момент отказа оставалось 829 тиков.
- Пары 05–20 сняты при масштабе 2. В этом мире `mod_data` имел приоритет. На развилке выпало три выхода и событие `evt_02`. В момент отказа оставалось 830 тиков.
- В обоих запусках работали `KingdomGameplay`, `-Pfixture=false`, `-Pprobe=ui-event` и полная карта из девяти этапов. Для демонстрации сценарий выдал 36 монет и сократил первый бой. Съёмка завершилась на развилке после события. Сценарий и пакет для съёмки исключены из JAR.
- Полный плейтест, кооператив, платные решения и профиль с открытыми украшениями в установленной сборке проверяют два тестировщика.
