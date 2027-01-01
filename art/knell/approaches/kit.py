"""Package the approved lighting and the four review rooms without running the editor."""
import argparse
from hashlib import sha256
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[3]
EDITION = 'art/knell/approaches/'
NOON = 'art/knell/noon/'
ALBUM = 'docs/handoff/knell/approaches/'
JAR = ROOT / 'build/knell-approaches/libs/lastcitadel-0.1.0-br02-approaches.jar'
TITLE = 'BR02-Approaches'
DELIVERY = 'd8c332ef0973ebdc952da14f1cdcc66de2806761'
SHOTS = '67db985eca9d248211fce87c5acb3a9c50cdf1a2'
MANIFEST_SHA = '665f22c4ba554c82e0b9bbb2814553b730e58f7d816b285077f4c43e421b10bc'


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)


def sha(data):
    return sha256(data).hexdigest()


def export_files():
    # Keep the original root-relative NBT paths AND the workshop-relative pack and schematics.
    # Restrict the source tree to tracked, published files. Never copy a client directory.
    parts = [EDITION, ALBUM, 'art/knell/paper/cuts', NOON + 'java', NOON + 'resources',
             NOON + 'preview.gradle', NOON + 'shader', NOON + 'shaderpacks', NOON + 'squall.mjs',
             NOON + 'modrinth.json', NOON + 'capture-options.txt', NOON + 'iris.properties',
             NOON + 'sodium-options.json', 'art/copper_star/pixels.mjs', 'art/copper_star/compass.mjs',
             'art/copper_star/homeward.mjs', 'art/tidewatch/paint.mjs']
    if git('status', '--porcelain', '--', *parts):
        raise ValueError('Commit the gallery and export before labelling the review ZIP')
    revision = git('rev-list', '-1', 'HEAD', '--', *parts).decode().strip()
    # On Windows, autocrlf=false alone still allows native CRLF in text=auto files.
    blob = git('-c', 'core.autocrlf=input', 'archive', '--format=zip', revision, '--', *parts)
    with ZipFile(io.BytesIO(blob)) as archive:
        source = {p: archive.read(p) for p in archive.namelist() if not p.endswith('/')}

    sums = EDITION + 'SHA256SUMS'
    if source[sums] != git('show', DELIVERY + ':' + sums):
        raise ValueError('Source checksums differ from the v1 delivery')
    files = {sums: source[sums]}
    for line in source[sums].decode().splitlines():
        digest, name = line.split('  ', 1)
        if sha(source[name]) != digest:
            raise ValueError('Source checksum mismatch for ' + name)
        files[name] = source[name]
        if name.startswith(EDITION + 'world/'):
            files['profile/saves/' + name.removeprefix(EDITION + 'world/')] = source[name]
        elif name.startswith(EDITION + 'vanilla/'):
            files[name.removeprefix(EDITION)] = source[name]
        elif name.startswith(NOON + 'shaderpacks/'):
            files['profile/' + name.removeprefix(NOON)] = source[name]

    for name in source:
        if name.startswith((NOON, 'art/knell/paper/cuts/', 'art/copper_star/', 'art/tidewatch/')):
            files[name] = source[name]
        elif name.startswith(ALBUM + 'frames/') and name.endswith('.webp'):
            files[name.removeprefix(ALBUM)] = source[name]
    for name in ('sources.json', 'originals.sha256', 'story.json'):
        files['frames/' + name] = source[ALBUM + name]

    manifest = source[EDITION + 'manifest.json']
    if sha(manifest) != MANIFEST_SHA:
        raise ValueError('The original manifest must remain byte-identical')
    doc = json.loads(manifest)
    workshop = doc['workshop']
    blueprints = [{'name': room['structure'].split('/')[-1],
                   **{k: v for k, v in room.items() if k != 'structure'}} for room in doc['rooms']]
    if doc['schema'] != 1 or blueprints != json.loads(files[EDITION + 'blueprints.json']):
        raise ValueError('Check the v1 catalogue fragment')
    files['packs/LastCitadel-BR02-Streets-1.1.zip'] = files[EDITION + workshop['resourcePack']]
    files['README.txt'] = source[EDITION + 'kit.txt']
    files['A-R06.txt'] = source[EDITION + 'A-R06.txt']
    url = 'https://github.com/StorageStreamCut/roguelite-minecraft/tree/'
    files['SOURCE.txt'] = (
        'Last Citadel / B-R02 / Minecraft 1.21.1 / NeoForge 21.1.269 / Java 21\n'
        f'Album and kit   {url}{revision}/{ALBUM}\n'
        f'Original v1     {url}{DELIVERY}/{EDITION}\n'
        f'Minecraft WebP  {url}{SHOTS}/{ALBUM}frames\n'
        f'Grey Noon       {url}{DELIVERY}/{NOON}\n'
        f'Instructions    {url}{revision}/{EDITION}README.md\n'
    ).encode()
    return files, workshop


