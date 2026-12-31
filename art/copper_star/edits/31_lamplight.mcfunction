# The two candles need the upper half-slabs. Lower the sill under the painted waterline.
setblock -1 85 37 minecraft:dark_oak_slab[type=bottom]
setblock 1 85 37 minecraft:dark_oak_slab[type=bottom]
setblock -2 85 37 minecraft:dark_oak_slab[type=top]
setblock 2 85 37 minecraft:dark_oak_slab[type=top]
setblock -2 86 37 minecraft:candle[candles=2,lit=true]
setblock 2 86 37 minecraft:candle[candles=3,lit=true]
# A continuous fireback picks up the colour of the fire.
setblock 0 82 39 lastcitadel:inn_clinker
setblock -2 80 36 lastcitadel:inn_kiln
setblock 2 80 36 lastcitadel:inn_kiln
# Continue the chains down to the three brass rings. No suspended timber in front of the rose.
setblock -3 88 32 minecraft:chain
setblock 3 88 32 minecraft:chain
setblock 0 88 26 minecraft:chain
# Small suspended crosses with light behind the beams at the bar and along the high table.
setblock -5 84 26 air
setblock -5 84 32 air
setblock 5 84 26 air
setblock 5 84 32 air
place template lastcitadel:props/cross_chandelier -5 85 26 clockwise_90
place template lastcitadel:props/cross_chandelier -5 85 32
place template lastcitadel:props/cross_chandelier 5 85 26
place template lastcitadel:props/cross_chandelier 5 85 32 clockwise_90
# Keep the taps clear. Dinner things, a glass backing for the shelf and a green recess behind the casks.
setblock -11 82 31 lastcitadel:inn_kiln
setblock -11 82 26 lastcitadel:inn_lens
setblock -10 83 29 lastcitadel:inn_cupboard
place template lastcitadel:props/ale_tankards -10 82 26 clockwise_90
# The hanging vines on the two gallery returns dip to different heights.
setblock -5 85 28 minecraft:azalea_leaves[persistent=true]
setblock -5 84 28 minecraft:cave_vines_plant[berries=false]
setblock -5 83 28 minecraft:cave_vines[berries=true]
setblock -5 85 27 minecraft:flowering_azalea_leaves[persistent=true]
setblock -5 84 27 minecraft:hanging_roots
setblock -5 85 30 minecraft:azalea_leaves[persistent=true]
setblock -5 84 30 minecraft:cave_vines[berries=false]
setblock 5 85 28 minecraft:azalea_leaves[persistent=true]
setblock 5 84 28 minecraft:cave_vines[berries=true]
setblock 5 85 30 minecraft:flowering_azalea_leaves[persistent=true]
setblock 5 84 30 minecraft:cave_vines_plant[berries=false]
setblock 5 83 30 minecraft:cave_vines[berries=true]
setblock 5 85 31 minecraft:azalea_leaves[persistent=true]
setblock 5 84 31 minecraft:hanging_roots
