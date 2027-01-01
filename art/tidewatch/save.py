"""Publish a Creative save from pickup.py and its game exports. Requires nbtlib 2.0.4."""
import argparse
import gzip
import io
import json
from pathlib import Path
import zlib
import zipfile

import nbtlib as n

HERE = Path(__file__).resolve().parent
NAME = 'LastCitadel-BR01'
WORLD = HERE/'world'/NAME
VANILLA = HERE.parents[1]/'src/main/resources/data/lastcitadel/structure/citadel'
TAVERN = VANILLA/'copper_star.nbt'
SIZE = (144, 96, 192)
ORIGIN = (-72, 74, -143)
ENTRY = (0, 83, -24)
DVERSION = 3955

# These are editing notes, outside the v1 RoomTemplate. Faces are before rotation.
FACING = {
    'SPAWN':'NORTH', 'EXIT/home':'SOUTH', 'PORTAL/kingdom':'NORTH',
    'TRAINING/training':'WEST', 'ARMORY/armory':'NORTH', 'BARRACKS/barracks':'NORTH',
    'CHALLENGES/challenges':'EAST', 'TAILOR/tailor':'EAST', 'RELICS/relics':'NORTH',
    'TAVERN/tavern':'WEST', 'NPC/herald':'SOUTH', 'NPC/guard_w':'NORTH',
    'NPC/guard_e':'NORTH', 'NPC/smith':'SOUTH', 'NPC/tailor':'WEST', 'NPC/keeper':'SOUTH',
    'NPC/innkeeper':'EAST', 'NPC/cook':'NORTH', 'NPC/guest':'NORTH',
    'NPC/minstrel':'SOUTH', 'NPC/watchman':'SOUTH'
}
LANDMARKS = {
    'compass': (0,83,-45), 'quay': (37,80,-8), 'deck': (48,81,0),
    'westWall': (-60,90,-34), 'lighthouse': (0,88,-120)
}


def local(pt):
    return tuple(int(v-b) for v,b in zip(pt,ORIGIN))


def triple(pt):
    return dict(zip('xyz',pt))


def unpack(data):
    return n.File.parse(io.BytesIO(gzip.decompress(data)))


def pack(data):
    raw = io.BytesIO()
    data.write(raw)
    return gzip.compress(raw.getvalue(), compresslevel=6, mtime=0)


def clean_level(level):
    data = level['Data']
    if data['DataVersion'] != DVERSION or data['LevelName'] not in (NAME, 'Copper-Star-BR01'):
        raise ValueError('Use the 1.21.1 B-R01 workshop only')
    player = data['Player']
    for key in ('UUID','RootVehicle','ShoulderEntityLeft','ShoulderEntityRight','LastDeathLocation'):
        player.pop(key,None)
    for key in ('Inventory','EnderItems'):
        player[key] = n.List[n.Compound]()
    x,y,z = ENTRY
    player['Pos'] = n.List[n.Double]([x+.5, y, z+.5])
    player['Motion'] = n.List[n.Double]([0,0,0])
    player['Rotation'] = n.List[n.Float]([180,-9])
    player['OnGround'] = n.Byte(1)
    player['abilities']['flying'] = n.Byte(0)
    data['SpawnX'],data['SpawnY'],data['SpawnZ'] = map(n.Int,ENTRY)
    data['SpawnAngle'] = n.Float(180)
    data['DayTime'] = n.Long(12600)
    data['LevelName'] = n.String(NAME)
    return pack(level)


def check_entities(records):
    for record in records:
        if record.get('Items') or 'LootTable' in record:
            raise ValueError('Loot in workshop')


def check_regions(regions):
    for z in range(-9,4):
        for x in range(-5,5):
            r = regions[f'region/r.{x//32}.{z//32}.mca']
            i = 4*((x%32)+32*(z%32))
            address = int.from_bytes(r[i:i+3],'big')*4096
            count = int.from_bytes(r[address:address+4],'big')
            if not address or r[address+4] != 2:
                raise ValueError(f'Bad chunk sector {x} {z}')
            chunk = n.File.parse(io.BytesIO(zlib.decompress(r[address+5:address+4+count])))
            if (chunk['xPos'],chunk['zPos'],chunk['Status'])!=(x,z,'minecraft:full'):
                raise ValueError(f'Incomplete chunk {x} {z}')
            check_entities(chunk['block_entities'])


def state(s):
    properties = sorted(s.get('Properties',{}).items())
    return str(s['Name']) + ('['+','.join(f'{k}={v}' for k,v in properties)+']' if properties else '')


def inn():
    model = n.load(TAVERN)
    names = list(map(state,model['palette']))
    return {(x-23,y+74,z+1): names[b['state']] for b in model['blocks']
            for x,y,z in [map(int,b['pos'])]}


