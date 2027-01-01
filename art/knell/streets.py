"""Export helpers for the six existing Minecraft 1.21.1 structures and the closed Creative save."""
from collections import deque
from itertools import product
from math import prod
import io
import zlib

import nbtlib as n

from desk import DIR, ROUTE, minimum
from pickup import CHUNKS, REGIONS, VERSION, origin, packed, payload
from studio import WORLD

SIZE = (55, 48, 55)
ANCHOR = (27, 8, 27)
FACES = {'NORTH': (0, -1), 'EAST': (1, 0), 'SOUTH': (0, 1), 'WEST': (-1, 0)}
AIR = 'minecraft:air'


def point(xyz):
    return dict(zip('xyz', xyz, strict=True))


def plus(a, b):
    return tuple(i+j for i, j in zip(a, b, strict=True))


def minus(a, b):
    return tuple(i-j for i, j in zip(a, b, strict=True))


def state(block):
    fields = ','.join(f'{k}={v}' for k, v in sorted(block.get('Properties', {}).items()))
    return str(block['Name']) + (f'[{fields}]' if fields else '')


def inventory(obj):
    if obj.get('Items') or 'Command' in obj or 'LootTable' in obj or obj.get('id') != 'minecraft:smoker':
        raise ValueError(f'Unexpected workshop block entity: {obj.get("id")}')
    return n.Compound({k: v for k, v in obj.items() if k not in ('x', 'y', 'z', 'keepPacked')})


def read_template(path):
    model = n.load(path)
    if (model['DataVersion'] != VERSION or tuple(model['size']) != SIZE
            or model['entities'] or 'palettes' in model):
        raise ValueError(f'Unexpected structure: {path}')
    names = list(map(state, model['palette']))
    cells, entities = {}, {}
    for block in model['blocks']:
        at = tuple(map(int, block['pos']))
        if at in cells or not all(0 <= i < j for i, j in zip(at, SIZE, strict=True)):
            raise ValueError(f'Invalid position in {path}: {at}')
        cells[at] = names[block['state']]
        if 'nbt' in block:
            entities[at] = inventory(block['nbt'])
    return cells, entities


def chunks(world=WORLD):
    regions = {name: (world/name).read_bytes() for name in REGIONS}
    for x, z in CHUNKS:
        name, index = origin(x, z)
        raw = zlib.decompress(payload(regions[name], index))
        chunk = n.File.parse(io.BytesIO(raw))
        if (chunk['xPos'], chunk['zPos'], chunk['DataVersion'], chunk['Status']) != (x, z, VERSION, 'minecraft:full'):
            raise ValueError(f'Incomplete chunk {x} {z}')
        yield chunk


