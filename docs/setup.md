# Запуск и воспроизводимость

## Инструменты

- Official [NeoForge MDK 1.21.1](https://github.com/NeoForgeMDKs/MDK-1.21.1-ModDevGradle/tree/90b2b51b593c2dd1f03c6267000d2dd9c1f3cf66). Лицензия шаблона сохранена в TEMPLATE_LICENSE.txt.
- Minecraft Java Edition 1.21.1, NeoForge 21.1.269, ModDevGradle 2.0.152, Parchment 2024.11.17. Целевая Java 21 x64. Проверено с Eclipse Temurin 21.0.13.1+2 (GPLv2 с Classpath Exception). Git, JDK и wrapper достаточны для сборки.
- Gradle 9.2.1, официальный wrapper [v9.2.1](https://github.com/gradle/gradle/tree/v9.2.1/gradle/wrapper), Apache 2.0. Поставляемый MDK указывал эту версию дистрибутива с иным wrapper JAR. Установлен соответствующий JAR от Gradle с проверкой SHA-256 `423cb469ccc0ecc31f0e4e1c309976198ccb734cdcbb7029d4bda0f18f57e8d9`. Контрольная сумма дистрибутива закреплена в properties.
- JUnit Jupiter 5.11.4 (EPL 2.0) используется только в тестах. Для воспроизведения dev NBT и иконки имеется `python3 tools/generate_fixtures.py`, без сторонних пакетов. В игре Python не требуется.
- Для агентов используйте [Context Mode](https://github.com/mksglu/context-mode/blob/main/docs/install/codex.md) из официального npm или Codex. Поддерживаемая версия Node указана в пакете. Локальный MCP не является частью сборки. Проверьте `context-mode doctor --agents codex`, `codex mcp list`, `ctx_doctor`. В Windows нужен Git Bash. Не дублируйте существующие плагины. Репозиторные навыки находятся в `.agents/skills`.

## Сборка

В установке на диске D есть отдельный JDK. Из PowerShell в D:\LastCitadel выполните

```powershell
$env:JAVA_HOME = (Resolve-Path '.tools\jdk-21.0.13.1+2').Path
$env:Path = "$env:JAVA_HOME\bin;$env:Path"
.\gradlew.bat --version
.\gradlew.bat clean build
.\gradlew.bat runGameTestServer
```

В другом checkout укажите свой JDK 21. В Linux используйте `./gradlew` вместо `.\gradlew.bat`. Первая сборка загружает зависимости и подготавливает исходники игры. `./gradlew tasks --all` перечисляет задачи. `build/libs/lastcitadel-0.1.0.jar` устанавливается в mods на обеих сторонах с той же версией NeoForge. Сохраните резервную копию существующего мира перед тестами. При отсутствии модуля B полноценный забег недоступен. Тестовый набор загружается только в dev runs, отключается флагом `-Pfixture=false`.

## Изолированная локальная проверка

`./gradlew runClient` использует run-client, `runServer` — run-server, `runGameTestServer` — run-gametest. Не запускайте clean при работающих процессах. Для обычного сервера владелец должен принять [EULA](https://aka.ms/MinecraftEULA) в run-server/eula.txt. Этот файл, серверные данные, кэши и JDK не входят в Git.

Для теста с локальными именами создайте перед запуском отдельный каталог run-server и в нём server.properties. Пример только для закрытого loopback-окружения

```properties
server-ip=127.0.0.1
server-port=25641
online-mode=false
enforce-secure-profile=false
enable-query=false
enable-rcon=false
spawn-protection=0
view-distance=4
simulation-distance=3
```

Не открывайте этот порт и не используйте такую конфигурацию на публичном сервере. В одном терминале запустите `./gradlew runServer`. После Done во втором запустите `./gradlew runClient -PjoinLocal -Pprobe=handshake`. Клиент сам завершится после получения собственного снимка. Для ручной игры уберите `-Pprobe=handshake`. Следующий клиент запускается с `-Pplayer=CitadelB -PclientDir=run-client-b`. Завершайте сервер командой `stop`.

## Параллельная разработка

После M0 из корня общей копии при отсутствии соответствующей ветки B выполните `git worktree add ../LastCitadel-B -b feature/gameplay-content main`. Если B уже ведёт свою копию, интегрируйте согласованную базу обычным merge через ревью. Каждый checkout имеет отдельные каталоги запуска. Используйте один и тот же JDK и при необходимости общий кэш Gradle.

## M1 · режим забега

В dev-копии A без модуля B по умолчанию загружается FixtureGameplay и короткий маршрут. При наличии B работает его GameplayBootstrap. Для совместного короткого прогона передайте серверу `-PshortRun=true` (в одиночной игре — клиенту). Этот флаг действует только при разработке. Короткий маршрут ведёт через трёхкомнатную зачистку и торговца к финальному боссу. В обычной игре с B используются правила сервера. При отключённой заглушке и отсутствии B доступен обмен SYNC и возврат сохранённого состояния, вход в забег недоступен.
