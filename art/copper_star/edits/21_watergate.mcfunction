# A pair of bollards either side of the water stairs. Broad gangway for deliveries at Y=79.
fill -14 78 46 13 78 48 minecraft:spruce_slab[type=top]
fill -14 78 47 13 78 47 lastcitadel:inn_boards
fill -14 78 48 13 78 48 lastcitadel:inn_beam[axis=x]
fill -3 78 46 3 78 47 lastcitadel:inn_flagstone
setblock 0 78 47 lastcitadel:inn_star
fill -13 74 47 -13 79 47 minecraft:dark_oak_log
setblock -13 78 47 lastcitadel:inn_strap
setblock -13 80 47 minecraft:lantern
clone -13 74 47 -13 80 47 -7 74 47
clone -13 74 47 -13 80 47 7 74 47
clone -13 74 47 -13 80 47 12 74 47
fill -10 74 48 -10 79 48 minecraft:stripped_spruce_log
fill 10 74 48 10 79 48 minecraft:stripped_spruce_log
fill -3 74 48 -3 79 48 minecraft:stripped_spruce_log
fill 3 74 48 3 79 48 minecraft:stripped_spruce_log
fill -4 78 45 -4 81 46 lastcitadel:inn_ashlar
fill 4 78 45 4 81 46 lastcitadel:inn_ashlar
setblock -4 82 45 minecraft:chiseled_deepslate
setblock 4 82 45 minecraft:chiseled_deepslate
place template lastcitadel:architecture/sun_cresset -4 82 46 180
place template lastcitadel:architecture/sun_cresset 4 82 46 180
setblock -4 83 45 lastcitadel:inn_ashlar_slab
setblock 4 83 45 lastcitadel:inn_ashlar_slab
fill -15 80 45 -5 80 45 lastcitadel:inn_ashlar
fill 5 80 45 14 80 45 lastcitadel:inn_ashlar
fill -15 81 45 -5 81 45 minecraft:deepslate_brick_wall
fill 5 81 45 14 81 45 minecraft:deepslate_brick_wall
fill -17 80 43 -15 80 43 lastcitadel:inn_ashlar
fill 14 80 43 17 80 43 lastcitadel:inn_ashlar
fill -17 81 43 -15 81 43 minecraft:deepslate_brick_wall
fill 14 81 43 16 81 43 minecraft:deepslate_brick_wall
fill -15 80 44 -15 81 44 lastcitadel:inn_ashlar
fill 14 80 44 14 81 44 lastcitadel:inn_ashlar
fill 9 77 45 9 81 45 lastcitadel:inn_ashlar
setblock 9 82 45 minecraft:chiseled_deepslate
setblock 9 83 45 minecraft:lantern
clone 9 77 45 9 83 45 -9 77 45
clone 9 77 45 9 83 45 -15 77 45
clone 9 77 45 9 83 45 14 77 45
fill 9 77 46 9 80 46 minecraft:polished_deepslate
fill -9 77 46 -9 80 46 minecraft:polished_deepslate
setblock 9 81 46 lastcitadel:inn_ashlar_stairs[facing=north]
setblock -9 81 46 lastcitadel:inn_ashlar_stairs[facing=north]
place template lastcitadel:architecture/arms_dusk 9 82 46 180
place template lastcitadel:architecture/arms_dusk -9 82 46 180
fill -13 79 46 -11 79 46 lastcitadel:inn_cask
setblock -12 80 46 lastcitadel:inn_cask
setblock -13 80 46 lastcitadel:inn_cask
setblock 11 79 46 lastcitadel:inn_cask
setblock 12 79 46 lastcitadel:inn_cask
setblock 12 80 46 lastcitadel:inn_cask
setblock 12 81 46 minecraft:lantern
# Outside window boxes and trailing leaves. No growth ticks are needed.
fill 10 81 44 13 81 44 minecraft:spruce_trapdoor[half=bottom,facing=north,open=true]
fill 10 81 45 13 81 45 minecraft:oak_leaves[persistent=true]
setblock 10 82 45 minecraft:flowering_azalea_leaves[persistent=true]
setblock 11 82 45 minecraft:oak_leaves[persistent=true]
setblock 12 82 45 minecraft:flowering_azalea_leaves[persistent=true]
setblock 13 82 45 minecraft:azalea_leaves[persistent=true]
setblock 10 81 46 minecraft:vine[north=true]
fill 10 79 46 10 80 46 minecraft:vine[north=true]
setblock 13 81 46 minecraft:vine[north=true]
fill 13 80 46 13 80 46 minecraft:vine[north=true]
fill -13 81 45 -11 81 45 minecraft:azalea_leaves[persistent=true]
setblock -12 82 45 minecraft:flowering_azalea_leaves[persistent=true]
setblock -11 81 46 minecraft:vine[north=true]
setblock -12 81 46 minecraft:vine[north=true]
setblock -13 81 46 minecraft:vine[north=true]
# A potting bench and the cooper's stacked staves on the kitchen return.
fill -16 81 40 -16 81 42 minecraft:spruce_stairs[facing=west]
setblock -16 81 39 lastcitadel:inn_cask
setblock -16 82 39 minecraft:potted_poppy
fill -12 81 38 -12 81 41 lastcitadel:inn_wainscot
setblock -12 82 38 minecraft:potted_dandelion
setblock -12 82 39 minecraft:potted_blue_orchid
setblock -12 82 40 minecraft:potted_fern
setblock -12 82 41 minecraft:lantern
setblock -12 83 39 minecraft:spruce_trapdoor[facing=west,open=true]
place template lastcitadel:props/wall_lantern -12 83 37 counterclockwise_90
place template lastcitadel:props/wall_lantern -14 83 37 180
fill -17 80 40 -17 80 43 lastcitadel:inn_ashlar
fill -17 81 40 -17 81 43 minecraft:deepslate_brick_wall
clone 9 77 45 9 83 45 -17 77 43
fill -19 80 20 -19 80 39 lastcitadel:inn_ashlar
fill -19 81 20 -19 81 39 minecraft:deepslate_brick_wall
fill -19 80 39 -17 80 39 lastcitadel:inn_ashlar
fill -18 81 39 -17 81 39 minecraft:deepslate_brick_wall
clone 9 77 45 9 83 45 -19 77 39
clone 9 77 45 9 83 45 -19 77 33
clone 9 77 45 9 83 45 -19 77 26
clone 9 77 45 9 83 45 -19 77 20
fill -20 74 39 -20 79 39 lastcitadel:inn_ashlar
fill -20 74 33 -20 79 33 lastcitadel:inn_ashlar
fill -20 74 26 -20 79 26 lastcitadel:inn_ashlar
fill -20 74 20 -20 79 20 lastcitadel:inn_ashlar
setblock -20 80 39 lastcitadel:inn_ashlar_stairs[facing=east]
setblock -20 80 33 lastcitadel:inn_ashlar_stairs[facing=east]
setblock -20 80 26 lastcitadel:inn_ashlar_stairs[facing=east]
setblock -20 80 20 lastcitadel:inn_ashlar_stairs[facing=east]
place template lastcitadel:architecture/moon_cresset -20 82 26 counterclockwise_90
place template lastcitadel:architecture/moon_cresset -20 82 39 counterclockwise_90
place template lastcitadel:architecture/banner_dawn -18 82 25 counterclockwise_90
place template lastcitadel:architecture/banner_dawn -18 82 33 counterclockwise_90
place template lastcitadel:props/wall_lantern -18 83 29 counterclockwise_90
place template lastcitadel:props/wall_lantern -18 83 21 counterclockwise_90
place template lastcitadel:props/wall_lantern -18 83 36 counterclockwise_90
