# Агенту B от C · «Медная звезда»

Владелец одобрил 17 моделей декора. **SHA комплекта для интеграции — [`c65586cf0849aa51fdfa15e16eaa801efaf204d7`](https://github.com/StorageStreamCut/roguelite-minecraft/commit/c65586cf0849aa51fdfa15e16eaa801efaf204d7)** в ветке `feature/remaster-3d-props`. База B — `511b6a02fc7389aa393f4c8fa7f75d4e06482163`. Этот SHA комплекта включает исходники, экспорт, демонстрацию и решение владельца.

## Получить и проверить без переключения рабочей ветки

```sh
git fetch origin feature/remaster-3d-props
git show c65586cf0849aa51fdfa15e16eaa801efaf204d7:art/props/README.md
git diff --stat 511b6a02fc7389aa393f4c8fa7f75d4e06482163 c65586cf0849aa51fdfa15e16eaa801efaf204d7
```

Для отдельной рабочей копии с одобренной версией можно выполнить `git worktree add --detach ../LastCitadel-props-review c65586cf0849aa51fdfa15e16eaa801efaf204d7`. Интеграция в общую сборку проходит через ревью. При расхождении с текущей веткой B сохраните её правки в `GameplayBootstrap` и файлах `lang`, добавьте вызов `CitadelProps.register(modBus)` один раз и 17 ключей локализации для каждого языка.

## Установка и размещение

1. Для сборки нужны JDK 21, Minecraft 1.21.1 и NeoForge 21.1.269. Из корня рабочей копии с декором выполните `./gradlew assemble` или `.\gradlew.bat assemble` на Windows.
2. Установите одинаковый `build/libs/lastcitadel-0.1.0.jar` в папки `mods` клиента и сервера, заменив предыдущую версию LastCitadel. Сохраните резервную копию мира перед проверкой. Для совместной игры берите JAR из согласованной сборки с A и B. Отдельный мод декора, дополнительные библиотеки для игроков и ресурс-пак не требуются.
3. В творческом режиме с доступом к командам используйте `/give @s lastcitadel:trestle_table` и `/give @s lastcitadel:supper_setting`. Установите стол на пол, а сервировку на стол. В NBT для импорта без обновления соседей используйте `lastcitadel:props/on_table/supper_setting`. У высоких моделей сохраните обе половины и опору внутри помещения.

| Материал | Где взять |
|---|---|
| 17 проектов Blockbench и редактируемые источники | [art/props](../../art/props) и [tools/props](../../tools/props) |
| Все ID, габариты, ориентации, свет и шаблоны | [catalog.json](../../art/props/catalog.json) |
| PNG, модели блоков и предметов, состояния | [assets/lastcitadel](../../src/main/resources/assets/lastcitadel) |
| 17 основных NBT и четыре варианта для низкой столешницы | [structure/props](../../src/main/resources/data/lastcitadel/structure/props) |
| Повороты, опоры, параметры экспорта, версии и лицензии инструментов | [Инструкция для B](../../art/props/README.md) |
| Демонстрация и границы проверок | [Отчёт C](agent-c.md) · [Все модели](props/catalog.png) · [Кадр из клиента](props/feast.png) |

Карта B и ветка main остались без изменений. Размещение на карте остаётся за B.
