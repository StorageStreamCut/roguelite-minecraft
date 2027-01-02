# Гарнизон Прилива · D-R05

[Шесть кадров Minecraft](../../docs/handoff/npc/garrison/index.html) · [Blender](garrison.blend) · [Атлас 512 × 256](../../src/main/resources/assets/lastcitadel/textures/entity/npc/garrison.png) · [Каталог D](../../src/main/resources/assets/lastcitadel/figures/npc/catalog.json)

Три запроса `NEEDS_MODEL_FROM_D` из [каталога F-R02.2](https://github.com/StorageStreamCut/roguelite-minecraft/blob/a91b53e0738fd048e03de879d118d8c89ef188d9/docs/npc-narrative/garrison-quarter-catalog.json). К обоим столбцам ID добавляется `lastcitadel:npc/`. Ссылка на `figureId` открывает исходник Blockbench. Высота в блоках измерена в Blender по верхней точке показной позы.

| Имя | npcId F | figureId D | Высота | Кубоиды | Предмет в `presentation` |
|---|---|---|---:|---:|---|
| Корд | `garrison/captain` | [garrison_captain](garrison_captain.bbmodel) | 1,972 | 111 | `grip_l → duty_book` |
| Ян | `garrison/recruit` | [garrison_recruit](garrison_recruit.bbmodel) | 1,849 | 100 | `grip_r → waster` |
| Арн | `garrison/instructor` | [garrison_instructor](garrison_instructor.bbmodel) | 1,955 | 99 | `grip_r → cane` |

- **Корд.** Командирская перевязь проходит от застёжки у правого плеча к поясу. Башня дозора на спине и на обложке журнала. Гребень загнут назад, чтобы не увеличивать высоту сверх двух блоков.
- **Ян.** Светлый короткий поддоспешник, узкие плечи, открытые волосы. У деревянного клинка видны рейки, поперечина и обмотанный конец. Плаща нет.
- **Арн.** Стёганка до колен, штопка на левой поле, три полосы на рукаве. Свисток закреплён на груди. Высота трости рассчитана для правого локтя в показной стойке на ровном полу. Для ходьбы, посадки и смены опоры скрывать предмет до появления отдельной анимации.

## Для B после приёмки

1. Разрешить временные ссылки F `garrison_*_tbd` по `npcId` через три новые строки `proposedBindings`. `markerTag: null` — привязок к маркерам на карте нет. У Корда выбрать одну модель вместо временного `guard`. Действующие `bindings` таверны и предложения для порта остаются отдельными.
2. Взять обновлённый `catalog.json`, три [геометрии](../../src/main/resources/assets/lastcitadel/figures/npc/) `garrison_*.json` и `textures/entity/npc/garrison.png`. Все три записи читаются через существующий путь `figures[].geometry`, как стражник D-R01. Общий атлас, индивидуальная посадка. `humanoid_v1`, 16 единиц на блок; масштаб уже учтён в геометрии. `shoe_*` и `shaft_*` — соседние дочерние узлы `shin_*` с общей точкой вращения.
3. В нейтрали скрыть поддеревья из `hideInNeutral` в записи фигуры. В Blockbench они выключены вместе с дочерними кубоидами. В Blender на трёх арматурах уже стоит `presentation`, текстура упакована. Подключение поведения, реплик и маршрутов — отдельная работа B.

## Повторить экспорт и показ

Из корня D с Pillow и Blender. Первая команда обновляет только три модели, общий лист и записи в существующем каталоге. `quay.py` также сохраняет их при пересборке каталога с нуля. Перед повторным экспортом сохранить отдельно ручные правки из редакторов.

```sh
python -B tools/npc/garrison.py
blender -b --factory-startup --python-exit-code 1 --python tools/npc/garrison_rig.py
```

Для стенда на отдельной копии B-R01 см. [подготовку каталога и команды Gradle](QUAY.md#мастерская-и-повтор-показа). При запуске заменить `-PclientDir=.tools/d-r02/show1 -Pprobe=npc-quay` на `-PclientDir=.tools/d-r05/show1 -Pprobe=npc-garrison`. Нужен новый пустой профиль. Стенд копирует четыре файла `region/*.mca` и открывает их с новыми метаданными Creative-мира. [Камеры и отрисовка](../../tools/npc/exhibit/HarbourView.java) используют игровой экспорт. Показ статический: фигуры рисуются клиентским стендом, в мир не добавляются сущности. Путь фактической съёмки указан в [отчёте](../../docs/handoff/agent-d.md).
