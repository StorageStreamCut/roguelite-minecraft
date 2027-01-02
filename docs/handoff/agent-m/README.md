# M-R01 · Дозорный красильного двора

**Архив v1 · визуал отклонён** · [Видео 1× · 19,53 с](https://github.com/StorageStreamCut/roguelite-minecraft/releases/download/media-m-r01/M-R01-Grey-Noon-1x.mp4) · [Видео 0,25× · 78,13 с](https://github.com/StorageStreamCut/roguelite-minecraft/releases/download/media-m-r01/M-R01-Grey-Noon-025x.mp4) · [SHA-256](SHA256SUMS). В плеере оставьте скорость 1×. Для замедленного ролика умножайте отметки ниже на четыре.

[Протокол и статус](../agent-m.md) · [Редактируемые исходники и подключение B](../../../art/m-r01/README.md) · [Поиск силуэта](frames/silhouettes.png)

![Четыре ракурса и удар солдата на улице у двора красильщиков](frames/review.webp)

### Сравнение в игре

Слева — существующий солдат B, справа — вариант M. Одна камера, один кадр, одинаковая высота пола и масштаб. Зона перекрытия глазниц, линия плеч, обрыв алого подола и длина тесака важнее орнамента. [Боевой ракурс с 7,5 блока](frames/distance.webp).

![B и M при Сером полдне](frames/compare.webp)

| Эпизод | Секунды от начала 1× | Кадры framebuffer |
|---|---:|---|
| Сравнение и стойка | 0,00–5,47 | [Фас](frames/front.webp) · [Профиль](frames/profile.webp) · [Спина](frames/back.webp) · [3/4](frames/three-quarter.webp) |
| Перемещение | 5,47–9,37 | [Шаг](frames/walk.webp) · [Бег](frames/run.webp) |
| Два поворота и реакция | 9,37–11,48 | [Поворот](frames/turn.webp) · [Урон](frames/hurt.webp) |
| Удар с индикатором B | 11,48–13,65 | [Замах](frames/tell.webp) · [Контакт](frames/strike.webp) · [Восстановление](frames/recovery.webp) |
| Удар в профиль без индикатора | 13,65–15,82 | [Положение клинка](frames/side-strike.webp) |
| Телеграф с дистанции | 15,82–17,98 | [7,5 блока](frames/distance.webp) |
| Смерть | 17,98–19,53 | [Падение](frames/fall.webp) |

### Как получены кадры

Код и данные модели: [`7fe30f24ba0f3446ee5fc8c29785a0861a28f0ea`](https://github.com/StorageStreamCut/roguelite-minecraft/tree/7fe30f24ba0f3446ee5fc8c29785a0861a28f0ea/art/m-r01). Окружение: [B-R02 Grey Noon](https://github.com/StorageStreamCut/roguelite-minecraft/tree/3aec3d23f6c339e1c43f4cd310faa9e56c6330de/art/knell/noon), копия мира `LastCitadel-BR02-Streets`, время 8400, пак Streets 1.1, Iris 1.8.12, Sodium 0.6.13, `LastCitadel-GreyNoon-0.2.zip` / `grey_noon` без изменений. По манифестам B проверены 10 SHA-256 мира и шейдера, два SHA-512 модов. Базовая точка ног (55,5; 88; 15,8), к югу от камеры. Съёмка на Minecraft Java 1.21.1, NeoForge 21.1.269, Temurin 21.

Стенд — отдельный локальный `dev` source set с камерой-наблюдателем на неинтерактивном рабочем столе Windows. `runClient` в Gradle отключён; десктоп клиента назначен при создании процесса и не переключался. Скрипт внутри клиента задаёт положение и позы на сетке 60 Гц, без клавиатуры и мыши. `RetinueRenderer.mesh` загружает оба варианта как `ModelPart`, игровое освещение снимается на высоте груди. В двух эпизодах `ThreatRenderer.draw` показывает круг радиуса 1,4 с фазой 13 тиков. Боковой удар намеренно показан без круга для проверки силуэта. `Screenshot.takeScreenshot` читает основной framebuffer в `RenderFrameEvent.Post`. WebP — уменьшенные кадры, на сводном листе добавлены подписи и кадрирование.

Это постановочная проверка движений в настоящем клиенте. Здесь нет прогона серверного AI, нанесения урона или кооператива. Номер кадра — отсчёт клипа, а не замер FPS компьютера. Клиентский адаптер состояний для игрового забега остаётся у B.

### Локальное воспроизведение M

Описание ниже относится к моменту съёмки v1. Исходный сценарий и probe сохранены в `.m-local/v1-preserved`. Активный стенд переведён на [парную съёмку v1 и v2](v2/README.md).

На стенде `D:\LastCitadel-M` сценарий `.m-local/record.ps1 -Sample` снимает выборку, без флага — полный план. `.m-local/prepare.ps1`, `film.gradle` и `probe/DyersFilm.java` готовят только dev-классы и временные ресурсы. `.m-local/desktop.py` проверяет имя нового рабочего стола и контрольные суммы, `.m-local/take.py` задаёт план. Проверка готовых роликов: `python -B .m-local/cut.py --verify`. Стенд, профили, сырые кадры и видео не входят в репозиторий. Повторять съёмку только при изменении модели, движения или камеры.
