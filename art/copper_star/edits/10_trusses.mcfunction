# Take the second pendant off the axis of the rose. Twin crowns on a trestle suspended from the great tie.
fill 0 87 33 0 91 33 air
setblock 0 92 33 lastcitadel:inn_beam[axis=z]
fill -3 92 32 3 92 32 lastcitadel:inn_beam[axis=x]
fill -3 89 32 -3 91 32 minecraft:chain
fill 3 89 32 3 91 32 minecraft:chain
setblock -3 88 32 lastcitadel:inn_strap
setblock 3 88 32 lastcitadel:inn_strap
place template lastcitadel:props/crown_chandelier -3 86 32
place template lastcitadel:props/crown_chandelier 3 86 32 clockwise_90
# Corbels for the main trusses. Eastern stair bay has no central post.
fill -6 93 19 -6 95 38 lastcitadel:inn_beam[axis=z]
fill 6 93 19 6 95 38 lastcitadel:inn_beam[axis=z]
fill -6 94 19 -6 94 38 lastcitadel:inn_limewash
fill 6 94 19 6 94 38 lastcitadel:inn_limewash
fill -6 93 22 -6 95 22 lastcitadel:inn_beam
fill 6 93 22 6 95 22 lastcitadel:inn_beam
fill -6 93 29 -6 95 29 lastcitadel:inn_beam
fill 6 93 29 6 95 29 lastcitadel:inn_beam
fill -6 93 35 -6 95 35 lastcitadel:inn_beam
fill 6 93 35 6 95 35 lastcitadel:inn_beam
fill -6 94 25 -6 94 26 lastcitadel:inn_leaded
fill 6 94 25 6 94 26 lastcitadel:inn_leaded
fill -6 94 31 -6 94 32 lastcitadel:inn_leaded
fill 6 94 31 6 94 32 lastcitadel:inn_leaded
setblock -6 94 37 lastcitadel:inn_embers
setblock 6 94 37 lastcitadel:inn_embers
setblock -6 94 20 lastcitadel:inn_embers
setblock 6 94 20 lastcitadel:inn_embers
# Principal kingpost. A pair of collar braces turn in across the central lantern line.
fill 0 93 29 0 101 29 lastcitadel:inn_beam
setblock 0 93 29 lastcitadel:inn_strap
setblock 0 97 29 lastcitadel:inn_strap
fill -4 96 29 4 96 29 lastcitadel:inn_beam[axis=x]
setblock 0 96 29 lastcitadel:inn_star
setblock -5 95 29 lastcitadel:inn_beam
setblock -5 94 29 minecraft:dark_oak_stairs[half=top,facing=west]
setblock -4 95 29 minecraft:dark_oak_stairs[half=top,facing=west]
setblock -3 95 29 lastcitadel:inn_carving
setblock -2 94 29 lastcitadel:inn_beam
setblock -1 93 29 lastcitadel:inn_beam
setblock 1 93 29 lastcitadel:inn_beam
setblock 2 94 29 lastcitadel:inn_beam
setblock 3 95 29 lastcitadel:inn_carving
setblock 4 95 29 minecraft:dark_oak_stairs[half=top,facing=east]
setblock 5 94 29 minecraft:dark_oak_stairs[half=top,facing=east]
setblock 5 95 29 lastcitadel:inn_beam
setblock -1 94 29 minecraft:dark_oak_stairs[facing=west]
setblock 1 94 29 minecraft:dark_oak_stairs[facing=east]
setblock -2 95 29 minecraft:dark_oak_stairs[facing=west]
setblock 2 95 29 minecraft:dark_oak_stairs[facing=east]
setblock -3 97 29 lastcitadel:inn_beam
setblock -2 98 29 lastcitadel:inn_beam
setblock -1 99 29 lastcitadel:inn_beam
setblock 3 97 29 lastcitadel:inn_beam
setblock 2 98 29 lastcitadel:inn_beam
setblock 1 99 29 lastcitadel:inn_beam
clone -5 93 29 5 101 29 -5 93 22 masked
clone -5 93 29 5 101 29 -5 93 35 masked
fill 0 100 19 0 100 37 lastcitadel:inn_beam[axis=z]
fill -4 97 19 -4 97 38 lastcitadel:inn_beam[axis=z]
fill 4 97 19 4 97 38 lastcitadel:inn_beam[axis=z]
setblock 0 92 29 lastcitadel:inn_embers
setblock 0 92 35 lastcitadel:inn_embers
setblock 0 92 22 lastcitadel:inn_embers
# Front gable. The north-facing loft has three glass lancets in separate frames.
fill -10 93 18 10 93 18 lastcitadel:inn_beam[axis=x]
fill -8 94 18 8 94 18 lastcitadel:inn_limewash
fill -7 95 18 7 95 18 lastcitadel:inn_limewash
fill -6 96 18 6 96 18 lastcitadel:inn_beam[axis=x]
fill -4 97 18 4 97 18 lastcitadel:inn_limewash
fill -3 98 18 3 98 18 lastcitadel:inn_limewash
fill -2 99 18 2 99 18 lastcitadel:inn_beam[axis=x]
fill -1 100 18 1 100 18 lastcitadel:inn_beam[axis=x]
setblock 0 101 18 lastcitadel:inn_beam
fill -6 93 18 -6 95 18 lastcitadel:inn_beam
fill 6 93 18 6 95 18 lastcitadel:inn_beam
fill -3 93 18 -3 98 18 lastcitadel:inn_beam
fill 3 93 18 3 98 18 lastcitadel:inn_beam
fill 0 93 18 0 100 18 lastcitadel:inn_beam
fill -5 94 18 -4 95 18 lastcitadel:inn_brace
fill 4 94 18 5 95 18 lastcitadel:inn_brace
fill -2 94 18 -1 96 18 lastcitadel:inn_lens
fill 1 94 18 2 96 18 lastcitadel:inn_lens
fill -2 97 18 -1 97 18 lastcitadel:inn_beam[axis=x]
fill 1 97 18 2 97 18 lastcitadel:inn_beam[axis=x]
setblock -1 98 18 lastcitadel:inn_brace
setblock 1 98 18 lastcitadel:inn_brace
setblock 0 98 18 lastcitadel:inn_embers
# Rear gable is split around the flue.
fill -10 93 39 -4 93 39 lastcitadel:inn_beam[axis=x]
fill 4 93 39 10 93 39 lastcitadel:inn_beam[axis=x]
fill -8 94 39 -3 94 39 lastcitadel:inn_limewash
fill 3 94 39 8 94 39 lastcitadel:inn_limewash
fill -7 95 39 -3 95 39 lastcitadel:inn_limewash
fill 3 95 39 7 95 39 lastcitadel:inn_limewash
fill -6 96 39 -3 96 39 lastcitadel:inn_beam[axis=x]
fill 3 96 39 6 96 39 lastcitadel:inn_beam[axis=x]
fill -4 97 39 4 97 39 lastcitadel:inn_limewash
fill -3 98 39 3 98 39 lastcitadel:inn_limewash
fill -2 99 39 2 99 39 lastcitadel:inn_beam[axis=x]
fill -1 100 39 1 100 39 lastcitadel:inn_beam[axis=x]
setblock 0 101 39 lastcitadel:inn_beam
fill -6 94 39 -6 95 39 lastcitadel:inn_brace
fill 6 94 39 6 95 39 lastcitadel:inn_brace
fill -4 94 39 -4 95 39 lastcitadel:inn_lens
fill 4 94 39 4 95 39 lastcitadel:inn_lens
