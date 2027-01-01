"""Publish clipboard files and a v1 rooms fragment from existing data. Does not launch Minecraft."""
import argparse
from collections import Counter
import hashlib
import json
import zipfile

import nbtlib as n

from desk import DATA, DIR, ROOT, ROUTE, minimum
from layout import MATERIALS, export_layout
from pickup import ENTRY, VERSION
from streets import (ANCHOR, SIZE, check_joins, check_paths, chunks, doors, minus, plus,
                     point, read_markers, read_save, read_template, schematic)
from studio import NAME, SKY


def digest(data):
    return hashlib.sha256(data).hexdigest()


def source_files(world, templates):
    level = n.load(world/'level.dat')['Data']
    if (level['DataVersion'] != VERSION or level['LevelName'] != NAME or level['GameType'] != 1
            or 'file/'+SKY not in level['DataPacks']['Enabled']
            or tuple(level['Spawn'+k] for k in 'XYZ') != ENTRY):
        raise ValueError('Use the published Creative save')
    player = level['Player']
    if 'UUID' in player or player.get('Inventory') or player.get('EnderItems'):
        raise ValueError('Clean the player profile with pickup.py before exporting')
    pack = world/'resources.zip'
    with zipfile.ZipFile(pack) as archive:
        if archive.testzip() or json.loads(archive.read('pack.mcmeta'))['pack']['pack_format'] != 34:
            raise ValueError('Invalid 1.21.1 resource pack')
    yield world/'level.dat'
    yield world/'icon.png'
    yield pack
    yield from sorted((world/'region').glob('*.mca'))
    yield from sorted(p for p in (world/'datapacks'/SKY).rglob('*') if p.is_file())
    yield from templates.values()


def placement_changes(before, after):
    """Report the client placement result. Never write adjusted states back to the source NBTs."""
    missing, connected = Counter(), Counter()
    if after.keys()-before.keys():
        raise ValueError('Unexpected new blocks in the review save')
    for at, original in before.items():
        name = original.split('[')[0]
        if at not in after:
            missing[name] += 1
        elif after[at].split('[')[0] != name:
            raise ValueError(f'Block replaced at {at}')
        elif after[at] != original:
            connected[name] += 1
    if missing.keys()-{'minecraft:hanging_roots', 'minecraft:dead_bush', 'minecraft:glow_lichen',
                       'minecraft:vine', 'minecraft:ladder', 'lastcitadel:inn_oaths'} or connected.keys()-{
            'minecraft:iron_bars', 'minecraft:dark_oak_fence', 'minecraft:tuff_brick_wall'}:
        raise ValueError('Review the differences between the templates and the placed save')
    return dict(absent=dict(sorted(missing.items())), changedStates=dict(sorted(connected.items())))


def publish(*, noon=False):
    # The preview lives entirely outside the default build and the published 1.0 world.
    out = DIR/'noon' if noon else DIR
    world = out/'world'/NAME
    materials = MATERIALS
    templates = {r['key']: DATA/'kingdom'/('knell_'+r['key']+'.nbt') for r in ROUTE}
    if noon:
        materials = MATERIALS | json.loads((out/'layout.json').read_text(encoding='utf-8'))
        for key in ('scales', 'dyers', 'spillway'):
            templates[key] = out/'resources/data/lastcitadel/structure/kingdom'/templates[key].name
    sources = list(source_files(world, templates))
    if noon:
        sources.extend([out/'iris.properties', out/'sodium-options.json', out/'capture-options.txt',
                        out/'modrinth.json', out/'comparison.shots',
                        out/'shaderpacks/LastCitadel-GreyNoon-0.2.zip'])
    raw_chunks = list(chunks(world))
    lows = [minimum(r) for r in ROUTE]
    low = tuple(map(min, zip(*lows)))
    high = plus(tuple(map(max, zip(*lows))), SIZE)
    size = minus(high, low)
    saved, saved_entities = read_save(raw_chunks, low, size)
    table = read_markers()
    rooms, placements, output, placed = [], [], {}, {}
    for spec, corner in zip(ROUTE, lows, strict=True):
        key = spec['key']
        name = 'knell_'+key
        source = templates[key]
        cells, entities = read_template(source)
        markers, facing = zip(*table[key])
        room = dict(structure='lastcitadel:kingdom/'+name, role=spec['role'], size=point(SIZE),
                    doors=list(doors(spec)), markers=list(markers), tags=['kingdom', 'knell'])
        check_paths(room, cells)
        snapshot = {}
        for local, value in cells.items():
            at = plus(corner, local)
            if at in placed:
                raise ValueError(f'Overlapping blocks: {at}')
            placed[at] = value
            if at in saved:
                snapshot[local] = saved[at]
        check_paths(room, snapshot)
        filename = 'schematics/'+name+'.schem'
        output[filename] = schematic(name, (0, 0, 0), SIZE, ANCHOR, cells, entities)
        rooms.append(room)
        placements.append(dict(key=key, title=spec['title'], structure=room['structure'],
                               min=point(corner), rotation=0, markerFacing=facing,
                               nbt=source.relative_to(ROOT).as_posix(), sha256=digest(source.read_bytes()),
                               blocks=len(cells), clipboard=filename))
    if plus(lows[0], tuple(rooms[0]['markers'][0]['at'].values())) != ENTRY:
        raise ValueError('Start marker does not match the Creative spawn')
    changes = placement_changes(placed, saved)
    workshop = dict(level=NAME, dataVersion=VERSION, origin=point(low), size=point(size),
                    maxInclusive=point(minus(high, (1, 1, 1))), spawn=point(ENTRY), facing='NORTH',
                    clipboard='schematics/knell.schem', roomAnchor=point(ANCHOR),
                    resourcePack=(world/'resources.zip').relative_to(out).as_posix(),
                    sourceBlocks=len(placed), savedBlocks=len(saved),
                    propsCR03=sum(s.startswith('lastcitadel:ash_') for s in saved.values()),
                    changesAfterPlacement=changes, placements=placements, joins=check_joins(rooms))
    manifest = dict(schema=1, worldId='lastcitadel:cursed_kingdom', rooms=rooms, workshop=workshop)
    output['manifest.json'] = (json.dumps(manifest, indent=2, ensure_ascii=False)+'\n').encode()
    output[workshop['clipboard']] = schematic(NAME, low, size, ENTRY, saved, saved_entities)
    if noon:
        original = json.loads((DIR/'manifest.json').read_text(encoding='utf-8'))
        if original['rooms'] != rooms or original['workshop']['joins'] != workshop['joins']:
            raise ValueError('The preview must preserve all v1 doors, markers, tags and joins')
    output.update(export_layout(raw_chunks, low, size, world=world, materials=materials))

    # All checks run before touching any derived file. The world and six NBTs are read-only inputs.
    sums = {p.relative_to(ROOT).as_posix(): digest(p.read_bytes()) for p in sources}
    sums.update({(out/k).relative_to(ROOT).as_posix(): digest(v) for k, v in output.items()})
    output['SHA256SUMS'] = ''.join(f'{v}  {k}\n' for k, v in sorted(sums.items())).encode()
    for name, data in output.items():
        path = out/name
        if not path.exists() or path.read_bytes() != data:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
    print(f'{len(rooms)} rooms, {sum(len(r["markers"]) for r in rooms)} markers, '
          f'{len(workshop["joins"])} joins, {len(placed)} template blocks, {len(saved)} in Creative, '
          f'{workshop["propsCR03"]} C-R03 blocks. {len(sums)} checksums.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--noon', action='store_true', help='Export only the separate Grey Noon edition')
    publish(noon=parser.parse_args().noon)
