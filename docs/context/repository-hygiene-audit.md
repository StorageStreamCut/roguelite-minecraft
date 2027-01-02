# Вес репозитория ≠ расход контекста

Срез 02.01.2027: 14 опубликованных веток, `git ls-remote --heads` и полные GitHub Trees по SHA. Размеры — вершины без сжатия, не клон и не токены. Локальные файлы и полный pack не измерялись.

| Вершина | Файлов | MiB | Основной вклад |
|---|---:|---:|---|
| C `157528a` | 1421 | 753.78 | 21 MP4 в `docs/handoff/motion/`: 663.34 |
| A `47d2dcd` | 2455 | 281.20 | `docs/handoff/a-r02/`: 148.23 |
| B `a7adc13` | 4547 | 259.00 | `docs/handoff/tidewatch/`: 87.68 |
| D `bda108a` | 173 | 215.33 | 4 MP4 в `docs/handoff/npc/{harbour,motion}/`: 141.29 |
| NPC Lab `6dd0dae` | 1043 | 95.10 | `art/experiments/npc-lab/`: 90.37; есть активные исходники |
| main `0df3a72` | 62 | 4.73 | Не представляет полный продукт |

По всем вершинам с дедупликацией по blob ID: 8 645 blobs, 1 583.50 MiB. Только изображения и видео в `docs/handoff/` и `docs/mockups/` — 1 349.41 MiB (85.2%); из них 25 MP4, 804.63 MiB. Вершины не складывать. 1.38 GiB — **исторический** замер pack из [QA-I02/I03](https://github.com/StorageStreamCut/roguelite-minecraft/blob/0df3a7271aa236572f5843d63819e8f6a400a4a3/docs/handoff/repository-hygiene.md), не новый результат.

## Что оставить

- Сборка, `src/main/resources/**`, `tools/**`, `.blend`, `.bbmodel`, карты, шаблоны, исходные паки, шейдеры, манифесты, SHA256SUMS, доказательства актуальной приёмки. На B два одинаковых `art/knell/{approaches/world/LastCitadel-BR02-Approaches,noon/world/LastCitadel-BR02-Streets}/resources.zip` по 3.40 MiB: для Git это уже один blob, а каждому автономному миру нужен свой файл.
- Сохранить M, NPC Lab, косметику и временную ветку. Из шести лабораторных `.log` некоторые документируют проверку модели (все вместе 8 928 байт). В вершинах нет отслеживаемых каталогов `build/`, `.gradle/`, `.tools/`; единственный JAR — Gradle Wrapper.
- Для экономии **контекста** читать последний блок, не весь журнал. Контрольный счётчик o200k_base, полный файл → верхний блок: A `agent-a.md` 51 447 → 859 токенов (стр. 1–15); B `agent-b.md` 45 475 → 608 (1–14); D `agent-d.md` 7 642 → 1 441 (1–24). Это не биллинг и не стоимость всей задачи. Четыре Lab `revision-r3/npc-*/runtime/pose.json` весят 11 833 131 байт: выбирать нужные поля скриптом, а не терять данные или отдавать весь JSON модели.

## Только предложение: архив C, не удаление

На C одинаковый префикс `docs/handoff/motion/`. Первые кандидаты — ровно 12 файлов (462 319 904 байта = 440.90 MiB):

```text
priest-classes.mp4  priest-polish.mp4  mage-classes.mp4  mage-polish.mp4
priest-book.mp4     ranger-polish.mp4  book-polish.mp4   ranger-classes.mp4
priest.mp4          warrior.mp4        ranger.mp4        mage.mp4
```

[Плеер и ранние показы](https://github.com/StorageStreamCut/roguelite-minecraft/blob/157528acf01354325530a292bde18984a05870c6/docs/handoff/motion/index.html#L50-L77) используют **другие** 9 файлов: `priest-reading{,-slow}`, `ranger-exchange{,-slow}`, `mage-staff{,-slow}`, `warrior-classes`, `warrior-sweep`, `ranger-shot` (все MP4). `tools/motion/package.py:16–41` требует эти 9 для ZIP и пропускает остальные. Исторические ссылки на 12 кандидатов — в [agent-c.md](https://github.com/StorageStreamCut/roguelite-minecraft/blob/157528acf01354325530a292bde18984a05870c6/docs/handoff/agent-c.md), строки 235–238, 294–296, 302/311, 335–338.

Только после отдельного решения владельца: копия 12 файлов в Release Assets, таблица «старый путь → URL → SHA-256», проверка скачивания и хешей. **Зеркало само ничего не освобождает**. 440.90 MiB — лишь потенциальное уменьшение одного checkout C при будущем отдельном удалении, не истории. Сейчас не удалять файлы/ветки и не переписывать историю.

## Безопасный перенос правил

[Правила QA-I03](https://github.com/StorageStreamCut/roguelite-minecraft/blob/0df3a7271aa236572f5843d63819e8f6a400a4a3/.gitignore#L48-L72) есть в main, M, NPC Lab и трёх ветках косметики, но **не** в A/B/D (старый blob `9bad9f1`). Предложение для владельцев этих веток: перенести только группы строк 48–72, без merge всей main. Они закрывают резервные копии, новые видео в `docs/`, каталоги `*.frames/`, `raw-frames/`, `video-frames/` и названные локальные пакеты. Не добавлять общие `*.png`, `*.zip`, `frames/`, `art/`; хранить архивные хеши в `SHA256SUMS`, поскольку `*.zip.sha256` игнорируется. Проверено через `git check-ignore --no-index`: видео игнорируется, PNG/WebP, карта MCA, resources.zip и SHA256SUMS — нет.
