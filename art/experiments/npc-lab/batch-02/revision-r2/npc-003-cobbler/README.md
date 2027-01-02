# LastCitadel · 003, Рута · пересмотр R2

Рута — сапожница. Это отдельный лабораторный исходник и демонстрация движения: **Blender Workbench, не клиент Minecraft**. Исходная пачка R1 не изменена, в основной мод ничего не зарегистрировано.

Откройте `npc-003-r2.blend` в Blender 4.3.2: уже выбран просмотр всей последовательности, 24 кадра/с. Семь отдельных действий редактируются в Action Editor; восьмое действие `PREVIEW | 003 | full sequence` содержит мировое продвижение и поворот один раз. Файл `.bbmodel` сохраняет вложенный атлас и отдельные анимации. Экспорт геометрии `.geo.json` не является встраиванием в мод.

- **Паспорт проверки:** `review/acceptance.json` (внутренние подписи, не одобрение владельца).
- **Сравнение:** `review/003-before-after.webp`: одна и та же ортографическая камера и поле 2,50 блока у старой и новой Руты; в четырёх видах видны рост, ширина корпуса, бок фартука и задняя портупея.
- **Работа:** `review/003-motion-poses.webp`. Шаги, торможение и разворот, осмотр ранта, полировка каблука и совместная работа кистей.
- **Видео отдельно от Git:** названия, размеры, частоты, длительность и SHA-256 в `review/recordings.json`. Полная версия включает последовательность в полный рост, три фрагмента стоп и крупные планы ремесла. Выборка исходных кривых 48 Гц; MP4 24 fps. При 0,25× это 12 уникальных поз в секунду без оптической интерполяции. Ролики намеренно без звука.
- **Редактируемые данные:** `inputs/shape-uv.json`, `inputs/motion.json`, `inputs/ruta-r2-atlas.png`. Проверки рига и ключи допусков/привязки в `review/rig-contract.json`, `review/rig-validation.json`, `review/evaluated-mesh.json`.

## Повторная сборка

В пустую **новую** рабочую папку, без редактирования имевшегося NPC:

```sh
bash source/rig/src/stage.sh inputs/shape-uv.json inputs/ruta-r2-atlas.png inputs/motion.json NEW-STAGE 003
```

Команда требует Python 3 и Blender 4.3.2. Она повторно открывает новый файл и проверяет геометрию, риг, UV и матрицы. Сверяйте смысловые тесты, а не битовую идентичность заново сериализованной сцены Blender. Для авторской пересборки: `source/geometry/author.py` с сохранённым `base-shape.json`; `source/materials/paint_ruta.py shape.json <исходный-R1-ruta-cobbler.bbmodel> NEW-MATERIALS` (Pillow); `source/motion/choreograph.py NEW-MATERIALS/shape-uv.json NEW-motion.json` (NumPy и SciPy). Старая модель для чтения портрета находится в `art/experiments/npc-lab/batch-02/npc-003-cobbler/` в коммите `cb74fbb2bf882aacf470b30cb0db5177e9711648`.

## Ограничения

Нативный показ в Minecraft 1.21.1 / NeoForge 21.1.269 не подтверждён: в этой лабораторной ветке не обнаружена независимая тестовая сцена, загружающая произвольного NPC/его действия. Приложены честные Blender-кадры; ревизия не меняет A/B/D или настройки компьютера. Заключение игрового клиента, освещение мира, контроллер и взаимодействие персонажа во время настоящей игры не тестировались.

## Съёмка

`source/qa/reel.py` принимает JSON-параметры через переменную среды `QA_CONFIG`: `blend` (абсолютный путь к .blend), `motion` (абсолютный путь к inputs/motion.json), `action` (имя демонстрации), `out` (новая папка для вывода), `upsample` (2 для этого показа), `resolution` ([960,540]) и `preview` (false — создать MP4, true — только диагностические неподвижные кадры). Пример для Bash:

```sh
python -c 'import json,pathlib as p; a=p.Path.cwd(); q={"blend":str(a/"npc-003-r2.blend"),"motion":str(a/"inputs/motion.json"),"action":"PREVIEW | 003 | full sequence","out":str(a/"NEW-REEL"),"upsample":2,"resolution":[960,540],"preview":False}; (a/"local-render.json").write_text(json.dumps(q))'
QA_CONFIG="$PWD/local-render.json" blender -b -t 1 --python-exit-code 17 -P source/qa/reel.py
python source/qa/encode.py NEW-REEL NEW-MP4 NPC-003-Ruta-R2
```

Перекодирование требует FFmpeg с libx264/libass и шрифт DejaVu Sans. Добавленные плашки обозначают текущую фазу; камера в каждой главе неподвижна, основания ног видны. Результат не маскирует движение монтажными переходами.
