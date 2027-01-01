"""Assemble the B-R01 review kit from the checked-in world and an already built mod."""
from argparse import ArgumentParser
import base64
import hashlib
import io
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

import comparison
from pack import PACK, pack
from photos import HERE, GALLERY, cameras, metadata

PROJECT = HERE.parents[1]
RES = PROJECT / 'src/main/resources'
NAME = 'LastCitadel-BR01'
JAR = PROJECT / 'build/libs/lastcitadel-0.1.0.jar'
STRUCT = 'data/lastcitadel/structure/'
ASSETS = 'assets/lastcitadel/'
TEMPLATE = STRUCT + 'citadel/tidewatch.nbt'
FILES = ('level.dat', 'icon.png', *(f'region/r.{x}.{z}.mca' for x in (-1, 0) for z in (-1, 0)))


def resources():
    """Only material used for building the island. Never walk a client or a user's saves folder."""
    for prefix in ('blockstates', 'models/block', 'textures/block', 'textures/entity/classes',
                   'figures/classes', 'lang'):
        for file in sorted((RES / ASSETS / prefix).rglob('*')):
            if file.suffix in {'.json', '.obj', '.mtl', '.png', '.mcmeta'}:
                yield file
    for block in sorted((RES / ASSETS / 'blockstates').glob('*.json')):
        model = RES / ASSETS / 'models/item' / block.name
        if model.is_file():
            yield model
    for group in ('architecture', 'props', 'citadel'):
        yield from sorted((RES / STRUCT / group).rglob('*.nbt'))


def verify(jar, files):
    with ZipFile(jar) as mod:
        if any('/workshop/' in p or p.endswith(('.bbmodel', '.draw', '.schem')) for p in mod.namelist()):
            raise ValueError('Found editing files in the release jar.')
        for name in ('Tidewatch', 'Tidewatch$HarbourLantern', 'CitadelProps'):
            mod.getinfo('dev/lastcitadel/gameplay/' + name + '.class')
        for file in [*files, RES / STRUCT / 'kingdom/court.nbt']:
            member = file.relative_to(RES).as_posix()
            actual, expected = mod.read(member), file.read_bytes()
            if file.suffix in {'.json', '.obj', '.mtl', '.mcmeta'}:
                actual, expected = actual.replace(b'\r\n', b'\n'), expected.replace(b'\r\n', b'\n')
            if actual != expected:
                raise ValueError(f'Build the jar with the current {member}')
        for sign in json.loads((HERE / 'enamel.json').read_text(encoding='utf-8')):
            mod.getinfo(ASSETS + 'blockstates/tide_way_' + sign + '.json')
            mod.getinfo(ASSETS + 'textures/block/tide/way_' + sign + '.png')
        mod.getinfo(TEMPLATE)


def workshop(out, jar, textures):
    files = list(resources())
    verify(jar, files)
    manifest = json.loads((HERE / 'manifest.json').read_text(encoding='utf-8'))
    if (HERE / manifest['workshop']['structureNbt']).resolve() != RES / TEMPLATE:
        raise ValueError('Check the NBT link in manifest.json')
    # The editor subtree mirrors repository paths, so the manifest and source artwork still resolve.
    editor = [HERE / name for name in ('manifest.json', 'markers.txt', 'enamel.json',
                                       'tidewatch.schem', 'substitutions.json', 'views/finishes.shots',
                                       'pack.py', 'pack/pack.mcmeta', 'refinish.py', 'save.py', 'desk.py')]
    editor.extend(HERE / part['file'] for part in manifest['workshop']['parts'])
    for pattern in ('drawings/**/*.draw', 'models/*.bbmodel', '*.mjs', 'finishes/*.mjs',
                    'pack/assets/**/*.png', 'pack/assets/**/*.png.mcmeta'):
        editor.extend(sorted(HERE.glob(pattern)))
    editor.extend(HERE.parent / 'copper_star' / file for file in (
        'pixels.mjs', 'compass.mjs', 'homeward.mjs', 'manifest.json'))
    with ZipFile(out, 'w', ZIP_DEFLATED) as z:
        z.write(HERE / 'INSTALL.txt', 'INSTALL.txt')
        z.write(jar, 'mods/' + JAR.name)
        z.writestr('resourcepacks/' + PACK, textures)
        notes = (HERE / 'README.md').read_text(encoding='utf-8')
        # Keep links to the repository-only tools and the other save out of the portable copy.
        summary = notes.split('## Привязка для A', 1)[1].split('## Повторная съёмка', 1)[0]
        z.writestr('editor/art/tidewatch/README.md', '# ' + NAME + '\n\n' +
                   '[Общий NBT](' + manifest['workshop']['structureNbt'] +
                   ') · [Схема](tidewatch.schem) · [Модели](models) · [Чертежи](drawings)' +
                   ' · [Материалы](finishes) · [Камеры](views/finishes.shots)\n\n' +
                   '## Привязка для A' + summary)
        z.writestr('editor/positions.txt', positions(manifest))
        for file in FILES:
            z.write(HERE / 'world' / NAME / file, f'saves/{NAME}/{file}')
        for file in editor + files:
            z.write(file, 'editor/' + file.relative_to(PROJECT).as_posix())


