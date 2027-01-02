# Врата прилива · Tidewatch

**QA-B02 · APPROVED · 02.01.2027**

[Реализация `4a2966b34054ce3561e6a5e370bdf799a012616c`](https://github.com/StorageStreamCut/roguelite-minecraft/commit/4a2966b34054ce3561e6a5e370bdf799a012616c) · [Передача A](integration.md) · [Что проверено](checks.md)

## Четыре записи из Minecraft

| Профиль | Обычная скорость | Замедленно |
|---|---|---|
| Без шейдера | [1× · 16 с](https://github.com/StorageStreamCut/roguelite-minecraft/releases/download/qa-b02-tidewatch/tidewatch-plain-1x.mp4) | [0,25× · 64 с](https://github.com/StorageStreamCut/roguelite-minecraft/releases/download/qa-b02-tidewatch/tidewatch-plain-0.25x.mp4) |
| Grey Noon 0.2 | [1× · 16 с](https://github.com/StorageStreamCut/roguelite-minecraft/releases/download/qa-b02-tidewatch/tidewatch-noon-1x.mp4) | [0,25× · 64 с](https://github.com/StorageStreamCut/roguelite-minecraft/releases/download/qa-b02-tidewatch/tidewatch-noon-0.25x.mp4) |

[Все четыре MP4 на GitHub Releases](https://github.com/StorageStreamCut/roguelite-minecraft/releases/tag/qa-b02-tidewatch) · [SHA-256 роликов](videos.sha256) · [SHA-256 кадров](SHA256SUMS)

Для просмотра на машине B откройте `D:\LastCitadel-B\build\QA-B02\index.html`. В плеере можно поменять профиль и скорость в той же точке пути. Ссылки в таблице скачивают исходные ролики для показа.

| На что смотреть | 1× | 0,25× |
|---|---|---|
| Подъём по лестнице и силуэт арки | 0–4 с | 0–16 с |
| Камера неподвижна. Видны течение, частицы и свет вокруг затмения | 4–6 с | 16–24 с |
| Вид сбоку. Кристаллы и рама выступают в зал | 10–11 с | 40–44 с |
| У порога. Ступени моста уходят к затмению | 15–16 с | 60–64 с |

Съёмка в отдельной копии мастерской, Minecraft Java 1.21.1 и NeoForge 21.1.269. Каждый ролик записан отдельно. Для замедления встроенный сервер копии работал на 5 TPS вместо 20. Маршрут камеры один, фазы течения и частиц могут различаться. Все файлы без звука, H.264, 1280 × 720, 30 кадров/с.

## Десять кадров

Нажмите на кадр, чтобы открыть его в размере 1120 × 630.

| Фронт · без шейдера | Фронт · Grey Noon 0.2 |
|---|---|
| [![Врата спереди без шейдера](frames/plain-front.webp)](frames/plain-front.webp) | [![Врата спереди с Grey Noon](frames/noon-front.webp)](frames/noon-front.webp) |

| Сбоку · без шейдера | Рельеф рамы и кристалла · Grey Noon 0.2 |
|---|---|
| [![Боковой вид из-за колонны](frames/plain-side.webp)](frames/plain-side.webp) | [![Кристалл и объёмный край арки сбоку](frames/noon-relief.webp)](frames/noon-relief.webp) |

| Общий вид зала · Grey Noon 0.2 | С порога в сторону зала · без шейдера |
|---|---|
| [![Зал с лестницей и порталом в глубине](frames/noon-hall.webp)](frames/noon-hall.webp) | [![Вид в зал со стороны портала](frames/plain-return.webp)](frames/plain-return.webp) |

| Подход с лестницы · без шейдера | От метки у моста · без шейдера |
|---|---|
| [![Подход снизу по ступеням](frames/plain-stairs.webp)](frames/plain-stairs.webp) | [![Мост, вода и затмение вблизи](frames/plain-marker.webp)](frames/plain-marker.webp) |

| С запада · без шейдера | Сверху · Grey Noon 0.2 |
|---|---|
| [![Арка и площадка с западной стороны](frames/plain-west.webp)](frames/plain-west.webp) | [![Арка и площадка сверху](frames/noon-high.webp)](frames/noon-high.webp) |

Владелец одобрил внешний вид и движение портала по [показу `59204c2`](https://github.com/StorageStreamCut/roguelite-minecraft/blob/59204c26819eb6e54f30e57b334ad8ef020e7a40/docs/handoff/qa-b02/README.md). Вид в сторону зала снят от метки. Возврат из забега, интерфейс приближения, готовность группы, активацию и сохранение мира после интеграции A здесь не проверяли. Полноценного кооперативного плейтеста не было.