def sheets(z, expected):
    w,h,length = SIZE
    cells = [0]*(w*length*h)
    palette = {'minecraft:air':0}
    entities = n.List[n.Compound]()
    tiles = {}
    manifest = []
    compared = 0
    for dy in range(2):
        for dz in range(4):
            for dx in range(3):
                name = f'{dx}_{dy}_{dz}.nbt'
                part = unpack(z.read('tiles/'+name))
                if tuple(part['size'])!=(48,48,48) or part['entities'] or part['DataVersion']!=DVERSION:
                    raise ValueError(f'Invalid template {name}')
                offset = (dx*48,dy*48,dz*48)
                names = list(map(state,part['palette']))
                kept = n.List[n.Compound]()
                states = n.List[n.Compound]()
                remap = {}
                for block in part['blocks']:
                    x,y,z0 = (a+int(b) for a,b in zip(offset,block['pos']))
                    k = block['state']
                    key = names[k]
                    if key=='minecraft:air' or (key.startswith('minecraft:water[') and y<3):
                        continue
                    if dx==1 and dz==3 and dy==0:
                        pos = (x-72,y+74,z0-143)
                        if -23<=pos[0]<=23 and pos[1]<112:
                            if expected.get(pos)!=key:
                                raise ValueError(f'Inn changed at {pos}: {expected.get(pos)} -> {key}')
                            compared += 1
                    cells[x+w*(z0+length*y)] = palette.setdefault(key,len(palette))
                    if 'nbt' in block:
                        data = n.Compound(block['nbt'])
                        check_entities([data])
                        entities.append(n.Compound(Pos=n.IntArray([x,y,z0]),Id=data.pop('id'),Data=data))
                    if k not in remap:
                        remap[k] = n.Int(len(states))
                        states.append(part['palette'][k])
                    block['state'] = remap[k]
                    kept.append(block)
                if kept:
                    part['blocks'] = kept
                    part['palette'] = states
                    tiles[name] = pack(part)
                    manifest.append(dict(file='tiles/'+name, offset=triple(offset), blocks=len(kept)))
    if compared!=len(expected):
        raise ValueError(f'Missing original blocks: {len(expected)-compared}')
    return cells, palette, entities, tiles, manifest


def markers():
    old = json.loads((HERE.parent/'copper_star/manifest.json').read_text(encoding='utf-8'))
    for line in (HERE/'markers.txt').read_text(encoding='utf-8').splitlines():
        if line.strip() and not line.startswith('#'):
            role,tag,x,y,z = line.split()
            yield dict(type=role,at=triple(local(map(int,[x,y,z]))),tag='' if tag=='-' else tag)
    for marker in old['template']['markers']:
        if marker['type']!='SPAWN':
            pt = (x+b for x,b in zip(marker['at'].values(),(-23,74,1)))
            yield {**marker,'at':triple(local(pt))}


def schematic(cells, palette, entities, points, *, vanilla=False):
    w,h,length = SIZE
    for marker in points:
        x,y,z = marker['at'].values()
        c = x+w*(z+length*y)
        if not (0<=x<w and 0<y<h-1 and 0<=z<length and cells[c-w*length] and not cells[c] and not cells[c+w*length]):
            raise ValueError(f'Check marker {marker}')
    stream = bytearray()
    for v in cells:
        while v>=128:
            stream.append(128+(v&127))
            v >>= 7
        stream.append(v)
    content = n.Compound(Palette=n.Compound({k:n.Int(v) for k,v in palette.items()}),
                         Data=n.ByteArray(stream),BlockEntities=entities)
    metadata = n.Compound(Name=n.String(NAME+'-Layout' if vanilla else NAME))
    if not vanilla:
        metadata['RequiredMods'] = n.List[n.String](['lastcitadel'])
    return pack(n.File({'Schematic': n.Compound(
        Version=n.Int(3),DataVersion=n.Int(DVERSION),Metadata=metadata,Width=n.Short(w),Height=n.Short(h),
        Length=n.Short(length),Offset=n.IntArray([-i for i in local(ENTRY)]),Blocks=content)}))


def publish(path):
    expected = inn()
    with zipfile.ZipFile(path) as z:
        level = clean_level(unpack(z.read('level.dat')))
        regions = {f'region/r.{x}.{z0}.mca': z.read(f'region/r.{x}.{z0}.mca') for x in (-1,0) for z0 in (-1,0)}
        check_regions(regions)
        cells, palette, entities, tiles, parts = sheets(z,expected)
    points = list(markers())
    if {m['type']+('/'+m['tag'] if m['tag'] else '') for m in points} != FACING.keys():
        raise ValueError('Check marker orientations')
    paste = schematic(cells,palette,entities,points)
    book = dict(schema=1,worldId='lastcitadel:cursed_kingdom',
        workshop=dict(level=NAME,origin=triple(ORIGIN),facing='NORTH',waterSurfaceY=77,dataVersion=DVERSION,
                      clipboard='tidewatch.schem',tileSize=48,parts=parts,
                      structureNbt='../../src/main/resources/data/lastcitadel/structure/citadel/tidewatch.nbt',
                      seaLayers=[74,75,76], spawn=triple(ENTRY), markerFacing=FACING,
                      maxInclusive=triple([a+b-1 for a,b in zip(ORIGIN,SIZE)]),
                      landmarksWorld={key:triple(p) for key,p in LANDMARKS.items()}),
        template=dict(structure='lastcitadel:citadel/tidewatch',role='LOBBY',size=triple(SIZE),
                      doors=[],markers=points,tags=['workshop','tidewatch']))
    # Only update the export once all checks have succeeded. These are copies of in-game data.
    (WORLD/'region').mkdir(parents=True,exist_ok=True)
    (HERE/'tiles').mkdir(exist_ok=True)
    for name,payload in regions.items():
        (WORLD/name).write_bytes(payload)
    (WORLD/'level.dat').write_bytes(level)
    for name,payload in tiles.items():
        (HERE/'tiles'/name).write_bytes(payload)
    (HERE/'tidewatch.schem').write_bytes(paste)
    (HERE/'manifest.json').write_text(json.dumps(book,indent=2)+'\n',encoding='utf-8')
    print(f'{len(expected)} original blocks intact. {sum(p["blocks"] for p in parts)} total, '
          f'{len(palette)-1} states, {len(points)} markers, {len(tiles)} nonempty tiles.')


if __name__ == '__main__':
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('archive',type=Path)
    publish(args.parse_args().archive)
