# Передача от A

## M0 · 29.12.2026 · API и базовая сборка готовы для B

Код `a68b0e37759ecb703a5b091d0a559b96072d517b`, основание MDK `6f5e359`. Для начала работы ответвляйтесь от актуальной main. Контракт v1 и схема 1 в [contracts.md](../contracts.md), инструкции в [setup.md](../setup.md). Установка модов B в отдельный JAR не требуется. Изменяемый B файл подключения — GameplayBootstrap.java. Имеются FixtureContext, FixtureGameplay, образец manifest, три тестовые комнаты, лобби и маленькая иконка. Работает SYNC и ответ View.

| Проверка | Результат |
|---|---|
| Temurin 21.0.13.1+2, Git, Gradle 9.2.1, NeoForge 21.1.269 | Проверены в Linux и Windows. Подготовка артефактов в обеих средах, exit 0. JAR на диске D имеет тот же SHA-256 |
| `./gradlew clean build --no-build-cache` | exit 0, JUnit 5 из 5. На Windows gradlew.bat clean build также успешен. Исправлен test classpath для NeoForge и Netty |
| `./gradlew runGameTestServer` | exit 0, один обязательный тест загрузки и размеров NBT |
| `./gradlew runServer` + `./gradlew runClient -PjoinLocal -Pprobe=handshake` | Реальный клиент CitadelA вошёл на loopback, получил ACK протокола 1 для собственного UUID. Клиент и повторный сервер завершились с кодом 0 |
| Отдельная рабочая копия check/m0-contract | `./gradlew --offline clean build --no-build-cache`, exit 0. JAR обеих сборок совпал, SHA-256 `d8b4b91b12ab32c7245151f58225de8156fe9739b89d253d8ab253db716a45b0` |
| `python3 tools/verify_jar.py` | 61 класс. В JAR нет dev-ресурсов и физических клиентских классов в common |
| Проектные skills и Context Mode | 5 SKILL.md прошли quick_validate. Windows 2.2.23, Git Bash, doctor PASS, MCP enabled. Облачный изолированный профиль 2.2.25, проверены doctor, list, ctx_execute, ctx_index, ctx_search, ctx_stats и ctx_doctor |

Первый сервер получил SIGTERM после пробы и сохранил чанки (процесс 143). Ввод Gradle исправлен, повторный запуск с командой stop успешен. На offline-проверке недоступны ключи публичного сервиса Yggdrasil. Это не проверка онлайн-аутентификации. В облаке диагностика MCP подтвердила доступность сервера. Повторный ctx_doctor подтвердил hook round trip и индекс из 55 фрагментов, вызовы Context Mode выполнены явно. Реализация B, плейтест 2–4 участников и игровой цикл M1 в M0 не проверялись.

Далее A ведёт feature/core-run. Первая задача — группы и конечный автомат. Затем dev-маршрут, инстансы и восстановление состояния. B может регистрировать свои каталоги и обработчики через общую точку и проверять их с doubles. Параметры в [ADR](../adr/0001-scope.md) пока предварительные.
