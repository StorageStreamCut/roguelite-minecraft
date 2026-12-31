# Четыре клятвы · C-R04

[Следопыт и Жрец](../../docs/handoff/classes/hunt.png) · [Общий лист](../../docs/handoff/classes/turnaround.png) · [Minecraft 1.21.1](../../docs/handoff/classes/minecraft.png) · [Силуэты](../../docs/handoff/classes/silhouettes.png) · [Полоса для A](../../docs/handoff/classes/v3.png)

| ID | Снаряжение | Образ |
|---|---|---|
| warrior | sword_shield + shield | Многослойные латы, закрытое забрало, щит с башней |
| ranger | short_bow + dagger | Охотник на проклятых, трофейный наплечник, рваный плащ и лук с серебряными зацепами |
| mage | staff | Широкополая шляпа, свободная мантия, друза аметиста |
| priest | wand | Инквизитор в закрытой маске, реликварий под цепями, печати и жезл очищения |

`lastcitadel` · Исходники Blockbench в нейтральной позе, Blender с упакованной текстурой и отдельными коллекциями поз. Для второй позы отключите `presentation`, включите `neutral`. Оригинальные работы под лицензией проекта.

## Чтение экспорта

От `src/main/resources/assets/lastcitadel/`: `figures/classes/<id>.json`, `textures/entity/classes/<id>.png`, `textures/gui/classes/<id>.png`. Карточки 720×800 RGBA, нижние 200 строк прозрачны. Не заменяют старые иконки.

16 единиц на блок. +Y вверх, −Z вперёд. У корня начало на земле. Для каждого узла: матрица родителя × перенос `offset` × Rz × Ry × Rx из `poses[поза][узел]`. Углы XYZ в градусах. Для каждого параллелепипеда перенести в `center`, так же применить `rotation`, границы ±`size`/2. UV каждой грани в пикселях [лево, верх, право, низ], начало сверху слева, ближайший пиксель. Точное направление граней в `render.py:mesh`. Не использовать старый плоский загрузчик фигур без адаптации.

`grip_r` и `grip_l` определены со стороны персонажа. Для смены оружия заменяется дочернее дерево, не кисть. У воина `sword_shield` обозначает меч из набора, `shield` его левую часть. `back` несёт колчан следопыта, `belt` поясной подсумок. Это данные для интеграции, не регистрация рендера.

## Походное крепление Воина

Для походного вида взять `neutral` и применить `mounts.stowed`: перенести единственный узел `sword_shield` из `grip_r` в `back/sword_mount`, обнулить его локальные перенос и поворот. Гарда остаётся выше плеча, клинок проходит под двумя ремнями. Щит остаётся на `grip_l`. В Blender включить только коллекцию `stowed`. Это вариант размещения, а не анимация.

## Сборка четвёрки из корня

Сохраните ручные изменения перед генерацией: скрипты перезаписывают результаты. Python 3, Pillow, NumPy и Blender 5.2 нужны только автору.

```sh
python tools/classes/masters.py
python tools/classes/proof.py
blender --background --factory-startup --python tools/classes/studio.py
```

Для обновления только этой пары добавьте `ranger priest` к команде `masters.py` и `-- ranger priest` к команде Blender. `proof.py` обновляет карточки этой пары и общие листы, берёт утверждённые карточки Воина и Мага без пересборки.

## Съёмка в Minecraft

В отдельном **новом** каталоге `.tools/c-r04/showN` создайте `options.txt` с двумя строками `version:3955` и `onboardAccessibility:false`. На JDK 21:

```powershell
.\gradlew.bat --no-configuration-cache -I tools/classes/exhibit.gradle '-PclientDir=.tools/c-r04/showN' '-Pprobe=oaths' '-Pfixture=false' runClient
```

Только этот запуск добавляет к dev-клиенту `OathsView`. Он открывает новый плоский мир, рисует модели из игровых JSON и PNG в масштабе 16 единиц на блок, сохраняет `minecraft.png` в каталоге запуска и закрывает клиент. Не распространяется с модом. Сохранённые миры не переиспользуются.
