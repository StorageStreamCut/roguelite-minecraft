# Аудит размера и чистоты GitHub (`QA-I02`)

**Статус:** `QA-I02: APPROVED` · `QA-I03: WAITING_FOR_APPROVAL` · **Дата:** `02.01.2027` · **Ветка:** `feature/integration-audit` (база `QA-I02`: `985497a`, `QA-I01`: `ee4cf64`)
**Режим:** `QA-I02` — строго **read-only** аудит. `QA-I03` — только добавление безопасных правил хранения в `.gitignore`, `README.md`, `AGENTS.md` и обновление этого handoff. Ни один существующий файл, ветка, коммит или тег не удалены и не перенесены; `temp/a-r03-tidewatch` сохранена; `force-push`, `git gc --prune` и переписывание истории **не** выполнялись; чужие ветки и рабочие копии A/B/D/E/F не затрагивались.
**Context Mode:** локальный `context-mode` установлен для Codex; в текущей сессии Antigravity MCP `ctx_*` не подключены, весь разбор выполнен локально через `git rev-list`, `git cat-file --batch-check`, `git ls-tree` и `git grep`.

---

## 1. Размер истории Git vs рабочих деревьев (HEAD)

**Ключевой факт:** `.git` pack занимает **`1,38 GiB`** (`10 917` объектов: `6 501` blob = **`1 422,01 MiB`** на диске / `1 517,94 MiB` без сжатия; `4 034` tree = `0,46 MiB`; `374` commit = `0,09 MiB`).
- **96,3% всего репозитория** занимают три медиа-формата ревью: **`.mp4` (`804,37 MiB`, 56,6%)**, **`.png` (`390,66 MiB`, 27,5%)** и **`.webp` (`173,46 MiB`, 12,2%)**.
- **Исходники и игровые ресурсы компактны:** `.blend` (`24,42 MiB`, 37 blob), `.bbmodel` (`4,88 MiB`, 192 blob), `.json` (`3,37 MiB`, 1 915 blob), `.nbt` (`2,62 MiB`, 221 blob), `.schem` (`1,20 MiB`, 35 blob), `.java` (`0,70 MiB`, 708 blob).
- **Blob'ы, которых уже нет ни в одном текущем `HEAD` (только в старой истории):** **`1 595` blob = `81,73 MiB` на диске** (`136,71 MiB` без сжатия), например удалённые `textures/gui/v3/{atlas,merchant,citadel,sky}.png` (`9,08 MiB` суммарно) и старые `docs/handoff/a-r02/themes/ar02-*.png`.
- **Важно:** **удаление файла из рабочего дерева не уменьшает размер старой истории Git автоматически.** Оно уменьшает только объём будущего `checkout`/ZIP, а `1,38 GiB` останется в `.git/objects/pack` до отдельной (рискованной, согласованной владельцем) перезаписи истории и повторного клонирования всеми агентами.
- **Проверка мусора (`build/`, `.gradle/`, `.tools/`, `*.log`, `*.tmp`, `*.bak`, `*.blend1`):** в отслеживаемых файлах всех веток **0** таких объектов; из `.jar` отслеживается только штатный `gradle/wrapper/gradle-wrapper.jar` (`0,04 MiB`). *(Примечание: `git count-objects -vH` показал лишь пустой каталог `worktrees/.../refs` — `0` байт, безвредно.)*

### Сводка по веткам (`origin`, проверено `02.01.2027`)

| Ветка | SHA | Файлов | Дерево (HEAD) | Диск (уник. blob) | Главный вклад в размер |
|---|---|---:|---:|---:|---|
| `main` | `439a594` | `60` | `4,68 MiB` | `4,42 MiB` | `docs/references` (`4,3 MiB`) |
| `feature/remaster-3d-props` (C) | `157528a` | `1 421` | **`753,78 MiB`** | `736,93 MiB` | `docs/handoff/motion/*.mp4` (**`663,3 MiB`**) |
| `feature/core-run` (A) | `332ad64` | `2 198` | **`258,64 MiB`** | `247,61 MiB` | `docs/handoff/a-r02` (`148,2 MiB`), `docs/mockups` (`39,4 MiB`) |
| `feature/gameplay-content` (B) | `b03deee` | `4 234` | **`233,26 MiB`** | `212,54 MiB` | `docs/handoff` (`192,8 MiB`: `tidewatch` `87,7M`, `knell` `36,1M`, `ruins` `26,8M`) |
| `temp/a-r03-tidewatch` | `e86595a` | `2 156` | `228,28 MiB` | `217,74 MiB` | Полностью внутри `feature/core-run` (**`0` уник. байт**) |
| `feature/npc-art` (D) | `a6ad1a7` | `168` | **`214,30 MiB`** | `203,82 MiB` | `docs/handoff/npc` (**`194,1 MiB`**, из них `141,3M` — 4 MP4) |
| `feature/npc-narrative` (F) | `a91b53e` | `75` | `5,02 MiB` | `4,51 MiB` | `docs/references` (`4,3 MiB`) |
| `feature/modpack-research` (E) | `01b385c` | `87` | `4,84 MiB` | `4,47 MiB` | `docs/references` (`4,3 MiB`) |
| `feature/integration-audit` | `ee4cf64` | `61` | `4,70 MiB` | `4,43 MiB` | `docs/references` (`4,3 MiB`) |

