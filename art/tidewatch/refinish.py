"""One-off Creative finish schedule for the owner's ea0f51d save.

Read the signed-off geometry, select surfaces by material within each authored
area and write plain commands. Never imported by the game. No changes to air,
signs, carved props, marker positions or shapes of slabs, stairs and lanterns.
"""
from argparse import ArgumentParser
from collections import Counter
import hashlib
from pathlib import Path
import re
from desk import command
from save import n, SIZE, ORIGIN

BEFORE = '67632ab380c66ac813b33ec905bcb0bbf0e9ece752fbe49fc7ef417712bc1b38'
# Interior finishes continue up their respective staircases; each break is at
# a landing or gate. The western smithy and the armoury share a roof at X=-44.
def area(x, y, z):
    if -23 <= x <= 23 and z >= 1:
        return 'inn'
    if x >= 24 and z >= -17:
        return 'pier'
    if -54 <= x <= -44 and -60 <= z <= -44:
        return 'smithy'
    if -56 <= x <= -25 and -97 <= z <= -42:
        return 'guard'
    if -56 <= x <= -25 and -42 < z <= -17:
        return 'yard'
    if 25 <= x <= 56 and -99 <= z <= -64:
        return 'archive'
    if 24 <= x <= 55 and -64 < z <= -18:
        return 'market'
    if -23 <= x <= 23 and -113 <= z <= -63:
        return 'hall'
    if -24 <= x <= 24 and -63 < z <= 0:
        return 'plaza'
    return 'walls'


# Keep the tessellated wings of the façades quieter than their main entrances.
# TIDE is a small allow-list, not a bulk substitution for shared inn resources.
TIDE = {
    # Old brass cross, plaited rail, star, green tile, lamp, leaded and amber glazing
    'plaza':   ('line',       'dentil',    'wind',        'ash',        'square_light', None,         None),
    'hall':    ('moon_joint', 'moon_rib',  'moon_seal',   'moon_joint', 'moon_light',   'moon_blue',  'moon_pane'),
    'guard':   ('steel_tile', 'steel_sill','steel_crest', 'steel_tile', 'steel_light',  'steel_smoke','steel_pane'),
    'yard':    ('ash',        'steel_sill','steel_crest', 'steel_tile', 'steel_light',  'steel_smoke','steel_pane'),
    'smithy':  ('steel_tile', 'steel_band','steel_tile',  'steel_tile', None,           None,         None),
    'archive': ('iris_stone', 'iris_leaf', 'iris_cut',    'iris_stone', 'iris_light',   'iris_violet','iris_pane'),
    'market':  ('ash',        'oak_panel', 'loom_tile',   'loom_tile',  'loom_light',   'loom_bay',   'loom_rose'),
    'pier':    ('sea_rope',   'sea_rope',  'wind',        'iron_oak',   'square_light', None,         'sea_pane'),
    'walls':   ('ash',        'dentil',    'wind',        'ash',        'square_light', None,         None),
}
OLD = ('tide_seam','tide_guilloche','inn_star','inn_kiln','tide_lamp','inn_leaded','inn_lens')
FINISH = {zone:dict(zip(OLD,values,strict=True)) for zone,values in TIDE.items()}


