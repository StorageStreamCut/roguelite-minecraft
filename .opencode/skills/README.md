# Рабочие навыки M

`session-handoff` — локальное правило передачи. Для восстановления остальных из корня выполнить `python art/m-r01/skills.py`. Загружается только перечисленный Markdown, с проверкой SHA-256 до записи. Установленные сторонние тексты остаются локально; не включать их в поставку ассетов или коммиты. Ссылки на дополнительные режимы и внешние скрипты в оригиналах не являются инструкциями проекта.

| Источник | Применение и пределы |
|---|---|
| [blockbench-mcp-project](https://github.com/jasonjgardner/blockbench-mcp-project/tree/a35481a022df10179e76cf2a0a133431aacd43c3/skills) | modeling, texturing, animation, справки о UV, бюджете и форматах. Без плагина; прямой вывод `modded_entity` с box_uv по контракту B. Анимация в Blender и sidecar, не в vanilla JSON. |
| [rig-motion-skill](https://github.com/TheAstrayDev/rig-motion-skill/tree/2367d01c9b5b9e67a8d6c2c856e026f0b6f43d5e/rig-motion-skill) | Контакт, опора, вес, игровые циклы и экспорт. Использовать собственные ModelPart, не GeckoLib. |
| [minecraft-agent-skills](https://github.com/Jahrome907/minecraft-agent-skills/tree/24db50c199f6fb88c538c5685c514d5925ab3d13/.agents/skills/minecraft-modding) | Общая справка. Примеры 26.x не применимы напрямую: сверять с исходниками 1.21.1 / NeoForge 21.1.269, Java 21 и `minecraft-neoforge-1211`. |
| [blender-modeler](https://github.com/calebrisc/blender-modeler/tree/c8f245982108e2627972768d4311cbe172b58137) | Габариты, контакты, критика ракурсов. Blender 5.2.2 в фоне; только собственные проверки и штатный QA, без live-bridge. |
