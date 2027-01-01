# Ночная смена · опоры и предметы

Разбор перед постановкой D-R04, 01.01.2027. Ссылки нужны для изучения движения. Кадры и материалы этих публикаций в проект не входят.

| Источник | Наблюдение для постановки |
|---|---|
| [HSE, Good handling technique](https://www.hse.gov.uk/msd/manual-handling/good-handling-technique.htm) | Сначала устойчивые стопы и обхват с двух сторон. Таз и колени разгибаются вместе. При переносе держать тяжесть близко к поясу, при опускании отпустить только после контакта с настилом. |
| [OSHA, Heavy lifting](https://www.osha.gov/etools/electrical-contractors/materials-handling/heavy) | Сравнить захват и положение спины при подъёме. Клим сначала опускает таз, держит бочонок за скобы и перемещает стопы без скручивания корпуса. |
| [Animated Knots, Cleat Hitch (Dock Line)](https://www.animatedknots.com/cleat-hitch-knot-dock-line) | Дальняя опора, обнос, перехлёст. Кисти работают со свободным концом. На карте у Валда уже закреплённый швартов на деревянном кнехте. Он выбирает слабину и проверяет натяжение. |
| [Равноплечие весы, 1850](https://commons.wikimedia.org/wiki/File:Balance_à_tabac_1850.JPG) | Рукоять следует за кистью, чашки остаются под точками подвеса. Дать колебанию затихнуть, прежде чем принять плату. |
| [Ippodo, Standard Sencha Brew, шаг 4](https://ippodotea.com/blogs/recipes-to-brew-japanese-tea/standard-sencha-brew) | Сначала совместить носик с чашкой, затем наклонить корпус чайника. После последней капли вернуть кисть и лишь потом подать кружку. |
| [Canadian Armed Forces, глава 3, рис. 3-16 и 3-17](https://www.canada.ca/en/services/defence/caf/military-identity-system/drill-manual/chapter-3.html#figure-3-17) | Укоротить шаг перед разворотом, поочерёдно разгрузить стопы. Для спокойного патруля смягчить подъём колен, взгляд опережает плечи. |

## Привязка к сохранению

[Сценарий F-R02.1](https://github.com/StorageStreamCut/roguelite-minecraft/blob/dcac9132cb59bfd3e1e4f64e1a3045b2bb5ceddb/docs/npc-narrative/harbour-market-scene.md) одобрен в передаче F. Все шесть связок `npcId → figureId` находятся в [proposedBindings](../../../src/main/resources/assets/lastcitadel/figures/npc/catalog.json). Значение `markerTag` там равно `null`. Маршруты и регистрация маркеров остаются у B.

Позиции проверены в [B-R01](https://github.com/StorageStreamCut/roguelite-minecraft/tree/4941b540f05b6a282775808e392d04c1a16eec25/art/tidewatch) по чертежам и блокам мира. Координаты относятся к Creative-копии, до переноса лобби.

| Место F | Ориентир B | Уровень ног |
|---|---|---:|
| `pier_hoist`, `cutter_berth` | `23_jetty.draw`, кран у (54, −13), кнехт у (52, −6), сходни X=47…49 | 80 |
| `pier_stair` | Нижняя площадка южной лестницы у (37, −10) | 80 |
| `east_market` | `14_commissions.draw`, прилавок у X=46, Z=−29…−25 | 83 |
| `tea_pavilion` | Вход с запада, столы X=43…45, Z=−20 | 83 |
