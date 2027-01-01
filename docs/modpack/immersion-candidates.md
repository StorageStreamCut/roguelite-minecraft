# LastCitadel — Кандидаты для погружения и качества игры (группа поверх одобренной базы)

- **Агент:** E (`E-R02`)
- **Статус:** `WAITING_FOR_APPROVAL`
- **Ветка:** `feature/modpack-research`
- **Одобренная база:** [profile/README.md](profile/README.md) (`APPROVED` · 7 клиентских / 3 серверных мода · `Minecraft 1.21.1 / NeoForge 21.1.269 / Java 21` · `Sodium 0.6.13 + Iris 1.8.12`, **шейдеры выключены по умолчанию**)
- **Ограничения:** ни один кандидат пока **не** установлен, тесты `stage0–stage3` и `coop_2p` не повторялись, дубли боёвки/NPC/HUD/классов/генерации/камеры не подбирались (`A-R08` отложен).
- **Дата проверки официального Modrinth API v2:** 01.01.2027.

---

## 1. Короткий приоритетный список

### Взять (первая очередь на проверку малыми группами)

| Приоритет | Мод | Точная версия (под `Sodium 0.6.13`) | Сторона | Зависимости | Лицензия | Конкретная польза для LastCitadel |
|---:|---|---|---|---|---|---|
| 1 | **ItemPhysic Lite** *(вместо Full!)* | `1.6.13` (release, 2026-09-25) | Только клиент | `CreativeCore 2.13.59` | `LGPL-2.1-only` | Реалистичное лежание и поворот выпавших предметов/лута на полу в таверне и подземельях **без изменения серверной физики и логики подбора** (важно для лута сундуков/уникалок LastCitadel). |
| 2 | **Sodium Dynamic Lights** | `neoforge-1.21.1-1.0.10` (release, 2025-01-02) *(пара к `Sodium 0.6.13`!)* | Только клиент *(проверить `TxniLib 1.0.24`)* | `Sodium Options API neoforge-1.21.1-1.0.10` + `TxniLib neoforge-1.21.1-1.0.24` | `MIT` (мод и `TxniLib`), `GPL-3.0-only` (`Sodium Options API`) | Живой свет от факелов, ламп, горящих мобов и предметов в руках в тёмных залах Проклятого королевства — работает даже при **выключенных шейдерах Iris** (наш текущий дефолт!). |
| 3 | **Sound Physics Remastered** | `neoforge-1.21.1-1.5.5` (beta, 2026-12-08) | Клиент (`optional` на сервере) | Нет (`Cloth Config` опционально) | `GPL-3.0-only` | Пространственная акустика, окклюзия стенами и эхо/реверберация в просторном тронном зале, соборе, подвалах и таверне (`R-MAP`) без чужих аудио-ассетов. |
| 4 | **[ETF] Entity Texture Features** | `7.2.11-neoforge-1.21` (release, 2026-12-20) | Только клиент | Нет | `LGPL-3.0-only` | Поддержка светящихся (emissive) и вариативных текстур глаз/брони/мобов для собственного ресурс-пака `B-R05A` без зависимости от OptiFine. |

### Опционально (вторая очередь — только если потребуется)

| Мод | Точная версия (под `Sodium 0.6.13`) | Сторона | Зависимости | Лицензия | Когда нужен |
|---|---|---|---|---|---|
| **Sodium Extra** | `mc1.21.1-0.6.0+neoforge` (release, 2024-11-17) | Только клиент | `Sodium 0.6.13` | `LGPL-3.0-only` | Если двум тестировщикам понадобятся тонкие настройки графики (туман, частицы, анимации) на слабом ПК. Следить, чтобы отключение частиц/тумана не скрывало боевые телеграфы (`R-KING`, `R-ART`). |
| **Fusion (Connected Textures)** | `1.3.20-neoforge-mc1.21.1` (release, 2026-12-26) | Только клиент | Нет (нативный NeoForge, **без** Sinytra Connector!) | `All Rights Reserved` *(только ссылка в манифесте, не перезаливать JAR)* | Если ресурс-пак `B-R05A` реально будет использовать connected textures для камня, витражей или полов цитадели. |
| **[EMF] Entity Model Features** | `3.3.17-neoforge-1.21` (release, 2026-12-20) | Только клиент | `ETF` | `LGPL-3.0-only` | Только если в `B-R05A` появятся `.jem` (CEM) модели для ванильных сущностей. Для собственных ригов `C-R04`/`C-R05` (`ClassFigure`) **не нужен**. |
| **Reese's Sodium Options** | `mc1.21.1-1.8.0-beta.4+neoforge` (beta, 2024-09-21) | Только клиент | `Sodium 0.6.13` | `MIT` | Чисто косметическое перестроение меню видео. Для `Sodium 0.6.x` на 1.21.1 есть только `beta`-релиз — при минимальном наборе модов не критичен. |
| **Crash Assistant** | `1.11.12` (release, 2026-08-13) | Только клиент | Нет | `KostromDan-MML-1.1.3` | Удобство **только в QA-профиле** (локальное окно сводки падения и списка модов). Не передавать логи во внешние публичные сервисы анализа (`AGENTS.md`). |
| **spark** | `1.10.124-neoforge` (release, 2025-02-23) | Клиент + Сервер (`optional`) | Нет | `GPL-3.0-only` | Только для диагностики в QA-профиле (не в пользовательскую сборку), если возникнут фризы или просадки TPS/аудио. |

