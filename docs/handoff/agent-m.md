# M-R01 · Проклятый солдат · альтернатива для ревью

**Этап: подготовка.** Ветка `feature/mob-art`, корень `D:\LastCitadel-M`. [Состояние](agent-m/state.json). Последний коммит передачи: `git log -1 --format=%H -- docs/handoff/agent-m/state.json`.

## Сверка и план

- [x] GitHub HEAD `0df3a7271aa236572f5843d63819e8f6a400a4a3`, AGENTS, ADR-0001, ТЗ 01/02/03, contracts v1 и QA-I03. Context Mode doctor Codex PASS; `ctx_*` в этой сессии не предоставлены, поиск и обработка локально.
- [x] [Навыки](../../.opencode/skills/README.md): шесть внешних + `session-handoff`, 18 внешних Markdown сверены с lock. В `.m-local/stand` `gradlew.bat --offline --no-configuration-cache -I art/knell/noon/preview.gradle devClasses assemble` PASS, 2963 записи JAR; проверено отсутствие Probe, BB и Blend. Это базовый JAR B для проверки стенда.
- [x] B `3aec3d23f6c339e1c43f4cd310faa9e56c6330de`: `Revenant.TYPE` = `lastcitadel:revenant`, `Bestiary.Kind.SOLDIER`, `lastcitadel:soldier#main`. 41 куб, семь независимых ModelPart, атлас 128². У C `157528acf01354325530a292bde18984a05870c6` три файла солдата идентичны B; `ClassFigure` и 37 клипов C-R05 относятся к героям. У солдата B есть процедурная походка и замах `RetinueRenderer.Figure.setupAnim`. `Skirmish` → `Threat.circles`, взмах на контакте. Обычный ближний бой, без щита, посоха, ауры и тяжёлого двуручника. `enemies.json`: windup 13, recovery 30; не менять.
- [ ] Три силуэта. Выбор M — дозорный двора красильщиков: скошенное плечо, алое сукно с оборванной аркой города и тесак. Широкая каска скрывает глаза в профиль, знамя можно принять за метку элиты. Сравнение — на утверждённых «Разрушенных улицах» B-R02 Grey Noon, не трогать пул QA-B01.
- [ ] Проверить соответствие BB ↔ JSON ↔ ModelPart, PNG, повороты ZYX, опору ног, стыки и бой, переоткрыть Blend. Ресурсы только в `art/m-r01`, вне JAR.
- [ ] Записать настоящий клиент в отдельном невидимом рабочем столе, без переключения рабочего стола и ввода ОС. Проверить четыре ракурса, дистанцию, удар, восстановление и смерть, сравнение с B. Опубликовать проверенные 1×/0.25× через Release Assets. Передать B контракт; очередь закрыта до решения владельца.

Стенд M: `.m-local/stand` — разреженная detached-копия B внутри M, исключённая через локальный `.git/info/exclude`. Только копия мира для запуска. JDK из `docs/setup.md`, системная Java 8 не подходит. Blender 5.2.2 LTS background, Python 3.12 с Pillow и imageio-ffmpeg. Установка Blockbench Desktop не подтверждена; работать напрямую с форматом B, без GUI/MCP-плагинов и сторонних установщиков.