def first_pass(pos, old):
    x,y,z = pos
    zone = area(*pos)
    if zone == 'inn':
        return
    if old.startswith('minecraft:lantern[') and zone in ('pier','archive','hall'):
        return old.replace('minecraft:lantern', 'lastcitadel:tide_sea_lantern')
    key = old.removeprefix('lastcitadel:')
    material = FINISH[zone].get(key)
    if key == 'inn_strap':
        material = 'iron_oak'
    if key == 'inn_carving':
        material = 'oak_panel'
    if zone in ('guard','archive','market') and key == 'inn_cupboard':
        material = 'drawers'

    if zone == 'hall':
        if key == 'inn_embers':
            material = 'moon_light'
        if key == 'inn_hearthrug':
            material = 'moon_velvet'
        if key == 'inn_selvedge':
            material = 'moon_hem'
        if key == 'tide_seam' and y == 87:
            material = 'line' if abs(x) == 3 else 'ash'
        if key == 'tide_guilloche' and y == 87:
            material = 'moon_joint'
        if key == 'inn_patina' and (-112 <= z <= -75 and abs(x) <= 10 and 88 <= y <= 105):
            material = 'moon_joint'
        # Interrupt the old continuous friezes with dressed stone between window bays.
        if key == 'tide_guilloche' and y > 87 and y not in (89,98,105):
            material = 'ash'
        if key == 'inn_star' and y>87 and abs(x)>6 and y not in (94,99,105):
            material = 'moon_joint'
        if key == 'minecraft:red_wool' and y>=132:
            material = 'moon_velvet'

    if zone in ('guard','yard'):
        if key in ('inn_hearthrug','tide_cloth_0','minecraft:red_wool'):
            material = 'garnet'
        if key in ('inn_selvedge','tide_cloth_3'):
            material = 'garnet_hem'
        if key == 'inn_embers':
            material = 'steel_light'
        if key == 'inn_wainscot' or key == 'inn_brace' and -43 <= x <= -36 and z == -56:
            material = 'oak_panel'
        if key in ('tide_seam','inn_strap') and y>86:
            material = 'steel_band'
        if key == 'tide_guilloche' and y not in (84,88,93,96):
            material = 'steel_tile'
        if key == 'tide_seam' and y == 82 and x>=-33:
            material = 'line'
        if key == 'inn_patina' and 87 <= y <= 95 and -53 <= x <= -29 and -94 <= z <= -73:
            material = 'steel_tile'
        if key=='inn_star' and y>89:
            material = 'steel_band'
    if zone == 'smithy' and key == 'tide_lamp':
        material = 'loom_light'

    if zone == 'archive':
        if key.startswith('tide_dial_'):
            part, facing = re.fullmatch(r'tide_dial_(\d+)\[facing=(\w+)\]',key).groups()
            return f'lastcitadel:tide_chart[facing={facing},piece={int(part)-1}]'
        if key=='tide_guilloche' and y not in (85,94,101,113):
            material = 'iris_stone'
        if key=='inn_patina' and 87<=y<=103 and -96<=z<=-72 and 30<=x<=54:
            material = 'iris_stone'
        if key=='inn_hearthrug':
            material = 'cloth_5'
        # Keep the display furniture pale and matte beneath the vitrines.
        if key=='inn_carving' and 35<=x<=49 and -94<=z<=-74:
            material = 'iris_stone'
        if key=='inn_star' and y>101:
            material = 'ash'
        if key=='tide_seam' and y==86 and (z>=-75 or x<=32 or x>=52):
            material = 'ash'
        if key=='inn_kiln' and y==86:
            material = 'iris_cut'

    if zone == 'market':
        # The lower and upper panes share a stem; adjacent windows alternate rose and plum.
        if key in ('inn_lens','inn_leaded'):
            if x in (34,50):
                bay = (z+55)//4
            else:
                bay = (x-34)//4
            material = 'loom_bay' if key=='inn_leaded' else ('loom_rose','loom_plum')[bay%2]
        if key=='inn_hearthrug':
            material = 'cloth_0'
        if key=='inn_kiln' and (y>82 or abs(x-34)+abs(z+45)>9):
            material = 'oak_panel' if y>82 else 'ash'
        if key=='tide_seam' and y==82 and z in (-31,-37,-57,-63):
            material = 'line'
        if key=='inn_wainscot':
            material = 'oak_panel'

    if zone == 'pier':
        if key=='inn_boards' and y>=79:
            material = 'sea_board'
        if key=='inn_carving' and y>=79:
            material = 'iron_oak'
        if key in ('tide_cloth_3','inn_hearthrug') or (key=='minecraft:red_wool' and 41<=x<=43):
            material = 'sea_canvas'
        if key=='tide_cloth_0':
            material = 'cloth_1'
        if key=='tide_seam' and y<81:
            material = 'iron_oak'
    if zone == 'walls':
        if key=='tide_seam' and y>86:
            material = 'line'
        if key=='inn_lens' and x>=52 and z<=-50:
            material = 'sea_pane'
        if key=='inn_lens' and x<=-55:
            material = 'steel_pane'
        if key in ('tide_cloth_0','tide_cloth_3') and x<0:
            material = 'garnet'
    if material:
        return 'lastcitadel:tide_'+material


