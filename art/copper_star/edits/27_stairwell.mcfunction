# Keep the actual upper landing beam. Remove its false underside to give the third riser headroom.
fill 8 85 27 10 85 27 air
setblock 9 86 27 lastcitadel:inn_embers
setblock 9 87 27 lastcitadel:inn_carving
setblock 9 88 27 minecraft:lantern
setblock 7 82 27 lastcitadel:inn_carving
setblock 7 83 28 lastcitadel:inn_carving
setblock 7 84 29 lastcitadel:inn_carving
setblock 7 85 30 lastcitadel:inn_carving
place template lastcitadel:props/wall_lantern 10 84 26 counterclockwise_90
place template lastcitadel:props/wall_lantern 10 88 29 counterclockwise_90
setblock 9 80 25 lastcitadel:inn_star
setblock 8 80 25 lastcitadel:inn_kiln
setblock 10 80 25 lastcitadel:inn_kiln
setblock 9 86 32 lastcitadel:inn_star
setblock 8 86 32 lastcitadel:inn_kiln
setblock 10 86 32 lastcitadel:inn_kiln
# Pair the landing with the little garret where the innkeeper keeps the ledgers.
setblock 10 88 25 minecraft:potted_poppy
fill 10 89 24 10 89 26 minecraft:dark_oak_trapdoor[half=top]
setblock 10 90 24 minecraft:bookshelf
setblock 10 90 25 lastcitadel:inn_cupboard
setblock 10 90 26 minecraft:bookshelf
# On the inside of the guardroom there is space to put down the evening watch's supper.
setblock 9 87 13 lastcitadel:inn_wainscot keep
setblock 9 87 14 lastcitadel:inn_wainscot keep
setblock 9 88 13 minecraft:potted_fern keep
place template lastcitadel:props/candle_dish 9 88 14 clockwise_90
# Guide the eye back down to the taproom. A warmer splash behind the taps, with a second faucet.
setblock -10 82 25 minecraft:potted_azalea_bush
setblock -10 82 30 minecraft:tripwire_hook[facing=east]
setblock -10 82 32 minecraft:tripwire_hook[facing=east]
setblock -11 82 26 lastcitadel:inn_embers
setblock -11 82 31 lastcitadel:inn_embers
place template lastcitadel:props/on_table/ale_tankards -6 82 32 180
setblock -8 80 33 lastcitadel:inn_kiln
setblock -9 80 33 lastcitadel:inn_kiln
setblock -10 80 33 lastcitadel:inn_kiln
setblock -11 80 33 lastcitadel:inn_star
setblock -13 80 33 lastcitadel:inn_kiln
setblock -14 80 33 lastcitadel:inn_kiln
# The last cups on the kitchen's long table, drying herbs and a lit pan rack.
setblock -12 82 25 minecraft:potted_fern
place template lastcitadel:props/on_table/ale_tankards -14 82 27 clockwise_90
setblock -15 84 30 minecraft:chain
setblock -15 84 32 minecraft:chain
setblock -16 83 28 minecraft:spruce_trapdoor[half=top]
setblock -16 83 27 minecraft:spruce_trapdoor[half=top]
setblock -16 84 28 minecraft:potted_red_mushroom
setblock -16 84 27 minecraft:potted_fern
setblock -16 84 29 lastcitadel:inn_embers
setblock -16 82 34 minecraft:potted_brown_mushroom
place template lastcitadel:props/wall_lantern -16 83 33 clockwise_90
setblock -15 85 30 minecraft:chain
setblock -15 85 32 minecraft:chain
