# Low kitchen and brewery on the west side. Service access from behind the bar, second door to the quay.
fill -16 80 22 -12 80 35 lastcitadel:inn_flagstone
fill -16 80 22 -16 80 35 lastcitadel:inn_kiln
fill -16 80 22 -12 80 22 lastcitadel:inn_kiln
fill -16 80 35 -12 80 35 lastcitadel:inn_kiln
fill -12 80 22 -12 80 35 lastcitadel:inn_kiln
fill -17 81 21 -12 84 21 lastcitadel:inn_ashlar
fill -17 81 36 -12 84 36 lastcitadel:inn_ashlar
fill -17 81 22 -17 84 35 lastcitadel:inn_clinker
fill -17 81 22 -17 81 35 lastcitadel:inn_ashlar
fill -17 81 21 -17 84 21 lastcitadel:inn_beam
setblock -17 81 21 lastcitadel:inn_strap
clone -17 81 21 -17 84 21 -17 81 25
clone -17 81 21 -17 84 21 -17 81 29
clone -17 81 21 -17 84 21 -17 81 33
clone -17 81 21 -17 84 21 -17 81 36
fill -16 82 21 -13 83 21 lastcitadel:inn_lens
fill -16 84 21 -12 84 21 lastcitadel:inn_beam[axis=x]
fill -14 81 21 -14 84 21 lastcitadel:inn_beam
fill -17 82 22 -17 83 24 lastcitadel:inn_leaded
fill -17 82 26 -17 83 28 lastcitadel:inn_lens
fill -17 82 34 -17 83 35 lastcitadel:inn_leaded
fill -17 84 21 -17 84 36 lastcitadel:inn_beam[axis=z]
fill -17 84 36 -12 84 36 lastcitadel:inn_beam[axis=x]
fill -16 82 36 -15 83 36 lastcitadel:inn_lens
fill -13 81 36 -13 82 36 air
place template lastcitadel:architecture/vigil_door -13 81 36 180
setblock -13 83 36 lastcitadel:inn_embers
fill -11 81 33 -11 83 34 air
fill -11 84 33 -11 84 34 lastcitadel:inn_beam[axis=z]
fill -11 81 32 -11 83 32 lastcitadel:inn_beam
setblock -11 84 34 lastcitadel:inn_embers
# Low collar and roof springs. Lamps over each work area.
fill -16 85 21 -12 85 36 lastcitadel:inn_boards
fill -16 84 25 -12 84 25 lastcitadel:inn_beam[axis=x]
fill -16 84 29 -12 84 29 lastcitadel:inn_beam[axis=x]
fill -16 84 33 -12 84 33 lastcitadel:inn_beam[axis=x]
fill -14 85 22 -14 85 35 lastcitadel:inn_beam[axis=z]
place template lastcitadel:props/cross_chandelier -14 84 23
place template lastcitadel:props/cross_chandelier -14 84 27
place template lastcitadel:props/cross_chandelier -14 84 32
# Wash counter, well, sideboard. No loot.
fill -16 81 22 -16 81 28 lastcitadel:inn_wainscot
setblock -16 81 24 minecraft:water_cauldron[level=3]
setblock -16 82 22 minecraft:potted_fern
setblock -16 82 26 minecraft:potted_brown_mushroom
place template lastcitadel:props/ale_tankards -16 82 27
setblock -16 82 28 minecraft:cake[bites=2]
fill -12 81 22 -12 81 25 lastcitadel:inn_cask
setblock -12 82 22 lastcitadel:inn_cask
setblock -12 82 23 lastcitadel:inn_cask
setblock -12 83 22 lastcitadel:inn_cask
setblock -12 82 25 minecraft:flower_pot
fill -12 81 29 -12 81 31 lastcitadel:inn_wainscot
fill -12 83 29 -12 83 31 lastcitadel:inn_cupboard
setblock -12 82 30 minecraft:brewing_stand
place template lastcitadel:props/candle_dish -12 82 31
place template lastcitadel:props/trestle_table -14 81 26 clockwise_90
place template lastcitadel:props/trestle_table -14 81 27 clockwise_90
place template lastcitadel:props/trestle_table -14 81 28 clockwise_90
place template lastcitadel:props/on_table/wine_service -14 82 26
place template lastcitadel:props/on_table/supper_setting -14 82 28 counterclockwise_90
# Blue tiled bake oven and copper vapour hood.
fill -17 81 30 -17 84 32 lastcitadel:inn_kiln
fill -16 81 30 -16 83 32 lastcitadel:inn_kiln
setblock -16 81 31 minecraft:smoker[facing=east]
setblock -16 82 31 lastcitadel:inn_embers
fill -16 83 30 -16 83 32 minecraft:waxed_cut_copper_stairs[half=top,facing=west]
fill -16 84 30 -16 84 32 minecraft:waxed_cut_copper
fill -15 83 30 -15 83 32 minecraft:waxed_weathered_cut_copper_slab[type=top]
setblock -16 81 34 minecraft:stripped_dark_oak_log[axis=y]
setblock -16 81 35 minecraft:stripped_spruce_log[axis=x]
setblock -16 82 35 minecraft:potted_crimson_fungus
# Outside rafters and lean-to, stepped flashing into the side of the great roof.
fill -17 85 21 -17 85 36 lastcitadel:inn_beam[axis=z]
fill -12 87 20 -12 87 37 lastcitadel:inn_slate_stairs[facing=east]
fill -13 87 20 -13 87 37 lastcitadel:inn_slate_slab
fill -14 86 20 -14 86 37 lastcitadel:inn_slate_stairs[facing=east]
fill -15 86 20 -15 86 37 lastcitadel:inn_slate_slab
fill -16 85 20 -16 85 37 lastcitadel:inn_slate_stairs[facing=east] replace air
fill -17 86 20 -17 86 37 lastcitadel:inn_patina_slab
fill -18 85 20 -18 85 37 lastcitadel:inn_patina_stairs[facing=east]
fill -18 84 21 -18 84 21 minecraft:dark_oak_stairs[half=top,facing=east]
setblock -18 84 25 minecraft:dark_oak_stairs[half=top,facing=east]
setblock -18 84 29 minecraft:dark_oak_stairs[half=top,facing=east]
setblock -18 84 33 minecraft:dark_oak_stairs[half=top,facing=east]
setblock -18 84 36 minecraft:dark_oak_stairs[half=top,facing=east]
fill -13 86 21 -12 86 36 lastcitadel:inn_beam[axis=z]
fill -13 86 20 -12 86 20 lastcitadel:inn_beam[axis=x]
fill -13 86 37 -12 86 37 lastcitadel:inn_beam[axis=x]
fill -16 85 20 -14 85 20 lastcitadel:inn_beam[axis=x]
fill -16 85 37 -14 85 37 lastcitadel:inn_beam[axis=x]
# The kiln cap and a plume from under the copper louvres.
fill -17 85 30 -16 89 32 lastcitadel:inn_clinker
fill -17 88 30 -16 88 32 lastcitadel:inn_ashlar
fill -17 90 30 -16 90 32 minecraft:waxed_weathered_cut_copper
setblock -17 91 31 minecraft:campfire[lit=true]
setblock -16 91 31 minecraft:campfire[lit=true]
fill -17 91 30 -16 91 30 minecraft:polished_blackstone_brick_wall
fill -17 91 32 -16 91 32 minecraft:polished_blackstone_brick_wall
fill -17 92 30 -16 92 32 minecraft:waxed_cut_copper_slab[type=top]
fill -17 93 31 -16 93 31 lastcitadel:inn_patina_slab