---

## 2. Распределение истории по расширениям (топ-12)

| Расширение | Blob'ов | Без сжатия | На диске | Доля диска |
|---|---:|---:|---:|---:|
| `.mp4` | `25` | `804,63 MiB` | **`804,37 MiB`** | `56,6%` |
| `.png` | `1 439` | `400,58 MiB` | **`390,66 MiB`** | `27,5%` |
| `.webp` | `487` | `173,45 MiB` | **`173,46 MiB`** | `12,2%` |
| `.blend` | `37` | `26,20 MiB` | `24,42 MiB` | `1,7%` |
| `.mca` | `101` | `14,84 MiB` | `6,18 MiB` | `0,4%` |
| `.zip` | `3` | `6,19 MiB` | `6,07 MiB` | `0,4%` |
| `.bbmodel` | `192` | `24,18 MiB` | `4,88 MiB` | `0,3%` |
| `.json` | `1 915` | `26,21 MiB` | `3,37 MiB` | `0,2%` |
| `.nbt` | `221` | `6,25 MiB` | `2,62 MiB` | `0,2%` |
| `.md` | `487` | `21,77 MiB` | `1,35 MiB` | `0,1%` |
| `.schem` | `35` | `1,24 MiB` | `1,20 MiB` | `0,1%` |
| `.java` | `708` | `5,21 MiB` | `0,70 MiB` | `<0,1%` |

---

## 3. Таблица классификации (`KEEP` / `ARCHIVE` / `DELETE_CANDIDATE` / `UNKNOWN`)

