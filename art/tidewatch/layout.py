"""Make a second, vanilla-compatible construction copy. Never write into the original workshop."""
import argparse
import io
from pathlib import Path
import zlib

import nbtlib as n

from save import NAME, WORLD, pack, state

# A deliberately different local palette for unmodded editing. All originals stay in the main save.
STONE = {'ashlar':'stone_brick', 'slate':'deepslate_tile', 'patina':'dark_prismarine'}
MATERIALS = {
    'inn_flagstone':'polished_andesite', 'inn_tidemark':'mossy_stone_bricks', 'inn_clinker':'bricks',
    'inn_limewash':'smooth_sandstone', 'inn_brace':'stripped_dark_oak_wood', 'inn_wainscot':'spruce_planks',
    'inn_boards':'spruce_planks', 'inn_strap':'stripped_spruce_wood', 'inn_carving':'chiseled_tuff',
    'inn_cask':'dark_oak_wood', 'inn_cupboard':'bookshelf', 'inn_lens':'glowstone',
    'inn_leaded':'light_blue_stained_glass', 'inn_kiln':'dark_prismarine', 'inn_vine':'moss_block',
    'inn_embers':'shroomlight', 'inn_star':'waxed_chiseled_copper', 'inn_hearthrug':'red_wool',
    'inn_selvedge':'red_glazed_terracotta', 'tide_arc':'chiseled_stone_bricks', 'tide_salt':'smooth_sandstone',
    'tide_road':'stone_bricks', 'tide_walk':'polished_deepslate', 'tide_guilloche':'chiseled_tuff_bricks',
    'tide_seam':'waxed_weathered_cut_copper', 'tide_lamp':'sea_lantern',
    'arch_finial':'chiseled_deepslate', 'arch_key':'gilded_blackstone', 'arch_spire':'polished_blackstone_wall',
    'arch_spring_left':'polished_blackstone_bricks', 'arch_spring_right':'polished_blackstone_bricks',
    'lancet_hood':'polished_deepslate', 'lancet_tip':'gilded_blackstone', 'pier_base':'chiseled_deepslate',
    'pier_cap':'chiseled_deepslate','pier_shaft':'polished_blackstone_wall', 'spire_base':'polished_blackstone',
    'spire_cap':'polished_blackstone','spire_shaft':'deepslate_tile_wall','gate_chain':'chain',
    'gate_grate':'iron_bars','gate_lintel':'polished_blackstone_bricks','gate_teeth':'iron_bars',
    'gate_winch':'waxed_cut_copper','round_table':'dark_oak_planks', 'bar_stool':'spruce_slab',
    'bar_corner':'dark_oak_planks','bar_counter':'dark_oak_planks','supper_setting':'light_gray_carpet',
    'ale_tankards':'flower_pot','wine_service':'flower_pot','candle_dish':'lantern','inn_oaths':'brown_carpet',
    'arms_dawn':'red_wool','arms_dusk':'blue_wool','banner_dawn':'red_wool','banner_dusk':'blue_wool',
    'tavern_sign':'spruce_fence', 'armory_sign':'dark_oak_fence', 'tide_quintain':'hay_block',
    'tide_buckler':'target', 'tide_dress':'cyan_wool', 'tide_orrery':'sea_lantern',
    'tide_warrior':'polished_basalt','tide_ranger':'green_terracotta','tide_priest':'quartz_pillar',
    'tide_mage':'purple_terracotta','sword_rack':'dark_oak_fence','polearm_rack':'spruce_fence'
}
CLOTH = ['red','cyan','purple','orange','blue','magenta']


def vanilla(v, props=None):
    out = n.Compound(Name=n.String('minecraft:'+v))
    if props:
        out['Properties'] = n.Compound({k:n.String(val) for k,val in props.items()})
    return out