### Не нужен (отклонить / не включать)

| Мод | Версия / статус | Причина отказа |
|---|---|---|
| **ItemPhysic (Full)** | `1.8.19` (`client=required, server=required`, `LGPL-2.1-only`) | Меняет **серверную** физику предметов, подбор (ПКМ/Shift) и поведение в огне/лаве — риск конфликтов с лутом/наградами LastCitadel и обязательная установка на выделенный сервер. **Вместо него берём `ItemPhysic Lite` (клиент-онли).** |
| **Presence Footsteps** | Нет сборки NeoForge 1.21.1 на Modrinth (`count=0`) | Отсутствует официальный релиз для нашей платформы. |
| **AmbientSounds 6** | `6.4.1` (release, `LGPL-3.0-only`, требует `CreativeCore`) | Добавляет чужие готовые звуковые ландшафты/треки — для авторской атмосферы Проклятого королевства лучше собственные звуки, а акустику уже даёт `Sound Physics Remastered`. |
| **RyoamicLights** | `0.2.11+mc1.21.1-neoforge` (alpha, 2024-08-19, `MIT`) | Устаревший `alpha` (не обновлялся с августа 2024); несовместим с `Sodium Dynamic Lights`. |
| **Sodium Dynamic Lights `2.0.2`** | `2.0.2+1.21.1-neoforge` (2026-12-18) | Ветка `2.x` пересобрана под новый шаблон (`TxniLib 2.1.0` отмечен `server=required` на Modrinth); для нашей одобренной пары **`Sodium 0.6.13`** безопаснее зафиксировать проверенную ветку **`1.0.10`**. |

---

## 2. Официальные ссылки и зависимости

