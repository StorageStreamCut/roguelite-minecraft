# The return of the harbour pilot. Read the ten tiles left to right from the room, facing south.
fill -2 86 37 2 87 37 air
setblock 2 87 38 lastcitadel:inn_homeward_1
setblock 1 87 38 lastcitadel:inn_homeward_2
setblock 0 87 38 lastcitadel:inn_homeward_3
setblock -1 87 38 lastcitadel:inn_homeward_4
setblock -2 87 38 lastcitadel:inn_homeward_5
setblock 2 86 38 lastcitadel:inn_homeward_6
setblock 1 86 38 lastcitadel:inn_homeward_7
setblock 0 86 38 lastcitadel:inn_homeward_8
setblock -1 86 38 lastcitadel:inn_homeward_9
setblock -2 86 38 lastcitadel:inn_homeward_10
place template lastcitadel:architecture/banner_dawn -3 86 37
place template lastcitadel:architecture/banner_dawn 3 86 37
setblock -2 86 37 minecraft:candle[candles=2,lit=true]
setblock 2 86 37 minecraft:candle[candles=3,lit=true]
# A darker grille. Keep all three existing campfires and the barrier to the flames.
fill -1 81 37 1 81 37 lastcitadel:inn_fret[east=true,west=true]
setblock 0 82 39 lastcitadel:inn_embers
setblock 1 82 39 lastcitadel:inn_clinker
setblock -1 82 39 lastcitadel:inn_clinker
# Two low footlights either side of the fire.
setblock -2 80 36 lastcitadel:inn_embers
setblock 2 80 36 lastcitadel:inn_embers
