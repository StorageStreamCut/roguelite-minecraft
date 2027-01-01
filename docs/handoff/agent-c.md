# LastCitadel · Исполнитель C

**Одобрено 01.01.2027** · [Боковой удар Воина и выстрел Следопыта](#c-r05--повторный-показ-двух-эталонов). Модели C-R04 одобрены. Этап C-R05 остаётся открытым.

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

**APPROVED** · 31.12.2026 · Владелец одобрил «Пепел короны» в версии [`5f06b2f`](https://github.com/StorageStreamCut/roguelite-minecraft/commit/5f06b2f4663d53c853466e2a1c52baeed324aa85). [ТЗ R1.2, R-ART](https://github.com/StorageStreamCut/roguelite-minecraft/blob/c66a819592cdbc4f650ba5e33ca8c4678c6aa7b0/docs/spec/TZ_03_Remaster_After_Playtest.md#r-art-модели-текстуры-анимации-эффекты).

### Показ владельцу

![Все 36 сборок «Пепел короны» на одном стенде в Minecraft 1.21.1](ruins/overview.png)

[Общий план в 4K](ruins/overview.png) · [26 крупных планов и открытие мира](ruins/README.md) · [Стенд NBT](ruins/exhibit.nbt) · [Мастерская и установка](../../art/ruins/README.md) · [Каталог координат и опор](../../art/ruins/catalog.json).

Показ принят. Комплект передан B для включения в его сборку.

### Что восстановлено

- Ветка `feature/remaster-3d-props`. Реализация [`591cd92f8ce434a6b536a01eed081f29cd852be9`](https://github.com/StorageStreamCut/roguelite-minecraft/commit/591cd92f8ce434a6b536a01eed081f29cd852be9) восстановлена из локального Git bundle поверх [согласованного перечня `c76003c`](https://github.com/StorageStreamCut/roguelite-minecraft/blob/c76003c0a2f5f5ce05da1b9cc4022143eb7394bd/docs/handoff/agent-c.md#c-r03). В архиве были все 52 ID и 36 шаблонов. Ни один исходник или игровой экспорт не потребовал повторной генерации.
- Показ [`a190b38e2ded4b5f076016949e2c49517f0e4d9c`](https://github.com/StorageStreamCut/roguelite-minecraft/commit/a190b38e2ded4b5f076016949e2c49517f0e4d9c) добавляет общий кадр клиента, переносимый стенд 37×17×33 и кнопку «Все 36 в Minecraft» в [автономной галерее](../../tools/ruins/gallery_ruins.py). Для сборки HTML из корня выполните `python tools/ruins/gallery_ruins.py`. По кнопке «В игре» виден кадр выбранной сборки. Студийные виды и экран вращения подписаны отдельно от игровых кадров.
- [52 редактируемых проекта Blockbench](../../art/ruins/) со встроенными атласами, [инструменты и материалы](../../tools/ruins/), [64 PNG](../../src/main/resources/assets/lastcitadel/textures/block/ruins), [96 JSON моделей блоков](../../src/main/resources/assets/lastcitadel/models/block/ruins), по 52 [состояния](../../src/main/resources/assets/lastcitadel/blockstates) и [модели предметов](../../src/main/resources/assets/lastcitadel/models/item), RU/EN и [36 NBT](../../src/main/resources/data/lastcitadel/structure/ruins). 22 высоких модуля имеют отдельные верхнюю и нижнюю половины.
- [KingdomRuins](../../src/main/java/dev/lastcitadel/gameplay/KingdomRuins.java) использует [регистрацию C-R02](../../src/main/java/dev/lastcitadel/gameplay/CitadelArchitecture.java) и штатные состояния NeoForge. Сохранены схема 1 и один JAR. Новых игровых зависимостей нет. Происхождение, версии и лицензии указаны в [инструкции](../../art/ruins/README.md#происхождение-и-лицензии).

### Минимальная проверка

На `591cd92` прошли `gradlew.bat --offline assemble` с JDK 21 и `tools/verify_jar.py`. Сверены фактические ID с перечнем, геометрия, UV и встроенные PNG с экспортом в JAR, палитры и координаты NBT с каталогом, пустые ячейки профиля 3/4/3. Проверен `git diff --check`. Для ТЗ, журналов и diff работал локальный Context Mode 2.2.23. CLI подтвердил подключение Codex. Встроенный `ctx_doctor` отметил расхождение записи MCP в проверке D3, при этом `ctx_index`, `ctx_search` и `ctx_execute` отработали.

В отдельном творческом мире Minecraft 1.21.1 с NeoForge 21.1.269 установлены все 36 шаблонов по одному разу. После размещения в мире были 52 разных ID `ash_*` в 137 ячейках. Общий кадр 3840×2160 снят в этой сессии, 26 кадров 1920×1080 сохранены из предыдущей. Стенд с подсветкой, средства съёмки и исходные проекты в JAR не входят.

Отдельно не проверялись повторное открытие архива мира, ручная установка каждого предмета, все повороты, работа на выделенном сервере, FPS и интеграция в карту B. Полный QA остаётся тестировщикам. При интеграции стоит проверить опоры подвесов и знамён после поворота и перезагрузки комнаты.

### C → B · согласованные размеры, формат и ID

[B подтвердил формат, размеры и ID в `20645a0`](https://github.com/StorageStreamCut/roguelite-minecraft/blob/20645a069af376cb383ac124ce001e2db72b23ad/docs/handoff/agent-b.md#L415). После одобрения владельцем B может перенести коммит реализации `591cd92` на базу C-R01 и C-R02 с сохранением своих ключей локализации. Слияние в B, A и main не выполнялось.

Весь набор использует **блоки `lastcitadel:ash_<суффикс>`** и **шаблоны `lastcitadel:ruins/<имя>`**. Список ниже даёт суффиксы без `ash_`. Для пары `{left,right}` или `{near,far}` нужны оба ID. Оси X×Y×Z, фасад −Z, минимум у ног (0,0,0), пол Y = −1, опора настенного декора +Z, вращение 0/90/180/270° вместе с `facing` и обеими половинами высоких блоков. В паре повозки `near` стоит на Z = 0, `far` на Z = 1.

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

## C-R04

**APPROVED** · 31.12.2026 · «Четыре клятвы» · Владелец одобрил Следопыта и Жреца в [показанной версии `e86e9d0`](https://github.com/StorageStreamCut/roguelite-minecraft/commit/e86e9d094fa78be359c506e7024b9091353afe0e). Все четыре класса одобрены.

Ветка `feature/remaster-3d-props` · [Коммит моделей, экспортов и кадров `6dbf73e0159914faa17e84fd1bcb258757d9dd85`](https://github.com/StorageStreamCut/roguelite-minecraft/commit/6dbf73e0159914faa17e84fd1bcb258757d9dd85) · [ТЗ R1.2, R-ART](https://github.com/StorageStreamCut/roguelite-minecraft/blob/c66a819592cdbc4f650ba5e33ca8c4678c6aa7b0/docs/spec/TZ_03_Remaster_After_Playtest.md#r-art-модели-текстуры-анимации-эффекты)

Первый комплект `b2cd263` отклонён. Направление Воина и Мага из `4d59858` одобрено, их модели из `93b8a5c` **APPROVED**. Исходники, текстуры, игровые файлы и карточки обоих сохранены без изменений. После замечаний к паре из `8fc2a6d` восстановлены локальные правки в 19 файлах. У Жреца устранено мерцание на стыке обуви и подола, отделка подогнана к ткани и переплёту.

### Показ владельцу

![Следопыт и Жрец в Minecraft 1.21.1](classes/duo.png)

[Пара сзади](classes/reverse.png) · [Четыре класса спереди](classes/minecraft.png) · [Четыре класса сзади](classes/minecraft-rear.png) · [Студийные виды пары](classes/hunt.png) · [Общий лист](classes/turnaround.png) · [Силуэты](classes/silhouettes.png) · [Полоса для A](classes/v3.png)

Владелец принял обе модели по кадрам из Minecraft.

- **Следопыт** — посадка капюшона с прошитой каймой, переход от короткого плаща и кожаного верха к широким штанам со складками, высокие сапоги с отворотами, пряжками и отдельной подошвой. Сохранены колчан, короткий лук и кинжал.
- **Жрец** — светлое облачение с бордовыми вставками, закрытый серебряный шлем с позолотой, раскрытая книга с печатями над ладонью вместо посоха. Сзади видны переплёт и отделка плаща.

### Материалы для A и B

[Исходники Blockbench и Blender](../../art/classes/) · [Описание формата и повторная съёмка](../../art/classes/README.md) · [Инструменты экспорта и показа](../../tools/classes/)

| Порядок A | ID | Карточка A | Геометрия и атлас B | Узлы снаряжения |
|---|---|---|---|---|
| Воин | `warrior` | [PNG](../../src/main/resources/assets/lastcitadel/textures/gui/classes/warrior.png) | [JSON](../../src/main/resources/assets/lastcitadel/figures/classes/warrior.json) · [PNG](../../src/main/resources/assets/lastcitadel/textures/entity/classes/warrior.png) | `sword_shield`, `shield` |
| Следопыт | `ranger` | [PNG](../../src/main/resources/assets/lastcitadel/textures/gui/classes/ranger.png) | [JSON](../../src/main/resources/assets/lastcitadel/figures/classes/ranger.json) · [PNG](../../src/main/resources/assets/lastcitadel/textures/entity/classes/ranger.png) | `short_bow`, `dagger`, `quiver` |
| Маг | `mage` | [PNG](../../src/main/resources/assets/lastcitadel/textures/gui/classes/mage.png) | [JSON](../../src/main/resources/assets/lastcitadel/figures/classes/mage.json) · [PNG](../../src/main/resources/assets/lastcitadel/textures/entity/classes/mage.png) | `staff` |
| Жрец | `priest` | [PNG](../../src/main/resources/assets/lastcitadel/textures/gui/classes/priest.png) | [JSON](../../src/main/resources/assets/lastcitadel/figures/classes/priest.json) · [PNG](../../src/main/resources/assets/lastcitadel/textures/entity/classes/priest.png) | `book_float`, `book_spine` |

**A** получает карточки 720×800 RGBA. Нижние 200 строк прозрачны. Общая полоса без рамок и надписей хранится вне JAR.

**B** получает JSON и атласы 512×512 в пространстве имён `lastcitadel`. Одна единица равна 1/16 блока. Начало `root` у подошв, +Y вверх, фасад −Z. Позы `neutral` и `presentation`, точки крепления `grip_r`, `grip_l`, `back`, `belt`. Походный вариант Воина `mounts.stowed` переносит меч на `sword_mount`.

У Жреца узел `book_float` закреплён на `torso` независимо от кисти. Обложки `cover_l`, `cover_r` и страницы `leaf_l`, `leaf_r` привязаны к корешку `book_spine`. Для перелистывания предусмотрена локальная ось Y. Боевой ID `wand`, способности и хитбоксы сохранены.

### Минимальная проверка

Локальный Context Mode 2.2.23, JDK 21, Minecraft 1.21.1, NeoForge 21.1.269. Прошли `runClient` с `-Pprobe=oaths` и `-Pfixture=false`, затем `jar` и `git diff --check`. В отдельном мире сняты четыре кадра из игровых JSON и PNG. В JAR сверены все 12 ресурсов классов, код стенда в него не входит. У пары проверены встроенные атласы Blockbench и прозрачный низ карточек.

Показ статический. Книга расположена над ладонью. Анимации, замена модели игрока и подключение к экрану выбора класса в этот пункт не входят. После интеграции QA стоит проверить масштаб на экране выбора и положение книги при движении. Полный QA не проводился.

**Работа C по C-R04 завершена.** Материалы готовы для A и B. Для следующего пункта нужно отдельное поручение владельца.


## C-R05

**REJECTED** · 31.12.2026 · Первый показ базовых классовых анимаций «Четыре клятвы»

[Версия показа `fffce9c08b25fa151f129a50b4822a9a254c5be8`](https://github.com/StorageStreamCut/roguelite-minecraft/commit/fffce9c08b25fa151f129a50b4822a9a254c5be8) · [передача A/B `a45f0e9`](https://github.com/StorageStreamCut/roguelite-minecraft/commit/a45f0e9) · [точки интеграции для B](c-to-ab-classes.md).

### Архив отклонённого показа в Minecraft Java 1.21.1

В первых девяти секундах каждого ролика видны ожидание, переход с шага на бег, прыжок с приземлением и реакция на урон. С 9,46 с начинаются классовые действия.

| Видео MP4 | Клипов | На что обратить внимание |
| --- | ---: | --- |
| [Воин · 15,48 с](motion/warrior.mp4) | 8 | Перенос веса при боковом ударе и замахе над головой, возврат меча и упор щитом |
| [Следопыт · 14,15 с](motion/ranger.mp4) | 8 | Изгиб плеч лука, натяжение, выпуск стрелы и переход к выпаду с кинжалом |
| [Маг · 14,52 с](motion/mage.mp4) | 7 | Дуга посоха и самостоятельное движение свободной руки при заклинании |
| [Жрец · 15,94 с](motion/priest.mp4) | 9 | Парение книги, призыв света и благословение. С 14-й секунды крупно показан поворот листа |

### Что передано

- [Четыре проекта Blender и таблица длительностей](../../art/motion) · [авторские траектории, экспорт и сценарий съёмки](../../tools/motion).
- [Риги](../../src/main/resources/assets/lastcitadel/figures/motion) используют атласы одобренных [моделей C-R04](../../art/classes). [Клипы NeoForge](../../src/main/resources/assets/lastcitadel/neoforge/animations/entity/classes) проигрываются через штатные `AnimationHolder` и `KeyframeAnimations`. [Клиентский адаптер](../../src/main/java/dev/lastcitadel/client/animation) принимает время и веса слоёв. У ходьбы и бега общая фаза шага. Реакция на удар, парение книги и поворот листа накладываются отдельно.
- A получил четыре портрета, B получил четыре модели и их атласы в каталогах `.tools/from-C/C-R04-402df8f` своих рабочих копий. Формат и вызовы сверены с кодом B на `814d665`. Запрос на подтверждение передан B. Ответ по C-R05 пока не зафиксирован.

### Минимальная проверка и границы показа

Context Mode 2.2.23. По журналу успешного `jar runClient` на NeoForge 21.1.269 записаны четыре ролика 1600×900, 48 кадров/с в отдельном мире. В JAR сверены 32 JSON анимаций, четыре рига и четыре атласа. Код съёмки в JAR не входит. Проверены `git status` и `git diff --check`.

В роликах действия запускает сценарий. Камера, подписи, следы оружия и световые акценты относятся к показу. Вызовы из реального боя, вид от первого лица и сетевой режим не проверялись. Обработчики, баланс, способности и протокол сохранены.

**Владелец отклонил первый показ.** Модели C-R04 сохранили одобрение. Для повторного показа владелец выбрал два движения. Слияния с A, B и main не было.

## C-R05 · повторный показ двух эталонов

**APPROVED** · 01.01.2027 · Два эталонных движения · Ветка `feature/remaster-3d-props` · [Реализация `cd6da3441b33ceaf7505179bda583a441642d071`](https://github.com/StorageStreamCut/roguelite-minecraft/commit/cd6da3441b33ceaf7505179bda583a441642d071).

После `git fetch origin` исходная точка C совпадала с `origin/feature/remaster-3d-props` на `83963bf`. Локальных правок и неопубликованных коммитов на старте не было. До правки ключей [разобраны 30 игровых видеопримеров](../../art/motion/reference-study.md#второй-просмотр-перед-правкой-ключей). В этот счёт входят № 01–27 первой подборки и три дополнительных игровых ролика. Спортивные записи № 28–30 в него не входят.

### Проверить в Minecraft Java 1.21.1

| Запись и исходник | Планы в 1× | Планы в 0,25× |
| --- | --- | --- |
| [Воин · 25,5 с](motion/warrior-sweep.mp4) · [Blender](../../art/motion/warrior.blend) | 0:00 спереди, 0:02 сбоку, 0:04 хват | 0:06 спереди, 0:12,5 сбоку, 0:19 хват |
| [Следопыт · 34,5 с](motion/ranger-shot.mp4) · [Blender](../../art/motion/ranger.blend) | 0:00 спереди, 0:03 сбоку, 0:06 первый выстрел | 0:07,5 спереди, 0:18,5 сбоку, 0:29,5 первый выстрел |

- **Воин.** В [`sweep`](../../tools/motion/sweep.py) ладонь сохраняет хват на рукояти. Воин переносит вес на заднюю ногу и начинает разворот с таза. Передняя стопа опускается до быстрого прохода клинка. Щит выходит из дуги. На 0:09,6 и 0:16,1 видны направление кромки и перенос веса. Рука гасит движение, меч возвращается ниже рабочей дуги.
- **Следопыт.** В [`draw` и `loose`](../../tools/motion/archery.py) кисть, хвостовик и обе части тетивы сходятся у щеки. Плечи лука сгибаются раздельно. После 35 мс разгона стрела продолжает движение самостоятельно. Тянущая кисть уходит назад, передняя рука остаётся вытянутой. В профиль выпуск виден на 0:24,95. На 0:29,85 показан прямой вход в `loose`, без проигрывания `draw`. Подготовка не задерживает первый выстрел.

[Исходники и воспроизведение](../../art/motion/README.md) · [Опоры и суставы](../../tools/motion/contacts.py) · [Сценарий съёмки](../../tools/motion/exhibit/Review.java). В двух проектах Blender упакованы текстуры, выделен диапазон нужного действия. Натяжение и выпуск стыкуются без промежуточного кадра ожидания.

### Проверка и границы работы

- Локальный Context Mode 2.2.23 использован для ТЗ, журналов и диффов. CLI-проверка прошла, MCP работал. Встроенный `ctx_doctor` по-прежнему отмечает D3 для записи хоста. Настройки не менялись.
- JDK 21, NeoForge 21.1.269. Сборка JAR и запись в отдельном мире прошли успешно. В JAR сверены 32 клипа, четыре рига, четыре атласа и отсутствие кода съёмки. Выполнены `git status` и `git diff --check`.
- Оба немых MP4 записаны из буфера клиента в 1920×1080 при 60 кадрах/с. Камера внутри плана неподвижна. Замедление получено изменением шага времени в клиенте. Проверены кадры замаха, прохода, возврата, натяжения и отделения стрелы. В показе нет следов оружия и частиц.
- Действия запускает сценарий. Вызовы из реального боя, вид от первого лица и сетевой режим не проверялись. Боевая логика, баланс, тайминги игровых событий, модели C-R04, остальные 29 клипов и первый комплект видео сохранены. Слияний с A, B и main не было.

**Решение владельца от 01.01.2027.** После просмотра в Minecraft одобрены боковой удар Воина (`sweep`) и выстрел Следопыта (`draw` и `loose`) из `cd6da34`. Сохранить их как эталоны для дальнейшей работы над C-R05. Остальные 29 клипов и подключение к бою в этот показ не входили. Новые модели оружия для четырёх классов и интерфейса A запланированы после завершения всего этапа анимаций. Работа над ними не начата.
