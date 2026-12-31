"""Expand the recorded brush strokes into ordinary Creative commands. No game code imports this."""
from pathlib import Path
import argparse

DIR = Path(__file__).resolve().parent
SHEETS = DIR / 'drawings'
FACES = ('north','east','south','west')
TURNS = ('','clockwise_90','180','counterclockwise_90')
NAMES = {'n':'north','e':'east','s':'south','w':'west'}


def span(spec):
    lo, _, hi = spec.partition('..')
    return int(lo), int(hi or lo)


def turn(x, y, z, pivot, rotation):
    for _ in range(rotation):
        x, z = -z, x
    return x+pivot[0], y+pivot[1], z+pivot[2]


def material(name, yaw):
    key, _, props = name.partition('[')
    if key.startswith('i:'):
        key = 'lastcitadel:inn_' + key[2:]
    elif key.startswith('t:'):
        key = 'lastcitadel:tide_' + key[2:]
    elif key.startswith('c:'):
        key = 'lastcitadel:' + key[2:]
    elif ':' not in key:
        key = 'minecraft:' + key
    fields = []
    if props:
        if not props.endswith(']'):
            raise ValueError(name)
        for field in props[:-1].split(','):
            prop, _, value = field.partition('=')
            if prop in NAMES and not value:
                prop, value = 'facing', NAMES[prop]
            if value in FACES:
                value = FACES[(FACES.index(value)+yaw)%4]
            if prop == 'axis' and yaw % 2:
                value = {'x':'z','z':'x','y':'y'}[value]
            if prop in FACES:
                prop = FACES[(FACES.index(prop)+yaw)%4]
            if not value:
                raise ValueError(field)
            fields.append(prop+'='+value)
    return key + ('['+','.join(fields)+']' if fields else '')


def strokes(path, pivot=(0,0,0), yaw=0, stack=()):
    if path in stack:
        raise ValueError(f'Cycle in {path.name}')
    for line_no, source in enumerate(path.read_text(encoding='utf-8').splitlines(),1):
        content = source.partition('#')[0].strip()
        if not content:
            continue
        key, locations = content.split(maxsplit=1)
        for place in locations.split(';'):
            try:
                x, y, z, *rest = place.split()
                start, end = [turn(*point, pivot, yaw) for point in zip(span(x),span(y),span(z))]
                if key.startswith(('@','&','%')):
                    if start != end or len(rest)>1:
                        raise ValueError('Place a single stamp at an anchor')
                    angle = (yaw + ('NESW'.index(rest[0]) if rest else 0))%4
                    if key.startswith('@'):
                        yield from strokes(SHEETS/'stamps'/(key[1:]+'.draw'), start, angle, (*stack,path))
                    else:
                        group = 'architecture' if key.startswith('&') else 'props'
                        yield ('place template lastcitadel:'+group+'/'+key[1:],start,start,TURNS[angle])
                elif not rest or rest == ['keep']:
                    yield (material(key,yaw), start, end, ''.join(rest))
                else:
                    raise ValueError(f'Unknown option {rest}')
            except ValueError as ex:
                raise ValueError(f'{path.name}:{line_no} {place}: {ex}') from ex


def command(key, start, end, suffix):
    for x,y,z in (start,end):
        if not (-72 <= x <= 71 and 74 <= y <= 169 and -143 <= z <= 48):
            raise ValueError(f'Outside export volume: {key} {x} {y} {z}')
        if -23 <= x <= 23 and z>=1:
            raise ValueError(f'Inside approved inn: {key} {x} {y} {z}')
    lo, hi = zip(*[(min(a,b),max(a,b)) for a,b in zip(start,end)])
    if lo[0]<=23 and hi[0]>=-23 and hi[2]>=1:
        raise ValueError('Crosses approved inn')
    xyz = lambda pos: ' '.join(map(str,pos))
    if key.startswith('place '):
        return f'{key} {xyz(start)} {suffix}'.rstrip()
    if start==end:
        return f'setblock {xyz(start)} {key} {suffix}'.rstrip()
    n = (hi[0]-lo[0]+1)*(hi[1]-lo[1]+1)*(hi[2]-lo[2]+1)
    if n > 32768:
        raise ValueError(f'Fill too large: {lo}, {hi}')
    return f'fill {xyz(lo)} {xyz(hi)} {key} {suffix}'.rstrip()


def record(target, begin, end):
    selected = [p for p in sorted(SHEETS.glob('[0-9][0-9]_*.draw')) if begin<=int(p.name[:2])<=end]
    if not selected:
        raise ValueError('No sheets selected')
    lines = []
    for path in selected:
        lines.append('# '+path.stem)
        lines.extend(command(*stroke) for stroke in strokes(path))
    target.parent.mkdir(exist_ok=True,parents=True)
    target.write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(f'{len(selected)} sheets, {len(lines)-len(selected)} Creative commands -> {target}')


if __name__ == '__main__':
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('output', type=Path)
    args.add_argument('--first', type=int, default=1)
    args.add_argument('--last', type=int, default=99)
    cfg = args.parse_args()
    record(cfg.output,cfg.first,cfg.last)
