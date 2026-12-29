---
name: roguelike-multiplayer-testing
description: Проверка групп 1–4, двух сессий, перезахода и повторов
---

Следуй `docs/test-plan.md`. Для отдельных клиентов используй разные `-Pplayer` и `-PclientDir`. При проверках локального offline сервера допускается только loopback. Запиши seed, UUID сессии, размер группы, действие обеих сторон и итоговое число выдач. Проверь уход лидера, reconnect, таймаут последнего игрока, дубликат носителя и перезапуск. [Сеть 1.21.1](https://docs.neoforged.net/docs/1.21.1/networking/payload/).
