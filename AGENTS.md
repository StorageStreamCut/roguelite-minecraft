# Last Citadel — короткий вход

1. Сверьте роль, ветку, HEAD, `git status -sb`, `git ls-remote origin refs/heads/<ветка>`. Не затирайте WIP. Один разрешённый пункт; `WAITING_FOR_APPROVAL` — стоп, пока владелец не даст новое решение.
2. Читайте только [карточку своей роли](docs/context/state/). Карточки — снимки, не поручения. Сверяйте SHA; при расхождении читайте начало актуального handoff (первые 15–25 строк, затем нужный раздел), не весь архив. M: `docs/handoff/agent-m/state.json`. Для новой задачи открывайте только нужный раздел [ТЗ](docs/spec/), [контракта](docs/contracts.md) и [ADR](docs/adr/0001-scope.md). Общие нормы — из актуального `origin/main`, контракт поставщика — из точного SHA его ветки. Не подменяйте код A/B копией main.
3. [Порядок работы и бюджеты](docs/agent-operations.md): краткие ответы инструментов, локальные индексы/логи и адресные тесты, а не повторный обход. Контекст и число шагов — разные ограничения. Context Mode локально обязателен. Перед работой в новом окружении и при сбое проверьте `context-mode doctor --agents codex` и `codex mcp list`. Для больших диффов и журналов используйте `ctx_execute`, для ТЗ — `ctx_index` и `ctx_search`. Код и логи не передавать внешним сервисам анализа.
4. Зоны A и B описаны ниже. D — NPC-модели/анимации; M — экспериментальный mob-art. LAB и косметика — отдельные эксперименты, не внедрять без приёмки.
5. Java 21, MC 1.21.1 / NeoForge 21.1.269; [сводка QA](tools/context/qa_brief.md). Не повторяйте успешный неизменившийся тест; при изменении входов или release-gate проверяйте заново. Не перехватывайте фокус и физический ввод ПК.
6. В checkpoint укажите решение, доказательство и один следующий шаг. Публикуйте только разрешённую ветку.
7. [Ревью](docs/context/media-review.md): видео — GitHub Release Assets, не Git (H.264 CRF 26–28, 720p30 ориентир); в Git только ссылки, SHA-256 и компактные PNG/WebP. Сырые кадры и локальные архивы сборок вне Git. Редактируемые .blend/.bbmodel, ресурсы, NBT, схемы/миры, манифесты, проектные ресурспаки/шейдерпаки сохранять. Историю и старые артефакты не удалять без отдельного согласования. [QA-I03](https://github.com/StorageStreamCut/roguelite-minecraft/blob/6084d51042a38bf5db95ca42213cc8c1addedd7b/docs/handoff/repository-hygiene.md).

## Локальные правила проекта

Работайте в одном репозитории. По своей задаче сверяйте [часть A](docs/spec/TZ_01_Core_Run_Architecture.md), [часть B](docs/spec/TZ_02_Gameplay_Content_HUD.md), [контракт](docs/contracts.md) и решения в [ADR](docs/adr/0001-scope.md). Рабочий ID мода — `lastcitadel`.

- A ведёт `feature/core-run`. В его зоне находятся сборка, точка входа, api, core, сеть, экраны группы, карты, лобби, покупок и наград, проверки инстансов и профилей.
- B ведёт `feature/gameplay-content`. Ему принадлежат gameplay, client/combat, client/classselect, игровые определения, структуры, HUD, модели и баланс. Подключайте их через `GameplayBootstrap` и `ClientBridge`.
- Меняйте общие контракты через согласованный diff в документации. Несовместимое изменение требует новой версии протокола и тестов обеих сторон. Один modId, один JAR, один кошелёк. Держите doubles только в `src/dev` и тестах.
- JDK 21. Команды из корня — `./gradlew clean build`, `./gradlew runGameTestServer`, `./gradlew runServer`, `./gradlew runClient`. На Windows используйте `.\gradlew.bat`. Смотрите [setup](docs/setup.md) и [тест-план](docs/test-plan.md).
- Сохраняйте чужие изменения. Перед коммитом проверьте `git status`, `git diff --check` и состав JAR. Для каждой вехи коммит и checkpoint в `docs/handoff/agent-a.md` или `agent-b.md` с хэшем, проверками, блокерами и следующими действиями. Интеграция через ревью без force-push.
