---
name: minecraft-neoforge-1211
description: Проверка API NeoForge, загрузки, событий и регистрации мода
---

Проверяй сигнатуры в `build/moddev/artifacts/*sources*.jar` после `./gradlew createMinecraftArtifacts`. Единственная точка `@Mod` находится у A. B регистрирует контент через `GameplayBootstrap`. Клиентские подписки помечай `Dist.CLIENT`. `RegisterPayloadHandlersEvent` связывает обе стороны. Проверяй main thread у игрового обработчика и загрузку на dedicated сервере. Сверяй [payloads](https://docs.neoforged.net/docs/1.21.1/networking/payload/) и [SavedData](https://docs.neoforged.net/docs/1.21.1/datastorage/saveddata/).
