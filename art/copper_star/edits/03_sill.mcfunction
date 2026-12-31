# Door surround. The air above the stair is deliberately left open.
setblock -4 82 12 lastcitadel:inn_ashlar
setblock 4 82 12 lastcitadel:inn_ashlar
setblock -4 83 12 lastcitadel:inn_ashlar_slab
setblock 4 83 12 lastcitadel:inn_ashlar_slab
place template lastcitadel:architecture/sun_cresset -4 82 11
place template lastcitadel:architecture/sun_cresset 4 82 11
fill -3 81 17 -3 85 17 lastcitadel:inn_beam
fill 3 81 17 3 85 17 lastcitadel:inn_beam
setblock -3 81 17 minecraft:polished_deepslate
setblock 3 81 17 minecraft:polished_deepslate
setblock -3 82 17 lastcitadel:inn_strap
setblock 3 82 17 lastcitadel:inn_strap
fill -5 81 17 -4 81 17 lastcitadel:inn_ashlar_stairs[half=top,facing=south]
fill 4 81 17 5 81 17 lastcitadel:inn_ashlar_stairs[half=top,facing=south]
fill -5 84 17 -4 84 17 minecraft:dark_oak_stairs[half=top,facing=south]
fill 4 84 17 5 84 17 minecraft:dark_oak_stairs[half=top,facing=south]
fill -6 81 17 -6 85 17 lastcitadel:inn_beam
fill 6 81 17 6 85 17 lastcitadel:inn_beam
place template lastcitadel:props/wall_lantern -3 83 16
place template lastcitadel:props/wall_lantern 3 83 16
place template lastcitadel:props/tavern_sign -3 84 16
place template lastcitadel:architecture/arms_dawn 3 84 16
fill -6 86 17 6 86 17 lastcitadel:inn_beam[axis=x] keep
fill -6 87 17 6 87 17 lastcitadel:inn_beam[axis=x]
fill -6 86 16 -3 86 16 lastcitadel:inn_patina_stairs[facing=south]
fill 3 86 16 6 86 16 lastcitadel:inn_patina_stairs[facing=south]
fill -6 86 15 -3 86 15 lastcitadel:inn_patina_slab
fill 3 86 15 6 86 15 lastcitadel:inn_patina_slab
setblock 0 86 17 lastcitadel:inn_star
# Blind ends of the taproom arcade. No chairs in the passage to the steps.
place template lastcitadel:architecture/pier -6 81 22
place template lastcitadel:architecture/pier 6 81 22
place template lastcitadel:architecture/pier -6 81 29
place template lastcitadel:architecture/pier 6 81 29
place template lastcitadel:architecture/pier -6 81 35
place template lastcitadel:architecture/pier 6 81 35
fill -5 85 22 -5 85 22 minecraft:dark_oak_stairs[half=top,facing=west]
setblock 5 85 22 minecraft:dark_oak_stairs[half=top,facing=east]
setblock -5 85 29 minecraft:dark_oak_stairs[half=top,facing=west]
setblock 5 85 29 minecraft:dark_oak_stairs[half=top,facing=east]
setblock -5 85 35 minecraft:dark_oak_stairs[half=top,facing=west]
setblock 5 85 35 minecraft:dark_oak_stairs[half=top,facing=east]
setblock -6 86 22 lastcitadel:inn_strap
setblock 6 86 22 lastcitadel:inn_strap
setblock -6 86 29 lastcitadel:inn_strap
setblock 6 86 29 lastcitadel:inn_strap
setblock -6 86 35 lastcitadel:inn_strap
setblock 6 86 35 lastcitadel:inn_strap
# A pair of warm entry pendants and the beacon high on the stair.
fill -3 85 20 3 85 20 lastcitadel:inn_beam[axis=x]
place template lastcitadel:props/cross_chandelier -2 84 20
place template lastcitadel:props/cross_chandelier 2 84 20
place template lastcitadel:props/wall_lantern -3 83 19 180
place template lastcitadel:props/wall_lantern 3 83 19 180
# Back wall cut stone fireplace. Three live flames and a slate throat, never open fire spread.
fill -3 81 38 3 92 39 lastcitadel:inn_clinker
fill -2 81 37 2 84 38 lastcitadel:inn_clinker
fill -1 81 37 1 83 38 air
fill -1 81 39 1 83 39 minecraft:polished_blackstone_bricks
fill -2 81 37 -2 84 37 minecraft:polished_deepslate
fill 2 81 37 2 84 37 minecraft:polished_deepslate
fill -3 84 37 3 84 37 lastcitadel:inn_ashlar
fill -3 85 37 3 85 37 minecraft:dark_oak_slab
fill -2 85 38 2 92 38 lastcitadel:inn_ashlar
fill -1 81 38 1 81 38 minecraft:campfire[facing=north,lit=true,waterlogged=false]
fill -1 81 37 1 81 37 minecraft:iron_bars
fill -1 83 37 1 83 37 minecraft:polished_blackstone_brick_stairs[half=top,facing=south]
setblock -2 81 37 minecraft:chiseled_deepslate
setblock 2 81 37 minecraft:chiseled_deepslate
setblock -2 83 37 minecraft:chiseled_deepslate
setblock 2 83 37 minecraft:chiseled_deepslate
setblock 0 84 37 lastcitadel:inn_star
place template lastcitadel:architecture/arms_dawn 0 86 37
place template lastcitadel:architecture/banner_dawn -2 86 37
place template lastcitadel:architecture/banner_dawn 2 86 37
place template lastcitadel:props/wall_lantern -3 83 37
place template lastcitadel:props/wall_lantern 3 83 37
