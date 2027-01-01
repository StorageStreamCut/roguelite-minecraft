"""Read back the Grey Noon handoff without starting a game or writing any blocks."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import struct
import sys
import zipfile

import nbtlib as n

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from desk import ROOT, ROUTE, minimum  # noqa: E402
from pickup import CHUNKS, ENTRY, VERSION  # noqa: E402
from streets import (AIR, FACES, SIZE, check_joins, check_paths, chunks, minus, point,
                     read_save, read_template)  # noqa: E402
from studio import NAME, WORLD  # noqa: E402

SAVE = HERE/'world'/NAME
VANILLA = HERE/'vanilla'/(NAME+'-Layout')


def load(path):
    return json.loads(path.read_text(encoding='utf-8'))


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def check(value, detail):
    if not value:
        raise ValueError(detail)


def read_world(world):
    level = n.load(world/'level.dat')['Data']
    check(level['DataVersion'] == VERSION and level['GameType'] == 1, 'Expected 1.21.1 Creative')
    check('UUID' not in level['Player'] and not level['Player']['Inventory'], 'Unexpected profile data')
    check(tuple(level['Spawn'+k] for k in 'XYZ') == ENTRY, 'Different spawn')
    if world != WORLD:
        check(level['DayTime'] == 8400 and not level['raining'] and not level['thundering'], 'Time or weather')
        for rule in ('doDaylightCycle', 'doWeatherCycle', 'doFireTick'):
            check(level['GameRules'][rule] == 'false', rule)
    sectors = list(chunks(world))
    check(len(sectors) == len(CHUNKS) == 96, 'Wrong crop')
    return read_save(sectors, (-82, 76, -55), (165, 52, 110))


def check_clip(path, cells, entities, size, low, anchor):
    # Decode Sponge v3's unsigned VarInts independently of the exporter.
    c = n.load(path)['Schematic']
    check(c['Version'] == 3 and c['DataVersion'] == VERSION, path)
    width, height, length = size
    check(tuple(c[key] for key in ('Width','Height','Length')) == size, path)
    check(tuple(c['Offset']) == minus(low, anchor), path)
    data = c['Blocks']
    palette = {int(i): key for key, i in data['Palette'].items()}
    check(len(palette) == len(data['Palette']) and palette[0] == AIR, path)
    stream = memoryview(data['Data']).cast('B')
    x0, y0, z0 = low
    shift = index = count = occupied = 0
    for byte in stream:
        index |= (byte & 127) << shift
        if byte & 128:
            shift += 7
            check(shift <= 28, path)
            continue
        if index:
            y, rem = divmod(count, width*length)
            z, x = divmod(rem, width)
            at = x+x0, y+y0, z+z0
            check(cells.get(at) == palette[index], (path, at))
            occupied += 1
        count += 1
        index = shift = 0
    check(not shift and count == width*height*length and occupied == len(cells), path)
    actual = {}
    for entry in data['BlockEntities']:
        at = tuple(int(a)+b for a,b in zip(entry['Pos'], low, strict=True))
        obj = n.Compound(entry['Data'])
        obj['id'] = entry['Id']
        actual[at] = obj
    check(len(data['BlockEntities']) == len(actual) and entities == actual, path)


def walk_turns(room, blocks):
    """Geometric clearance only. Rendering rotated blocks belongs to the game."""
    def turn(p):
        return 54-p[2], p[1], p[0]

    def rotated(item):
        return dict(item, at=point(turn(tuple(item['at'][k] for k in 'xyz'))))

    faces = list(FACES)
    for i in range(4):
        check_paths(room, blocks)
        if i < 3:
            blocks = {turn(p): s for p,s in blocks.items()}
            doors = [dict(rotated(d), face=faces[(faces.index(d['face'])+1) % 4]) for d in room['doors']]
            room = dict(room, doors=doors, markers=[rotated(m) for m in room['markers']])


def check_pack(pack):
    with zipfile.ZipFile(pack) as z:
        check(z.testzip() is None and json.loads(z.read('pack.mcmeta'))['pack']['pack_format'] == 34, pack)
        for path in (HERE/'pack').rglob('*'):
            if path.is_file() and path.suffix in ('.png','.json','.mcmeta','.txt'):
                check(path.read_bytes() == z.read(path.relative_to(HERE/'pack').as_posix()), path)
        for name in z.namelist():
            if name.endswith('.png.mcmeta'):
                w, h = struct.unpack('>II', z.read(name[:-7])[16:24])
                check(h % w == 0 and 'animation' in json.loads(z.read(name)), name)
        for lang in ('ru_ru','en_us'):
            names = json.loads(z.read(f'assets/lastcitadel/lang/{lang}.json'))
            check(set(names) == {'block.lastcitadel.'+k for k in load(HERE/'layout.json')}, lang)
        sky = z.read('assets/lastcitadel/textures/environment/knell_overcast.png')
    with zipfile.ZipFile(HERE/'shaderpacks/LastCitadel-GreyNoon-0.2.zip') as z:
        check(z.testzip() is None and sky == z.read('shaders/textures/knell_overcast.png'), 'Shader sky')
        for f in (HERE/'shader').glob('*.glsl'):
            check(z.read('shaders/knell/'+f.name) == f.read_bytes().replace(b'\r\n', b'\n'), f)
        profiles = z.read('shaders/shaders.properties')
        for key in (b'profile.grey_noon=', b'profile.grey_quick='):
            check(profiles.count(key) == 1, key)


def check_jar(jar, placements):
    with zipfile.ZipFile(jar) as z:
        names = set(z.namelist())
        check(z.testzip() is None and len(z.namelist()) == len(names), 'Corrupt or duplicate JAR entry')
        check(not any('/workshop/' in f or f.endswith(('.jar','.zip','.draw','.py')) for f in names), jar)
        check('dev/lastcitadel/client/combat/KnellSky.class' in names, jar)
        for p in placements:
            f = ROOT/p['nbt']
            check(z.read('data/lastcitadel/structure/kingdom/'+f.name) == f.read_bytes(), f)
        for src in (HERE/'resources').rglob('*'):
            if src.is_file():
                check(z.read(src.relative_to(HERE/'resources').as_posix()) == src.read_bytes(), src)
        assets = 'assets/lastcitadel/'
        allowed = set(load(HERE/'layout.json'))
        check({Path(f).stem for f in names if f.startswith(assets+'blockstates/knell_ruin_')} == allowed,
              'Preview IDs differ from layout')
        def model(key):
            return assets+'models/'+key.split(':')[1]+'.json'

        for label in allowed:
            data = json.loads(z.read(assets+'blockstates/'+label+'.json'))
            for options in data['variants'].values():
                for variant in options if isinstance(options, list) else [options]:
                    check(model(variant['model']) in names, label)
            item = json.loads(z.read(assets+'models/item/'+label+'.json'))
            check(model(item['parent']) in names, label)
        for name in names:
            if name.startswith(assets+'models/block/knell/ruin_') and name.endswith('.json'):
                for texture in json.loads(z.read(name))['textures'].values():
                    if texture.startswith('lastcitadel:'):
                        check(assets+'textures/'+texture.split(':')[1]+'.png' in names, name)
    print('Preview JAR', digest(jar))


def verify(jar):
    sums = (HERE/'SHA256SUMS').read_text(encoding='utf-8').splitlines()
    for line in sums:
        expected,path = line.split('  ', 1)
        check(digest(ROOT/path) == expected, path)
    before = load(HERE.parent/'manifest.json')
    now = load(HERE/'manifest.json')
    for key in ('rooms', 'schema', 'worldId'):
        check(now[key] == before[key], key)
    rooms, plan = now['rooms'], now['workshop']
    check(check_joins(rooms) == plan['joins'] == before['workshop']['joins'], 'v1 joins')
    original, _ = read_world(WORLD)
    saved, entities = read_world(SAVE)
    raw, raw_entities = read_world(VANILLA)
    check(all(b.startswith('minecraft:') for b in raw.values()), 'Non-vanilla block')
    for state in (original, saved):
        counts = Counter(s.removeprefix('lastcitadel:knell_') for s in state.values())
        print('Street blocks',len(state),'waylight',counts['waylight'],'rift',counts['rift'])
    def props(table):
        return {p:s for p,s in table.items() if s.startswith('lastcitadel:ash_')}
    check(props(original) == props(saved) and len(props(saved)) == 1305, 'C-R03 position or state')
    low = tuple(plan['origin'].values())
    extent = tuple(plan['size'].values())
    check_clip(HERE/plan['clipboard'], saved, entities, extent, low, ENTRY)
    check_clip(HERE/'vanilla/knell-layout.schem', raw, raw_entities, extent, low, ENTRY)
    for spec, room, placement in zip(ROUTE, rooms, plan['placements'], strict=True):
        src = ROOT/placement['nbt']
        check(placement['sha256'] == digest(src), src)
        template, data = read_template(src)
        corner = minimum(spec)
        def inside(cells):
            return {minus(p, corner):v for p,v in cells.items()
                    if all(i <= x < i+size for x,i,size in zip(p, corner, SIZE, strict=True))}
        local = inside(saved)
        previous = inside(original)
        if spec['key'] in ('scales', 'dyers', 'spillway'):
            check(template == local and data == inside(entities), src)
        else:
            check(local == previous, 'Neighbour changed: '+spec['key'])
        print(spec['key'], 'changed positions',sum(local.get(x) != previous.get(x) for x in local.keys() | previous.keys()))
        walk_turns(room, template)
        walk_turns(room, local)
        check_clip(HERE/placement['clipboard'], template, data, SIZE, (0,0,0), (27,8,27))
    check_pack(SAVE/'resources.zip')
    if jar:
        check_jar(jar, plan['placements'])
    print('PASS', len(sums), 'hashes, eight schematics, six v1 rooms, four geometric rotations, two packs')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--jar', type=Path)
    verify(parser.parse_args().jar)
