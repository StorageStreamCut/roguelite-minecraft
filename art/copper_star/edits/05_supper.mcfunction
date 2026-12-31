# Two well-used tables and a long table near the fire. The inn faces north.
# Chairs face their tables. Two seats absent from the big oak table so the aisle stays clear.
place template lastcitadel:props/trestle_table 4 81 24 clockwise_90
place template lastcitadel:props/trestle_table 4 81 25 clockwise_90
place template lastcitadel:props/trestle_table 4 81 26 clockwise_90
place template lastcitadel:props/trestle_table 4 81 27 clockwise_90
place template lastcitadel:props/trestle_table 4 81 28 clockwise_90
place template lastcitadel:props/on_table/supper_setting 4 82 24 clockwise_90
place template lastcitadel:props/on_table/ale_tankards 4 82 25
place template lastcitadel:props/on_table/candle_dish 4 82 26 180
place template lastcitadel:props/on_table/wine_service 4 82 27
place template lastcitadel:props/on_table/supper_setting 4 82 28 counterclockwise_90
place template lastcitadel:props/gothic_chair 5 81 24 counterclockwise_90
place template lastcitadel:props/gothic_chair 3 81 25 clockwise_90
place template lastcitadel:props/gothic_chair 5 81 26 counterclockwise_90
place template lastcitadel:props/gothic_chair 3 81 28 clockwise_90
place template lastcitadel:props/bar_stool 4 81 23 180
place template lastcitadel:props/bar_stool 5 81 28 counterclockwise_90
place template lastcitadel:props/trestle_table 3 81 32
place template lastcitadel:props/trestle_table 4 81 32
place template lastcitadel:props/trestle_table 5 81 32
place template lastcitadel:props/on_table/wine_service 3 82 32 clockwise_90
place template lastcitadel:props/on_table/candle_dish 4 82 32
place template lastcitadel:props/on_table/supper_setting 5 82 32 180
place template lastcitadel:props/gothic_chair 3 81 31 180
place template lastcitadel:props/gothic_chair 5 81 31 180
place template lastcitadel:props/gothic_chair 5 81 33
place template lastcitadel:props/gothic_chair 3 81 33
# Coats, rack and the east terrace door. A pair of windows looking out onto the quay.
fill 7 81 18 10 84 18 lastcitadel:inn_limewash
fill 7 81 18 10 81 18 lastcitadel:inn_wainscot
fill 8 82 18 9 83 18 lastcitadel:inn_lens
fill 7 84 18 10 84 18 lastcitadel:inn_vine
place template lastcitadel:props/polearm_rack 4 81 19 180
setblock 5 81 19 lastcitadel:inn_wainscot
setblock 5 82 19 minecraft:potted_fern
place template lastcitadel:props/wall_lantern 6 83 19 180
setblock 9 81 19 lastcitadel:inn_cask
setblock 10 81 19 lastcitadel:inn_cask
setblock 10 82 19 lastcitadel:inn_cask
place template lastcitadel:props/candle_dish 9 82 19 180
fill 11 81 20 11 84 22 lastcitadel:inn_ashlar
fill 11 81 21 11 82 21 air
place template lastcitadel:architecture/vesper_door 11 81 21 counterclockwise_90
place template lastcitadel:architecture/lancet_arch 10 81 22 counterclockwise_90
setblock 11 83 21 lastcitadel:inn_embers
place template lastcitadel:props/wall_lantern 10 83 23 counterclockwise_90
# Open oak flight with green stair rods. Cut the gallery before fitting the last four risers.
fill 7 85 28 10 86 31 air
fill 7 86 27 10 86 27 lastcitadel:inn_beam[axis=x]
fill 7 86 32 10 86 32 lastcitadel:inn_beam[axis=x]
fill 7 85 27 10 85 27 lastcitadel:inn_beam[axis=x]
fill 8 81 26 10 81 26 minecraft:dark_oak_stairs[facing=south]
fill 8 81 27 10 81 27 minecraft:dark_oak_stairs[facing=north,half=top]
fill 8 82 27 10 82 27 minecraft:dark_oak_stairs[facing=south]
fill 8 82 28 10 82 28 minecraft:dark_oak_stairs[facing=north,half=top]
fill 8 83 28 10 83 28 minecraft:dark_oak_stairs[facing=south]
fill 8 83 29 10 83 29 minecraft:dark_oak_stairs[facing=north,half=top]
fill 8 84 29 10 84 29 minecraft:dark_oak_stairs[facing=south]
fill 8 84 30 10 84 30 minecraft:dark_oak_stairs[facing=north,half=top]
fill 8 85 30 10 85 30 minecraft:dark_oak_stairs[facing=south]
fill 8 85 31 10 85 31 lastcitadel:inn_beam[axis=x]
fill 8 86 31 10 86 31 minecraft:dark_oak_stairs[facing=south]
fill 7 81 26 7 82 26 lastcitadel:inn_beam
setblock 7 82 26 lastcitadel:inn_strap
setblock 7 83 26 minecraft:lantern
fill 7 81 27 7 82 27 lastcitadel:inn_beam
fill 7 82 28 7 83 28 lastcitadel:inn_beam
fill 7 83 29 7 84 29 lastcitadel:inn_beam
fill 7 84 30 7 85 30 lastcitadel:inn_beam
fill 7 85 31 7 86 31 lastcitadel:inn_beam
setblock 7 83 27 minecraft:dark_oak_fence
setblock 7 84 28 minecraft:dark_oak_fence
setblock 7 85 29 minecraft:dark_oak_fence
setblock 7 86 30 minecraft:dark_oak_fence
setblock 7 87 31 lastcitadel:inn_strap
setblock 7 88 31 minecraft:lantern
fill 7 87 27 10 87 27 minecraft:dark_oak_fence
fill 8 84 32 10 84 32 minecraft:dark_oak_stairs[facing=north,half=top]
fill 8 85 32 10 85 32 lastcitadel:inn_beam[axis=x]
# The high stair window brings the blue of the twilight sky into the stairwell.
fill 11 82 24 11 83 25 lastcitadel:inn_lens
fill 11 84 24 11 84 28 lastcitadel:inn_vine
fill 11 82 27 11 83 28 lastcitadel:inn_leaded
fill 11 84 30 11 86 31 lastcitadel:inn_lens
fill 11 82 30 11 83 31 lastcitadel:inn_brace
fill 11 82 33 11 83 34 lastcitadel:inn_leaded
setblock 11 84 33 lastcitadel:inn_vine
setblock 11 84 34 lastcitadel:inn_vine
# Woodpile below the stair and a place by the fire.
fill 9 81 28 10 81 29 minecraft:stripped_spruce_log[axis=z]
fill 9 82 29 10 82 29 minecraft:spruce_log[axis=z]
setblock 10 81 30 lastcitadel:inn_cask
setblock 9 81 30 lastcitadel:inn_cask
setblock 10 82 30 lastcitadel:inn_cask
setblock 10 81 31 lastcitadel:inn_wainscot
setblock 10 82 31 minecraft:potted_dead_bush
place template lastcitadel:props/round_table -4 81 35
place template lastcitadel:props/on_table/ale_tankards -4 82 35
place template lastcitadel:props/gothic_chair -5 81 35 clockwise_90
place template lastcitadel:props/gothic_chair -4 81 36
place template lastcitadel:props/bar_stool -4 81 34 180
place template lastcitadel:props/round_table 8 81 34
place template lastcitadel:props/on_table/supper_setting 8 82 34
place template lastcitadel:props/gothic_chair 9 81 34 counterclockwise_90
place template lastcitadel:props/gothic_chair 8 81 33 180
setblock 8 85 34 lastcitadel:inn_carving
place template lastcitadel:props/cross_chandelier 8 84 34
place template lastcitadel:props/wall_lantern 10 83 35 counterclockwise_90
setblock 10 81 35 lastcitadel:inn_cask
setblock 10 82 35 minecraft:potted_azalea_bush
