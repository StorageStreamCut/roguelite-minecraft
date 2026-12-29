# Last Citadel

Совместный PvE-рогалик для 1–4 игроков. Рабочая платформа — Minecraft Java 1.21.1, NeoForge 21.1.269, JDK 21. В репозитории один мод и один итоговый JAR.

## С чего начать

Прочитайте [общий контракт](docs/contracts.md), [настройку среды](docs/setup.md) и [план испытаний](docs/test-plan.md). Соберите проект из корня с помощью `./gradlew clean build` или `.\gradlew.bat clean build` в PowerShell. Проверьте зарегистрированные GameTest командой `./gradlew runGameTestServer`. Клиент и выделенный сервер запускаются задачами runClient и runServer.

## Статус M0

В общей ветке подготовлены серверный и клиентский API, версионированный обмен снимками, точки подключения и тестовые образцы. Это базовая сборка для интеграции. Игровое содержимое B в неё ещё не вошло. Не устанавливайте тестовые миры и профили поверх пользовательских данных.

- [ТЗ ядра](docs/spec/TZ_01_Core_Run_Architecture.md) и [ТЗ контента](docs/spec/TZ_02_Gameplay_Content_HUD.md)
- [Решения и рабочие значения](docs/adr/0001-scope.md)
- [Статус A](docs/handoff/agent-a.md) и [история изменений](CHANGELOG.md)

Ветка A — feature/core-run. Для B зарезервирована feature/gameplay-content, ответвляемая от main. Ограничения на изменение общих файлов описаны в [AGENTS.md](AGENTS.md).
