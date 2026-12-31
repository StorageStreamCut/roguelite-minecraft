# Copper Star • west spur of the citadel. Recorded edits in Creative, not a runtime function.
# y = 76 waterline, y = 78 causeway, y = 80 hearth floor. Faces north (-Z).
fill -17 74 16 17 78 43 minecraft:tuff_bricks
fill -15 74 13 14 78 15 minecraft:tuff_bricks
fill -11 74 12 7 78 12 minecraft:tuff_bricks
fill -19 74 20 -18 78 39 minecraft:tuff_bricks
fill 18 74 22 19 78 39 minecraft:tuff_bricks
fill -15 74 44 14 78 45 minecraft:tuff_bricks
fill -17 79 16 17 79 43 lastcitadel:inn_ashlar
fill -15 79 13 14 79 15 lastcitadel:inn_ashlar
fill -19 79 20 -18 79 39 lastcitadel:inn_ashlar
fill 18 79 22 19 79 39 lastcitadel:inn_ashlar
fill -15 79 44 14 79 45 lastcitadel:inn_ashlar
fill -16 80 17 16 80 42 lastcitadel:inn_flagstone
fill -14 80 14 13 80 16 lastcitadel:inn_flagstone
fill -18 80 21 -17 80 38 lastcitadel:inn_flagstone
fill 17 80 23 18 80 38 lastcitadel:inn_flagstone
fill -14 80 43 13 80 44 lastcitadel:inn_flagstone
# The front walk is a pier with a vault beneath it and a broad stair at the far end.
fill -3 77 1 3 77 11 minecraft:deepslate_bricks
fill -3 78 1 3 78 11 lastcitadel:inn_flagstone
fill -4 74 1 -3 78 2 lastcitadel:inn_ashlar
fill -4 74 8 -3 78 9 lastcitadel:inn_ashlar
fill -4 78 3 -4 78 7 lastcitadel:inn_ashlar
fill -4 77 3 -4 77 3 lastcitadel:inn_ashlar_stairs[half=top,facing=north]
setblock -4 77 7 lastcitadel:inn_ashlar_stairs[half=top,facing=south]
clone -4 74 1 -4 78 9 4 74 1 masked
clone -3 74 1 -3 78 9 3 74 1 masked
fill -4 79 3 -4 79 7 minecraft:polished_deepslate_slab
fill 4 79 3 4 79 7 minecraft:polished_deepslate_slab
fill -3 79 3 -3 79 7 minecraft:deepslate_brick_wall
fill 3 79 3 3 79 7 minecraft:deepslate_brick_wall
fill -2 78 1 -2 78 11 minecraft:polished_deepslate
fill 2 78 1 2 78 11 minecraft:polished_deepslate
setblock 0 78 2 lastcitadel:inn_star
setblock 0 78 8 lastcitadel:inn_star
# Lintels of the quay lanterns.
fill -4 79 1 -4 80 1 lastcitadel:inn_ashlar
setblock -4 81 1 minecraft:chiseled_deepslate
setblock -4 82 1 lastcitadel:inn_ashlar_slab
setblock -3 81 1 lastcitadel:moon_cresset[facing=east]
fill 4 79 1 4 80 1 lastcitadel:inn_ashlar
setblock 4 81 1 minecraft:chiseled_deepslate
setblock 4 82 1 lastcitadel:inn_ashlar_slab
setblock 3 81 1 lastcitadel:moon_cresset[facing=west]
fill -6 74 10 6 77 12 minecraft:tuff_bricks
fill -6 78 10 -4 78 11 lastcitadel:inn_ashlar
fill 4 78 10 6 78 11 lastcitadel:inn_ashlar
fill -6 79 11 -4 79 11 minecraft:polished_deepslate_slab
fill 4 79 11 6 79 11 minecraft:polished_deepslate_slab
fill -5 78 12 5 78 12 minecraft:polished_deepslate
fill -3 79 12 3 79 12 lastcitadel:inn_ashlar_stairs[facing=south]
fill -3 80 13 3 80 13 lastcitadel:inn_ashlar_stairs[facing=south]
fill -5 78 12 -4 80 13 lastcitadel:inn_ashlar
fill 4 78 12 5 80 13 lastcitadel:inn_ashlar
setblock -4 81 12 minecraft:chiseled_deepslate
setblock 4 81 12 minecraft:chiseled_deepslate
setblock -4 82 12 lastcitadel:inn_ashlar_slab
setblock 4 82 12 lastcitadel:inn_ashlar_slab
fill -4 79 8 -4 80 8 lastcitadel:inn_ashlar
fill 4 79 8 4 80 8 lastcitadel:inn_ashlar
setblock -4 81 8 minecraft:polished_deepslate
setblock 4 81 8 minecraft:polished_deepslate
setblock -4 82 8 minecraft:lantern
setblock 4 82 8 minecraft:lantern
# Main inlay outside the threshold.
fill -3 80 14 3 80 17 minecraft:polished_deepslate
fill -2 80 14 2 80 17 lastcitadel:inn_flagstone
fill -1 80 15 1 80 15 minecraft:waxed_weathered_cut_copper
fill 0 80 14 0 80 16 minecraft:waxed_weathered_cut_copper
setblock 0 80 15 lastcitadel:inn_star
# Soffit under the rear stair and water gate.
fill -9 74 46 8 77 47 minecraft:deepslate_bricks
fill -8 78 46 7 78 47 lastcitadel:inn_flagstone
fill -3 79 46 3 79 46 lastcitadel:inn_ashlar_stairs[facing=north]
fill -3 80 45 3 80 45 lastcitadel:inn_ashlar_stairs[facing=north]
