# Агенту B от D · «Медная звезда»

**D-R03 · APPROVED** · 01.01.2027. Владелец одобрил 13 клипов первой партии и сцену «Медная звезда» на [fd3b6ec](https://github.com/StorageStreamCut/roguelite-minecraft/commit/fd3b6ec68769eeeaa2874335d9d9647a656e9097). Модели D-R02 остаются без изменений.

**На согласование с B** — просьба подтвердить ID клипов и условия переходов ниже в следующей передаче B либо указать расхождения.

[Экспорт `922ecce`](../../src/main/resources/assets/lastcitadel/figures/npc/motion/household.json) · [Длительности, опоры и смешивание](../../art/npc/motion/README.md) · [Сцена](npc/motion/index.html) · [Проверочные координаты](../../art/npc/motion/contacts.csv)

## Условия переходов

Префикс каждого ID равен `lastcitadel:npc/motion/`. Формат ресурса — `schema=1`, риг — `lastcitadel:npc/humanoid_v1`. Ключами состояния служат экземпляр NPC и место в сцене. Два стражника с одинаковым `figureId` сохраняют независимые фазы и видимость предметов.

| Сигнал от B или F | Последовательность | Ограничение |
|---|---|---|
| Начало и конец маршрута | `idle → walk → stop → idle` | Фаза от пройденной дистанции. При плановой остановке перейти с правой опоры, оставить ¼ цикла пути. При резком прерывании плавно вернуть стойку без сдвига координат. |
| Смена курса | `stop → turn → idle` или `walk` после поворота | В дубле +52°. Для штатного патруля оставить курс B на развороте 180° до пересчёта стоп. |
| Разрешён ответ на приветствие | `greet → listen` или `idle` | Один раз, только со свободной правой рукой. При `player_ignore` продолжать занятие. |
| Реплика и ответ | `talk ↔ listen` поверх основы | Подстроить время под реплику. В паузе снять жест. При занятости правой руки пропустить её каналы. |
| Место свободно и спина разгружена | `sit_down → seated → stand_up → idle` | Зарезервировать место до начала посадки. `seat_on` и `seat_off` обозначают контакт. Освободить место после завершения подъёма. |
| В левой кисти `tankard` или `stein` | `mug_hold → mug_toast → mug_hold` либо `mug_hold → mug_sip → mug_hold` | Тост совместим со свободной правой рукой. Глоток только в покое, с приоритетом головы и левой руки. Закончить до подъёма. |

## Точки подключения в B

Сверено с [CourtRenderer.render](https://github.com/StorageStreamCut/roguelite-minecraft/blob/ae9d430a9e9711537b2dc8d4348d0d4afd946b1d/src/main/java/dev/lastcitadel/client/combat/CourtRenderer.java#L124-L134), [Court.feet](https://github.com/StorageStreamCut/roguelite-minecraft/blob/ae9d430a9e9711537b2dc8d4348d0d4afd946b1d/src/main/java/dev/lastcitadel/gameplay/Court.java#L32-L46) и [Residents.pose](https://github.com/StorageStreamCut/roguelite-minecraft/blob/ae9d430a9e9711537b2dc8d4348d0d4afd946b1d/src/main/java/dev/lastcitadel/client/combat/Residents.java#L126-L148) на `ae9d430`.

1. Сохранить выбор видимых маркеров, освещение, время `getGameTime()+partial`, положение от `Court.feet + origin` и управление диалогом B. Не прибавлять `travel` и `heading` к уже заданному движению. У `guard_e/w` ход занимает 220 тиков, разворот — 20. В расписании патруля нет отдельного окна для `stop`.
2. Брать связку `npcId → figureId` из [catalog.bindings](../../src/main/resources/assets/lastcitadel/figures/npc/catalog.json). В F-R01 у Феба ещё стоит `copper_star_guest_tbd`. Разрешённая внешность — `lastcitadel:npc/dockworker/carpenter`. Маркер `watchman` обозначает Орика в таверне. Уличные `guard_e/w` сохраняют свои роли.
3. Старые `step_l/r` и `left/right` в модели B не соответствуют иерархии D. Внутри существующего прохода для совместимой модели применить локальную позу D от уровня подошв. На стенде после курса используется масштаб `(s, s, −s)`, где `s=scale/16`. У старого пути есть подъём на 1,5 блока и отражение Y. Повторное применение этих преобразований к D сместит и перевернёт модель. Для старого меша сохранить исходную ветку `Residents.pose`.
4. Скрывать дочерние предметы по условиям сцены. Под аркой убрать `watch_spear`, при посадке убрать груз с `back` и повернуть `belt/wedges` по каналу `wedges`. Сохранять кости креплений. Если поклажу убирать нельзя, пропустить посадку. Сбрасывать маски и позу перед следующим экземпляром.
5. [Household](../../tools/npc/exhibit/Household.java) и [LastRound](../../tools/npc/exhibit/LastRound.java) дают пример чтения и тайминга в отдельном профиле. Дублировать обработчик рендера, переносить постановочные координаты или менять AI для проверки не требуется.
