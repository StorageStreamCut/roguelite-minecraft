"""Collect verified screenshots from the five closed B-R02 sessions, with no retouching."""
from pathlib import Path
import hashlib
import json
import re

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
EDITION = ROOT/'art/knell/noon'
FRAMES = HERE/'frames'
SESSIONS = ROOT/'.tools/br02'
SHADER = 'LastCitadel-GreyNoon-0.2.zip'


def digest(path):
    with path.open('rb') as file:
        return hashlib.file_digest(file, 'sha256').hexdigest()


def shots(path):
    return {t[0]: list(map(float, t[1:])) for line in path.read_text(encoding='utf-8-sig').splitlines()
            if (t := line.split()) and not t[0].startswith('#')}


def collect():
    if FRAMES.exists():
        raise FileExistsError('Archive the existing frames first')
    cameras = shots(EDITION/'comparison.shots')
    checksum = {}
    files = {}
    report = {}
    options = (EDITION/'capture-options.txt').read_text(encoding='utf-8')
    iris = (EDITION/'iris.properties').read_text(encoding='utf-8').splitlines()
    for name in ('oldplain', 'oldlight01', 'press01', 'patina01', 'noon01'):
        path = SESSIONS/name
        log = (SESSIONS/(name+'.log')).read_text(encoding='utf-8-sig', errors='replace')
        if ('BUILD SUCCESSFUL' not in log or 'All dimensions are saved' not in log or 'KNELL skipped' in log
                or '/ERROR]' in log or '/FATAL]' in log or 'Missing textures in model' in log):
            raise ValueError(f'Check the {name} logs')
        if (path/'options.txt').read_text(encoding='utf-8') != options:
            raise ValueError(f'Changed client settings for {name}')
        active = name in ('oldlight01', 'noon01')
        before = name in ('oldplain', 'oldlight01')
        mods = set(p.name for p in (path/'mods').glob('*.jar'))
        if active:
            lock = json.loads((EDITION/'modrinth.json').read_text(encoding='utf-8'))
            if (f'Using shaderpack: {SHADER}' not in log or 'Profile: grey_noon (+0 options' not in log
                    or digest(path/'shaderpacks'/SHADER) != digest(EDITION/'shaderpacks'/SHADER)
                    or mods != {lock[k]['file'] for k in ('iris','sodium')}):
                raise ValueError(f'Check installed shader profile for {name}')
            for key in ('iris', 'sodium'):
                mod = lock[key]
                if hashlib.sha512((path/'mods'/mod['file']).read_bytes()).hexdigest() != mod['sha512']:
                    raise ValueError(f'Unpinned client file: {key}')
            props = (path/'config/iris.properties').read_text(encoding='utf-8').splitlines()
            if sorted(iris) != sorted(line for line in props if line and not line.startswith('#')):
                raise ValueError('Different Iris options')
            if digest(path/'config/sodium-options.json') != digest(EDITION/'sodium-options.json'):
                raise ValueError('Different Sodium settings')
        elif mods or 'Using shaderpack:' in log:
            raise ValueError('Plain views must not use a shader loader')
        raw = shots(path/'views.shots')
        traces = {key: [int(time), *map(float, pos.split(', '))]
                  for key, pos, time in re.findall(r'KNELL frame (\w+) \(([^)]+)\) time=(\d+)', log)}
        views, tiles = map(int, re.search(r'KNELL saved\. Views=(\d+) tiles=(\d+)', log).groups())
        if len(raw) != len(traces) or views != len(traces):
            raise ValueError('Incomplete session: '+name)
        pack = next((path/'resourcepacks').glob('*.zip'))
        paper = (path/'paper.mcfunction').read_text(encoding='utf-8').splitlines()
        rec = report[name] = dict(views=views, exports=tiles, shader=active, captured=[],
                                  creativeCommands=sum(bool(s) and not s.startswith('#') for s in paper),
                                  resourcePackSHA256=digest(pack), logSHA256=digest(SESSIONS/(name+'.log')),
                                  warnings=log.count('/WARN]'))
        for key, params in raw.items():
            if params[:4] != traces.get(key):
                raise ValueError(f'Unconfirmed camera {name}/{key}')
            if key not in cameras:
                continue
            if params != cameras[key]:
                raise ValueError(f'Different framing: {name}/{key}')
            label = '-'.join([key, 'shader' if active else 'plain', 'before' if before else 'after'])
            if label in files:
                raise ValueError(f'Duplicate {label}')
            image = path/(key+'.png')
            with Image.open(image) as frame:
                if frame.size != (1920, 1080) or frame.format != 'PNG':
                    raise ValueError(f'Check {image}')
                frame.verify()
            files[label] = image
            rec['captured'].append(label)
            checksum[name+'/'+image.name] = digest(image)
    if len(files) != 12:
        raise ValueError('Need three scenes × two rendering modes × two states')
    for paths in (('oldplain', 'oldlight01'), ('press01', 'patina01', 'noon01')):
        if len({report[p]['resourcePackSHA256'] for p in paths}) != 1:
            raise ValueError('Unexpected pack change between light modes')
    FRAMES.mkdir(parents=True)
    for label, src in sorted(files.items()):
        with Image.open(src) as frame:
            # One conversion for review. No crop, resizing or colour adjustments.
            frame.save(FRAMES/(label+'.webp'), 'WEBP', quality=94, method=5)
    (HERE/'sources.json').write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8', newline='\n')
    (HERE/'originals.sha256').write_text(''.join(f'{v}  {k}\n' for k,v in sorted(checksum.items())),
                                          encoding='utf-8', newline='\n')
    print(len(files), 'verified views', sum(p.stat().st_size for p in FRAMES.glob('*.webp')), 'bytes')


if __name__ == '__main__':
    collect()
