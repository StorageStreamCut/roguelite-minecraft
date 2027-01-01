"""Assemble the B-R02 offline gallery from the published frames. No Minecraft session required."""
import argparse
import base64
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCENES = HERE.parents[3] / 'art/knell/approaches'
LABELS = {'mint': 'Бронзовый сундук', 'assay': 'Серебряный сундук',
          'regalia': 'Золотой сундук', 'keel': 'Прилавок без NPC'}


def read(path):
    return path.read_text(encoding='utf-8-sig')


def xyz(value):
    return [value[k] for k in 'xyz']


def catalog():
    """Join the story, camera trace and v1 markers without duplicating them in the viewer."""
    story = json.loads(read(HERE / 'story.json'))
    manifest = json.loads(read(SCENES / 'manifest.json'))
    sources = json.loads(read(HERE / 'sources.json'))
    cameras = {k: v for source in sources.values() for k, v in source['captured'].items()}
    planner = {line.split()[0]: line.split() for s in sources.values() for line in s['planner']
               if line.split()[0] in story}
    anchor = xyz(manifest['workshop']['roomAnchor'])
    courts = []
    for tile, room in zip(manifest['workshop']['placements'], manifest['rooms'], strict=True):
        key = tile['key']
        text = story[key]
        if tile['structure'] != room['structure'] or tile['rotation'] != 0:
            raise ValueError(f'Check atlas placement for {key}')

        def offsets(kind):
            return [[a - b for a, b in zip(xyz(m['at']), anchor)]
                    for m in room['markers'] if m['type'] == kind]

        def route(points):
            # The editor's paper uses x, z, [height above street].
            return [[x, more[0] if more else 0, z] for x, z, *more in points]

        start, = offsets('SPAWN')
        goal, = offsets(room['role'])
        guards = offsets('ENEMY')
        paths = [route(text[field]) for field in ('route', 'other') if field in text]
        if (len(guards) != tile['guards'] or paths[0][0] != start or
                any(p[-1] != goal or p[0] not in paths[0] for p in paths)):
            raise ValueError(f'Route or guards disagree with manifest for {key}')
        center = [a + b for a, b in zip(xyz(tile['min']), anchor)]
        atlas = 'atlas_' + key
        time, x, y, z, yaw, pitch, fov = cameras[atlas]['camera']
        if (x, z, yaw, pitch) != (center[0] + .5, center[2] + .5, 180, 90):
            raise ValueError(f'Expected a centred, north-up overhead camera for {key}')
        shots = text['shots']
        # First two plates are the review pair. The unaltered route follows.
        pair = ('wide_guard_' + key, 'wide_hall' if key == 'keel' else 'wide_prize_' + key)
        by_name = {s[0]: s for s in shots}
        ordered = [by_name[k] for k in pair] + [s for s in shots if s[0] not in pair]
        ordered.append([atlas, 'План', text['story']])
        if len(ordered) != 8 or ordered[2][0] != key + '_gate':
            raise ValueError(f'Expected eight frames for {key}')
        frames = []
        for name, title, caption in ordered:
            data = cameras[name]
            _, *pose, angle = data['camera']
            frames.append(dict(id=name, title=title, caption=caption, pixels=data['pixels'],
                               fov=angle, tp='/tp @s ' + ' '.join(f'{v:g}' for v in pose)))
        frames[-1]['eyeY'] = y + 1.62  # standing player, looking straight down
        seed, stage = map(int, planner[key][-2:])
        courts.append(dict(key=key, title=tile['title'], type=text['type'], station=LABELS[key],
                           seed=seed, stage=stage, guards=guards, goal=goal, paths=paths, frames=frames,
                           street=center[1]))
    ids = [frame['id'] for court in courts for frame in court['frames']]
    expected = {p.stem for p in (HERE / 'frames').glob('*.webp')}
    if (len(courts) != 4 or len(ids) != len(set(ids)) or set(ids) != expected or set(ids) != cameras.keys()):
        raise ValueError('Check the four courts, published WebP files and camera trace')
    return courts


def build():
    courts = catalog()
    images = {}
    for c in courts:
        for f in c['frames']:
            data = (HERE / 'frames' / (f['id'] + '.webp')).read_bytes()
            if data[:4] != b'RIFF' or data[8:12] != b'WEBP':
                raise ValueError(f"Bad frame {f['id']}")
            images[f['id']] = 'data:image/webp;base64,' + base64.b64encode(data).decode('ascii')
    page = read(HERE / 'album.html.in')
    meta = json.dumps(courts, ensure_ascii=False, separators=(',', ':')).replace('<', r'\u003c')
    for tag, value in [('STYLE', read(HERE / 'album.css')), ('COURTS', meta),
                       ('SCRIPT', read(HERE / 'album.js')),
                       ('FRAMES', json.dumps(images, separators=(',', ':')))]:
        token = '{{' + tag + '}}'
        if page.count(token) != 1:
            raise ValueError(f'Missing or repeated {token}')
        page = page.replace(token, value)
    return page.encode('utf-8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out', type=Path, help='New standalone .html file')
    path = parser.parse_args().out
    data = build()
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as file:
        file.write(data)
    print(path, len(data), hashlib.sha256(data).hexdigest())
