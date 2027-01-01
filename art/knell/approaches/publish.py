"""Publish the Knell Creative save and four independent A-R06 rooms, without rebuilding a block."""
from collections import Counter
import argparse
import hashlib
from itertools import product
import json
from pathlib import Path
import re
import shutil
import tempfile
import zipfile

import nbtlib as n

from session import HERE, NOON, SCENES, KEYS, PACK_SOURCE, PACK_HASH, SHADER, WORK, desk
import layout
from export import placement_changes
from noon.verify import check_clip, walk_turns
from pickup import ENTRY, VERSION, SKY, packed, pickup
from streets import (ANCHOR, FACES, SIZE, chunks, minus, plus, point, read_save,
                     read_template, schematic)

LEVEL = 'LastCitadel-BR02-Approaches'
SAVE = Path('world')/LEVEL
TILES = Path('resources/data/lastcitadel/structure/kingdom')
LAYOUT = LEVEL+'-Layout'
MATERIALS = layout.MATERIALS | json.loads((NOON/'layout.json').read_text(encoding='utf-8')) | {
    'armory_sign': 'dark_oak_trapdoor', 'tavern_sign': 'spruce_trapdoor',
    'bar_counter': 'dark_oak_planks', 'bar_corner': 'dark_oak_planks',
    'polearm_rack': 'dark_oak_fence', 'sword_rack': 'iron_bars', 'tide_buckler': 'spruce_fence'
}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def encode(obj):
    return (json.dumps(obj, indent=2, ensure_ascii=False)+'\n').encode()


def capture(session, staging):
    if not re.fullmatch('[a-z0-9_-]+', session):
        raise ValueError('Specify a closed Knell session')
    root = WORK/session
    archive = root/'district.zip'
    if not archive.exists():
        pickup(session)  # Extract only 96 chunks and scrub the Creative player.
    world = staging/SAVE
    with zipfile.ZipFile(archive) as z:
        z.extractall(world)
    level = n.load(world/'level.dat')
    level['Data']['LevelName'] = n.String(LEVEL)
    level['Data']['DayTime'] = n.Long(8400)
    (world/'level.dat').write_bytes(packed(level))
    shutil.copyfile(PACK_SOURCE, world/'resources.zip')
    (staging/TILES).mkdir(parents=True)
    for key in KEYS:
        file = 'knell_'+key+'.nbt'
        shutil.copyfile(root/'tiles'/file, staging/TILES/file)


def markers():
    result = {key: [] for key in KEYS}
    for line in (HERE/'markers.txt').read_text(encoding='utf-8').splitlines():
        content = line.partition('#')[0].strip()
        if not content:
            continue
        key, kind, tag, x, y, z, face = content.split()
        if face not in FACES:
            raise ValueError(line)
        at = point(plus((int(x), int(y), int(z)), ANCHOR))
        result[key].append((dict(type=kind, at=at, tag='' if tag == '-' else tag), face))
    return result


def room_for(spec, cells, marks):
    key, role = spec['key'], spec['role']
    expected = Counter(['SPAWN', 'OBJECTIVE', 'SOUL', 'PORTAL', role] + ['ENEMY'] * spec['guards'])
    if (Counter(m['type'] for m in marks) != expected or any(m['tag']=='reserve' for m in marks)
            or len({tuple(m['at'].values()) for m in marks}) != len(marks)):
        raise ValueError(f'Check A-R06 positions in {key}')
    room = dict(structure='lastcitadel:kingdom/knell_'+key, role=role, size=point(SIZE),
                doors=[], markers=list(marks), tags=['kingdom', 'knell', spec['tag']])
    # Test the internal hall at each of its three sections. They are NOT exterior sockets.
    hall = plus(ANCHOR, spec['hall'])
    sections = [dict(face='NORTH', socket='hall', at=point(plus(hall, (0, 0, i)))) for i in (-1, 0, 1)]
    walk_turns(dict(room, doors=sections), cells)
    for mark in marks:
        for i, j in product(range(-1, 2), repeat=2):
            if plus(tuple(mark['at'].values()), (i, 2, j)) in cells:
                raise ValueError(f'Low headroom in {key}: {mark}')
    return room


def verify_world(world):
    data = n.load(world/'level.dat')['Data']
    player = data['Player']
    if (data['DataVersion'] != VERSION or data['LevelName'] != LEVEL or data['GameType'] != 1
            or data['DayTime'] != 8400 or data['raining'] or data['thundering']
            or 'file/'+SKY not in data['DataPacks']['Enabled']
            or tuple(data['Spawn'+k] for k in 'XYZ') != ENTRY
            or 'UUID' in player or player.get('Inventory') or player.get('EnderItems')):
        raise ValueError('Use a clean Knell Creative capture')
    if sha((world/'resources.zip').read_bytes()) != PACK_HASH:
        raise ValueError('Unexpected resource pack')


