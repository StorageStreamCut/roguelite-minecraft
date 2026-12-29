# Last Citadel

Работайте в одном репозитории. Сначала прочитайте [часть A](docs/spec/TZ_01_Core_Run_Architecture.md), [часть B](docs/spec/TZ_02_Gameplay_Content_HUD.md), [контракт](docs/contracts.md) и решения в [ADR](docs/adr/0001-scope.md). Рабочий ID мода — `lastcitadel`.

- A ведёт `feature/core-run`. В его зоне находятся сборка, точка входа, api, core, сеть, экраны группы, карты, лобби, покупок и наград, проверки инстансов и профилей.
- B ведёт `feature/gameplay-content`. Ему принадлежат gameplay, client/combat, client/classselect, игровые определения, структуры, HUD, модели и баланс. Подключайте их через `GameplayBootstrap` и `ClientBridge`.
- Меняйте общие контракты через согласованный diff в документации. Несовместимое изменение требует новой версии протокола и тестов обеих сторон. Один modId, один JAR, один кошелёк. Держите doubles только в `src/dev` и тестах.
- Используйте локальный Context Mode. Перед работой проверьте `context-mode doctor --agents codex` и `codex mcp list`. Для журналов и диффов используйте `ctx_execute`, для ТЗ — `ctx_index` и `ctx_search`. Не передавайте код и логи во внешние сервисы анализа.
- JDK 21. Команды из корня — `./gradlew clean build`, `./gradlew runGameTestServer`, `./gradlew runServer`, `./gradlew runClient`. На Windows используйте `.\gradlew.bat`. Смотрите [setup](docs/setup.md) и [тест-план](docs/test-plan.md).
- Сохраняйте чужие изменения. Перед коммитом проверьте `git status`, `git diff --check` и состав JAR. Для каждой вехи коммит и checkpoint в `docs/handoff/agent-a.md` или `agent-b.md` с хэшем, проверками, блокерами и следующими действиями. Интеграция через ревью без force-push.
