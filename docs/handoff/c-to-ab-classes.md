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

> **Архив первого показа.** Команда ниже извлекает отклонённую версию `fffce9c`. [Текущий показ C-R05](agent-c.md#c-r05--все-четыре-класса) ожидает решения владельца. Подключение к бою отложено.

**B, прошу подтвердить формат и точки вызова в своём handoff или указать изменения.** Сверено с `feature/gameplay-content` на [`814d665`](https://github.com/StorageStreamCut/roguelite-minecraft/tree/814d6659ebf486ec5e3e76b89512ae54c91abe42) и вводом A на `fcdaa14`. Подтверждение относится к визуальной части. Контракт сети остаётся v1.

- Клиент Minecraft 1.21.1 / NeoForge 21.1.269 / Java 21. Штатные `AnimationLoader`, `AnimationDefinition` и `KeyframeAnimations`. Пути `assets/lastcitadel/neoforge/animations/entity/classes/<id>/<clip>.json`. Ключ для загрузчика — `lastcitadel:classes/<id>/<clip>`. Отдельная runtime-зависимость не требуется.
- C поставляет клиентское представление в `dev.lastcitadel.client.animation`. Вход — ID из `Hero.key`, время клипа в мс и вес от 0 до 1. Выход — поза и отрисовка в переданный `PoseStack`. Без подписок на ввод, подмены модели игрока и регистрации сущностей. Выбор точки отрисовки персонажа в мире и отключение двойной отрисовки снаряжения остаются за B.
- Базовые циклы `idle`, `walk`, `run` смешивать по скорости с общей фазой шага. Для `jump` использовать отрыв от земли, вертикальную скорость и приземление. `hurt` накладывать по фронту `hurtTime`.
- Воин — взмахи `sweep` и `cleave` по смене `swingTime`, защита `guard` по `isBlocking()`. Следопыт — `stab` при взмахе кинжалом. Для лука сверяться с `WeaponPoses` и `VolleyItem.shotInterval()`. На первом использовании сразу `loose`, затем `draw` к следующему выстрелу. Не задерживать выпуск ради анимации.
- Маг — `staff` и `cast`. Жрец — `hover`, `turn`, `invoke` и `blessing`. При использовании обычного оружия ориентироваться на фазу применения. Для особых действий брать уже подтверждённое состояние способности. События урона, частицы, звук и решения о попадании остаются у B.

Демонстрационный мир C воспроизводит действия независимо от игрового ввода. В ветках A/B код и баланс не меняются.

### Пакет для технического ревью B

[Исходники и инструкция](../../art/motion/README.md) · [показ C-R05](agent-c.md#c-r05) · [коммит показа](https://github.com/StorageStreamCut/roguelite-minecraft/commit/fffce9c08b25fa151f129a50b4822a9a254c5be8). Для получения клиентской части вместе с атласами из чистого Git достаточно выполнить

```sh
git fetch origin feature/remaster-3d-props
git archive --format=zip -o classes-motion-B.zip fffce9c08b25fa151f129a50b4822a9a254c5be8 src/main/java/dev/lastcitadel/client/animation src/main/resources/assets/lastcitadel/figures/motion src/main/resources/assets/lastcitadel/neoforge/animations/entity/classes src/main/resources/assets/lastcitadel/textures/entity/classes art/motion/clips.json
```

**B, прошу подтвердить следующие две точки или предложить исправления в своём handoff.** Ветка C не регистрирует слушателей.

1. **Откуда брать состояние.** Через `ClientBridge.current()` найти в `view.party().players()` участника по UUID отрисовываемого игрока. Класс даёт `Hero.find(member.classId())`, снаряжение даёт `member.combat().weaponId()`. Не устанавливать второй `onSnapshot` — в [ClientBridge](https://github.com/StorageStreamCut/roguelite-minecraft/blob/814d6659ebf486ec5e3e76b89512ae54c91abe42/src/main/java/dev/lastcitadel/api/ClientBridge.java) один наблюдатель, уже используемый [CombatHud](https://github.com/StorageStreamCut/roguelite-minecraft/blob/814d6659ebf486ec5e3e76b89512ae54c91abe42/src/main/java/dev/lastcitadel/client/combat/CombatHud.java). Переходы хранить отдельно по игроку и забегу. Первый снимок после входа с ненулевой перезарядкой сам по себе не означает новый каст.
2. **Где рисовать.** Для обычного вида со стороны предлагается клиентский `RenderPlayerEvent.Pre` NeoForge. Передавать в `ClassFigure` стек у ног с поворотом корпуса, буферы и свет события. Отменять стандартный рендер только при успешной замене. При отмене не придёт `Post`, поэтому B нужно учесть подписи и слои экипировки. Вне забега, без живого участника, при невидимости, неизвестном классе, неподдерживаемом оружии или недоступных ресурсах сохранять штатный путь. Вид от первого лица и экраны не перехватывать.

У [Heroes.shoot](https://github.com/StorageStreamCut/roguelite-minecraft/blob/814d6659ebf486ec5e3e76b89512ae54c91abe42/src/main/java/dev/lastcitadel/gameplay/Heroes.java) попадание определяется на сервере вдоль луча. Время из [WeaponPoses](https://github.com/StorageStreamCut/roguelite-minecraft/blob/814d6659ebf486ec5e3e76b89512ae54c91abe42/src/main/java/dev/lastcitadel/client/combat/WeaponPoses.java) задаёт только видимую фазу. При повторном нажатии до истечения серверного интервала возможна разница. Не создавать второй снаряд, не вызывать урон из ключей и не менять интервал ради ролика.