def indices(section):
    # Java 1.21.1 does not split a palette index across longs.
    size = len(section['palette'])
    if size == 1:
        return [0]*4096
    bits = max(4, (size-1).bit_length())
    step = 64//bits
    words = list(map(int, section['data']))
    mask = (1 << bits)-1
    return [(words[i//step] >> (bits*(i % step))) & mask for i in range(4096)]


def read_save(chunks, low, size):
    cells, entities = {}, {}
    high = plus(low, size)
    for chunk in chunks:
        x0, z0 = int(chunk['xPos'])*16, int(chunk['zPos'])*16
        for sec in chunk['sections']:
            y0 = int(sec['Y'])*16
            if y0+16 <= low[1] or y0 >= high[1] or 'block_states' not in sec:
                continue
            states = sec['block_states']
            names = list(map(state, states['palette']))
            if names == [AIR]:
                continue
            for i, k in enumerate(indices(states)):
                if names[k] == AIR:
                    continue
                x, y, z = x0+i%16, y0+i//256, z0+(i//16)%16
                if low[0] <= x < high[0] and low[1] <= y < high[1] and low[2] <= z < high[2]:
                    cells[x, y, z] = names[k]
        for obj in chunk['block_entities']:
            entities[tuple(int(obj[k]) for k in 'xyz')] = inventory(obj)
    return cells, entities


def schematic(name, low, size, anchor, cells, entities, *, vanilla=False):
    """Sponge v3 clipboard. Positions in cells and entities use the same frame as low."""
    w, h, length = size
    palette = {AIR: 0}
    ids = [0]*prod(size)
    for at, key in cells.items():
        x, y, z = minus(at, low)
        if not (0 <= x < w and 0 <= y < h and 0 <= z < length):
            raise ValueError(f'{name} outside clipboard: {at}')
        ids[x+w*(z+length*y)] = palette.setdefault(key, len(palette))
    stream = bytearray()
    for value in ids:
        while value >= 128:
            stream.append(128 | (value & 127))
            value >>= 7
        stream.append(value)
    records = n.List[n.Compound]()
    for at, obj in entities.items():
        if cells[at].split('[')[0] != obj['id']:
            raise ValueError(f'Block entity mismatch: {at}')
        data = n.Compound(obj)
        records.append(n.Compound(Pos=n.IntArray(minus(at, low)), Id=data.pop('id'), Data=data))
    blocks = n.Compound(Palette=n.Compound({k: n.Int(v) for k, v in palette.items()}),
                        Data=n.ByteArray(stream), BlockEntities=records)
    meta = n.Compound(Name=n.String(name))
    if not vanilla:
        meta['RequiredMods'] = n.List[n.String](['lastcitadel'])
    return packed(n.File({'Schematic': n.Compound(
        Version=n.Int(3), DataVersion=n.Int(VERSION), Metadata=meta,
        Width=n.Short(w), Height=n.Short(h), Length=n.Short(length),
        Offset=n.IntArray(minus(low, anchor)), Blocks=blocks)}))


def read_markers():
    result = {r['key']: [] for r in ROUTE}
    for line in (DIR/'markers.txt').read_text(encoding='utf-8').splitlines():
        content = line.partition('#')[0].strip()
        if not content:
            continue
        key, kind, tag, x, y, z, face = content.split()
        if face not in FACES:
            raise ValueError(f'Check orientation: {line}')
        at = plus((int(x), int(y), int(z)), ANCHOR)
        result[key].append((dict(type=kind, at=point(at), tag='' if tag == '-' else tag), face))
    return result


def doors(room):
    for face, dy in room['doors'].items():
        dx, dz = FACES[face]
        at = plus(ANCHOR, (dx*27, dy, dz*27))
        yield dict(socket='hall', face=face, at=point(at))


def check_paths(room, cells):
    """Conservative path on solid street blocks and dry stairs, restricted to this room."""
    def clear(at, height):
        x, y, z = at
        return all((x, y+i, z) not in cells for i in range(height))

    # A scatter prop or a slanted timber never counts as a full street block.
    def solid(at, walking=False):
        x, y, z = at
        floor = cells.get((x, y-1, z), '')
        if floor.startswith('lastcitadel:knell_ruin_') and '[' in floor:
            return False
        return (floor.startswith(('lastcitadel:knell_', 'minecraft:dark_oak_log['))
                or floor in ('minecraft:andesite', 'minecraft:coarse_dirt', 'minecraft:spruce_planks',
                             'minecraft:cracked_stone_bricks', 'minecraft:cracked_deepslate_bricks')
                or walking and '_stairs[' in floor and 'half=bottom' in floor and 'waterlogged=false' in floor)

    required = set()
    for marker in room['markers']:
        at = tuple(marker['at'].values())
        required.add(at)
        for dx, dz in product(range(-1, 2), repeat=2):
            p = plus(at, (dx, 0, dz))
            if not solid(p) or not clear(p, 2):
                raise ValueError(f'Blocked marker pad: {room["structure"]} {marker} {p}')
    for door in room['doors']:
        at = tuple(door['at'].values())
        required.add(at)
        dx, dz = FACES[door['face']]
        for i in range(-3, 4):
            p = plus(at, (dz*i, 0, dx*i))
            if not solid(p) or not clear(p, 4):
                raise ValueError(f'Blocked hall: {room["structure"]} {door} {p}')
    spawn, = [tuple(m['at'].values()) for m in room['markers'] if m['type'] == 'SPAWN']
    queue, seen = deque([spawn]), {spawn}
    while queue and required:
        x, y, z = queue.popleft()
        required.discard((x, y, z))
        for dx, dz in FACES.values():
            for dy in (0, 1, -1):
                p = (x+dx, y+dy, z+dz)
                if p in seen or not solid(p, walking=True) or not clear(p, 2):
                    continue
                if dy == 1 and (x, y+2, z) in cells or dy == -1 and (x+dx, y+1, z+dz) in cells:
                    continue
                seen.add(p)
                queue.append(p)
    if required:
        raise ValueError(f'Unreachable from spawn in {room["structure"]}: {required}')


def check_joins(rooms):
    edges = {}
    for source, room in zip(ROUTE, rooms, strict=True):
        for door in room['doors']:
            pos = plus(minimum(source), tuple(door['at'].values()))
            dx, dz = FACES[door['face']]
            other = plus(pos, (dx, 0, dz))
            edges[pos] = (other, door['socket'], source['key'])
    joins = []
    for pos, (other, socket, key) in edges.items():
        if other not in edges or edges[other][:2] != (pos, socket):
            raise ValueError(f'Unpaired socket at {pos}')
    for a, b in zip(ROUTE, ROUTE[1:]):
        pair, = [(p, q) for p, (q, _, key) in edges.items() if key == a['key'] and edges[q][2] == b['key']]
        joins.append(dict(start=a['key'], end=b['key'], feetWorld=list(map(point, pair))))
    return joins
