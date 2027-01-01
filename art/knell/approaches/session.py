"""Mount four hand-drawn sheets on the existing Knell Creative desk. No runtime generator."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import sys
import tempfile

HERE = Path(__file__).resolve().parent
KNELL = HERE.parent
NOON = KNELL/'noon'
sys.path.insert(0, str(KNELL))
import desk
from studio import WORK, NAME, PACK, new_world
from noon.paper.retouch import SURFACES, TIMBER

SCENES = json.loads((HERE/'rooms.json').read_text(encoding='utf-8'))
KEYS = [s['key'] for s in SCENES]
PACK_SOURCE = NOON/'world'/NAME/'resources.zip'
PACK_HASH = 'cc2a599826fe1391f4caacfad33eb19f8ddd323ff81fd03b6bd24b4cbd234654'
SHADER = 'LastCitadel-GreyNoon-0.2.zip'
SURFACE = {desk.material('k:'+s, 0): desk.material('k:ruin_'+out, 0) for s, out in SURFACES.items()}
SURFACE.update({desk.material(s, 0): desk.material('k:ruin_'+out, 0) for s, out in TIMBER.items()})


def sheets(key):
    """Reuse the approved brush library and finish table. Each cut and placement has an author."""
    previous = desk.SHEETS
    with tempfile.TemporaryDirectory() as tmp:
        desk.SHEETS = Path(tmp)
        cuts = desk.SHEETS/'cuts'
        cuts.mkdir()
        try:
            for library in (KNELL/'paper/cuts', HERE/'paper/cuts'):
                for src in library.glob('*.draw'):
                    if (cuts/src.name).exists():
                        raise ValueError(f'Name clashes with an earlier drawing: {src.name}')
                    shutil.copyfile(src, cuts/src.name)
            for block, a, b, mode in desk.strokes(HERE/'paper'/(key+'.draw')):
                yield SURFACE.get(block, block), a, b, mode
        finally:
            desk.SHEETS = previous


def paper(selection):
    strokes, exports = [], []
    for scene in SCENES:
        key = scene['key']
        if key in selection:
            strokes.append('# '+key)
            strokes.extend(desk.command(scene['centre'], *s) for s in sheets(key))
            exports.append(f'knell_{key} {desk.xyz(desk.minimum(scene))}')
    return strokes, exports


def prepare(session, selection, views, loaders):
    if not re.fullmatch('[a-z0-9_-]+', session):
        raise ValueError('Specify a new short session name')
    root = WORK/session
    if root.exists():
        raise FileExistsError(root)
    if hashlib.sha256(PACK_SOURCE.read_bytes()).hexdigest() != PACK_HASH:
        raise ValueError('Check the approved Streets 1.1 pack')
    commands, exports = paper(selection)
    cameras = selection if views == 'review' else [views]
    shots = '\n'.join((HERE/(view+'.shots')).read_text(encoding='utf-8') for view in cameras)
    incoming = {}
    if loaders:
        profile = json.loads((NOON/'modrinth.json').read_text(encoding='utf-8'))
        for mod in ('iris', 'sodium'):
            expected = profile[mod]
            src = Path(loaders)/expected['file']
            if hashlib.sha512(src.read_bytes()).hexdigest() != expected['sha512']:
                raise ValueError(src)
            incoming['mods/'+src.name] = src
        incoming['shaderpacks/'+SHADER] = NOON/'shaderpacks'/SHADER
        for file in ('iris.properties', 'sodium-options.json'):
            incoming['config/'+file] = NOON/file
    root.mkdir(exist_ok=False, parents=True)
    new_world(root/'saves'/NAME)
    # The historic filename is fixed by KnellDesk and capture-options.txt.
    incoming['resourcepacks/'+PACK] = PACK_SOURCE
    for target, src in incoming.items():
        dest = root/target
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dest)
    for name, lines in (('paper.mcfunction', commands), ('exports.txt', exports)):
        (root/name).write_text(''.join(line+'\n' for line in lines),encoding='utf-8')
    (root/'views.shots').write_text(shots, encoding='utf-8')
    print(root, len(commands), 'Creative strokes,', len(exports), 'tiles')


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('session')
    cli.add_argument('--views', default='review')
    cli.add_argument('--sheets', nargs='+', choices=KEYS, default=KEYS)
    cli.add_argument('--loaders', type=Path, help='Directory with both approved client preview files')
    args = cli.parse_args()
    prepare(args.session, args.sheets, args.views, args.loaders)
