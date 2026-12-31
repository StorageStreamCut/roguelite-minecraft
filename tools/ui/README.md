# A-R02 · Ресурсы интерфейса

Штатная сборка Gradle читает готовые PNG и TTF. Для игры Node и Python не требуются.

- `export.cjs` берёт из [утверждённой V3](../../docs/mockups/A-R01/README.md) только фоны, декоративные слои и раздельные ячейки атласа. Текст, выбор, время, связи графа и кнопки рисует клиент. Сверяйте порядок ячеек в выводе с `V3.Art`.
- `fonts.py` переводит локальные WOFF2 Cormorant Garamond и Golos Text в статические TTF для FreeType в Minecraft. Имена производных начертаний изменены, обе лицензии OFL включены в ресурсы.
- Четыре портрета в `textures/gui/classes` взяты без изменений из [C-R04](https://github.com/StorageStreamCut/roguelite-minecraft/tree/402df8f9a797707fb326ba66d6e0fa6f5084cf9a/src/main/resources/assets/lastcitadel/textures/gui/classes). Рендер мира и анимации сюда не входят.

Для повторного экспорта из корня с Node 24, Playwright, Chromium, Python 3 и fonttools с поддержкой WOFF2 выполните

```sh
CHROMIUM=/usr/bin/chromium node tools/ui/export.cjs
python tools/ui/fonts.py
```

Переменная CHROMIUM не нужна, если Playwright использует свой браузер. Экспорт перезаписывает производные файлы в `src/main/resources/assets/lastcitadel`. Оригиналы V3 и C-R04 он не меняет.
