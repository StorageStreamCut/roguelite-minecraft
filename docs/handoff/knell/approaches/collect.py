"""Collect full game frames from the Creative world and the separate dev-only cast sitting."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import tempfile

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
EDITION = ROOT/'art/knell/approaches'
NOON = EDITION.parent/'noon'
WORK = ROOT/'.tools/br02'
SHADER = 'LastCitadel-GreyNoon-0.2.zip'


def read(path):
    return path.read_text(encoding='utf-8-sig')


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def shots(path):
    return {f[0]: list(map(float, f[1:])) for line in read(path).splitlines()
            if (f := line.split()) and not f[0].startswith('#')}


def collect(master, cast, out):
    if (HERE/'frames').exists():
        raise FileExistsError('Keep previous editions intact')
    story = json.loads(read(HERE/'story.json'))
    requested = {shot[0] for s in story.values() for shot in s['shots']} | {'atlas_'+k for k in story}
    cameras = {k:v for scene in [*story,'posing/stills'] for k,v in shots(EDITION/(scene+'.shots')).items()}
    report, sums, images = {}, {}, {}
    manifest = json.loads(read(EDITION/'manifest.json'))
    pack_hash = digest(EDITION/manifest['workshop']['resourcePack'])
    mods = json.loads(read(NOON/'modrinth.json'))
    for session in (master, cast):
        profile = WORK/session
        log = WORK/(session+'.log')
        trace = read(log)
        if ('BUILD SUCCESSFUL' not in trace or 'All dimensions are saved' not in trace or
                'Using shaderpack: '+SHADER not in trace or 'Profile: grey_noon (+0 options' not in trace or
                any(t in trace for t in ('/ERROR]', '/FATAL]', 'Missing textures in model'))):
            raise ValueError(f'Check {session} client log')
        if (read(profile/'options.txt') != read(NOON/'capture-options.txt')
                or digest(profile/'shaderpacks'/SHADER) != digest(NOON/'shaderpacks'/SHADER)
                or digest(next((profile/'resourcepacks').glob('*.zip'))) != pack_hash
                or {p.name for p in (profile/'mods').glob('*.jar')} != {mods[k]['file'] for k in ('iris','sodium')}):
            raise ValueError(f'Check {session} lighting, mods and world pack')
        for k in ('iris','sodium'):
            data = (profile/'mods'/mods[k]['file']).read_bytes()
            if hashlib.sha512(data).hexdigest() != mods[k]['sha512']:
                raise ValueError(k)
        export_count = 0 if session==cast else 4
        if session==master:
            for tile in manifest['workshop']['placements']:
                if digest(profile/'tiles'/Path(tile['nbt']).name) != tile['sha256']:
                    raise ValueError('Different Creative session')
        else:
            if digest(profile/'manifest.json') != digest(EDITION/'manifest.json'):
                raise ValueError('The preview and export disagree')
        raw = shots(profile/'views.shots')
        traces = {key: [int(time), *map(float, pos.split(', '))]
                  for key, pos, time in re.findall(r'KNELL frame (\w+) \(([^)]+)\) time=(\d+)', trace)}
        views, tiles = map(int, re.search(r'KNELL saved\. Views=(\d+) tiles=(\d+)',trace).groups())
        if views != len(traces) or tiles != export_count:
            raise ValueError('Incomplete session')
        rec = report[session] = dict(views=views, exports=tiles, shader=SHADER, resourcePackSHA256=pack_hash,
                                      logSHA256=digest(log), skipped=sorted(raw.keys()-traces.keys()),
                                      planner=[], captured={})
        if session==cast:
            rec['planner'] = re.findall(r'^APPROACH (.+)$',trace,re.M)
            if len(rec['planner']) != 11:
                raise ValueError('Missing A-R06 views')
        for key in sorted(requested & raw.keys()):
            if raw[key] != cameras[key] or raw[key][:4]!=traces.get(key) or key in images:
                raise ValueError(f'Camera trace missing or reused: {key}')
            src = profile/(key+'.png')
            sizes = (3072,2048) if key.startswith('atlas_') else (2560,1440) if key.startswith('wide_') else (1920,1080)
            with Image.open(src) as image:
                if image.format!='PNG' or image.size!=sizes:
                    raise ValueError(f'Unexpected image {src}')
                image.verify()
            images[key] = src
            sums[session+'/'+src.name] = digest(src)
            rec['captured'][key] = dict(camera=raw[key], pixels=sizes)
    if requested != images.keys():
        raise ValueError('Missing frames: '+str(requested-images.keys()))
    frames = out/'frames'
    frames.mkdir()
    for key, src in sorted(images.items()):
        with Image.open(src) as image:
            # One WebP encoding. No crop, resize, overlays, colour adjustments or compositing.
            image.save(frames/(key+'.webp'), 'WEBP', quality=92, method=5)
    (out/'sources.json').write_bytes((json.dumps(report,indent=2,ensure_ascii=False)+'\n').encode())
    (out/'originals.sha256').write_bytes(''.join(f'{v}  {k}\n' for k,v in sorted(sums.items())).encode())
    for item in out.iterdir():
        item.replace(HERE/item.name)
    print(len(images), 'Minecraft frames,',sum(p.stat().st_size for p in (HERE/'frames').iterdir()),'bytes')


if __name__ == '__main__':
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('creative')
    args.add_argument('cast')
    pair = args.parse_args()
    with tempfile.TemporaryDirectory(dir=HERE) as folder:
        collect(pair.creative,pair.cast,Path(folder))