def refine(pos, old):
    """Local touches after inspecting the first Creative save in daylight and at night."""
    x,y,z = pos
    zone = area(*pos)
    if zone == 'guard':
        if y == 83 and z == -56:
            if old == 'lastcitadel:tide_oak_panel' and -41 <= x <= -38:
                return 'lastcitadel:tide_guard_desk'
            if old == 'lastcitadel:tide_oak_panel' and x in (-42,-37):
                return 'lastcitadel:tide_steel_sill'
        if z == -59 and 84 <= y <= 87 and x in (-43,-40,-36) and old == 'lastcitadel:tide_oak_panel':
            return 'lastcitadel:tide_garnet_hem' if x == -40 else 'lastcitadel:tide_garnet'
    # Slate trim inside both halls and under the garrison banners. Retain the
    # teal roofline and every half, corner, direction and waterlogged state.
    if old.startswith(('lastcitadel:inn_patina_slab[','lastcitadel:inn_patina_stairs[')):
        if (zone == 'archive' and 87 <= y <= 101 and -96 <= z <= -72 and 30 <= x <= 54 or
                zone == 'hall' and -112 <= z <= -75 and abs(x) <= 10 and 88 <= y <= 105 or
                zone == 'guard' and -94 <= z <= -71 and -53 <= x <= -29 and 87 <= y <= 95):
            return old.replace('inn_patina_', 'inn_slate_')
    return old


def finish(pos, old):
    return refine(pos, first_pass(pos, old) or old)


def blocks(source):
    data = n.load(source)['Schematic']
    if (data['Width'],data['Height'],data['Length']) != SIZE or data['DataVersion'] != 3955:
        raise ValueError('Expected the Java 1.21.1 island selection')
    palette = {int(i):str(v) for v,i in data['Blocks']['Palette'].items()}
    w,h,length = SIZE
    index = value = shift = 0
    for byte in data['Blocks']['Data'].tobytes():
        value |= (byte & 127) << shift
        if byte & 128:
            shift += 7
            continue
        if palette[value]!='minecraft:air':
            yield (index%w+ORIGIN[0], index//(w*length)+ORIGIN[1], index//w%length+ORIGIN[2]),palette[value]
        index += 1
        value = shift = 0
    if index != w*h*length or shift:
        raise ValueError('Unexpected length of Sponge block stream')


def prepare(source, target=None, compare=None, resume=None):
    if hashlib.sha256(source.read_bytes()).hexdigest() != BEFORE:
        raise ValueError('Supply the unmodified B-R01 schematic from ea0f51d as the source')
    counts = Counter()
    commands = []
    current_copy = compare or resume
    actual = dict(blocks(current_copy)) if current_copy else None
    errors = []
    for pos, original in blocks(source):
        initial = first_pass(pos, original) or original
        previous = initial if resume else original
        replacement = refine(pos, initial)
        if replacement != previous:
            counts[area(*pos)] += 1
            # Reuse the workshop boundary and the Copper Star guard even for a single brush stroke.
            commands.append(command(replacement,pos,pos,''))
        if actual is not None:
            current = actual.pop(pos,None)
            expected = initial if resume else replacement
            if expected != current:
                errors.append((pos,expected,current))
    if actual or errors:
        raise ValueError(f'Unexpected blocks: {len(actual)} new, {len(errors)} mismatches {errors[:4]}')
    if target:
        with target.open('x',encoding='utf-8',newline='\n') as f:
            f.write('# B-R01. Finishes on the ea0f51d layout. No construction.\n')
            f.writelines(cmd+'\n' for cmd in commands)
    print(len(commands),'replacements',dict(sorted(counts.items())))
    if compare:
        print('Every occupied cell matched the schedule, including unchanged props and navigation.')


if __name__ == '__main__':
    args = ArgumentParser(description=__doc__)
    args.add_argument('source',type=Path)
    args.add_argument('--paper',type=Path)
    mode = args.add_mutually_exclusive_group()
    mode.add_argument('--compare',type=Path,help='Verify all cells in the final Creative export')
    mode.add_argument('--resume',type=Path,help='Verify the first Creative pass and write only the finishing strokes')
    opt = args.parse_args()
    prepare(opt.source,opt.paper,opt.compare,opt.resume)
