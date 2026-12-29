---
name: minecraft-run-testing
description: Запуск JUnit и GameTest с фиксацией результата для A и B
---

Из корня выполни `./gradlew clean build`, проверь `build/test-results/test` и состав `jar tf build/libs/lastcitadel-<version>.jar`. Классы `fixture` и dev-структуры должны отсутствовать. Запусти `./gradlew runGameTestServer`, зафиксируй число действительно найденных тестов и exit code. Сверь [GameTests 1.21.1](https://docs.neoforged.net/docs/1.21.1/misc/gametest/). Обнови `docs/test-plan.md` и свой checkpoint. Проверку поведения живого клиента фиксируй отдельно.
