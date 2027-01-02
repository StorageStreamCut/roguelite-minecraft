# LastCitadel: межветочный снимок · 02.01.2027 UTC

**Архивная справка, не очередь задач.** Проверен remote Git, не игра или локальные копии. Перед переносом сверить SHA и последнее решение владельца.

## Какую ветку считать источником

Общие ТЗ/QA-I03 — из **main**; проверенный игровой код — из **A**; пакет поставщика — конкретный SHA его ветки. На снимке в A и B нет файла main `docs/spec/TZ_03_Remaster_After_Playtest.md`, а их `AGENTS.md` отличается от main. Контракты A/B различны: переносить раздел, не весь файл.

| Источник (ветки, кроме main, с префиксом feature/) | SHA головы | Что брать / куда |
|---|---|---|
| main | `0df3a7271aa236572f5843d63819e8f6a400a4a3` | Общие нормы, не готовая сборка |
| core-run (A) | `47d2dcd0a5dc5f5b1cd8d1541253c1386b2ce25c` | Ядро, рабочий UI/сеть, финальная увязка; B-R04 уже принят на A (код fd7bf588, показ 1d99b91f) |
| gameplay-content (B) | `a7adc13af28610ed1c54fba8b920a85f039effac` | Карты, жители, взаимодействия → A; B-R05 и B-R06 не один пакет |
| npc-art (D) | `bda108a287b3ba7acca1c1b997765c32976d0426` | QA-D01 одобрен → B: пять JSON и патч трёх файлов, не второй JAR |
| mob-art (M) | `e5b83e63c82c0cfdf7ef4535f983157017756290` | Две пробы M-R01 v3 ждут решения; не бой, не вход в производство |
| npc-lab-experiments | `4f02194b84f0e0646323ff5d6d18b3aa2e41389b` | Независимые эксперименты; внутренний native pass ≠ разрешение подключать к A/B/D |
| cosmetic-accessories | `110f24127e15d069a976baf899388be7824c51e6` | 6 финальных прототипов уже доступны для примерки в A, без экономики |
| cosmetics-3d-draft | `d6a5ff662a0101e04a66fb738847dbf6721cf76e` | 46 одобренных черновиков на 832201f; не финал |
| fashion-concepts | `4191e1f19590c280f0615e83425b5a0d9da8adc1` | 240 одобренных черновиков на 815df3c; последние две ветки имеют идентичный dots-handoff-ready.md, не две очереди |

C `157528ac` — классы → B; E `01b385c0` — manifest профиля; F `a91b53e0` — каталоги → B. QA-I01 описывает coop.1.

## Три контролируемых стыка

- **B → A, ночь.** [Контракт B-R05](https://github.com/StorageStreamCut/roguelite-minecraft/blob/3aec3d23f6c339e1c43f4cd310faa9e56c6330de/docs/handoff/b-r05/integration.md): источник ea51607e, показ adca3a2, статус 3aec3d2. Три новых файла src/main (TideNight, NightSky, tide_night.png), тест отдельно; два поля типа измерения у A. В A на снимке этих файлов нет, прежние значения 12600 / minecraft:overworld.
- **D → B, походка.** [Инструкция D](https://github.com/StorageStreamCut/roguelite-minecraft/blob/bda108a287b3ba7acca1c1b997765c32976d0426/docs/handoff/d-to-b.md): исходник 8ced3207, показ dba911c6. Пять JSON отличаются от B; точечный патч для Household, PatronRenderer, TavernFigure проверялся D на 8aff0c7c. ПКМ по Хольту принадлежит B: не переписывать логику через D.
- **B → A, Хольт.** [Handoff B-R06](https://github.com/StorageStreamCut/roguelite-minecraft/blob/e67735185ab37444cf03138de87e956be1185286/docs/handoff/b-r06/README.md) показывает 8aff0c7c на dev-адаптере. Более поздний a7adc13a меняет 5 файлов, в т.ч. runtime PatronFocus. Нужна привязка актуального показа к коду и решению владельца; рабочие сессия/старт/снятие эффекта у A, не доказаны dev-показом.

## Перенос одного одобренного пакета

1. Зафиксировать `id, owner, consumer, source_sha, approval_ref, target_base, files[{path,old_blob,new_blob}], target_edits, exclusions, proof, integrated_at`. Без подтверждённого допуска не переносить.
2. Только список путей из контракта: `git ls-tree -r <sha> -- <paths>`; совпавшие blob пропустить. Если текущий blob не равен ожидаемому старому, остановить **этот** перенос до разбора. Изменения общих файлов — согласованный diff, не замена. Исключить dev/съёмку и не трогать сохранения владельца.
3. Одна изолированная кандидатная копия, проверить `git apply --check` для патча, затем состав JAR/отдельного мира, целевой тест плюс затронутую границу. Записать новый SHA/контрольную сумму, ссылку на результат и отдельно решение владельца. Не повторять полный плейтест для движения/текста.
4. Почему не merge обеих голов: база A/B `511b6a02`, 172 уникальных коммита A и 107 B. Из 1670 общих путей src/main различаются 15, включая CombatHud, ClassScreen, GameplayBootstrap, Residents, TideGateRenderer и neoforge.mods.toml. Только A: 188, только B: 742.
