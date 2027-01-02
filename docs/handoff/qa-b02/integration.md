# Передача A · QA-B02 · PORTAL/kingdom

[Показ владельцу](README.md) · [Привязка и проверка ПКМ](../../../art/tide_gate/INTEGRATION.md) · [Контракт проекта](../../contracts.md)

**Реализация B** — [`4a2966b34054ce3561e6a5e370bdf799a012616c`](https://github.com/StorageStreamCut/roguelite-minecraft/commit/4a2966b34054ce3561e6a5e370bdf799a012616c) в `feature/gameplay-content`. Тег `qa-b02-tidewatch` указывает на этот коммит. **APPROVED** · 02.01.2027. Владелец одобрил внешний вид и движение по [показу `59204c2`](https://github.com/StorageStreamCut/roguelite-minecraft/blob/59204c26819eb6e54f30e57b334ad8ef020e7a40/docs/handoff/qa-b02/README.md). Серверная интеграция остаётся за A.

## Редактируемый Tidewatch-A

Готовые файлы на машине B лежат в `D:\LastCitadel-B\build\QA-B02\Tidewatch-A\`. Для передачи без изменения содержимого подготовлен соседний `Tidewatch-A-QA-B02.zip`.

```text
a87ca44bfb2bdd5c9b0f45ac23112fa913aee1ec382a437ed3b813e8f2b03a83  Tidewatch-A-QA-B02.zip
```

[SHA-256 архива и шести файлов](tidewatch-a.sha256) считаются от `build/QA-B02`. В архиве пути начинаются с `dimensions/` и `lastcitadel/`. Есть четыре редактируемых региона `dimensions/lastcitadel/tidewatch/region/*.mca`, `lastcitadel/tidewatch.json` и памятка. Внутренний `README.txt` относится к базе QA-B01 и сохранён побайтно. Принадлежность к QA-B02 проверяется по [дельте регионов](../../../art/tide_gate/delta.json). Дельта **уже применена**. Файла `level.dat` нет.

На другой машине те же шесть файлов можно [восстановить из Git](../../../art/tide_gate/README.md) на указанном SHA. Нужны новые каталоги и зависимости из инструкции. Из корня репозитория выполните только вариант для отдельного измерения.

```powershell
python tools/qa_b01/world_from_git.py --dimension --out build/QA-B02/from-git/Tidewatch-A
python art/tide_gate/apply_gate.py build/QA-B02/from-git/Tidewatch-A build/QA-B02/Tidewatch-A
```

**До исправления загрузчика не устанавливать в рабочее сохранение.** Импорт выполнять один раз при остановленном сервере в пустое назначение после резервной копии. Корень архива соответствует корню серверного сохранения. Далее загружать существующие регионы и их метаданные. При повреждении остановить вход с диагностикой. Не смешивать с `Tidewatch` для Creative.

## Положение и hitbox

| Элемент | Привязка |
|---|---|
| Мир и станция | `lastcitadel:cursed_kingdom`, измерение `lastcitadel:tidewatch`, поворот 0. В метаданных одна пара `type=PORTAL`, `tag=kingdom`, направление `NORTH` |
| Метка | `origin (−72, 74, −143) + local (72, 16, 39) = M (0, 90, −104)`. В `PlacedRoom.markers` координаты уже абсолютные |
| Задник | Твёрдая стена 7 × 7 на `x=−3…3, y=90…96, z=−107`. 48 блоков `lastcitadel:tide_gate_back` и один `lastcitadel:tide_gate`. У рамы, частиц и моста собственной коллизии нет |
| Ключ | `TideGate.anchor(M) = M.north(3).above(3) = (0, 93, −107)`. Одна блочная сущность `TideGate.Heart` без тикера |
| Область попадания | Игрок смотрит из зала на север. Лицевая грань `SOUTH`, плоскость `z=−106`, допуск строго меньше 0,001 блока. Эллипс обрезан полом |

```text
y ≥ 90
((x − 0.5) / 2.52)² + ((y − 92.76) / 3.28)² ≤ 1
```

[Точка подключения B](../../../src/main/java/dev/lastcitadel/gameplay/TideGate.java) — `TideGate.targets(level, M, serverHit)`. Проверяет попадание в лицевую область, координаты и материалы ячейки и ключа. Отсекает луч изнутри и с тыла. Положительный ответ сам по себе не даёт права открыть панель.

## Что остаётся за A

Состояние проверено по `feature/core-run` на [`f62d3066d036b3899c161942d36c2f1a741d4366`](https://github.com/StorageStreamCut/roguelite-minecraft/commit/f62d3066d036b3899c161942d36c2f1a741d4366).

1. **Загрузка и сохранение.** Старый [RoomPlacement](https://github.com/StorageStreamCut/roguelite-minecraft/blob/f62d3066d036b3899c161942d36c2f1a741d4366/src/main/java/dev/lastcitadel/core/instance/RoomPlacement.java#L54-L102) использует `readIsland()` и повторное размещение. В [проверке QA-B01](../qa-b01/README.md) после перезапуска в `(0, 82, −24)` вместо сохранённого андезита вернулся `inn_flagstone`. A должен сохранить внешние правки, 49 блоков и единственную `Heart` при возврате, переподключении и полном перезапуске.
2. **Старая цель и надпись.** В [ArenaObjects](https://github.com/StorageStreamCut/roguelite-minecraft/blob/f62d3066d036b3899c161942d36c2f1a741d4366/src/main/java/dev/lastcitadel/core/instance/ArenaObjects.java#L80-L194) невидимый `Interaction` размером 1 × 1,65 может перехватить клик. У этой станции лобби A предстоит убрать его, `TextDisplay` с текстом `[Начать забег]` и ванильные `ParticleTypes.PORTAL`. Логическую станцию и `nearLobby(PORTAL)` для панели и старта сохранить. Станции маршрута в забеге не затрагивать.
3. **ПКМ и запуск.** A проверяет игрока, членство, измерение, привязку к лобби, наличие `Heart`, дистанцию и прямую видимость. От глаз игрока пересчитать на сервере первый блок в пределах серверной дальности, максимум 4,5 блока, сверить грань и позицию. Передать результат в `targets`. Для одной обработки основной руки использовать путь [RunEngine](https://github.com/StorageStreamCut/roguelite-minecraft/blob/f62d3066d036b3899c161942d36c2f1a741d4366/src/main/java/dev/lastcitadel/core/run/RunEngine.java#L266-L334) через `interact(actor, NONE, -1, placedMarker)` → `Panel.PORTAL`. Прямого `START` из блока или рендера нет. Интерфейс приближения, готовность группы, лидерство, подтверждение и активация принадлежат A.

После подключения A проверить однократное открытие панели, отказ через препятствие, с тыла, по обрамлению и издалека. Затем проверить готовность, запуск, возврат, переподключение и перезапуск. В текущую проверку B эти сценарии не входят.
