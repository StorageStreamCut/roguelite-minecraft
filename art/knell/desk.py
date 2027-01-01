"""Expand the recorded brush strokes into ordinary Creative commands. No game code imports this."""
from pathlib import Path
import json
from functools import lru_cache
from math import prod
import nbtlib

DIR = Path(__file__).resolve().parent
SHEETS = DIR / 'paper'
ROOT = DIR.parents[1]
DATA = ROOT / 'src/main/resources/data/lastcitadel/structure'
ROUTE = json.loads((DIR/'route.json').read_text(encoding='utf-8'))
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
    if key.startswith('k:'):
        key = 'lastcitadel:knell_' + key[2:]
    elif key.startswith('i:'):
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
                if key.startswith(('@','&','%','!')):
                    if start != end or len(rest)>1:
                        raise ValueError('Place a single stamp at an anchor')
                    angle = (yaw + ('NESW'.index(rest[0]) if rest else 0))%4
                    if key.startswith('@'):
                        yield from strokes(SHEETS/'cuts'/(key[1:]+'.draw'), start, angle, (*stack,path))
                    else:
                        group = {'&':'architecture','%':'props','!':'ruins'}[key[0]]
                        yield ('place template lastcitadel:'+group+'/'+key[1:],start,start,TURNS[angle])
                elif not rest or rest == ['keep']:
                    yield (material(key,yaw), start, end, ''.join(rest))
                else:
                    raise ValueError(f'Unknown option {rest}')
            except ValueError as ex:
                raise ValueError(f'{path.name}:{line_no} {place}: {ex}') from ex


@lru_cache(maxsize=None)
def far_corner(key):
    rel = key.split(':',1)[1]
    return tuple(int(q)-1 for q in nbtlib.load(DATA/(rel+'.nbt'))['size'])


def xyz(pos):
    return ' '.join(map(str,pos))


def minimum(room):
    return turn(-27,-8,-27,room['centre'],0)


def command(centre, key, start, end, suffix):
    if key.startswith('place '):
        end = turn(*far_corner(key),start,TURNS.index(suffix))
    for x,y,z in (start,end):
        if not (-27<=x<=27 and -8<=y<=39 and -27<=z<=27):
            raise ValueError(f'Outside room at {x} {y} {z}: {key} {start} {end}')
    a,b = [turn(*point,centre,0) for point in (start,end)]
    if key.startswith('place '):
        return f'{key} {xyz(a)} {suffix}'.rstrip()
    if a==b:
        return f'setblock {xyz(a)} {key} {suffix}'.rstrip()
    lo,hi = zip(*[(min(i,j),max(i,j)) for i,j in zip(a,b)])
    if prod(j-i+1 for i,j in zip(lo,hi))>32768:
        raise ValueError(f'Fill too large: {lo}, {hi}')
    return f'fill {xyz(lo)} {xyz(hi)} {key} {suffix}'.rstrip()


def record(selection):
    lines=[]
    for room in ROUTE:
        if room['key'] not in selection:
            continue
        path=SHEETS/(room['key']+'.draw')
        lines.append('# '+path.stem)
        first=len(lines)
        for stroke in strokes(path):
            lines.append(command(room['centre'],*stroke))
        print(path.name,len(lines)-first,'strokes')
    return lines


if __name__ == '__main__':
    commands=record([p.stem for p in SHEETS.glob('*.draw')])
    print(len(commands),'lines, including sheet headers')
