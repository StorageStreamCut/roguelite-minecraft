# B-R06 · «Медная звезда»

**IN_PROGRESS** · 02.01.2027 · Вторая контрольная точка B

Ветка `feature/gameplay-content` от `3aec3d23f6c339e1c43f4cd310faa9e56c6330de`. Проверены Context Mode, ТЗ, B-R03.1, утверждённые F-R01 и D-R02/R03. [Предложение для A](../../contracts.md#b-r06--обслуживание-у-хольта-в-медной-звезде) описывает три услуги Хольта, ограничения и границу интеграции.

[Каталог](../../../src/main/java/dev/lastcitadel/gameplay/tavern/Meal.java) определяет ID, величины и сроки. [Стенд](../../../src/dev/java/dev/lastcitadel/gameplay/tavern/TrialOrders.java) и [проверки](../../../src/test/java/dev/lastcitadel/gameplay/tavern/MealTest.java) моделируют два независимых выбора, повтор, замену, отмену и однократное расходование. Эффекты на игроков в лобби и забеге не назначаются.

Первый checkpoint `c3ba04176115c121db57c46cfa11bbd6fd68a813`. Теперь ванильный ПКМ по [самому жителю](../../../src/main/java/dev/lastcitadel/gameplay/tavern/Patron.java) создаёт [встречу](../../../src/main/java/dev/lastcitadel/gameplay/tavern/TavernVisit.java). У Хольта в `src/dev` при `lastcitadel.probe=copper-star` её принимает временный адаптер B. Житель может промолчать, меню при этом остаётся доступным.

В чистой копии B прошли 60 JUnit и все 52 GameTest. Проверка JAR насчитала 267 классов без dev. Отдельный Minecraft на базе A с имитацией согласуемого исключения маркера подтвердил наведение на сущность Хольта, ПКМ, выбор похлёбки и замену на взвар. Впереди проверка отказов, второго игрока и запись. Интеграция с ядром A ожидает решения.
