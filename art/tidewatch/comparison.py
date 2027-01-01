"""Paired, uncropped Minecraft photographs. The portable comparison has no remote dependencies."""
from argparse import ArgumentParser
import base64
import json
from pathlib import Path

from photos import HERE, GALLERY, cameras, metadata

COMPARE = GALLERY / 'compare'
PHASES = ('before', 'after')
PERIODS = {'day': 5400, 'night': 17500}


def selection():
    poses = cameras(HERE / 'views/finishes.shots')
    for key, pose in poses.items():
        name, period = key.rsplit('_', 1)
        if pose[0] != PERIODS[period]:
            raise ValueError(f'Bad time of day at {name}')
        for other in PERIODS:
            if poses[name + '_' + other][1:] != pose[1:]:
                raise ValueError(f'Camera moved between captures of {name}')
    return poses


def export(before, after, out):
    from PIL import Image
    if before.resolve() == after.resolve():
        raise ValueError('Two distinct capture sessions required')
    poses = selection()
    for folder in (before, after):
        recorded = cameras(folder / 'views.shots')
        for key, pose in poses.items():
            if recorded.get(key) != pose or not (folder / (key + '.png')).is_file():
                raise ValueError(f'No matching capture for {key} in {folder}')
    for directory in (*PHASES, 'thumb'):
        (out / directory).mkdir(exist_ok=True, parents=True)
    for folder, phase in zip((before, after), PHASES):
        for key in poses:
            with Image.open(folder / (key + '.png')) as image:
                if image.size != (1920, 1080):
                    raise ValueError(f'Expected the original 1920 × 1080 frame for {key}')
                frame = image.convert('RGB')
            name = key + '.webp'
            frame.save(out / phase / name, 'WEBP', method=4, quality=89)
            if phase == 'after':
                small = frame.resize((256, 144), Image.Resampling.LANCZOS)
                small.save(out / 'thumb' / name, 'WEBP', method=4, quality=77)
        print(f'{phase} · {len(poses)} frames')
    (out / 'cameras.js').write_text(metadata(poses), encoding='utf-8')


def album():
    def read(name):
        return (COMPARE / name).read_text(encoding='utf-8')

    poses = selection()
    if metadata(poses) != read('cameras.js'):
        raise ValueError('Recapture the comparison cameras before building the kit')
    html = read('index.html').replace('<link rel="stylesheet" href="compare.css">',
                                      '<style>\n' + read('compare.css') + '</style>')
    for js in ['catalog.js', 'cameras.js', 'compare.js']:
        html = html.replace(f'<script src="{js}"></script>', '<script>\n' + read(js) + '</script>')
    data = {}
    for folder in (*PHASES, 'thumb'):
        for name in poses:
            path = folder + '/' + name
            data[path] = base64.b64encode((COMPARE / (path + '.webp')).read_bytes()).decode('ascii')
    # Parse the embedded frames once. Only the open scene and its small contact strip are decoded.
    payload = '<script id="photos" type="application/json">' + json.dumps(data, separators=(',', ':')) + '</script>'
    return html.replace('<!-- embedded photos -->', payload).encode('utf-8')


if __name__ == '__main__':
    args = ArgumentParser(description=__doc__)
    args.add_argument('before', type=Path)
    args.add_argument('after', type=Path)
    args.add_argument('--out', type=Path, default=COMPARE)
    opt = args.parse_args()
    export(opt.before, opt.after, opt.out)