| Путь / объект | Ветка | Размер | Решение | Причина, ссылки и нужно ли для сборки / приёмки |
|---|---|---:|---|---|
| `docs/handoff/motion/{priest-classes,priest-polish,mage-classes,mage-polish,priest-book,ranger-polish,book-polish,ranger-classes,priest,warrior,ranger,mage}.mp4` (12 промежуточных MP4) | `feature/remaster-3d-props` | **`440,89 MiB`** | **`ARCHIVE`** *(кандидат на вынос в Releases)* | Упомянуты только исторически в `agent-c.md`, **не** используются плеером `docs/handoff/motion/index.html` и **не** нужны для сборки или запуска игры; заменены финальными 6 роликами `C-R05`. |
| `docs/handoff/motion/{priest-reading,priest-reading-slow,ranger-exchange,ranger-exchange-slow,mage-staff,mage-staff-slow}.mp4` (6 финальных MP4 `C-R05`) | `feature/remaster-3d-props` | **`125,85 MiB`** | **`ARCHIVE`** | Активно подключены в `docs/handoff/motion/index.html` (`data-hero`) и `agent-c.md` для **приёмки** (`C-R05` уже `APPROVED`). Не нужны для сборки JAR — идеально перенести в Release Assets с сохранением ссылок. |
| `docs/handoff/motion/{warrior-classes,warrior-sweep,ranger-shot}.mp4` (3 ранних эталонных MP4) | `feature/remaster-3d-props` | **`96,58 MiB`** | **`ARCHIVE`** | Ссылки в секции «Ранние показы» `motion/index.html`, `agent-c.md`, `art/motion/README.md`. Для сборки не нужны; сохранить во внешнем архиве/Release. |
| `docs/handoff/npc/harbour/harbour-{025x,1x}.mp4` (2 MP4 `D-R04`) | `feature/npc-art` | **`78,71 MiB`** | **`ARCHIVE`** | Ссылки из `agent-d.md` и `npc/harbour/index.html` (`D-R04 APPROVED`). Для сборки не нужны; кандидат на вынос в Release Assets. |
| `docs/handoff/npc/motion/last-round-{025x,1x}.mp4` (2 MP4 `D-R03`) | `feature/npc-art` | **`62,58 MiB`** | **`ARCHIVE`** | Ссылки из `agent-d.md` и `npc/motion/index.html` (`D-R03 APPROVED`). Для сборки не нужны; кандидат на вынос в Release Assets. |
| `docs/handoff/a-r02/` (`93` PNG, темы/кадры) | `feature/core-run` | **`148,23 MiB`** | **`ARCHIVE`** | Ссылки из `a-r02/README.md`, `a-r03/README.md`, `agent-a.md`. Историческая приёмка `A-R02` (не участвует в сборке JAR). |
| `docs/handoff/tidewatch/` + `docs/handoff/knell/` + `docs/handoff/ruins/` + `docs/handoff/copper-star/` + `docs/handoff/architecture/` + `docs/handoff/props/` | `feature/gameplay-content` / `C` | **`192,6 MiB`** *(B)* / **`60,9 MiB`** *(C)* | **`ARCHIVE`** | Альбомы и PNG/WebP показов (`B-R01`, `B-R02`, `C-R01`–`C-R04`). Сборка их не читает; сохранять до финального релиза или вынести в Releases/отдельное хранилище. |
| `docs/handoff/npc/` (скриншоты без MP4) | `feature/npc-art` | **`52,8 MiB`** | **`ARCHIVE`** | Галереи приёмки `D-R01`/`D-R02`. В сборку не входят. |
| `docs/mockups/A-R01/` (`25,23 MiB`) + `docs/mockups/A-R02/` (`14,21 MiB`) | `feature/core-run` | **`39,44 MiB`** | **`ARCHIVE`** | Статические макеты UI; ссылки из `docs/handoff/a-r02/*` и `agent-a.md`. Для сборки не нужны. |
| `docs/handoff/a-r06/` (`21,48M`), `a-r03/` (`14,23M`), `a-r05/` (`5,31M`), `a-r04/` (`3,50M`) | `feature/core-run` | **`44,52 MiB`** | **`ARCHIVE`** | Скриншоты приёмки `A-R03`–`A-R06`, не нужны в JAR. (Держать минимум до финального одобрения `A-R06`.) |
| `art/knell/approaches/world/LastCitadel-BR02-Approaches/resources.zip` == `art/knell/noon/world/LastCitadel-BR02-Streets/resources.zip` (blob `e2ff427335`) | `feature/gameplay-content` | **`3,40 MiB × 2`** *(дубль в дереве; в pack 1 копия `3,35M`)* | **`ARCHIVE`** *(один — дубль)* | **Единственный крупный точный дубль внутри ветки!** Обе ссылки есть в `art/knell/*/SHA256SUMS` и `README.md`. В Git pack хранится 1 раз; в рабочем дереве можно оставить 1 каноническую копию (при обновлении `SHA256SUMS`/`kit.txt`). |
| `art/knell/world/LastCitadel-BR02-Streets/resources.zip` (`0,55M`) и `art/knell/noon/shaderpacks/LastCitadel-GreyNoon-0.2.zip` (`2,24M`) | `feature/gameplay-content` | **`2,79 MiB`** | **`KEEP`** | Компактные паки, прямо упомянутые в `SHA256SUMS`, `export.py` и `session.py`. |
| `art/tidewatch/world`, `art/copper_star/world`, `art/knell/*/world` (`.mca` = `6,18M` disk в истории) и `*.schem` (`1,20M` disk) | `feature/gameplay-content` | **`~7,4 MiB`** | **`KEEP`** | Утверждённые авторские миры и схемы экспорта; нужны для воспроизводимых пересборок B. |
| `art/*/vanilla/*Layout` (4 тестовых layout-мира `.mca`: `0,41–0,77M` каждый) | `feature/gameplay-content` | **`~2,0 MiB`** | **`UNKNOWN`** | Ссылки на геометрическую проверку в `art/knell/noon/README.md` (без модов). Уточнить у B после финальной приёмки `B-R02`, нужны ли ещё. |
| `src/main/resources/**` (`.nbt`, `.json`, `.png`, `figures/`, `motion/`) | `A`, `B`, `C`, `D` | **`13,3–24,5 MiB`** | **`KEEP`** | Рабочие игровые ресурсы, обязательны для сборки JAR. |
| `art/**/*.blend` (`24,42M` disk) и `art/**/*.bbmodel` (`4,88M` disk) | `B`, `C`, `D` | **`29,30 MiB`** | **`KEEP`** | Авторские редактируемые исходники моделей/ригов. **Не считать мусором.** |
| `art/npc/motion/last-round.jsonl.gz` | `feature/npc-art` | **`0,08 MiB`** | **`KEEP`** | Позволяет пересобрать `last-round.blend` без запуска Minecraft (`art/npc/motion/README.md`). |
| `docs/references/ui/elden-ring-hud-reference.png` | `main`, `E`, `F`, `D`, `audit` | **`4,29 MiB`** | **`KEEP`** | Эталонный референс UI на `main` (всего 1 копия blob в `.git`). |
| `gradle/wrapper/gradle-wrapper.jar` | все ветки | **`0,04 MiB`** | **`KEEP`** | Обязательный загрузчик Gradle Wrapper. |
| Ветка **`origin/temp/a-r03-tidewatch`** (`e86595a`) | `temp/a-r03-tidewatch` | **`0,00 MiB` уник.** *(0 уник. коммитов / 0 уник. blob)* | **`DELETE_CANDIDATE`** *(только ссылка ветки)* | Полностью является предком `origin/feature/core-run` (`332ad64`). Удаление **не** сэкономит место в `.git`, но уберёт временную ветку. **Перед удалением** поправить строку `git fetch origin temp/a-r03-tidewatch` в `feature/core-run:docs/setup.md` и пометку в `agent-a.md` (либо поставить тег `archive/a-r03-tidewatch`). |
| `1 595` historical-only blob'ов (`textures/gui/v3/*.png`, старые `ar02-*.png` и промежуточные `.blend`) | только история | **`81,73 MiB`** disk | **`ARCHIVE`** *(без переписи истории)* | Уже удалены из HEAD, остаются только в истории Git. Удалять их можно лишь через `git filter-repo` по отдельному решению владельца — **сейчас не трогать**. |