def add_jar(files, workshop, jar):
    subprocess.run([sys.executable, ROOT / 'tools/verify_jar.py', jar], check=True, cwd=ROOT)
    data = jar.read_bytes()
    with ZipFile(io.BytesIO(data)) as mod:
        if any(s in name for name in mod.namelist()
               for s in ('.jar', '/ApproachSitting', '/KnellDesk', '/core/instance/Plans')):
            raise ValueError('Unexpected dependency or dev-only class in the preview')
        for cls in ('client/combat/KnellSky', 'gameplay/KnellMaterials'):
            mod.getinfo('dev/lastcitadel/' + cls + '.class')
        for tile in workshop['placements']:
            name = tile['nbt']
            if (sha(files[name]) != tile['sha256']
                    or mod.read(name.removeprefix(EDITION + 'resources/')) != files[name]):
                raise ValueError('Preview and export differ for ' + name)
            if EDITION + tile['clipboard'] not in files:
                raise ValueError('Missing ' + tile['clipboard'])
        for name in files:
            if name.startswith(NOON + 'resources/') and mod.read(name.removeprefix(NOON + 'resources/')) != files[name]:
                raise ValueError('Check Grey Noon resources in the preview JAR: ' + name)
    files['profile/mods/' + jar.name] = data


def write_kit(target, files):
    files['SHA256SUMS'] = ''.join(f'{sha(data)}  {name}\n' for name, data in sorted(files.items())).encode()
    with ZipFile(target, 'x') as out:
        for name, data in sorted(files.items()):
            item = ZipInfo(TITLE + '/' + name, date_time=(2027, 1, 1, 0, 0, 0))
            item.create_system = 3
            item.external_attr = 0o100644 << 16
            out.writestr(item, data, compress_type=ZIP_DEFLATED)
    with ZipFile(target) as check:
        if len(check.namelist()) != len(files):
            raise ValueError('Unexpected archive entry count')
        for name, data in files.items():
            if check.read(TITLE + '/' + name) != data:
                raise ValueError('Archive differs at ' + name)


def build(directory, jar):
    directory.mkdir(parents=True, exist_ok=True)
    names = (TITLE + '.html', TITLE + '.zip')
    for name in names:
        if (directory / name).exists():
            raise FileExistsError('Keep existing reviews intact. Choose a new directory.')
    files, workshop = export_files()
    add_jar(files, workshop, jar.resolve())
    with tempfile.TemporaryDirectory(dir=directory) as folder:
        staging = Path(folder)
        subprocess.run([sys.executable, ROOT / ALBUM / 'album.py', staging / names[0]], check=True)
        files[names[0]] = (staging / names[0]).read_bytes()
        write_kit(staging / names[1], files)
        for name in names:
            target = directory / name
            with target.open('xb') as dest, (staging / name).open('rb') as src:
                shutil.copyfileobj(src, dest)
        archive = directory / names[1]
        print(archive, len(files), 'files,', archive.stat().st_size, 'bytes, SHA-256', sha(archive.read_bytes()))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', nargs='?', default=ROOT / 'build', type=Path)
    parser.add_argument('--jar', type=Path, default=JAR)
    args = parser.parse_args()
    build(args.directory.resolve(), args.jar)
