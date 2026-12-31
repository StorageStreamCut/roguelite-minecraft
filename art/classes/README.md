# Четыре клятвы · C-R04

**Minecraft 1.21.1** · [Следопыт и Жрец спереди](../../docs/handoff/classes/duo.png) · [Сзади](../../docs/handoff/classes/reverse.png) · [Все четыре класса](../../docs/handoff/classes/minecraft.png) · [Вид со спины](../../docs/handoff/classes/minecraft-rear.png)

**Рендеры** · [Следопыт и Жрец](../../docs/handoff/classes/hunt.png) · [Общий лист](../../docs/handoff/classes/turnaround.png) · [Силуэты](../../docs/handoff/classes/silhouettes.png) · [Полоса для A](../../docs/handoff/classes/v3.png)

| ID | Снаряжение | Образ |
|---|---|---|
| warrior | sword_shield + shield | Многослойные латы, закрытое забрало, щит с башней |
| ranger | short_bow + dagger | Глубокий капюшон и короткий плащ с зелёной каймой, широкие штаны со складками, высокие кожаные сапоги с отворотами и пряжками |
| mage | staff | Широкополая шляпа, свободная мантия, друза аметиста |
| priest | book_float | Светлое облачение с бордовой отделкой, закрытый серебряный шлем с позолотой, раскрытая книга над ладонью |

`lastcitadel` · Исходники Blockbench в нейтральной позе, Blender с упакованной текстурой и отдельными коллекциями поз. Для второй позы отключите `presentation`, включите `neutral`. Оригинальные работы под лицензией проекта.

## Чтение экспорта

Ресурсы лежат в [assets/lastcitadel](../../src/main/resources/assets/lastcitadel/). Порядок классов на общем листе совпадает с таблицей выше.

- **A** берёт [карточки](../../src/main/resources/assets/lastcitadel/textures/gui/classes/) `<id>.png` 720×800 RGBA. Нижние 200 строк прозрачны. Старые иконки остаются на месте.
- **B** берёт [геометрию](../../src/main/resources/assets/lastcitadel/figures/classes/) `<id>.json` и [атлас](../../src/main/resources/assets/lastcitadel/textures/entity/classes/) `<id>.png` 512×512 с тем же ID.

16 единиц на блок. +Y вверх, −Z вперёд. У корня начало на земле. Для каждого узла: матрица родителя × перенос `offset` × Rz × Ry × Rx из `poses[поза][узел]`. Углы XYZ в градусах. Для каждого параллелепипеда перенести в `center`, так же применить `rotation`, границы ±`size`/2. UV каждой грани в пикселях [лево, верх, право, низ], начало сверху слева, ближайший пиксель. Точное направление граней в `render.py:mesh`. Не использовать старый плоский загрузчик фигур без адаптации.

`grip_r` и `grip_l` определены со стороны персонажа. Для смены оружия заменяется дочернее дерево, не кисть. У воина `sword_shield` обозначает меч из набора, `shield` его левую часть. `back` несёт колчан следопыта, `belt` поясной подсумок. Это данные для интеграции, не регистрация рендера.

## Книга Жреца

`torso → book_float → book_spine`. Положение книги задаётся отдельно от рук. У корешка четыре дочерних узла: `cover_l`, `cover_r` с блоками страниц и `leaf_l`, `leaf_r` с печатями и текстом. Начала осей листов стоят на сгибе. Для будущего перелистывания используйте локальную ось Y. Это статическая модель. ID боевого предмета `wand` не менялся.

## Походное крепление Воина

Для походного вида взять `neutral` и применить `mounts.stowed`: перенести единственный узел `sword_shield` из `grip_r` в `back/sword_mount`, обнулить его локальные перенос и поворот. Гарда остаётся выше плеча, клинок проходит под двумя ремнями. Щит остаётся на `grip_l`. В Blender включить только коллекцию `stowed`. Это вариант размещения, а не анимация.

## Обновление Следопыта и Жреца из корня

Сохраните ручные изменения перед генерацией. Скрипты перезаписывают результаты. Для сборки нужны Python 3, Pillow, NumPy и Blender 5.2.

```sh
python tools/classes/masters.py ranger priest
python tools/classes/proof.py
blender --background --factory-startup --python tools/classes/studio.py -- ranger priest
```

`proof.py` обновляет карточки пары и общие листы. Для Воина и Мага он читает уже утверждённые карточки. Без списка ID `masters.py` и `studio.py` пересобирают все четыре модели.

## Съёмка в Minecraft

В отдельном **новом** каталоге `.tools/c-r04/showN` создайте `options.txt` с двумя строками `version:3955` и `onboardAccessibility:false`. Запустите клиент с JDK 21.

```powershell
.\gradlew.bat --no-configuration-cache -I tools/classes/exhibit.gradle '-PclientDir=.tools/c-r04/showN' '-Pprobe=oaths' '-Pfixture=false' runClient
```

Только этот запуск добавляет к dev-клиенту `OathsView`. Он открывает новый плоский мир, рисует модели из игровых JSON и PNG в масштабе 16 единиц на блок, сохраняет четыре PNG в каталоге запуска и закрывает клиент. `duo.png` и `reverse.png` показывают пару в разрешении 2560×1440, `minecraft.png` и `minecraft-rear.png` показывают все четыре класса в разрешении 3072×1280. Код показа в JAR не входит. Для повторной съёмки выберите новую папку.