- **ItemPhysic Lite `1.6.13`:** [Modrinth](https://modrinth.com/mod/itemphysic-lite/version/KyZkwHoQ) · [GitHub](https://github.com/CreativeMD/ItemPhysicLite)
  - Требует **CreativeCore `2.13.59`**: [Modrinth](https://modrinth.com/mod/creativecore/version/Z1K0Wxbf) · [GitHub](https://github.com/CreativeMD/CreativeCore) (`LGPL-3.0-only`, `client=required, server=optional`).
- **ItemPhysic Full `1.8.19` *(не брать, для справки)*:** [Modrinth](https://modrinth.com/mod/itemphysic/version/abg42dgH) · [GitHub](https://github.com/CreativeMD/ItemPhysic)
- **Sodium Dynamic Lights `neoforge-1.21.1-1.0.10`:** [Modrinth](https://modrinth.com/mod/sodium-dynamic-lights/version/XI0WLXdn) · [GitHub](https://github.com/txnimc/SodiumDynamicLights)
  - Требует **Sodium Options API `neoforge-1.21.1-1.0.10`**: [Modrinth](https://modrinth.com/mod/sodium-options-api/version/lrsX3TMS) · [GitHub](https://github.com/txnimc/SodiumOptionsAPI)
  - Требует **TxniLib `neoforge-1.21.1-1.0.24`**: [Modrinth](https://modrinth.com/mod/txnilib/version/M1CyD3Uu) · [GitHub](https://github.com/txnimc/TxniLib)
- **Sound Physics Remastered `neoforge-1.21.1-1.5.5` (beta):** [Modrinth](https://modrinth.com/mod/sound-physics-remastered/version/FzWntP3D) · [GitHub](https://github.com/henkelmax/sound-physics-remastered)
- **[ETF] Entity Texture Features `7.2.11-neoforge-1.21`:** [Modrinth](https://modrinth.com/mod/entitytexturefeatures/version/B3V6gc0V) · [GitHub](https://github.com/Traben-0/Entity_Texture_Features)
- **[EMF] Entity Model Features `3.3.17-neoforge-1.21`:** [Modrinth](https://modrinth.com/mod/entity-model-features/version/u8G9bycc) · [GitHub](https://github.com/Traben-0/Entity_Model_Features)
- **Fusion (Connected Textures) `1.3.20-neoforge-mc1.21.1`:** [Modrinth](https://modrinth.com/mod/fusion-connected-textures/version/YshEcCxT) · [GitHub](https://github.com/SuperMartijn642/Fusion)
- **Sodium Extra `mc1.21.1-0.6.0+neoforge`:** [Modrinth](https://modrinth.com/mod/sodium-extra/version/pFmw1eci) · [GitHub](https://github.com/FlashyReese/sodium-extra-fabric)
- **Reese's Sodium Options `mc1.21.1-1.8.0-beta.4+neoforge`:** [Modrinth](https://modrinth.com/mod/reeses-sodium-options/version/orx6Yu4G) · [GitHub](https://github.com/FlashyReese/reeses-sodium-options)
- **Crash Assistant `1.11.12`:** [Modrinth](https://modrinth.com/mod/crash-assistant/version/18SR4EJw) · [GitHub](https://github.com/KostromDan/Crash-Assistant)
- **spark `1.10.124-neoforge`:** [Modrinth](https://modrinth.com/mod/spark/version/v5qtqRQi) · [GitHub](https://github.com/lucko/spark)

---

## 3. Пересечения и риски с одобренной базой (7 клиент / 3 сервер)

1. **`ItemPhysic Lite` ↔ `Entity Culling` / `Sodium 0.6.13`:** прилежащие на полу предметы имеют изменённый рендер; проверить, не мигают ли/не исчезают ли выпавшие предметы у стен и на полу (`Entity Culling`). Убедиться, что `CreativeCore` не требует установки на выделенный сервер.
2. **`Sodium Dynamic Lights` (`1.0.10`) ↔ `Sodium 0.6.13` / `Iris 1.8.12`:**
   - Проверить загрузку **только на клиенте** (у `TxniLib 2.1.0` указан `server=required`, нужно подтвердить поведение именно `TxniLib 1.0.24` при чистом 3-модовом сервере).
   - Проверить отсутствие мерцающих белых линий/артефактов в темноте при удерживании факела (известное замечание на `1.21.1`).
   - В `1.0.9+` динамический свет от сущностей по умолчанию выключен ради производительности — при тесте явно решить, включать ли свет от горящих/светящихся мобов.
3. **`Sound Physics Remastered` (`beta`) ↔ `Lithium` / бой на 2 игроков:** графический стек не затрагивает; проверить нагрузку на CPU при одновременных звуках способностей и эхо в закрытых помещениях (`lastcitadel:tidewatch`).
4. **`ETF` ↔ `ImmediatelyFast` / `Iris`:** проверить emissive-слои и отсутствие артефактов на портретах/сущностях. При `enableShaders=false` (текущий дефолт) работает стабильно.
5. **`Sodium Extra` (`0.6.0`) / `Reese's` (`1.8.0-beta.4`):** **не** ставить ветки `0.9.x` / `2.2.x` — они рассчитаны на `Sodium 0.8.x` и уронят одобренную пару `Sodium 0.6.13 + Iris 1.8.12`.
6. **Лицензии:** все JAR остаются только внешними ссылками в манифесте (`Fusion` — `All Rights Reserved`, `Crash Assistant` — `KostromDan-MML-1.1.3`, `GPL`/`LGPL` без модификации кода).

---

## 4. План короткой проверки после одобрения (2 малые группы)

- **Группа I1 (ощущение мира):** `ItemPhysic Lite` (+ `CreativeCore`) + `Sound Physics Remastered` поверх одобренной базы.
- **Группа I2 (свет и ресурс-пак):** `Sodium Dynamic Lights 1.0.10` (+ `Sodium Options API 1.0.10`, `TxniLib 1.0.24`) + `ETF`.
- `Sodium Extra`, `Fusion`, `EMF`, `Reese's`, `Crash Assistant`, `spark` — подключать только по отдельному запросу, если действительно понадобятся.

---

## 5. Статус: `WAITING_FOR_APPROVAL`

Подтвердите перед установкой в отдельный тестовый профиль:
1. Подходит ли выбор **`ItemPhysic Lite`** вместо **`ItemPhysic Full`** (чисто клиентская физика без вмешательства в серверный подбор лута)?
2. Одобряете ли проверку **группы I1** (`ItemPhysic Lite` + `CreativeCore` + `Sound Physics Remastered`) и **группы I2** (`Sodium Dynamic Lights 1.0.10` + зависимости + `ETF`)?
3. Нужны ли сразу какие-то из **опциональных** (`Sodium Extra`, `Fusion`, `Crash Assistant`, `spark`)?
