# LastCitadel · Агент D

## D-R01 · Жители Прилива

**APPROVED** · 01.01.2027 · `feature/npc-art` от [de1750b](https://github.com/StorageStreamCut/roguelite-minecraft/commit/de1750b9943ea4043008de279d73b45c3b9a3af7)

[Коммит эталона и игровых кадров `03d1a45`](https://github.com/StorageStreamCut/roguelite-minecraft/commit/03d1a45b0a8fe6793afb81d7698e7beb91267356) · [Мастерская и контракт B](../../art/npc/README.md) · [Манифест](../../src/main/resources/assets/lastcitadel/figures/npc/manifest.json) · [Риг Blender](../../art/npc/tidewatch.blend)

### Показ владельцу

[Автономная галерея](npc/index.html) открывается из локальной копии репозитория. Переключение стрелками, щелчок по кадру включает масштаб 1:1.

Слева направо — стражник, тавернщик, ткачиха и игрок. Оценить разницу в росте и силуэтах, выражения лиц, читаемость профессии без подписей и сочетание с [утверждённой цитаделью B-R01](https://github.com/StorageStreamCut/roguelite-minecraft/tree/4941b540f05b6a282775808e392d04c1a16eec25/art/tidewatch) и [классами C-R04](https://github.com/StorageStreamCut/roguelite-minecraft/tree/e86e9d094fa78be359c506e7024b9091353afe0e/docs/handoff/classes).

![На площади, спереди](npc/front.png)
![На площади, со спины](npc/rear.png)

| [Стражник](npc/watch.png) | [Тавернщик](npc/copper-star.png) | [Ткачиха](npc/looms.png) |
|---|---|---|
| ![У казарм](npc/watch.png) | ![Медная звезда](npc/copper-star.png) | ![Улица ткачей](npc/looms.png) |
| Воронёная сталь, шрам, башня на табарде | Рыжие усы, фартук с полотенцем, дубовая кружка | Платок, коса, катушки ниток и тюк сукна |

Все пять кадров получены через `Screenshot.takeScreenshot` в Minecraft Java 1.21.1, NeoForge 21.1.269, JDK 21. Отдельный профиль открыл копию карты B. Клиентский стенд отрисовал экспорт D при освещении мира и модель локального игрока в том же кадре. Это статический показ. В рабочей карте B жители не размещены.

### Передача B

Геометрия и каталог находятся в [figures/npc](../../src/main/resources/assets/lastcitadel/figures/npc/), [общий атлас 512×512](../../src/main/resources/assets/lastcitadel/textures/entity/npc/tidewatch.png) в `textures/entity/npc`. У каждой фигуры свой комплект одежды и пропорции при общей иерархии костей. `grip_r`, `grip_l`, `belt` и `back` позволяют крепить предметы. Для переключения на исходную стойку прочитать `hideInNeutral`.

- `lastcitadel:npc/guard` подходит для `guard_w` и `guard_e`. Для прохода под низкой аркой скрыть копьё.
- `lastcitadel:npc/innkeeper` подходит для `innkeeper`. Кружка — отдельный узел.
- `lastcitadel:npc/weaver` пока без своего маркера. Сохранить за Портным его функцию.

[Инструменты](../../tools/npc/) и [редактируемые исходники](../../art/npc/) хранятся вне релизных ресурсов. Движок поведения, расписания, диалоги, навигация, серверные параметры и регистрация рендера остаются у B. Ветки остальных исполнителей не изменялись.

### Минимальная проверка

Локальный Context Mode 2.2.26. Прочитаны AGENTS, исходные ТЗ, ремастер R1.3, ADR, контракт и передачи B и C из их профильных веток. В Blockbench 5.2.4 открыты все три проекта. В Blender 4.3.2 сверены положения костей с JSON и уровень подошв. `jar` собран в ветке D. Все пять ресурсов совпали с файлами на диске. В JAR нет кода стенда, Blender и Blockbench. Выполнены `git diff --check` и [съёмка через runClient](../../art/npc/README.md#повторить-съёмку).

Полный QA, производительность толпы и движение одежды не проверялись. В D-R01 набор из 8–12 архетипов, массовые варианты и бытовые анимации не входили.

**Решение владельца от 01.01.2027** — полностью одобрены стражник, тавернщик и ремесленница (ткачиха) из демонстрации [cf38e06](https://github.com/StorageStreamCut/roguelite-minecraft/commit/cf38e0658d1aa95e5f9a559b802ff7ec2d414d4f). Сохранить эталоны без правок. Разрешено только расширение D-R02.
