"""Package one explicit B-R02 preview, without client loaders, private profiles or logs."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ALBUM = ROOT/'docs/handoff/knell/noon'
NAME = 'LastCitadel-BR02-Streets'
JAR = ROOT/'build/knell-noon/libs/lastcitadel-0.1.0-br02-grey-noon.jar'
PREFIX = 'BR02-GreyNoon/'


def build(out, jar):
    with tempfile.TemporaryDirectory() as temp:
        album = Path(temp)/'BR02-GreyNoon.html'
        subprocess.run([sys.executable, ALBUM/'pack.py', album], check=True)
        files = {album.name: album.read_bytes()}
    revision = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    url = 'https://github.com/StorageStreamCut/roguelite-minecraft/tree/'+revision
    files['SOURCE.txt'] = (url+'/art/knell/noon\n'+url+'/docs/handoff/knell/noon\n'
                           +'Minecraft 1.21.1 / NeoForge 21.1.269 / Java 21 / LastCitadel 0.1.0 B-R02\n').encode()
    files['README.txt'] = (HERE/'kit.txt').read_bytes()
    files['profile/mods/'+jar.name] = jar.read_bytes()
    for rel in ['iris.properties','sodium-options.json','capture-options.txt','modrinth.json','comparison.shots']:
        files['settings/'+rel] = (HERE/rel).read_bytes()
    for rel in ['sources.json', 'originals.sha256']:
        files['settings/'+rel] = (ALBUM/rel).read_bytes()
    with zipfile.ZipFile(jar) as archive:
        if 'dev/lastcitadel/client/combat/KnellSky.class' not in archive.namelist():
            raise ValueError('Use the isolated preview JAR')

    world = HERE/'world'/NAME
    # Copy the published crop only. Never include playerdata, usercache, options or logs.
    checked = {path: h for h,path in (line.split('  ',1) for line in
               (HERE/'SHA256SUMS').read_text(encoding='utf-8').splitlines())}
    for path, digest in checked.items():
        p = ROOT/path
        data = p.read_bytes()
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(f'Checksum failed: {path}')
        if p.is_relative_to(world):
            files['profile/saves/LastCitadel-BR02-GreyNoon/'+p.relative_to(world).as_posix()] = data
        elif p.is_relative_to(HERE/'vanilla'):
            files[p.relative_to(HERE).as_posix()] = data
        elif p.is_relative_to(HERE/'schematics'):
            files['export/'+p.relative_to(HERE).as_posix()] = data
    shader = 'LastCitadel-GreyNoon-0.2.zip'
    files['profile/shaderpacks/'+shader] = (HERE/'shaderpacks'/shader).read_bytes()
    pack = 'LastCitadel-BR02-Streets-1.1.zip'
    files['packs/'+pack] = (world/'resources.zip').read_bytes()
    manifest = json.loads((HERE/'manifest.json').read_text(encoding='utf-8'))
    manifest['workshop']['resourcePack'] = '../packs/'+pack
    with zipfile.ZipFile(jar) as archive:
        for record in manifest['workshop']['placements']:
            p = ROOT/record['nbt']
            record['nbt'] = 'nbt/'+p.name
            data = p.read_bytes()
            if data != archive.read('data/lastcitadel/structure/kingdom/'+p.name):
                raise ValueError('JAR does not contain '+p.name)
            files['export/'+record['nbt']] = data
    files['export/manifest.json'] = (json.dumps(manifest, indent=2, ensure_ascii=False)+'\n').encode()
    for path in ('squall.mjs', 'modrinth.json'):
        files['source/art/knell/noon/'+path] = (HERE/path).read_bytes()
    for path in ('copper_star/pixels.mjs','copper_star/compass.mjs','copper_star/homeward.mjs','tidewatch/paint.mjs'):
        files['source/art/'+path] = (ROOT/'art'/path).read_bytes()
    for part in ('NOTICE.md', 'COPYING', 'weave.py', 'upper.glsl', 'lower.glsl', 'rain.glsl'):
        files['source/art/knell/noon/shader/'+part] = (HERE/'shader'/part).read_bytes()
    files['SHA256SUMS'] = ''.join(hashlib.sha256(data).hexdigest()+'  '+name+'\n'
                                  for name,data in sorted(files.items())).encode()
    out.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out, 'x') as outzip:
        for name, data in sorted(files.items()):
            item = zipfile.ZipInfo(PREFIX+name, date_time=(2027,1,1,0,0,0))
            item.create_system = 3
            outzip.writestr(item, data, compress_type=zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(out) as check:
        if check.testzip() is not None or len(files) != len(check.namelist()):
            raise ValueError('Archive verification failed')
    print(out, len(files), hashlib.sha256(out.read_bytes()).hexdigest())


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('out', type=Path, help='New ZIP outside the source tree')
    cli.add_argument('--jar', type=Path, default=JAR)
    args = cli.parse_args()
    build(args.out, args.jar)