---

## 4. Предлагаемый безопасный `.gitignore` *(применено в `QA-I03` с уточнением по `frames/`)*

Текущий `.gitignore` уже хорошо защищает `.gradle`, `build/`, `.tools/`, `run/`, `logs/`, `*.log`, `.env`. Первоначальная рекомендация `QA-I02` (применена в `QA-I03` — см. раздел 7 с заменой общего `frames/` на `raw-frames/` и `video-frames/` и расширением `docs/handoff/` → `docs/`):

```gitignore
# Временные резервные копии редакторов
*.blend1
*.blend2
*.bbmodel.bak
*.bak
*.tmp
*.swp

# Локальные видео, тяжёлые записи и дампы кадров (выносить в GitHub Releases / внешнее хранилище)
docs/handoff/**/*.mp4
docs/handoff/**/*.webm
docs/handoff/**/*.mov
docs/handoff/**/*.avi
*.frames/
frames/

# Локальные сборочные пакеты и тестовые клиенты вне build/
*.zip.sha256
LastCitadel-Coop-Test-*.zip
LastCitadel-C-to-AB-*.zip
BR031-to-A.zip
BR02-Approaches.zip
*.part
```

*(Правило для существующих отслеженных файлов: добавление в `.gitignore` **не** удаляет уже закоммиченные файлы и **не** ломает работу `art/knell/*/resources.zip`, потому что `*.zip` глобально не игнорируется.)*

---

## 5. Как хранить будущие видео и тяжёлые показы

1. **GitHub Releases (Draft / Release Assets) — рекомендуемый вариант:**
   - Для каждого этапа (`C-R05`, `D-R03`, `D-R04`, `B-R03.x`) создавать тег-релиз или общий релиз-архив (например, `media-c-r05`, `media-d-r04`) и загружать MP4 / тяжёлые HTML-альбомы как **Release Assets** (лимит GitHub: до `2 GiB` на файл, не раздувает `git clone` и pack!).
   - В `docs/handoff/*.md` оставлять **постоянные HTTPS-ссылки** на Release Assets, локальный `SHA256SUMS` и лёгкий Markdown/превью-кадр (WebP `100–300 КБ`).
2. **Альтернатива — Git LFS:**
   - Не рекомендуется по умолчанию без платного тарифа: на бесплатном GitHub действует жёсткая квота **1 GiB хранилища и 1 GiB трафика/мес** (`0,80 GiB` MP4 уже съедят 80% квоты!).
3. **Правило сжатия будущих роликов (если видео всё же прикладывается):**
   - `H.264`, `CRF 26–28`, `1280×720`, `30 fps` (вместо `1920×1080` `60 fps`), **не** коммитить промежуточные итерации (`-polish`, ранние дубли), хранить только финальный 1× ролик и короткую нарезку проблемных стыков в 0,25×.

---

## 6. Что НЕ делалось (строго соблюдены ограничения)

- Ни один файл, ветка, коммит или тег не удалены; `temp/a-r03-tidewatch` сохранена.
- `git filter-repo`, `git gc --prune`, `force-push` не выполнялись.
- Чужие ветки (`main`, `A`, `B`, `C`, `D`, `E`, `F`) и рабочие копии не затрагивались.
- Старые отслеженные медиа-файлы и дубли не переносились и не удалялись.
- Очистка старых артефактов из раздела 3 остаётся отдельным решением владельца.

