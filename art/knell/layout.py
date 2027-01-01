"""Create an independent vanilla editing copy by remapping the saved chunks in memory."""
import json
import zlib

import nbtlib as n

from pickup import ENTRY, REGIONS, append, origin, packed, raw
from streets import DIR, WORLD, indices, read_save, schematic, state
from studio import NAME

LAYOUT = NAME+'-Layout'
MATERIALS = json.loads((DIR/'layout.json').read_text(encoding='utf-8'))
MATERIALS.update({
    'inn_cask': 'dark_oak_wood', 'inn_cupboard': 'bookshelf', 'inn_oaths': 'brown_carpet',
    'tide_sea_rope': 'dark_prismarine', 'tide_drawers': 'spruce_planks',
    'round_table': 'dark_oak_planks', 'bar_stool': 'spruce_slab', 'supper_setting': 'light_gray_carpet',
    'ale_tankards': 'flower_pot', 'wine_service': 'flower_pot', 'candle_dish': 'lantern',
    'wall_lantern': 'shroomlight'
})
# Preserve the position and rough silhouette of each assembly. No server-side registration needed.
RUINS = {
    'plinth': 'chiseled_stone_bricks', 'oath': 'chiseled_tuff', 'mourner': 'polished_deepslate',
    'helm': 'polished_blackstone_slab', 'epitaph': 'chiseled_tuff_bricks', 'cross': 'tuff_brick_wall',
    'slab': 'tuff_brick_slab', 'foot': 'chiseled_tuff_bricks', 'flute': 'polished_tuff_wall',
    'break': 'tuff_slab', 'drum': 'polished_tuff', 'cap': 'chiseled_tuff', 'shard': 'tuff_slab',
    'key': 'chiseled_stone_bricks', 'crown': 'gilded_blackstone', 'chalice': 'shroomlight',
    'lectern': 'spruce_planks', 'votive': 'lantern', 'root': 'chiseled_deepslate',
    'rune': 'crying_obsidian', 'eye': 'sea_lantern', 'point': 'polished_blackstone_wall',
    'split': 'polished_blackstone_slab', 'gibbet': 'iron_bars', 'cage': 'iron_bars',
    'chain': 'chain', 'fetters': 'chain', 'manacles': 'chain', 'blades': 'dark_oak_fence',
    'pikes': 'iron_bars', 'stakes': 'spruce_fence', 'mantlet': 'dark_oak_planks',
    'chips': 'gray_carpet', 'scrap': 'light_gray_carpet', 'tumbril': 'dark_oak_slab',
    'shafts': 'spruce_fence', 'banner_crown': 'red_wool', 'banner_stag': 'cyan_wool',
    'arms_crown': 'waxed_cut_copper', 'arms_stag': 'waxed_oxidized_cut_copper'
}
for side in ('left', 'right'):
    RUINS.update({'wing_'+side: 'polished_tuff_wall', 'span_'+side: 'tuff_bricks', 'spur_'+side: 'tuff_slab'})
for side in ('near', 'far'):
    RUINS.update({'axle_'+side: 'dark_oak_log', 'bed_'+side: 'spruce_planks', 'yoke_'+side: 'spruce_fence'})
MATERIALS.update({'ash_'+k: v for k, v in RUINS.items()})


def substitute(block, materials=MATERIALS):
    namespace, key = block['Name'].split(':')
    if namespace == 'minecraft':
        return block
    if namespace != 'lastcitadel':
        raise ValueError(block['Name'])
    props = {}
    if key == 'gothic_chair':
        before = block['Properties']
        name = 'air' if before['half'] == 'upper' else 'spruce_stairs'
        if name != 'air':
            props['facing'] = before['facing']
    elif key == 'trestle_table':
        name, props = 'dark_oak_slab', {'type': 'top'}
    elif key == 'cross_chandelier':
        name, props = 'lantern', {'hanging': 'true'}
    else:
        name = materials[key]
        if key == 'knell_ruin_rafter':
            props['facing'] = block['Properties']['facing']
    result = n.Compound(Name=n.String('minecraft:'+name))
    if props:
        result['Properties'] = n.Compound({k: n.String(v) for k, v in props.items()})
    return result


def remap(section, materials=MATERIALS):
    source = section['palette']
    if all(b['Name'].startswith('minecraft:') for b in source):
        return
    unique, by_state, mapping = n.List[n.Compound](), {}, []
    for old in source:
        new = substitute(old, materials)
        key = state(new)
        if key not in by_state:
            by_state[key] = len(unique)
            unique.append(new)
        mapping.append(by_state[key])
    if len(unique) == 1:
        section.pop('data', None)
    else:
        bits = max(4, (len(unique)-1).bit_length())
        step = 64//bits
        words = [0]*(4095//step+1)
        for i, index in enumerate(indices(section)):
            word, slot = divmod(i, step)
            words[word] |= mapping[index] << (bits*slot)
        section['data'] = n.LongArray([x if x < 1<<63 else x-(1<<64) for x in words])
    section['palette'] = unique


def convert(chunk, materials=MATERIALS):
    for sec in chunk['sections']:
        if 'block_states' in sec:
            remap(sec['block_states'], materials)
        if 'biomes' in sec:
            sec['biomes'] = n.Compound(palette=n.List[n.String](['minecraft:plains']))
        for key in ('BlockLight', 'SkyLight'):
            sec.pop(key, None)
    # Vanilla will recompute these after the palette change.
    chunk.pop('isLightOn', None)
    chunk.pop('Heightmaps', None)
    for key in ('block_ticks', 'fluid_ticks'):
        chunk[key] = n.List[n.Compound]([v for v in chunk[key] if v['i'].startswith('minecraft:')])
    data = raw(chunk)
    if b'lastcitadel:' in data:
        raise ValueError('Unknown mod reference in vanilla chunk')
    return zlib.compress(data)


def export_layout(chunks, low, size, *, world=WORLD, materials=MATERIALS):
    level = n.load(world/'level.dat')
    level.pop('fml', None)
    data = level['Data']
    data['DataPacks']['Enabled'] = n.List[n.String](['vanilla'])
    data['LevelName'] = n.String(LAYOUT)
    settings = data['WorldGenSettings']['dimensions']['minecraft:overworld']['generator']['settings']
    settings['biome'] = n.String('minecraft:plains')
    for key in ('forgeLifecycle', 'neoDayTimeFraction', 'neoDayTimePerTick', 'confirmedExperimentalSettings'):
        data.pop(key, None)
    if b'lastcitadel:' in raw(level):
        raise ValueError('Mod reference in level.dat')
    regions = {name: bytearray(8192) for name in REGIONS}
    for chunk in chunks:
        name, index = origin(int(chunk['xPos']), int(chunk['zPos']))
        append(regions[name], index, convert(chunk, materials))
    cells, entities = read_save(chunks, low, size)
    clip = schematic(LAYOUT, low, size, ENTRY, cells, entities, vanilla=True)
    files = {f'vanilla/{LAYOUT}/{k}': bytes(v) for k, v in regions.items()}
    files[f'vanilla/{LAYOUT}/level.dat'] = packed(level)
    files[f'vanilla/{LAYOUT}/icon.png'] = (world/'icon.png').read_bytes()
    files['vanilla/knell-layout.schem'] = clip
    return files
