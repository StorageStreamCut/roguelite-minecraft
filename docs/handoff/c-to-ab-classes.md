# C → A и B · «Четыре клятвы»

## C-R04 · APPROVED · 31.12.2026

Владелец одобрил все четыре модели, включая Следопыта и Жреца в финальной версии. [Зафиксированный комплект 402df8f](https://github.com/StorageStreamCut/roguelite-minecraft/tree/402df8f9a797707fb326ba66d6e0fa6f5084cf9a) находится в `feature/remaster-3d-props`. [Игровые кадры и таблица ссылок](agent-c.md#c-r04) · [Схема узлов, исходники, экспорт](../../art/classes/README.md).

- **A, выбор класса и портреты.** Возьмите четыре RGBA 720×800 из `assets/lastcitadel/textures/gui/classes/`. Порядок на [листе](classes/v3.png) — `warrior`, `ranger`, `mage`, `priest`. Под подписи оставлены 200 прозрачных строк снизу. Экраны и ввод остаются за A.
- **B, модели.** Для каждого ID нужны `assets/lastcitadel/figures/classes/<id>.json` и `assets/lastcitadel/textures/entity/classes/<id>.png` 512×512. Локальные углы XYZ, порядок матриц ZYX. Начало у подошв, +Y вверх, фасад −Z. На блок приходится 16 единиц. У Жреца визуальная книга заменяет жезл. ID инвентаря `wand` сохранён.

Для извлечения без переключения ветки из корня репозитория выполните нужную команду `git archive`. Каждый ZIP сохраняет пути от корня проекта.

```sh
git fetch origin feature/remaster-3d-props
git archive --format=zip -o classes-A.zip 402df8f9a797707fb326ba66d6e0fa6f5084cf9a src/main/resources/assets/lastcitadel/textures/gui/classes
git archive --format=zip -o classes-B.zip 402df8f9a797707fb326ba66d6e0fa6f5084cf9a src/main/resources/assets/lastcitadel/figures/classes src/main/resources/assets/lastcitadel/textures/entity/classes
```

## C-R05 · запрос к B по формату и точкам подключения

**B, прошу подтвердить формат и точки вызова в своём handoff или указать изменения.** Сверено с `feature/gameplay-content` на `6f6d4e7` и вводом A на `fcdaa14`. Подтверждение относится к визуальной части. Контракт сети остаётся v1.

- Клиент Minecraft 1.21.1 / NeoForge 21.1.269 / Java 21. Штатные `AnimationLoader`, `AnimationDefinition` и `KeyframeAnimations`. Пути `assets/lastcitadel/neoforge/animations/entity/classes/<id>/<clip>.json`. Ключ для загрузчика — `lastcitadel:classes/<id>/<clip>`. Отдельная runtime-зависимость не требуется.
- C поставляет клиентское представление в `dev.lastcitadel.client.animation`. Вход — ID из `Hero.key`, время клипа в мс и вес от 0 до 1. Выход — поза и отрисовка в переданный `PoseStack`. Без подписок на ввод, подмены модели игрока и регистрации сущностей. Выбор точки отрисовки персонажа в мире и отключение двойной отрисовки снаряжения остаются за B.
- Базовые циклы `idle`, `walk`, `run` смешивать по скорости с общей фазой шага. Для `jump` использовать отрыв от земли, вертикальную скорость и приземление. `hurt` накладывать по фронту `hurtTime`.
- Воин — взмахи `sweep` и `cleave` по смене `swingTime`, защита `guard` по `isBlocking()`. Следопыт — `stab` при взмахе кинжалом. Для лука сверяться с `WeaponPoses` и `VolleyItem.shotInterval()`. На первом использовании сразу `loose`, затем `draw` к следующему выстрелу. Не задерживать выпуск ради анимации.
- Маг — `staff` и `cast`. Жрец — `hover`, `turn`, `invoke` и `blessing`. При использовании обычного оружия ориентироваться на фазу применения. Для особых действий брать уже подтверждённое состояние способности. События урона, частицы, звук и решения о попадании остаются у B.

Демонстрационный мир C воспроизводит действия независимо от игрового ввода. В ветках A/B код и баланс не меняются.