def export(staging):
    world = staging/SAVE
    verify_world(world)
    sectors = list(chunks(world))
    origins = [desk.minimum(s) for s in SCENES]
    low = tuple(map(min, zip(*origins)))
    high = plus(tuple(map(max, zip(*origins))), SIZE)
    size = minus(high, low)
    saved, saved_entities = read_save(sectors, low, size)
    table = markers()
    rooms, placements, blueprints = [], [], []
    placed, tile_entities, output = {}, {}, {}

    def clipboard(name, offset, dims, anchor, blocks, entities):
        path = 'schematics/'+name+'.schem'
        output[path] = schematic(name, offset, dims, anchor, blocks, entities)
        return path

    for spec, corner in zip(SCENES, origins, strict=True):
        key = spec['key']
        name = 'knell_'+key
        source = TILES/(name+'.nbt')
        cells, entities = read_template(staging/source)
        marks, facing = zip(*table[key])
        room = room_for(spec, cells, marks)
        rooms.append(room)
        blueprints.append({'name':name, **{k:v for k,v in room.items() if k != 'structure'}})
        for local, value in cells.items():
            pos = plus(corner, local)
            if pos in placed:
                raise ValueError(f'Overlapping tiles at {pos}')
            placed[pos] = value
        tile_entities.update({plus(corner, p): value for p, value in entities.items()})
        placements.append(dict(key=key, title=spec['title'], structure=room['structure'],
                               min=point(corner), rotation=0, markerFacing=facing,
                               nbt=(HERE.relative_to(desk.ROOT)/source).as_posix(),
                               sha256=sha((staging/source).read_bytes()), blocks=len(cells),
                               clipboard=clipboard(name, (0,0,0), SIZE, ANCHOR, cells, entities),
                               guards=spec['guards'], internalHall=dict(at=point(plus(ANCHOR, spec['hall'])),
                                                                        width=7, height=4, depth=3)))
    changes = placement_changes(placed, saved)
    if changes['absent'] or tile_entities != saved_entities:
        raise ValueError(f'Creative capture differs from NBT. Inspect {changes}')
    if plus(origins[0], tuple(rooms[0]['markers'][0]['at'].values())) != ENTRY:
        raise ValueError('Check the Creative entry')
    workshop = dict(level=LEVEL, dataVersion=VERSION, origin=point(low), size=point(size),
                    maxInclusive=point(minus(high, (1,1,1))), spawn=point(ENTRY), facing='NORTH',
                    clipboard=clipboard('knell-approaches', low, size, ENTRY, saved, saved_entities),
                    roomAnchor=point(ANCHOR), resourcePack=(SAVE/'resources.zip').as_posix(),
                    sourceBlocks=len(placed), savedBlocks=len(saved),
                    propsCR03=sum(s.startswith('lastcitadel:ash_') for s in saved.values()),
                    changesAfterPlacement=changes, placements=placements, joins=[])
    output['manifest.json'] = encode(dict(schema=1, worldId='lastcitadel:cursed_kingdom',
                                          rooms=rooms, workshop=workshop))
    output['blueprints.json'] = encode(blueprints)
    layout.LAYOUT = LAYOUT
    output.update(layout.export_layout(sectors, low, size, world=world, materials=MATERIALS))
    for key, data in output.items():
        path = staging/key
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    for p in placements:
        cells, entities = read_template(staging/TILES/('knell_'+p['key']+'.nbt'))
        check_clip(staging/p['clipboard'], cells, entities, SIZE, (0,0,0), ANCHOR)
    check_clip(staging/workshop['clipboard'], saved, saved_entities, size, low, ENTRY)
    vanilla, objects = read_save(sectors, low, size)
    check_clip(staging/'vanilla/knell-layout.schem', vanilla, objects, size, low, ENTRY)
    print(f'{len(rooms)} rooms, {sum(len(r["markers"]) for r in rooms)} markers, '
          f'{sum(p["guards"] for p in placements)} guards, {len(saved)} blocks, '
          f'{workshop["propsCR03"]} C-R03. After placement: {changes}')


def publish(session=None):
    """Use a clean capture to replace only this edition's generated files, or re-export in place."""
    with tempfile.TemporaryDirectory() as tmp:
        staging = Path(tmp)
        if session:
            capture(session, staging)
        else:
            for folder in (SAVE, TILES):
                shutil.copytree(HERE/folder, staging/folder)
        export(staging)
        files = {f.relative_to(staging):f for f in staging.rglob('*') if f.is_file()}
        for name, src in files.items():
            dest = HERE/name
            if not dest.exists() or dest.read_bytes() != src.read_bytes():
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(src, dest)
    sources = [HERE/name for name in files]
    sources += list((HERE/'paper').rglob('*.draw')) + list(HERE.glob('*.shots'))
    sources += [HERE/f for f in ('rooms.json', 'markers.txt', 'session.py', 'preview.gradle', 'publish.py')]
    sources += [NOON/f for f in ('modrinth.json', 'capture-options.txt', 'iris.properties', 'sodium-options.json')]
    sources.append(NOON/'shaderpacks'/SHADER)
    # Hash tracked text as checked into git, independently of core.autocrlf on the packing machine.
    sums = {}
    for p in sources:
        data = p.read_bytes()
        if p.suffix in {'.py','.gradle','.json','.mcmeta','.txt','.draw','.shots','.properties'}:
            data = data.replace(b'\r\n', b'\n')
        sums[p.relative_to(desk.ROOT).as_posix()] = sha(data)
    (HERE/'SHA256SUMS').write_bytes(''.join(f'{v}  {k}\n' for k,v in sorted(sums.items())).encode())


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--capture', help='Closed Knell Creative session with four tiles')
    publish(cli.parse_args().capture)
