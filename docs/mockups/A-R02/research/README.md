# Last Citadel · A-R02 · Исследование интерфейсов

**40 разных игровых экранов, исходный HUD владельца и 6 профессиональных материалов.** Изучены до разработки двух эталонов. Для каждого кадра сохранены ссылка на публикацию, ссылка на изображение и конкретное наблюдение. Разметка некоторых кадров сделана издателями для руководств. Кинематографические сцены без интерфейса, повторные копии одного файла и материалы разборов в число 40 не включены.

## Что определяет макеты

- **Бой.** Здоровье, имена и состояние читаются сверху вниз слева. Чем ближе к центру, тем меньше постоянных элементов. Справа остаются общий ресурс и задача. Снизу разделены смена оружия и два активных умения. Время пишется цифрами.
- **Выбор.** Выбранному классу отведены один крупный предмет и одна колонка сведений. Каждая смена сохраняет расположение имени, роли, снаряжения и трёх способностей. Силуэт должен узнаваться даже в маленькой пиктограмме.
- **Контраст.** Сохранить только локальное затемнение и разную яркость. Общая холодная тональность допускает приглушённый красный для здоровья и естественный цвет материала. Не нужны ореолы, круги, обводка букв, жёлтый фокус или позолота.
- **Карта.** Только запись решения на будущее. Сохранить звёзды, постепенно проявляющиеся цветные события и развилки. Доступную связь отличать светлотой и непрерывностью линии. Макета карты на этом этапе нет.

## Главный ориентир