def substitute(block):
    namespace, key = block['Name'].split(':')
    if namespace=='minecraft':
        return block
    if namespace!='lastcitadel':
        raise ValueError(block['Name'])
    p = block.get('Properties',{})
    if key in MATERIALS:
        return vanilla(MATERIALS[key])
    for stone,prefix in STONE.items():
        name = 'inn_'+stone
        if key==name:
            return vanilla(prefix+('s' if stone!='patina' else ''))
        if key.startswith(name+'_'):
            return vanilla(prefix+key[len(name):],p)
    if key in ('inn_honey','inn_russet'):
        return vanilla('azalea_leaves' if key=='inn_honey' else 'flowering_azalea_leaves',p)
    if key in ('vesper_door','vigil_door','inn_beam','inn_fret'):
        return vanilla(dict(vesper_door='spruce_door',vigil_door='dark_oak_door',
                            inn_beam='spruce_log',inn_fret='iron_bars')[key],p)
    if key.startswith('inn_homeward_'):
        return vanilla('blue_glazed_terracotta')
    if key.startswith('inn_compass_'):
        return vanilla('orange_glazed_terracotta',p)
    if key.startswith('tide_dial_'):
        return vanilla('cyan_glazed_terracotta' if key!='tide_dial_31' else 'yellow_glazed_terracotta',p)
    if key.startswith('tide_cloth_'):
        return vanilla(CLOTH[int(key[-1])]+'_wool')
    if key.startswith(('tide_call_', 'tide_way_')):
        return vanilla('bamboo_trapdoor',dict(facing=p['facing'],open='true'))
    if key in ('tide_kingdom','tide_eclipse'):
        i = int(p['tile'])
        edge = i%7 in (0,6) or i//7 in (0,6)
        return vanilla(('gilded_blackstone' if edge else 'sea_lantern') if key=='tide_kingdom'
                       else ('waxed_cut_copper' if edge else 'glowstone'))
    if key.startswith(('nocturne_','rose_')):
        return vanilla('orange_stained_glass' if key.startswith('rose_') else 'cyan_stained_glass')
    if key in ('sun_cresset','moon_cresset','wall_lantern'):
        return vanilla('soul_wall_torch' if key=='moon_cresset' else 'wall_torch',dict(facing=p['facing']))
    if key=='trestle_table':
        return vanilla('dark_oak_slab',dict(type='top'))
    if key=='gothic_chair':
        return vanilla('air') if p['half']=='upper' else vanilla('spruce_stairs',dict(facing=p['facing']))
    if key in ('cross_chandelier','crown_chandelier'):
        if p.get('half')=='upper':
            return vanilla('chain')
        return vanilla('lantern',dict(hanging='true'))
    raise ValueError(f'No construction substitute for {key}')


def palette(section):
    old = section['palette']
    converted = list(map(substitute,old))
    if old == converted:
        return
    by_id, unique, index = {}, n.List[n.Compound](), []
    for value in converted:
        ident = state(value)
        if ident not in by_id:
            by_id[ident]=len(unique)
            unique.append(value)
        index.append(by_id[ident])
    section['palette'] = unique
    # In modern Anvil storage each group of values fits in a single 64-bit long.
    if len(unique)==1:
        section.pop('data',None)
        return
    a,b = (max(4,(len(p)-1).bit_length()) for p in (old,unique))
    before = section['data']
    after = [0]*((4095//(64//b))+1)
    for i in range(4096):
        w,s = divmod(i,64//a)
        value = (int(before[w])>>(a*s))&((1<<a)-1)
        w,s = divmod(i,64//b)
        after[w] |= index[value]<<(b*s)
    section['data'] = n.LongArray([x if x<1<<63 else x-(1<<64) for x in after])


def region(data):
    out = bytearray(8192)
    for index in range(0,4096,4):
        offset = int.from_bytes(data[index:index+3],'big')*4096
        if not offset:
            continue
        size = int.from_bytes(data[offset:offset+4],'big')
        if data[offset+4]!=2:
            raise ValueError('Expected zlib')
        chunk = n.File.parse(io.BytesIO(zlib.decompress(data[offset+5:offset+4+size])))
        for sec in chunk['sections']:
            if 'block_states' in sec:
                palette(sec['block_states'])
            for k in ('BlockLight','SkyLight'):
                sec.pop(k,None)
        chunk.pop('isLightOn',None)
        chunk.pop('Heightmaps',None)
        for k in ('block_ticks','fluid_ticks'):
            chunk[k]=n.List[n.Compound]([v for v in chunk[k] if not v['i'].startswith('lastcitadel:')])
        buf = io.BytesIO()
        chunk.write(buf)
        if b'lastcitadel:' in buf.getvalue():
            raise ValueError('Custom namespace remaining')
        compressed = b'\x02'+zlib.compress(buf.getvalue())
        payload = len(compressed).to_bytes(4,'big')+compressed
        sectors = (len(payload)+4095)//4096
        out[index:index+3] = (len(out)//4096).to_bytes(3,'big')
        out[index+3] = sectors
        out.extend(payload.ljust(sectors*4096,b'\0'))
    return out


def layout(parent):
    target = parent/(NAME+'-Layout')
    if target.exists():
        raise ValueError(f'Choose a new export directory, {target} already exists.')
    level = n.load(WORLD/'level.dat')
    data = level['Data']
    data['DataPacks']['Enabled']=n.List[n.String](['vanilla'])
    data['LevelName']=n.String(target.name)
    for key in ('forgeLifecycle','neoDayTimeFraction','neoDayTimePerTick','confirmedExperimentalSettings'):
        data.pop(key,None)
    regions = {p.name: region(p.read_bytes()) for p in (WORLD/'region').glob('*.mca')}
    (target/'region').mkdir(parents=True)
    for name,payload in regions.items():
        (target/'region'/name).write_bytes(payload)
    (target/'level.dat').write_bytes(pack(level))
    print(f'{len(regions)} regions in {target}')


if __name__ == '__main__':
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument('parent',type=Path)
    layout(args.parse_args().parent)
