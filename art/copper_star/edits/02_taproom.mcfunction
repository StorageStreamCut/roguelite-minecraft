# Ground floor. Frame of the old malthouse, between the kitchen and the stair.
fill -10 80 19 10 80 38 lastcitadel:inn_boards
fill -11 80 18 11 80 18 lastcitadel:inn_beam[axis=x]
fill -11 80 39 11 80 39 lastcitadel:inn_beam[axis=x]
fill -11 80 19 -11 80 38 lastcitadel:inn_beam[axis=z]
fill 11 80 19 11 80 38 lastcitadel:inn_beam[axis=z]
fill -6 80 19 -6 80 38 lastcitadel:inn_beam[axis=z]
fill 6 80 19 6 80 38 lastcitadel:inn_beam[axis=z]
fill -5 80 22 5 80 22 lastcitadel:inn_beam[axis=x]
fill -5 80 35 5 80 35 lastcitadel:inn_beam[axis=x]
fill -1 80 17 1 80 21 lastcitadel:inn_flagstone
setblock 0 80 20 lastcitadel:inn_star
# Outer base course and plaster field. Leave the fireplace, shutters and door reveals till later.
fill -11 81 19 -11 85 38 lastcitadel:inn_limewash
fill 11 81 19 11 85 38 lastcitadel:inn_limewash
fill -11 81 39 11 85 39 lastcitadel:inn_ashlar
fill -11 81 18 11 85 18 lastcitadel:inn_ashlar
fill -11 81 19 -11 81 38 lastcitadel:inn_wainscot
fill 11 81 19 11 81 38 lastcitadel:inn_wainscot
fill -11 85 19 -11 85 38 lastcitadel:inn_beam[axis=z]
fill 11 85 19 11 85 38 lastcitadel:inn_beam[axis=z]
fill -11 86 18 11 86 18 lastcitadel:inn_beam[axis=x]
fill -11 86 39 11 86 39 lastcitadel:inn_beam[axis=x]
fill -11 86 19 -11 86 38 lastcitadel:inn_beam[axis=z]
fill 11 86 19 11 86 38 lastcitadel:inn_beam[axis=z]
# Granite feet and trussed uprights.
setblock -11 81 18 minecraft:polished_deepslate
setblock -11 82 18 lastcitadel:inn_strap
fill -11 83 18 -11 85 18 lastcitadel:inn_beam
clone -11 81 18 -11 85 18 11 81 18
clone -11 81 18 -11 85 18 -11 81 23
clone -11 81 18 -11 85 18 11 81 23
clone -11 81 18 -11 85 18 -11 81 29
clone -11 81 18 -11 85 18 11 81 29
clone -11 81 18 -11 85 18 -11 81 35
clone -11 81 18 -11 85 18 11 81 35
clone -11 81 18 -11 85 18 -11 81 39
clone -11 81 18 -11 85 18 11 81 39
clone -11 81 18 -11 85 18 -6 81 18
clone -11 81 18 -11 85 18 6 81 18
clone -11 81 18 -11 85 18 -6 81 39
clone -11 81 18 -11 85 18 6 81 39
# The hall has an unobstructed three-wide arch. Side doors go to the stairs and the service room.
fill -1 81 18 1 83 18 air
setblock 0 84 18 air
place template lastcitadel:architecture/vesper_arch -2 81 17
fill -2 81 18 -2 85 18 lastcitadel:inn_carving
fill 2 81 18 2 85 18 lastcitadel:inn_carving
fill -1 81 39 1 84 39 lastcitadel:inn_clinker
# Two narrow leaded lights flank the landing.
fill -5 82 18 -4 83 18 lastcitadel:inn_lens
fill 4 82 18 5 83 18 lastcitadel:inn_lens
fill -5 81 18 -4 81 18 lastcitadel:inn_wainscot
fill 4 81 18 5 81 18 lastcitadel:inn_wainscot
fill -6 84 18 -3 84 18 lastcitadel:inn_beam[axis=x]
fill 3 84 18 6 84 18 lastcitadel:inn_beam[axis=x]
fill -3 81 18 -3 83 18 lastcitadel:inn_beam
fill 3 81 18 3 83 18 lastcitadel:inn_beam
# Foundation of the inglenook and raised tile hearth.
fill -4 80 36 4 80 38 lastcitadel:inn_ashlar
fill -3 80 36 3 80 37 lastcitadel:inn_clinker
fill -1 80 35 1 80 35 lastcitadel:inn_flagstone
setblock 0 80 35 lastcitadel:inn_star
# Balcony and short return over the porch.
fill -10 86 19 10 86 22 lastcitadel:inn_boards
fill -10 86 23 -6 86 38 lastcitadel:inn_boards
fill 6 86 23 10 86 38 lastcitadel:inn_boards
fill -6 86 22 -6 86 38 lastcitadel:inn_beam[axis=z]
fill 6 86 22 6 86 38 lastcitadel:inn_beam[axis=z]
fill -6 86 22 6 86 22 lastcitadel:inn_beam[axis=x]
fill -10 85 22 10 85 22 lastcitadel:inn_beam[axis=x]
fill -8 85 19 -8 85 21 lastcitadel:inn_beam[axis=z]
fill 8 85 19 8 85 21 lastcitadel:inn_beam[axis=z]
fill -3 85 19 -3 85 21 lastcitadel:inn_beam[axis=z]
fill 3 85 19 3 85 21 lastcitadel:inn_beam[axis=z]
fill -6 85 23 -6 85 38 lastcitadel:inn_beam[axis=z]
fill 6 85 23 6 85 38 lastcitadel:inn_beam[axis=z]
fill -10 85 29 -6 85 29 lastcitadel:inn_beam[axis=x]
fill -10 85 35 -6 85 35 lastcitadel:inn_beam[axis=x]
fill 6 85 29 10 85 29 lastcitadel:inn_beam[axis=x]
fill 6 85 35 10 85 35 lastcitadel:inn_beam[axis=x]