[Кадр владельца](https://github.com/StorageStreamCut/roguelite-minecraft/blob/c66a819592cdbc4f650ba5e33ca8c4678c6aa7b0/docs/references/ui/elden-ring-hud-reference.png) · [Примечания к нему](https://github.com/StorageStreamCut/roguelite-minecraft/blob/c66a819592cdbc4f650ba5e33ca8c4678c6aa7b0/docs/references/ui/README.md)

Отдельная шкала игрока длиннее полос союзников. Взгляд проходит от левого верхнего угла к центру и двум нижним действиям. Область над персонажем открыта. Для Last Citadel сохраняется эта иерархия. Уровень, расходники, выносливость и мана из чужой игры не добавляются. Эмблема заменяет портрет.

## 01–08 · Elden Ring Nightreign

![Снимки 01–08 · Elden Ring Nightreign](ui-01-08.webp)

**01 · [Разметка HUD в руководстве](https://www.fromsoftware.jp/manual/nightreign/ps5/screen.html)** · [кадр](https://www.fromsoftware.jp/manual/nightreign/resources/images/screen/fgr_01.jpg). Здоровье союзников видно сразу под шкалой игрока. Два действия внизу по центру оставляют открытым пространство перед персонажем. В нашем HUD отведём эти места умениям Z и X.

**02 · [Смена оружия](https://www.fromsoftware.jp/manual/nightreign/ps5/menu.html)** · [кадр](https://www.fromsoftware.jp/manual/nightreign/resources/images/menu/fgr_02_ps5.jpg). Связанная с выбранным мечом информация собрана в одном месте, остальная сцена видна. При смене класса обновлять один общий текстовый блок.

**03 · [Состояние отряда](https://www.fromsoftware.jp/manual/nightreign/ps5/menu.html)** · [кадр](https://www.fromsoftware.jp/manual/nightreign/resources/images/menu/fgr_03_ps5.jpg). Имена и оружие читаются вертикально на одной оси. Подробные параметры не нужны рядом с именем союзника во время боя.

**04 · [Инвентарь на фоне светлого неба](https://en.bandainamcoent.eu/elden-ring/news/elden-ring-nightreign-starter-guide-ps5)** · [кадр](https://p325k7wa.twic.pics/high/elden-ring/elden-ring-nightreign/01-news/ERN-Network-Test-Starter-Guide/Equipment.jpg). Подсказка про меч остаётся тёмной даже на белых облаках. Мягкое затемнение должно следовать за содержимым, не занимая всю ширину.

**05 · [Состав группы в сетевом тесте](https://en.bandainamcoent.eu/elden-ring/news/elden-ring-nightreign-starter-guide-ps5)** · [кадр](https://p325k7wa.twic.pics/high/elden-ring/elden-ring-nightreign/01-news/ERN-Network-Test-Starter-Guide/Status.jpg). Персонажи разделены интервалами. Группа в углу может расти вниз, не сдвигая собственное здоровье игрока.

**06 · [Карта поверх поля](https://www.fromsoftware.jp/manual/nightreign/ps5/menu.html)** · [кадр](https://www.fromsoftware.jp/manual/nightreign/resources/images/menu/fgr_01_ps5.jpg). Окно справа оставляет видимым персонажа слева. Одновременное чтение двух планов требует локального контраста.

**07 · [Два состояния раскрытия карты](https://www.fromsoftware.jp/manual/nightreign/ps5/basic.html)** · [кадр](https://www.fromsoftware.jp/manual/nightreign/resources/images/basic/fgr_08.jpg). Местность остаётся на месте, меняется плотность информации. После одобрения показывать новые события на уже проложенных путях.

**08 · [Стартовое меню](https://www.fromsoftware.jp/manual/nightreign/ps5/start.html)** · [кадр](https://www.fromsoftware.jp/manual/nightreign/resources/images/start/fgr_01.jpg). Текущая строка выделяется яркостью в коротком вертикальном списке. При выборе класса достаточно высветлить его символ и имя.

## 09–20 · Elden Ring

![Снимки 09–20 · Elden Ring](ui-09-20.webp)

**09 · [Бой с боссом](https://interfaceingame.com/screenshots/elden-ring-boss-fight/)** · [кадр](https://interfaceingame.com/wp-content/uploads/elden-ring/elden-ring-boss-fight-500x281.png). Углы отданы постоянным показателям. Длинная шкала противника смещена вниз. Не ставить постоянную полосу в центре.

**10 · [Выбор основы персонажа](https://interfaceingame.com/screenshots/elden-ring-character-selection/)** · [кадр](https://interfaceingame.com/wp-content/uploads/elden-ring/elden-ring-character-selection.png). Сравнить варианты легко, но повтор характеристик под каждым уводит взгляд от самого выбора. Для четырёх классов оставить сведения только об активном.

**11 · [Создание персонажа](https://interfaceingame.com/screenshots/elden-ring-chararacter-creation/)** · [кадр](https://interfaceingame.com/wp-content/uploads/elden-ring/elden-ring-chararacter-creation.png). Крупная фигура противопоставлена неподвижной колонке параметров. Заменить фигуру единственным хорошо освещённым предметом.

**12 · [Место благодати](https://interfaceingame.com/screenshots/elden-ring-grace/)** · [кадр](https://interfaceingame.com/wp-content/uploads/elden-ring/elden-ring-grace.png). Тёмный край за текстом плавно растворяется в локации. Контраст можно создать без прямоугольной панели и контура букв.

**13 · [Меню в игре](https://interfaceingame.com/screenshots/elden-ring-menu-in-game/)** · [кадр](https://interfaceingame.com/wp-content/uploads/elden-ring/elden-ring-menu-in-game.png). Инструменты расходятся к краям, главный проход остаётся виден. Для HUD сохранить свободную траекторию от прицела к цели.

**14 · [Экипировка](https://interfaceingame.com/screenshots/elden-ring-equipment/)** · [кадр](https://interfaceingame.com/wp-content/uploads/elden-ring/elden-ring-equipment.png). Даже маленький меч узнаётся по диагонали и длинной рукояти. В слоте использовать крупный силуэт без дублирующей рамки.

**15 · [Повышение уровня](https://interfaceingame.com/screenshots/elden-ring-level-up/)** · [кадр](https://interfaceingame.com/wp-content/uploads/elden-ring/elden-ring-level-up.png). Ровная правая ось удерживает изменяемые числа. У цифр в отсчёте должна быть одинаковая ширина, чтобы текст не смещался.

**16 · [Кузница](https://interfaceingame.com/screenshots/elden-ring-smithing-table/)** · [кадр](https://interfaceingame.com/wp-content/uploads/elden-ring/elden-ring-smithing-table.png). В одном ряду различаются имя, число и результат. В описании приёма соединить название с длительностью отката.

**17 · [Вход в новую область](https://interfaceingame.com/screenshots/elden-ring-new-area/)** · [кадр](https://interfaceingame.com/wp-content/uploads/elden-ring/elden-ring-new-area.png). Крупное название временно забирает центр. В боевом состоянии цель и этап должны уйти к правому краю.

**18 · [Распределение фляг](https://interfaceingame.com/screenshots/elden-ring-flask-allocation/)** · [кадр](https://interfaceingame.com/wp-content/uploads/elden-ring/elden-ring-flask-allocation.png). Два различимых силуэта помогают понять, что изменит действие. Для экипировки важнее разный профиль предметов, чем цветная подложка.

**19 · [Получение предмета](https://interfaceingame.com/screenshots/elden-ring-pick-item/)** · [кадр](https://interfaceingame.com/wp-content/uploads/elden-ring/elden-ring-pick-item.png). В награде внимание удерживает одиночная вещь на тихом фоне. Предмет класса можно показать без подиума и рамки.

**20 · [Диалог на светлом пейзаже](https://interfaceingame.com/screenshots/elden-ring-dialogue/)** · [кадр](https://interfaceingame.com/wp-content/uploads/elden-ring/elden-ring-dialogue.png). К низу сцена темнее, чем за героями. Контраст локального текста не требует затемнять передний план целиком.

## 21–25 · Dark Souls III

![Снимки 21–25 · Dark Souls III](ui-21-25.webp)

**21 · [Боевой HUD](https://www.fromsoftware.jp/manual/darksouls3/ps4/screen.html)** · [кадр](https://www.fromsoftware.jp/manual/darksouls3/static/images/ps4/screen/ingame.png). Изношенная стена и доспехи создают много шума. Тонким полосам в углу нужна собственная спокойная область.

**22 · [Костёр](https://www.fromsoftware.jp/manual/darksouls3/ps4/bonfire.html)** · [кадр](https://www.fromsoftware.jp/manual/darksouls3/static/images/ps4/bonfire/menu.jpg). Действия собраны слева от места отдыха. Отступы и разница в яркости позволяют сразу увидеть текущую строку.

**23 · [Экипировка меча](https://www.fromsoftware.jp/manual/darksouls3/ps4/menu1.html)** · [кадр](https://www.fromsoftware.jp/manual/darksouls3/static/images/ps4/menu1/equipment.jpg). Длинные названия вынесены из сетки предметов. Полное имя активного оружия лучше разместить рядом с его силуэтом.

**24 · [Инвентарь и действия](https://www.fromsoftware.jp/manual/darksouls3/ps4/menu1.html)** · [кадр](https://www.fromsoftware.jp/manual/darksouls3/static/images/ps4/menu1/inventory.jpg). Малое меню поверх большого экрана закрывает данные. В эталоне описание умения должно быть видно без наведения.

**25 · [Характеристики](https://www.fromsoftware.jp/manual/darksouls3/ps4/menu2.html)** · [кадр](https://www.fromsoftware.jp/manual/darksouls3/static/images/ps4/menu2/status.jpg). Данные сгруппированы по назначению. Стартовый комплект стоит отделить расстоянием от навыков.

## 26–28 · Dark Souls Remastered

![Снимки 26–28 · Dark Souls Remastered](ui-26-28.webp)

**26 · [Двор и активное снаряжение](https://www.fromsoftware.jp/manual/darksoulsremastered/ps4/screen.html)** · [кадр](https://www.fromsoftware.jp/manual/darksoulsremastered/static/img/screen/fgr_01_ps.png). Щит и клинок образуют нижнюю группу отдельно от HP. Отсюда принцип разделения экипировки и состояния персонажа.

**27 · [Инвентарь](https://www.fromsoftware.jp/manual/darksoulsremastered/ps4/menu1.html)** · [кадр](https://www.fromsoftware.jp/manual/darksoulsremastered/static/img/menu1/fgr_01_ps.png). Узкие ячейки уверенно различают форму предметов, но фон отнимает много места. Оставить воздух вокруг свободной иконки.

**28 · [Выбор предмета](https://www.fromsoftware.jp/manual/darksoulsremastered/ps4/menu2.html)** · [кадр](https://www.fromsoftware.jp/manual/darksoulsremastered/static/img/menu2/fgr_01_ps.png). Похожие клинки требуют явного отличия активного. Помимо яркости достаточно одного имени текущего комплекта.

## 29–34 · Diablo IV · бета

![Снимки 29–34 · Diablo IV · бета](ui-29-34.webp)

**29 · [Выбор персонажа](https://interfaceingame.com/screenshots/diablo-iv-beta-character-selection/)** · [кадр](https://interfaceingame.com/wp-content/uploads/diablo-iv-beta/diablo-iv-beta-character-selection.png). Один крупный объект удерживает экран между двумя наборами команд. В нашем случае оставить одну колонку фактов, чтобы не зажать оружие.

**30 · [Бой в тёмном помещении](https://interfaceingame.com/screenshots/diablo-iv-beta-boss-fight/)** · [кадр](https://interfaceingame.com/wp-content/uploads/diablo-iv-beta/diablo-iv-beta-boss-fight.png). Клавиши привязаны к конкретным приёмам. У нас две подписи могут стоять прямо под знаками без общей полосы.

**31 · [Союзник и босс](https://interfaceingame.com/screenshots/diablo-iv-beta-boss-fight-2/)** · [кадр](https://interfaceingame.com/wp-content/uploads/diablo-iv-beta/diablo-iv-beta-boss-fight-2.png). Статусы, чат и задачи конкурируют у краёв. Список отряда должен занимать одну сторону, задача — другую.

**32 · [Заснеженный переход](https://interfaceingame.com/screenshots/diablo-iv-beta-in-game-3/)** · [кадр](https://interfaceingame.com/wp-content/uploads/diablo-iv-beta/diablo-iv-beta-in-game-3.png). Белый снег не мешает разобрать нижний ряд благодаря контрасту. Проверять элементы на разном по светлоте камне и небе.

**33 · [Владение оружием](https://interfaceingame.com/screenshots/diablo-iv-beta-weapon-mastery-2/)** · [кадр](https://interfaceingame.com/wp-content/uploads/diablo-iv-beta/diablo-iv-beta-weapon-mastery-2.png). Иконка, название и прогресс образуют повторяемую строку. Умения можно сгруппировать отступом, без медальонов.

**34 · [Дерево умений](https://interfaceingame.com/screenshots/diablo-iv-beta-skill-tree/)** · [кадр](https://interfaceingame.com/wp-content/uploads/diablo-iv-beta/diablo-iv-beta-skill-tree.png). Толщина активной связи отделяет её от остальных даже без красного. Сохранить этот приём как заметку для карты после решения владельца.

## 35–40 · Path of Exile 2

![Снимки 35–40 · Path of Exile 2](ui-35-40.webp)

**35 · [Босс в руинах](https://store.steampowered.com/app/2694490/Path_of_Exile_2/)** · [кадр](https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/2694490/29a8f70e50291aa9fab22a51ec8334f3eedeb267/ss_29a8f70e50291aa9fab22a51ec8334f3eedeb267.1920x1080.jpg?t=1797984923). Расходники и атаки разведены по сторонам. Кнопки переключения оружия должны читаться отдельно от клавиш способностей.

**36 · [Луч и огненная атака](https://store.steampowered.com/app/2694490/Path_of_Exile_2/)** · [кадр](https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/2694490/e91a68cabd08ce676bb1a554a0205ac8b0ca6221/ss_e91a68cabd08ce676bb1a554a0205ac8b0ca6221.1920x1080.jpg?t=1797984923). Яркая диагональ проходит через весь бой. Чтобы не отвлекать от луча, готовность умения передаём светлым силуэтом без бликов.

**37 · [Карта с сетью путей](https://store.steampowered.com/app/2694490/Path_of_Exile_2/)** · [кадр](https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/2694490/f4676d0b868f78aef63d15833a1d96afc76dc8d2/ss_f4676d0b868f78aef63d15833a1d96afc76dc8d2.1920x1080.jpg?t=1797984923). Линии связывают отмеченные точки через ландшафт. При будущем редизайне показать доступный путь светлой непрерывной линией без колец вокруг узлов.

**38 · [Ледяное заклинание](https://store.steampowered.com/app/2694490/Path_of_Exile_2/)** · [кадр](https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/2694490/e8d9749bf7885a38c2db8c4ba64e55fd376b4715/ss_e8d9749bf7885a38c2db8c4ba64e55fd376b4715.1920x1080.jpg?t=1797984923). Светлая дуга у противника уже несёт игровой смысл. Не добавлять круговые эффекты к отсчёту умений.

**39 · [Снежная арена](https://store.steampowered.com/app/2694490/Path_of_Exile_2/)** · [кадр](https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/2694490/69140f666c152c1af0cefb077fbc0b770f87e569/ss_69140f666c152c1af0cefb077fbc0b770f87e569.1920x1080.jpg?t=1797984923). Холодный центр остаётся видимым даже при нескольких активных эффектах. Статусы имеют смысл у игрока, вдали от прицела.

**40 · [Бой в сумерках](https://store.steampowered.com/app/2694490/Path_of_Exile_2/)** · [кадр](https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/2694490/ss_53775fd509ed9ffea3d6252ba47143a1973d4a1c.1920x1080.jpg?t=1797984923). Верхние пиктограммы и нижние команды легко перепутать по одному цвету. Для состояний использовать подпись, форму и число.

## Профессиональные разборы и рекомендации

- [Angela Del Priore · Blizzard · Дневник разработки Diablo IV](https://news.blizzard.com/en-us/article/23308274/diablo-iv-quarterly-updatefebruary-2020). Мелкие живописные изображения теряли фактуру. Команда испытала вид, близкий к 3D-моделям, и приглушила фон. В тестах на ПК панель действий вернули вниз по центру. В макете для большого изображения важен материал, а в бою нужны простые, различимые силуэты.
- [Mila Pavlin · Santa Monica Studio · Доступность God of War Ragnarök](https://blog.playstation.com/2022/05/19/god-of-war-ragnarok-accessibility-features-revealed/). Студия показывает текст и значки при разных масштабах, затемнение и размытие под субтитрами на сложном фоне. Проверять кегль и узнаваемость знаков отдельно на полном кадре и в 720p.
- [Micah Bowers · Toptal · Четыре типа игрового интерфейса](https://www.toptal.com/designers/ui/game-ui). Шкала на экране и предмет в игровом пространстве читаются по-разному. Оружие можно показать как физический объект, а здоровье и время всегда держать в предсказуемом месте.
- [Xbox Accessibility Guidelines 102 · Контраст на меняющемся фоне](https://learn.microsoft.com/en-us/xbox/accessibility/xbox-accessibility-guidelines/102). В примере Sea of Thieves контраст проверяют на самом светлом фрагменте за светлым текстом. Для важного текста ориентир 4,5 к 1. В HUD измерять на небе и на камне, а не только на тёмном образце цвета.
- [Xbox Accessibility Guidelines 103 · Несколько признаков одного состояния](https://learn.microsoft.com/en-us/xbox/accessibility/xbox-accessibility-guidelines/103). В Grounded и Forza цвет поддержан знаком или надписью. Кулдаун получает число и убывающее время. Класс определяется подписью и крупным оружием даже без цветового различия.
- [Game Accessibility Guidelines · Читаемый начальный размер текста](https://gameaccessibilityguidelines.com/use-an-easily-readable-default-font-size/). Расстояние до телевизора меняет восприятие мелкой типографики. Важно смотреть на реальный размер текста. Консольные ориентиры из статьи не считаем автоматическим подтверждением доступности на ПК.

## Источники и использование

Кадры 01–08 взяты из руководств FromSoftware и Bandai Namco, 09–20 и 29–34 — из архива Interface In Game, 21–28 — из руководств FromSoftware, 35–40 — из галереи Grinding Gear Games в Steam. У Diablo IV показана именно бета-версия, у Nightreign отдельно отмечены материалы сетевого теста. Это иллюстрации для сравнения и критического разбора. Права на изображения остаются у их владельцев. Иллюстрации из исследования используются только в этом разборе.