---

## 7. `QA-I03` — Безопасные правила хранения и итоговый handoff временного аудитора

**База:** `985497a` (`QA-I02`, одобрен владельцем `02.01.2027`).

### Изменённые файлы (только ветка `feature/integration-audit`)
- `.gitignore` — добавлены группы исключений:
  - временные копии редакторов (`*.blend1`, `*.blend2`, `*.bbmodel.bak`, `*.bak`, `*.tmp`, `*.swp`);
  - новые видео ревью в документации (`docs/**/*.{mp4,webm,mov,avi}`) и сырые дампы кадров (`*.frames/`, `raw-frames/`, `video-frames/`);
  - локальные пакеты сборок вне `build/` (`*.zip.sha256`, `LastCitadel-Coop-Test-*.zip`, `LastCitadel-C-to-AB-*.zip`, `BR031-to-A.zip`, `BR02-Approaches.zip`, `*.part`).
- `AGENTS.md` — добавлено краткое обязательное правило для всех агентов: новые видео → **GitHub Release Assets**, в Git → ссылки, `SHA256SUMS`/`*.sha256` и компактные скриншоты; исходники/ресурсы/карты/манифесты остаются в репозитории.
- `README.md` — добавлен раздел «Хранение артефактов и видео ревью» (профиль сжатия `H.264, CRF 26–28, 1280×720, 30 fps`, не полагаться на бесплатный Git LFS, старые коммиты не трогаются).

### Важное уточнение при проверке всех веток
Скан `git ls-tree` по `origin/{main,feature/*}` выявил реальные каталоги компактных скриншотов `docs/handoff/a-r02/frames/*.png` (`A`) и `docs/handoff/knell/**/frames/*.webp` (`B`). Поэтому вместо широкого шаблона `frames/` из черновика `QA-I02` в `.gitignore` внесены узкие `*.frames/`, `raw-frames/` и `video-frames/`, чтобы **не** скрывать будущие компактные скриншоты приёмки.

### Проверка `git check-ignore --no-index`
- **Должны игнорироваться — 23/23 OK:** `docs/handoff/motion/test-review.mp4`, `docs/handoff/npc/harbour/harbour-1x.mp4`, `docs/mockups/A-R02/demo.webm`, `docs/handoff/demo.{mov,avi}`, `*.frames/`, `raw-frames/`, `video-frames/`, `*.blend1`, `*.blend2`, `*.bbmodel.bak`, `*.bak`, `*.tmp`, `*.swp`, `LastCitadel-Coop-Test-*.zip`, `*.zip.sha256`, `LastCitadel-C-to-AB-*.zip`, `BR031-to-A.zip`, `BR02-Approaches.zip`, `*.part`, а также существующие `build/`, `run/`, `.tools/`.
- **Должны сохраняться — 22/22 OK (не игнорируются):** `.blend`, `.bbmodel`, `art/npc/motion/last-round.jsonl.gz`, `src/main/resources/**` (`.nbt`, `.png`, `.json`), `src/main/java/**`, `.mca`, `.schem`, `art/tidewatch/manifest.json`, `art/knell/*/resources.zip`, `LastCitadel-GreyNoon-0.2.zip`, `docs/handoff/a-r02/frames/01-class.png`, `docs/handoff/knell/approaches/frames/assay_gate.webp`, `originals.sha256`, `runtime.sha256`, `SHA256SUMS`, `elden-ring-hud-reference.png`, `docs/modpack/profile/manifest.json`, `docs/npc-narrative/f-r01-catalog.json`, `gradle/wrapper/gradle-wrapper.jar` *(явное исключение `!gradle/wrapper/gradle-wrapper.jar`)*.

### Handoff и завершение работы временного аудитора
- Отчёт интеграции `QA-I01` ([integration-audit.md](integration-audit.md), `ee4cf64`), аудит чистоты `QA-I02` (`985497a`, `APPROVED`) и правила `QA-I03` подготовлены в `feature/integration-audit`.
- После одобрения владельца правила `QA-I03` можно перенести в `main` (и далее подлить в активные ветки); удаление старых MP4/`temp/a-r03-tidewatch` и любая перезапись истории остаются отдельными будущими решениями.
- **QA-I03: APPROVED** — 02.01.2027, владелец одобрил правила в `120fc7e` и их перенос в `main`. Работа временного аудитора завершена. Рабочие ветки и старые артефакты не изменены.
