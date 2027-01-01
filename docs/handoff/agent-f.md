# LastCitadel · Агент F (сценарист NPC)

## F-R01 · Эталонная сцена живой таверны «Медная звезда» (правка по ревью владельца)

**Статус:** `WAITING_FOR_APPROVAL` (окончательное одобрение `F-R01`) · **01.01.2027** · **Ветка:** `feature/npc-narrative` (от `origin/main` / `de1750b`; предыдущий коммит — `c82393f`)

### Внесённые правки (все существующие диалоги NPC и характеры сохранены)
1. **Закреплено владельцем:** **Хольт** → `NPC/innkeeper` (`D-R01 lastcitadel:npc/innkeeper`), **Яра** → `NPC/cook` (сохранено существующее имя из `Residents.java`).
2. **Расширены доброжелательные и нейтральные реакции на игрока:** у всех 6 персонажей есть тёплые приветствия (`player_greeting`: 7 записей) и спокойные нейтральные фразы (`player_neutral`: 6 записей).
3. **Добавлено право NPC промолчать (`player_ignore`):** `defaultNoReactionChance: 0.35`, `noReactionDuringDialogueChance: 0.85` — NPC не обязаны окликать каждого прохожего.
4. **Ворчливые/холодные реплики (`player_unfriendly`: 4 записи) сделаны редкими и строго ситуативными:** вес `0.25`, `cooldownSec: 120`, точные триггеры (`visitCount >= 3`, за спиной у огня, блокировка прохода `>= 4 с`, касание тюка `< 1.5` блока), без агрессии в безопасном лобби.

### Проверка обновлённого каталога
- `docs/npc-narrative/copper-star-catalog.json`: **6** персонажей, **7** зон, **28** записей (`npc_dialogue=7`, `ambient_monologue=2`, `chore_reaction=1`, `player_greeting=7`, `player_neutral=6`, `player_ignore=1`, `player_unfriendly=4`), **79** вариантов реплик, самая длинная — **47 символов** (лимит `≤ 64`), `PASS (0 errors)`.

### Артефакты
- Обзор, правила надголовных реплик и таблица согласования ID с B и D: [docs/npc-narrative/README.md](../npc-narrative/README.md)
- Читаемый сценарий (~4 минуты естественной жизни, связи, распорядок, примеры реакций): [docs/npc-narrative/copper-star-scene.md](../npc-narrative/copper-star-scene.md)
- Структурированный черновой каталог (`schema: 1`): [docs/npc-narrative/copper-star-catalog.json](../npc-narrative/copper-star-catalog.json)

### Прочитанные источники
- [AGENTS.md](../../AGENTS.md), [TZ_03_Remaster_After_Playtest.md](../spec/TZ_03_Remaster_After_Playtest.md) (`R1.3`, `R-NPC`), [TZ_02_Gameplay_Content_HUD.md](../spec/TZ_02_Gameplay_Content_HUD.md) (`B-06`).
- `origin/feature/npc-art` (`ddafe60`): `docs/handoff/agent-d.md`, `art/npc/README.md`, `assets/lastcitadel/figures/npc/manifest.json` (эталонные `D-R01` `APPROVED`: `guard`, `innkeeper`, `weaver`).
- `origin/feature/gameplay-content`: `docs/handoff/agent-b.md`, `docs/handoff/copper-star/README.md`, `art/copper_star/README.md`, `art/copper_star/manifest.json`, `art/tidewatch/manifest.json`, `src/main/java/dev/lastcitadel/client/combat/Residents.java`.

### Что сделано (только `F-R01`)
- **6 персонажей с индивидуальными характерами, профессиями, связями и распорядком по реальным зонам «Медной звезды»:**
  1. **Хольт** — трактирщик (`NPC/innkeeper`, `D-R01 lastcitadel:npc/innkeeper`).
  2. **Яра** — кухарка (`NPC/cook`, новый образ нужен у D).
  3. **Феб** — портовый плотник / постоянный гость (`NPC/guest`, новый образ нужен у D).
  4. **Даль** — менестрель с галереи и стола «Четыре клятвы» (`NPC/minstrel`, новый образ нужен у D).
  5. **Орик** — дозорный на пересменке (`NPC/watchman`, `D-R01 lastcitadel:npc/guard`, под низкой аркой скрывать копьё по правилу D).
  6. **Стефа** — ткачиха с пристани, вечерняя гостья (`D-R01 lastcitadel:npc/weaver`, без блокировки `B-R01` — доп. точка маршрута при согласовании с B).
- Написан 4-минутный нелинейный/повторяемый цикл бытовой жизни (не принудительная кат-сцена): диалоги между NPC, деловые стычки (сырые дрова, сквозняк, сукно и запах трески, расстроенная лютня, краюха хлеба дозорному), тёплые и **недружелюбные/холодные реакции на игрока без атаки в безопасном лобби**, прерывание и возврат к делам.
- Речь живая и бытовая, без пересказа лора.
- В каталоге у каждой записи указаны `speaker`, `addressee`, `trigger`, `zone`, `category`, `priority`, `cooldownSec`, `repeatLimit` и минимум 2 коротких варианта реплики.

### Вопросы для согласования с B и D
1. **B (`Residents.java`):** **утверждено владельцем** — закрепить имя **Хольт** за `innkeeper` (`D-R01 lastcitadel:npc/innkeeper`), имя **Яра** перенести на `NPC/cook`.
2. **B (`B-R03`):** подтвердить добавление маршрутной точки для `weaver` (**Стефа**) и использование правил антиспама (`maxConcurrentBubblesInRadius: 2`, `npcGlobalCooldownSec: 8`, `requireLineOfSight: true`).
3. **D (будущие этапы после одобрения `F-R01`):** 3 новых силуэта под `lastcitadel:npc/humanoid_v1` — `cook` (фартук, половник), `guest` (плотник, пояс с клиньями), `minstrel` (плащ, лютня).

### Проверки и ограничения
- Повторная проверка `docs/npc-narrative/copper-star-catalog.json` подтвердила **6** персонажей, **7** зон, **28** записей и **79** вариантов реплик (`≤ 47` символов), синтаксис/ссылки/уникальность ID — **`PASS (0 errors)`**.
- Игровая логика, карты, модели, анимации, сборка модов и **остальные районы цитадели** не изменялись и не расписывались.
- **Context Mode:** локальный `context-mode` установлен для Codex (`D:\Roblox\DeveloperTools\ContextMode\bin\context-mode.ps1`), но в текущей сессии Antigravity инструменты `ctx_*` не подключены как MCP; все исходники читались локально без передачи во внешние сервисы анализа.

### Что оценить владельцу (`WAITING_FOR_APPROVAL`)
1. Подходит ли состав (6 персонажей) и распределение имён (**Хольт** — трактирщик под `D-R01`, **Яра** — кухарка)?
2. Хорош ли тон диалогов (живая бытовая средневековая речь, доля ворчания и недружелюбия, отсутствие лекций по лору)?
3. Утверждаете ли `F-R01` как эталон для будущей реализации `B-R03` и следующих районов?

**Остановка:** `WAITING_FOR_APPROVAL`. Остальные районы до одобрения не начинать.
