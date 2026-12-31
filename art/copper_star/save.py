"""Copy a flushed 1.21.1 build save and the structure block export. Never edit the input world."""
import argparse
import gzip
import io
import json
from pathlib import Path
import zlib

import nbtlib as nbt

ROOT = Path(__file__).resolve().parent
MANIFEST = json.loads((ROOT / 'manifest.json').read_text(encoding='utf-8'))
WORKSHOP = MANIFEST['workshop']
ROOM = MANIFEST['template']
WORLD = ROOT / 'world' / WORKSHOP['level']
TEMPLATE = ROOT.parents[1] / 'src/main/resources/data/lastcitadel/structure/citadel/copper_star.nbt'
SCHEMATIC = ROOT / 'copper_star.schem'
SECTOR = 4096


def xyz(point):
    return tuple(point[axis] for axis in 'xyz')


MIN = xyz(WORKSHOP['origin'])
SIZE = xyz(ROOM['size'])
ENTRY = xyz(next(m['at'] for m in ROOM['markers'] if m['type'] == 'SPAWN'))


def save_gzip(data, path):
    raw = io.BytesIO()
    data.write(raw)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(gzip.compress(raw.getvalue(), mtime=0))


def region_crop(folder, dest):
    """Keep the original Anvil sector data for the island plus one chunk of lighting margin."""
    groups = {}
    for z in range(-1, 5):
        for x in range(-3, 3):
            name = f'r.{x // 32}.{z // 32}.mca'
            groups.setdefault(name, []).append((x, z))
    regions = {}
    for name, coords in groups.items():
        out = bytearray(2 * SECTOR)
        original = (folder / name).read_bytes()
        for x, z in coords:
            index = 4 * (x % 32 + 32 * (z % 32))
            address = int.from_bytes(original[index:index+3], 'big') * SECTOR
            count = original[index+3]
            if not address or not count:
                raise ValueError(f'Load and save the complete island first. Missing chunk {x}, {z}')
            record = original[address:address+count*SECTOR]
            length = int.from_bytes(record[:4], 'big')
            if length < 2 or length + 4 > len(record) or record[4] != 2:
                raise ValueError(f'Unexpected Anvil sector in {name}')
            chunk = nbt.File.parse(io.BytesIO(zlib.decompress(record[5:4+length])))
            assert (chunk['xPos'], chunk['zPos']) == (x, z) and chunk['Status'] == 'minecraft:full'
            for entity in chunk['block_entities']:
                if entity.get('Items') or 'LootTable' in entity:
                    raise ValueError(f'Non-empty container in {name}')
            out[index:index+3] = (len(out) // SECTOR).to_bytes(3, 'big')
            out[index+3] = count
            out.extend(record[:length+4])
            out.extend(bytes(count * SECTOR - length - 4))
        regions[name] = out
    dest.mkdir(parents=True, exist_ok=True)
    for name, data in regions.items():
        (dest / name).write_bytes(data)


def structure_copy(path):
    model = nbt.load(path)
    if tuple(model['size']) != SIZE or model['entities'] or model['DataVersion'] != WORKSHOP['dataVersion']:
        raise ValueError('Expected the B-R01 47×38×48 selection, no entities, Java 1.21.1')
    palette = model['palette']
    ignored = {'minecraft:air', 'minecraft:cave_air', 'minecraft:water', 'minecraft:structure_void'}
    kept = {i: p for i, p in enumerate(palette) if p['Name'] not in ignored}
    remap = {i: nbt.Int(j) for j, i in enumerate(kept)}
    blocks = nbt.List[nbt.Compound]()
    for b in model['blocks']:
        if b['state'] not in kept:
            continue
        if b.get('nbt', {}).get('Items') or 'LootTable' in b.get('nbt', {}):
            raise ValueError(f'Unexpected loot at {b["pos"]}')
        b['state'] = remap[b['state']]
        blocks.append(b)
    model['palette'] = nbt.List[nbt.Compound](kept.values())
    model['blocks'] = blocks
    return model


def schematic(model):
    """Sponge v3 clipboard. Preserve states and block entity data. Anchor the paste at the guest's feet."""
    w, h, length = SIZE
    states = nbt.Compound({'minecraft:air': nbt.Int(0)})
    for i, block in enumerate(model['palette'], 1):
        key = str(block['Name'])
        props = sorted(block.get('Properties', {}).items())
        if props:
            key += '[' + ','.join(f'{k}={v}' for k, v in props) + ']'
        states[key] = nbt.Int(i)
    cells = [0] * (w * length * h)
    entities = nbt.List[nbt.Compound]()
    for b in model['blocks']:
        x, y, z = map(int, b['pos'])
        cells[x + w * (z + length * y)] = int(b['state']) + 1
        if 'nbt' in b:
            data = nbt.Compound(b['nbt'])
            entities.append(nbt.Compound(Pos=nbt.IntArray([x, y, z]), Id=data.pop('id'), Data=data))
    for marker in ROOM['doors'] + ROOM['markers']:
        x, y, z = xyz(marker['at'])
        if not (0 <= x < w and 0 < y < h - 1 and 0 <= z < length):
            raise ValueError(f'Outside structure: {marker}')
        index = x + w * (z + length * y)
        if not cells[index - w * length] or cells[index] or cells[index + w * length]:
            raise ValueError(f'Check floor and clearance: {marker}')
    # Unsigned palette indices use seven payload bits per byte, low group first.
    stream = []
    for value in cells:
        while value >= 128:
            stream.append((value & 127) - 128)  # NBT's byte array is signed
            value >>= 7
        stream.append(value)
    blocks = nbt.Compound(Palette=states, Data=nbt.ByteArray(stream), BlockEntities=entities)
    metadata = nbt.Compound(Name=nbt.String(WORKSHOP['level']),
                            RequiredMods=nbt.List[nbt.String](['lastcitadel']))
    return nbt.File({'Schematic': nbt.Compound(
        Version=nbt.Int(3), DataVersion=model['DataVersion'], Metadata=metadata,
        Width=nbt.Short(w), Height=nbt.Short(h), Length=nbt.Short(length),
        Offset=nbt.IntArray([-i for i in ENTRY]), Blocks=blocks)})


def copy(world, source):
    if world.resolve() == WORLD.resolve():
        raise ValueError('Edit a copy of the saved map and export from that copy.')
    level = nbt.load(world / 'level.dat')
    data = level['Data']
    if data['DataVersion'] != WORKSHOP['dataVersion'] or data['LevelName'] != WORKSHOP['level']:
        raise ValueError('Use the named B-R01 workshop world only')
    model = structure_copy(source)
    clipboard = schematic(model)
    # Retain Creative mode and a first-person view on the landing. No local profile or inventory.
    player = data['Player']
    for key in ('UUID', 'RootVehicle', 'ShoulderEntityLeft', 'ShoulderEntityRight', 'LastDeathLocation'):
        player.pop(key, None)
    for key in ('Inventory', 'EnderItems'):
        player[key] = nbt.List[nbt.Compound]()
    x, y, z = (base + offset for base, offset in zip(MIN, ENTRY))
    player['Pos'] = nbt.List[nbt.Double]([x + .5, y, z + .5])
    player['Motion'] = nbt.List[nbt.Double]([0, 0, 0])
    player['Rotation'] = nbt.List[nbt.Float]([0, -13])
    player['OnGround'] = nbt.Byte(1)
    player['abilities']['flying'] = nbt.Byte(0)
    data['SpawnX'], data['SpawnY'], data['SpawnZ'] = map(nbt.Int, (x, y, z))
    data['SpawnAngle'] = nbt.Float(0)
    region_crop(world / 'region', WORLD / 'region')
    save_gzip(level, WORLD / 'level.dat')
    save_gzip(model, TEMPLATE)
    save_gzip(clipboard, SCHEMATIC)
    print(f'{len(model["blocks"])} occupied cells, {len(model["palette"])} states. World, NBT and schematic saved.')


if __name__ == '__main__':
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('world', type=Path)
    args.add_argument('structure', type=Path)
    config = args.parse_args()
    copy(config.world, config.structure)