def positions(manifest):
    origin = manifest['workshop']['origin']
    rows = ['# Type/tag  x y z  facing']
    for mark in manifest['template']['markers']:
        key = mark['type'] + ('/' + mark['tag'] if mark['tag'] else '')
        pos = ' '.join(str(origin[a] + mark['at'][a]) for a in 'xyz')
        rows.append(f"{key}  {pos}  {manifest['workshop']['markerFacing'][key]}")
    return '\n'.join(rows) + '\n'


def layout(out):
    folder = NAME + '-Layout'
    with ZipFile(out, 'w', ZIP_DEFLATED) as z:
        z.write(HERE / 'vanilla/INSTALL.txt', 'INSTALL.txt')
        for file in FILES:
            z.write(HERE / 'vanilla' / folder / file, f'saves/{folder}/{file}')
        z.write(HERE / 'vanilla/tidewatch-layout.schem', 'editor/tidewatch-layout.schem')
        # Absolute working positions, without a pointer to a modded template.
        manifest = json.loads((HERE / 'manifest.json').read_text(encoding='utf-8'))
        z.writestr('editor/positions.txt', positions(manifest))


def album():
    def read(name):
        return (GALLERY / name).read_text(encoding='utf-8')

    frames = cameras(HERE / 'views/review.shots')
    if metadata(frames) != read('cameras.js'):
        raise ValueError('Update the gallery with photos.py for this set of cameras')
    html = read('index.html').replace('<link rel="stylesheet" href="album.css">',
                                      '<style>\n' + read('album.css') + '</style>')
    for js in ['catalog.js', 'cameras.js', 'album.js']:
        html = html.replace(f'<script src="{js}"></script>', '<script>\n' + read(js) + '</script>')
    # Store only the curated images. The viewer decodes one scene at a time without a network.
    data = {id_: base64.b64encode((GALLERY / 'views' / (id_ + '.webp')).read_bytes()).decode('ascii')
            for id_ in frames}
    html = html.replace('</head>', '<script>window.packed=' + json.dumps(data) + ';</script>\n</head>')
    return html.encode('utf-8')


def assemble(target, jar, include_original=False):
    target.mkdir(exist_ok=True, parents=True)
    textures = pack()
    jobs = {NAME + '.zip': lambda out: workshop(out, jar, textures),
            NAME + '-Layout.zip': layout, PACK: lambda out: out.write(textures),
            NAME + '-Compare.html': lambda out: out.write(comparison.album())}
    if include_original:
        jobs[NAME + '-Original.html'] = lambda out: out.write(album())
    if any((target / name).exists() for name in (*jobs, 'SHA256SUMS.txt')):
        raise FileExistsError('Choose a new output directory to keep the previous review intact.')
    sums = []
    for name, make in jobs.items():
        buffer = io.BytesIO()
        make(buffer)
        content = buffer.getbuffer()
        with (target / name).open('xb') as f:
            f.write(content)
        sums.append(hashlib.sha256(content).hexdigest() + '  ' + name)
        print(name, len(content))
    (target / 'SHA256SUMS.txt').write_text('\n'.join(sums) + '\n', encoding='utf-8')


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--jar', type=Path, default=JAR)
    parser.add_argument('--out', type=Path, default=PROJECT / 'build' / NAME)
    parser.add_argument('--include-original', action='store_true',
                        help='Also export the first review album with the older materials')
    args = parser.parse_args()
    assemble(args.out, args.jar, args.include_original)
