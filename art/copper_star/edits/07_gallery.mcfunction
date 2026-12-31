# The projecting bay makes room to pass the stair head in both directions.
fill 4 86 26 5 86 32 lastcitadel:inn_boards
fill 4 86 26 4 86 32 lastcitadel:inn_vine
fill 4 85 29 5 85 29 lastcitadel:inn_beam[axis=x]
setblock 5 84 29 minecraft:dark_oak_stairs[half=top,facing=east]
fill 5 86 26 6 86 26 lastcitadel:inn_beam[axis=x]
fill 5 86 32 6 86 32 lastcitadel:inn_beam[axis=x]
fill -6 87 22 6 87 22 minecraft:dark_oak_fence
fill -6 87 23 -6 87 38 minecraft:dark_oak_fence
fill 6 87 23 6 87 25 minecraft:dark_oak_fence
fill 6 87 33 6 87 38 minecraft:dark_oak_fence
fill 4 87 26 5 87 26 minecraft:dark_oak_fence
fill 4 87 32 5 87 32 minecraft:dark_oak_fence
fill 4 87 27 4 87 31 minecraft:dark_oak_fence
fill 7 87 28 7 87 30 minecraft:dark_oak_fence
setblock -3 87 22 lastcitadel:inn_carving
setblock 3 87 22 lastcitadel:inn_carving
setblock -3 88 22 minecraft:lantern
setblock 3 88 22 minecraft:lantern
setblock 4 87 26 lastcitadel:inn_strap
setblock 4 87 32 lastcitadel:inn_strap
setblock 4 88 26 minecraft:lantern
setblock 4 88 32 minecraft:lantern
setblock -6 87 26 lastcitadel:inn_strap
setblock -6 87 32 lastcitadel:inn_strap
setblock -6 88 26 minecraft:lantern
setblock -6 88 32 minecraft:lantern
# Outer walls, limewashed top storey.
fill -11 87 18 -11 91 39 lastcitadel:inn_limewash
fill 11 87 18 11 91 39 lastcitadel:inn_limewash
fill -11 87 18 -11 87 39 lastcitadel:inn_wainscot
fill 11 87 18 11 87 39 lastcitadel:inn_wainscot
fill -11 92 18 -11 92 39 lastcitadel:inn_beam[axis=z]
fill 11 92 18 11 92 39 lastcitadel:inn_beam[axis=z]
fill -11 91 18 -11 91 39 lastcitadel:inn_vine
fill 11 91 18 11 91 39 lastcitadel:inn_vine
fill -11 87 18 -11 91 18 lastcitadel:inn_beam
setblock -11 87 18 lastcitadel:inn_strap
clone -11 87 18 -11 91 18 -11 87 23
clone -11 87 18 -11 91 18 -11 87 29
clone -11 87 18 -11 91 18 -11 87 35
clone -11 87 18 -11 91 18 -11 87 39
clone -11 87 18 -11 91 18 11 87 18
clone -11 87 18 -11 91 18 11 87 23
clone -11 87 18 -11 91 18 11 87 29
clone -11 87 18 -11 91 18 11 87 35
clone -11 87 18 -11 91 18 11 87 39
# The alcove over the alewife's table has low amber windows.
fill -11 88 20 -11 89 21 lastcitadel:inn_lens
fill -11 90 20 -11 90 21 lastcitadel:inn_brace
fill -11 88 25 -11 90 27 lastcitadel:inn_leaded
place template lastcitadel:architecture/nocturne -11 88 26 clockwise_90
fill -11 88 31 -11 89 33 lastcitadel:inn_lens
fill -11 90 31 -11 90 33 lastcitadel:inn_beam[axis=z]
fill -11 88 36 -11 89 37 lastcitadel:inn_leaded
fill -11 90 36 -11 90 37 lastcitadel:inn_brace
# The east bay watches the sea. Open the window of the stair, and brace the end.
fill 11 88 20 11 89 21 lastcitadel:inn_lens
fill 11 90 20 11 90 21 lastcitadel:inn_brace
fill 11 88 25 11 89 27 lastcitadel:inn_lens
fill 11 90 25 11 90 27 lastcitadel:inn_beam[axis=z]
fill 11 88 31 11 90 33 lastcitadel:inn_leaded
place template lastcitadel:architecture/nocturne 11 88 32 counterclockwise_90
fill 11 88 36 11 89 37 lastcitadel:inn_lens
fill 11 90 36 11 90 37 lastcitadel:inn_brace
# Rear gable base. The beam turns into the brick chimney at each shoulder.
fill -10 87 39 -4 91 39 lastcitadel:inn_limewash
fill 4 87 39 10 91 39 lastcitadel:inn_limewash
fill -10 87 39 -4 87 39 lastcitadel:inn_wainscot
fill 4 87 39 10 87 39 lastcitadel:inn_wainscot
fill -10 92 39 -4 92 39 lastcitadel:inn_beam[axis=x]
fill 4 92 39 10 92 39 lastcitadel:inn_beam[axis=x]
fill -6 87 39 -6 91 39 lastcitadel:inn_beam
fill 6 87 39 6 91 39 lastcitadel:inn_beam
fill -9 88 39 -8 90 39 lastcitadel:inn_leaded
fill 8 88 39 9 90 39 lastcitadel:inn_leaded
fill -5 88 39 -4 90 39 lastcitadel:inn_lens
fill 4 88 39 5 90 39 lastcitadel:inn_lens
fill -10 91 39 -4 91 39 lastcitadel:inn_vine
fill 4 91 39 10 91 39 lastcitadel:inn_vine
place template lastcitadel:architecture/arms_dusk -6 89 38
place template lastcitadel:architecture/arms_dusk 6 89 38
# Strong posts stand above the lower piers, tied to the walls.
fill -6 87 22 -6 92 22 lastcitadel:inn_beam
setblock -6 87 22 lastcitadel:inn_strap
setblock -6 91 22 lastcitadel:inn_strap
clone -6 87 22 -6 92 22 6 87 22
clone -6 87 22 -6 92 22 -6 87 29
clone -6 87 22 -6 92 22 -6 87 35
clone -6 87 22 -6 92 22 6 87 35
fill -10 92 22 10 92 22 lastcitadel:inn_beam[axis=x]
fill -10 92 29 10 92 29 lastcitadel:inn_beam[axis=x]
fill -10 92 35 10 92 35 lastcitadel:inn_beam[axis=x]
fill -10 92 19 -7 92 38 lastcitadel:inn_boards keep
fill 7 92 19 10 92 38 lastcitadel:inn_boards keep
fill -6 92 19 -6 92 38 lastcitadel:inn_beam[axis=z] keep
fill 6 92 19 6 92 38 lastcitadel:inn_beam[axis=z] keep
fill -9 91 19 -9 91 38 lastcitadel:inn_beam[axis=z]
fill 9 91 19 9 91 38 lastcitadel:inn_beam[axis=z]
# Banner drops on the hearth side. Use the clearances in the C-R02 handoff.
place template lastcitadel:architecture/banner_dawn -5 88 22 clockwise_90
place template lastcitadel:architecture/banner_dawn 5 88 22 counterclockwise_90
place template lastcitadel:architecture/banner_dusk -5 88 35 clockwise_90
place template lastcitadel:architecture/banner_dusk 5 88 35 counterclockwise_90
place template lastcitadel:architecture/arms_dawn -6 89 23 180
place template lastcitadel:architecture/arms_dawn 6 89 23 180
place template lastcitadel:architecture/banner_dawn -6 88 28
place template lastcitadel:architecture/arms_dawn -5 89 29 clockwise_90
setblock -6 89 29 lastcitadel:inn_carving
place template lastcitadel:architecture/banner_dusk -6 88 34
place template lastcitadel:architecture/banner_dusk 6 88 34
# Inner corbels and crossed oak ties. Keep the centre above the runner free.
setblock -5 91 22 minecraft:dark_oak_stairs[half=top,facing=west]
setblock -5 91 29 minecraft:dark_oak_stairs[half=top,facing=west]
setblock -5 91 35 minecraft:dark_oak_stairs[half=top,facing=west]
setblock 5 91 22 minecraft:dark_oak_stairs[half=top,facing=east]
setblock 5 91 35 minecraft:dark_oak_stairs[half=top,facing=east]
setblock 6 91 29 lastcitadel:inn_carving
setblock 6 90 29 minecraft:chain
setblock 6 89 29 minecraft:lantern[hanging=true]
fill -4 91 22 -3 91 22 minecraft:dark_oak_slab[type=top]
fill -4 91 29 -3 91 29 minecraft:dark_oak_slab[type=top]
fill -4 91 35 -3 91 35 minecraft:dark_oak_slab[type=top]
fill 3 91 22 4 91 22 minecraft:dark_oak_slab[type=top]
fill 3 91 29 4 91 29 minecraft:dark_oak_slab[type=top]
fill 3 91 35 4 91 35 minecraft:dark_oak_slab[type=top]
# Hung lighting. Each lower rim has three unobstructed cells of span.
fill 0 92 22 0 92 35 lastcitadel:inn_beam[axis=z]
setblock 0 92 26 lastcitadel:inn_strap
setblock 0 92 33 lastcitadel:inn_strap
fill 0 89 26 0 91 26 minecraft:chain
setblock 0 88 26 lastcitadel:inn_carving
place template lastcitadel:props/crown_chandelier 0 86 26
fill 0 90 33 0 91 33 minecraft:chain
setblock 0 89 33 lastcitadel:inn_carving
place template lastcitadel:props/crown_chandelier 0 87 33
setblock -9 91 26 lastcitadel:inn_carving
setblock -9 91 33 lastcitadel:inn_carving
setblock 9 91 25 lastcitadel:inn_carving
setblock 9 91 33 lastcitadel:inn_carving
place template lastcitadel:props/cross_chandelier -9 90 26
place template lastcitadel:props/cross_chandelier -9 90 33
place template lastcitadel:props/cross_chandelier 9 90 25
place template lastcitadel:props/cross_chandelier 9 90 33
place template lastcitadel:props/wall_lantern -10 89 23 clockwise_90
place template lastcitadel:props/wall_lantern -10 89 34 clockwise_90
place template lastcitadel:props/wall_lantern 10 89 23 counterclockwise_90
place template lastcitadel:props/wall_lantern 10 89 34 counterclockwise_90
