# LastCitadel · Исполнитель C

## C-R01 · R-ART · Декор таверны и цитадели · 31.12.2026

**APPROVED** · 31.12.2026 владелец одобрил показанный комплект «Медная звезда» из 17 моделей в версии `1e81b200bd16976ae7111853e38b986fe9360ae5`. Работа C по этому комплекту завершена. Для продолжения нужно отдельное поручение.

- Ветка `feature/remaster-3d-props`, коммит реализации `a0821d6a30c01c3bb4e5407a3bb2bed2398eceda`.
- База B `origin/feature/gameplay-content` на `511b6a02fc7389aa393f4c8fa7f75d4e06482163`, чтобы использовать существующий GameplayBootstrap и набор определений B.
- [ТЗ R1.2 из origin/main](https://github.com/StorageStreamCut/roguelite-minecraft/blob/c66a819592cdbc4f650ba5e33ca8c4678c6aa7b0/docs/spec/TZ_03_Remaster_After_Playtest.md) · [контракт](../contracts.md). Для документации, журналов и diff применялся локальный Context Mode.

### Одобренная демонстрация

[Таверна в клиенте](props/tavern.png) · [Стол и стойка](props/feast.png) · [Люстра](props/chandelier.png) · [Оружейные стойки](props/watch.png) · [Все 17 моделей в Blender](props/catalog.png).

![Сервировка в клиенте Minecraft 1.21.1](props/feast.png)

Игровые кадры сняты в отдельном проверочном мире. Карта B не менялась. Визуал Blender и автономный просмотрщик построены по игровым JSON и PNG, с собственным студийным освещением.

### Передача B и границы интеграции

[Инструкция, все ID, повороты, примеры размещения, лицензии и пути](../../art/props/README.md) · [Габариты и состояния](../../art/props/catalog.json). Для локального вращения всех моделей выполните `python tools/props/gallery.py` из корня ветки и откройте `build/LastCitadel-Props.html`.

- В [art/props](../../art/props) и [tools/props](../../tools/props) находятся авторские проекты Blockbench, геометрия, материалы, экспортёр и просмотр. Оригинальные модели и PNG принадлежат проекту по общей лицензии. Для NBT использована библиотека nbtlib из инструментария B.
- Экспорт лежит в `assets/lastcitadel/{blockstates,models/block/props,models/item,textures/block/props,lang}` и [data/lastcitadel/structure/props](../../src/main/resources/data/lastcitadel/structure/props). Всего 17 ID и 21 шаблон, включая четыре варианта для низкой столешницы.
- [CitadelProps](../../src/main/java/dev/lastcitadel/gameplay/CitadelProps.java) использует штатный API NeoForge. В [GameplayBootstrap](../../src/main/java/dev/lastcitadel/gameplay/GameplayBootstrap.java) добавлена одна строка регистрации. Сохраняются обычные состояния блоков. Регистрировать отдельные маркеры, ставить ещё один мод или менять схему A не нужно.
- Новых runtime-зависимостей нет. Использован действующий формат A/B, отдельного ответа A/B об интеграции пока нет. Изменения переданы в ветке C для ревью. Слияние в A, B и main не выполнялось.

### Проверка и ограничения

`assemble` прошёл на Java 21 с NeoForge 21.1.269. В клиенте Minecraft 1.21.1 через шаблоны размещено 47 экземпляров всех 17 ID. Состояние низкой сервировки в этом показе пересчитано при обновлении соседей. После съёмки для импорта без обновлений добавлены четыре готовых NBT с `on_table=true`. Повторно собран только `jar`, проверены `tools/verify_jar.py`, состав 17 комплектов и палитры 21 NBT в JAR, а также `git diff --check`. Служебная сцена и код съёмки в поставку не входят.

Ручная установка предметами, повторный импорт четырёх вариантов в клиенте, открытие исходников самим редактором Blockbench, перенос в карту B и работа на выделенном сервере отдельно не проверялись. Полная QA и M3 не проводились. Известные ограничения для строителя — запас места вокруг большого обода и обе ячейки высоких моделей внутри шаблона. Посадка на стулья и подбор оружия в статический декор не входят.

## C-R02

**APPROVED** · 31.12.2026 владелец одобрил показанный в Minecraft комплект «Рубеж зари» из 41 модуля и 19 сборок в версии `572ef44a3c84299dc134ff32bf3c653c1fdac796`. B подтвердил размеры, ID и формат. Комплект готов к интеграции агентом B. Работа C по второй партии завершена.

### Передача агенту B

**SHA реализации — [`905b34b2cf5a1e5ad9007334afb4ae02a4cd8225`](https://github.com/StorageStreamCut/roguelite-minecraft/commit/905b34b2cf5a1e5ad9007334afb4ae02a4cd8225)**. Ветка `feature/remaster-3d-props`. Этот коммит содержит всю вторую партию и рассчитан на уже подключённый C-R01. Родитель `5f07625` добавляет только предложение по размерам в отчёт C. Карту, разметку и подключение к игровой сборке ведёт B.

[Предложение C](https://github.com/StorageStreamCut/roguelite-minecraft/blob/5f0762596b702faf8957440ebbbdf72bf9856e26/docs/handoff/agent-c.md#L34) · [Подтверждение B](https://github.com/StorageStreamCut/roguelite-minecraft/blob/e748bf0a20999a1303be5da42504542e06f49feb/docs/handoff/agent-b.md#c-r02) · [ТЗ R1.2 из origin/main](https://github.com/StorageStreamCut/roguelite-minecraft/blob/c66a819592cdbc4f650ba5e33ca8c4678c6aa7b0/docs/spec/TZ_03_Remaster_After_Playtest.md).

[Установка, опоры, размещение, версии и лицензии](../../art/architecture/README.md) · [Каталог ID и локальных координат](../../art/architecture/catalog.json) · [Редактируемые .bbmodel](../../art/architecture/) · [PNG](../../src/main/resources/assets/lastcitadel/textures/block/architecture) · [Модели](../../src/main/resources/assets/lastcitadel/models/block/architecture) · [NBT](../../src/main/resources/data/lastcitadel/structure/architecture).

Для просмотра коммита без переключения рабочей ветки выполните в репозитории

```sh
git fetch origin feature/remaster-3d-props
git show 905b34b2cf5a1e5ad9007334afb4ae02a4cd8225:art/architecture/README.md
```

Регистрация вынесена в [CitadelArchitecture.java](../../src/main/java/dev/lastcitadel/gameplay/CitadelArchitecture.java). В `GameplayBootstrap` добавлен один вызов на общей шине. Код `CitadelProps` и экспорт первой партии не менялись. В `assets/lastcitadel` добавлены варианты блоков, предметы, текстуры и ключи `ru_ru` и `en_us`. [Исходники инструментов](../../tools/architecture/) используют общие функции мастерской из `tools/props` для упаковки PNG, рендера в Blender и автономного просмотра. Схема, ядро A, карта и интерфейс B без правок. Слияние не выполнялось.

### Согласованные размеры и ID

Основа — [геометрия B](../kingdom.md) на `511b6a02fc7389aa393f4c8fa7f75d4e06482163`, `tools/kingdom_rooms.py`, [контракт схемы 1](../contracts.md). Minecraft 1.21.1, NeoForge 21.1.269, JDK 21. Обычные блоки `lastcitadel:<id>`, шаблоны `lastcitadel:architecture/<имя>` в `data/lastcitadel/structure/architecture`. Внутри только палитра и блоки, без команд, сущностей, маркеров и воздуха. Новых игровых библиотек нет.

Размеры ниже в блоках X×Y×Z. До поворота фасад смотрит на север (−Z), начало в минимальном углу на уровне ног, пол на один блок ниже. Поддерживаются повороты 0/90/180/270° вокруг Y. Шаблоны рассчитаны на подготовленное свободное место. Стыку `hall` оставляем непрерывный проход шириной 3, высотой 3 по краям и 4 по центру. В системе арки центр у ног (2,0,0). Ворота имеют второй слой за фасадом, его нужно оставить внутри своей комнаты.

| Назначение | Имена готовых шаблонов | Размер | ID блоков без префикса |
|---|---|---|---|
| Готические двери, одиночные и двойные | `vesper_door`, `vigil_door`, `vesper_double`, `vigil_double` | 1×2×1 и 2×2×1 | `vesper_door`, `vigil_door`, штатный DoorBlock |
| Большая арка и двойная аркада | `vesper_arch`, `vesper_arcade` | 5×6×1 и 9×6×1 | Опоры `pier_*`, `arch_spring_left`, `arch_spring_right`, `arch_key`, `arch_finial`, `arch_spire` |
| Узкая арка под одну дверь | `lancet_arch` | 3×4×1 | Опоры `spire_*`, `lancet_hood`, `lancet_tip` |
| Ворота, поднятая и опущенная решётки | `gate_raised`, `gate_closed` | 5×6×2 | Большая арка и `gate_winch`, `gate_chain`, `gate_lintel`, `gate_grate`, `gate_teeth`. Два статических варианта, закрытый только вне действующего прохода |
| Два разборных ордера колонн | `pier`, `spire` | 1×5×1 и 1×4×1 | `pier_base`, `pier_shaft`, `pier_cap`, `spire_base`, `spire_shaft`, `spire_cap`. Секции ствола можно повторять |
| Витражи | `sunrose`, `nocturne` | 3×4×1 и 1×3×1 | `rose_<x><y>`, x=0…2 слева направо по +X, y=0…3 снизу вверх, и `nocturne_foot`, `nocturne_mid`, `nocturne_head` |
| Фонари на стену | `sun_cresset`, `moon_cresset` | 1×1×1 | Как у шаблонов |
| Знамёна на стену | `banner_dawn`, `banner_dusk` | 1×2×1 | Как у шаблонов |
| Рельефные гербы на стену | `arms_dawn`, `arms_dusk` | 1×1×1 | Как у шаблонов |

Монтаж настенного декора на грань стены, опора за ним со стороны +Z. Направление задаёт `facing`. У дверей, знамён, пят арок и пинаклей обе половины сохраняются вместе. Решётка декоративная. Логика смены состояния ворот и карта в работу C не входят.

### Демонстрация владельцу

![Стенд в клиенте Minecraft](architecture/chapel.png)

[Все 16 игровых кадров](architecture/README.md) · [Оба варианта ворот](architecture/portcullis.png) · [Петли в открытом положении](architecture/opened.png) · [Витраж](architecture/sunrose.png) · [Лист 19 сборок в Blender](architecture/catalog.png).

Для оценки — масштаб аркады рядом с малой дверью, читаемость узоров на стекле и ткани, силуэт герсы с обеих сторон, различие солнечного и ночного орденов. Кадры сняты в отдельных проверочных мирах без правок карты B. Часть стенда подсвечена штатными невидимыми блоками света Minecraft. Стенд и код съёмки не входят в игровой JAR. Для вращения сборок в браузере выполните `python tools/architecture/gallery_kit.py` из корня ветки и откройте `build/LastCitadel-Architecture.html`.

### Проверки и ограничения

Context Mode · JDK 21 · NeoForge 21.1.269. Прошли `assemble`, обновление `jar`, `tools/verify_jar.py` и `git diff --check`. Сверены 41 ID, 67 файлов моделей блоков и палитры 19 NBT внутри JAR, свободный объём 3/4/3 в каждом слое прохода и наличие 21 шаблона C-R01. В Minecraft 1.21.1 на финальном стенде размещено 75 экземпляров всех 19 сборок. Створки открыты и закрыты штатным методом DoorBlock. Съёмка проходила без звука.

Отдельно не проверялись открытие исходников самим редактором Blockbench, ручная установка каждого модуля, редстоун, все комбинации поворотов, перезагрузка мира, выделенный сервер, FPS и интеграция в карту B. Известных блокирующих визуальных дефектов при съёмке не обнаружено. При замене закрытой решётки на поднятую надо освободить нижние ячейки заднего слоя. Пустое пространство шаблона не затирает существующие блоки.

## C-R03

**IN_PROGRESS** · 31.12.2026 · «Пепел короны», модульные декорации Проклятого королевства. [ТЗ R1.2, R-ART](https://github.com/StorageStreamCut/roguelite-minecraft/blob/c66a819592cdbc4f650ba5e33ca8c4678c6aa7b0/docs/spec/TZ_03_Remaster_After_Playtest.md#r-art-модели-текстуры-анимации-эффекты).

### C → B · предложение по размерам, формату и ID

B, прошу подтвердить новую таблицу в своём handoff. Сохраняю [принятый для C-R02 стык](https://github.com/StorageStreamCut/roguelite-minecraft/blob/e748bf0a20999a1303be5da42504542e06f49feb/docs/handoff/agent-b.md#c-r02) и схему 1. Весь новый набор использует **блоки `lastcitadel:ash_<суффикс>`** и **шаблоны `lastcitadel:ruins/<имя>`**. Список ниже даёт суффиксы без `ash_`. Для пары `{left,right}` или `{near,far}` нужны оба ID. Оси X×Y×Z, фасад −Z, минимум у ног (0,0,0), пол Y = −1, опора настенного декора +Z, вращение 0/90/180/270° вместе с `facing` и обеими половинами высоких блоков. В паре повозки `near` стоит на Z = 0, `far` на Z = 1.

| Сборки NBT | Габарит в блоках | Суффиксы блоков |
|---|---|---|
| `oath`, `mourner`, `helm` | 1×3×1, 3×3×1, 1×1×1 | `plinth`, `oath`, `mourner`, `wing_{left,right}`, `helm` |
| `epitaph`, `cross`, `tomb` | 1×1×1, 1×2×1, 1×2×2 | `epitaph`, `cross`, `slab` |
| `stump`, `pillar`, `drum` | 1×2×1, 1×3×1, 1×1×1 | `foot`, `flute`, `break`, `drum` |
| `arch`, `breach`, `cloister` | 5×6×1, 5×5×1, 9×6×1 | В дополнение к колоннам `cap`, `shard`, `span_{left,right}`, `key`, `crown`, `spur_{left,right}` |
| `chalice`, `lectern`, `votive`, `shrine` | 1×2×1, 1×2×1, 1×1×1, 3×2×1 | `chalice`, `lectern`, `votive` |
| `obelisk`, `splinter` | 1×4×1, 1×3×1 | `root`, `rune`, `eye`, `point`, `split` |
| `gibbet`, `cage`, `fetters`, `manacles` | 1×3×1, 1×1×1, 1×2×1, 1×1×1 | `gibbet`, `cage`, `chain`, `fetters`, `manacles` |
| `blades`, `pikes`, `arsenal` | 1×2×1, 1×2×1, 2×2×1 | `blades`, `pikes` |
| `stakes`, `mantlet`, `barricade`, `chips`, `scrap` | 1×1×1, 1×2×1, 3×2×1, два по 1×1×1 | `stakes`, `mantlet`, `chips`, `scrap` |
| `wagon`, `handcart` | 3×2×2, 2×2×1 | `axle_{near,far}`, `bed_{near,far}`, `yoke_{near,far}`, `tumbril`, `shafts` |
| `banner_crown`, `banner_stag`, `arms_crown`, `arms_stag` | Два по 1×2×1 и два по 1×1×1 | Как у шаблонов |

`arch` и `breach` сохраняют у `hall` центр (2,0,0), а `cloister` — центры (2,0,0) и (6,0,0). Свободный габарит 3/4/3 включает блоки и коллизии. Для `gibbet` и `fetters` над шаблоном нужна балка, для `manacles`, знамён и гербов — стена. Алтари и обелиски статические, без логики или маркеров OBJECTIVE. Все сборки разреженные, без воздуха, сущностей, команд, наград и маркеров. Регистрация отдельно, штатные JSON/PNG/NBT, без новых игровых зависимостей. Размещение в мире и интеграция остаются у B.
