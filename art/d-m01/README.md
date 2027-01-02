# D-M01 · Утопший тюремщик

Один обычный моб Проклятого королевства. **APPROVED** · 02.01.2027 · [передача D](../../docs/handoff/agent-d.md) · [видео 1×](https://github.com/StorageStreamCut/roguelite-minecraft/releases/download/media-d-m01/D-M01-Grey-Noon-1x.mp4) · [0,25×](https://github.com/StorageStreamCut/roguelite-minecraft/releases/download/media-d-m01/D-M01-Grey-Noon-025x.mp4).

| [Фас](../../docs/handoff/d-m01/front.webp) | [Правый профиль](../../docs/handoff/d-m01/right.webp) | [Спина](../../docs/handoff/d-m01/rear.webp) | [Левый профиль](../../docs/handoff/d-m01/left.webp) |
|---|---|---|---|
| ![Фас](../../docs/handoff/d-m01/front.webp) | ![Ключи](../../docs/handoff/d-m01/right.webp) | ![Спина](../../docs/handoff/d-m01/rear.webp) | ![Цепь](../../docs/handoff/d-m01/left.webp) |

Ключи от камер, шлюза и склепа висят в правой руке. На левой осталась оборванная цепь с разомкнутой колодкой. Рисунок решётки повторяется на наморднике и на спине. За тяжёлым верхом видны узкая талия, костяные пальцы и тонкие ноги. На промокшем сукне — ступенчатые разводы соли и выцветший шнур. Холодный блик глаз нарисован в атласе.

## Передача B

| Ресурс | Контракт |
|---|---|
| [Figure](export/figures/drowned_jailer.json) | Предлагаемый ID `lastcitadel:drowned_jailer`, мир `lastcitadel:cursed_kingdom`. В проекте ассетов: `assets/lastcitadel/figures/drowned_jailer.json`. Регистрация и баланс за B после приёмки. |
| [Атлас](export/textures/entity/drowned_jailer.png) | `lastcitadel:textures/entity/drowned_jailer.png`, 512×512 RGB, nearest, один материал. Поставлять вместе с figure. 1 254 независимых прямоугольника UV, 177 900 текселей без полей, по 1 px вылета с каждой стороны. |
| [Blender](drowned_jailer.blend) | Открывается в нейтрали. 32 кости, 31 жёстко прикреплённый меш, 209 кубоидов / 2 508 треугольников. PNG упакован. В Action Editor два теста: `01 idle \| rig probe` и `02 walk \| rig probe`, 60 Гц. |
| [Blockbench](drowned_jailer.bbmodel) | Free 4.10, группы по костям, те же пивоты, именованные кубоиды с индивидуальными UV. Текстура встроена. |

**Габарит в нейтрали**, X × Y × Z: **1,365529 × 2,253693 × 0,889162 блока**. Крайние точки относительно подошв: `(-0.682220, 0, -0.529662)` … `(0.683309, 2.253693, 0.359500)`. Включены колодка, ключи и свес капюшона. Это визуальные границы; размеры коллизии и дистанцию удара по ним не назначать.

**Чтение.** Иерархический формат D/C с `nodes`, локальными `offset`, `boxes` и шестью UV на кубоид. Та же математика, что в `TavernFigure` B для полной геометрии; семисекционный `RetinueRenderer.mesh` солдата M этот JSON напрямую не читает. B потребуется иерархический путь отрисовки. Без записи в каталог NPC. 16 ед. на блок, масштаб 1; +Y вверх, фас −Z, `r` и `l` у персонажа. `poses.neutral` = `poses.presentation`, все углы нулевые, сутулость задана конструкцией. Для кости: `parent × T(offset) × Rz × Ry × Rx`; для кубоида так же с `center` и `rotation` в градусах, границы ±`size/2`. Ориентация граней — [HarbourView.box](../../tools/npc/exhibit/HarbourView.java). В клиенте при нулевом угле показа масштаб `(1,1,-1)/16`.

### Пивоты и крепления

В таблице — `offset` в единицах модели от родителя; сначала правая сторона. Полная точность и все 32 узла — в `nodes`.

| Цепочка | Смещения / назначение |
|---|---|
| `root → torso → chest → head` | `(0,0,0)` между подошвами → `(0,15.2,0)` → `(0,5.8,-0.25)` → `(0,6.6,-3.05)`. Корень перемещает всё тело. |
| `torso → belt`, `torso → tails`, `chest → back` | `(0,1.1,0)` пояс и сумка; `(0,1.1,2.45)` задние полы; `(0,4.8,2.55)` пелерина. Передние разрезные полы закреплены на бёдрах. |
| `root → thigh_r/l → shin_r/l` | `(∓2.12,15.2,0)` → `(0,-6.95,0)`. У каждой голени две дочерние кости `shaft_*` и `shoe_*`, обе `(0,-6.5,0)`. Голенище следует голени, стопа компенсирует наклон. |
| `chest → upper_r/l → lower_r/l → grip_r/l` | Плечи `(-5.86,5.75,-1.26)` / `(5.86,4.79,-1.26)`; локти `(∓0.93,-6.26,-0.67)`; кисти `(-0.5,-5.947414,-3.296705)` / `(0.5,-6.733823,-0.946377)`. |
| `grip_r → keyring → gaol / floodgate / crypt` | Захват `(0,-1.76,-0.31)`, три самостоятельных ключа. Не дублировать предметом в руке. |
| `lower_l → link_0 → … → link_5 → broken_cuff` | Вертлюг `(2.62,-5.613823,-0.726377)`, далее шаг `(0,-1.37,0)`. Подвес на манжете, не на ладони. |

**Смерть обычного моба** — [контракт M для B/A](https://github.com/StorageStreamCut/roguelite-minecraft/blob/e5b83e63c82c0cfdf7ef4535f983157017756290/docs/handoff/agent-m.md#L11-L15). При первом подтверждении сервером сразу снять угрозу, отложенный удар, AI, навигацию, урон, выбор цели и коллизии. Одно событие и один зачёт, без задержки комнаты. Клиент берёт последнюю позу целиком, включая ключи, цепь и полы; растворение в тусклом пепле за 0,3–0,6 с. Без падения, разворота и трупа. Очистка при выгрузке. Здесь только описание для интегратора.

## Повторная проверка

Из корня ветки (Python 3.13 + Pillow, Blender 5.3.1). Стенд и материалы находятся вне `src`.

```text
python -B art/d-m01/jailer.py
blender -b --factory-startup --python-exit-code 1 -P art/d-m01/rig.py -- --probe
blender -b --factory-startup art/d-m01/drowned_jailer.blend --python-exit-code 1 -P art/d-m01/inspect_rig.py
python -B art/d-m01/probe.py <private-profile>/probe.json
```

`inspect_rig.py` сверяет встроенные PNG, UV с полями, кости, матрицы и опору после повторного открытия `.blend`. Для проверки в Minecraft компилировать [JailerView](exhibit/JailerView.java) вместе с `tools/npc/exhibit` только в локальный стенд, `-Dlastcitadel.probe=d-m01`. Нужен свежий каталог `d-m01/<take>` на **отдельном неактивном рабочем столе**, копия [BR02 Streets с Grey Noon 0.2](https://github.com/StorageStreamCut/roguelite-minecraft/tree/c5acb11f8a7cf4da908ebb4bbaf42770a1a191d5/art/knell/noon), `export/` под `assets/lastcitadel/` и `probe.json` рядом с `options.txt`. Параметры и результаты — в [протоколе съёмки](../../docs/handoff/d-m01/README.md).

Ориентиры проекта: [гарнизон D-R05](../npc/GARRISON.md), [классы C-R04/C-R05](https://github.com/StorageStreamCut/roguelite-minecraft/tree/157528acf01354325530a292bde18984a05870c6/art/motion), [солдат M-R01 v2.1](https://github.com/StorageStreamCut/roguelite-minecraft/tree/17455552d5b55c0f27e815e000f3955a39c4f501/art/m-r01/v2). Внешний референс формы бородки — [Warded Lock Keys](https://commons.wikimedia.org/wiki/File:Warded_Lock_Keys.png). Геометрия и рисунок созданы для LastCitadel.
