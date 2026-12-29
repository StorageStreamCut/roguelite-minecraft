"""Validate the editable models against the runtime export with standard Python."""
import base64
import json
from pathlib import Path
import struct

root = Path(__file__).resolve().parents[1]
src = root / 'art/figures'
assets = root / 'src/main/resources/assets/lastcitadel'
mesh = assets / 'figures'
skin = assets / 'textures/entity'


def check(path):
    name = path.stem
    project = json.loads(path.read_text())
    model = json.loads((mesh / (name+'.json')).read_text())
    atlas = (skin / (name+'.png')).read_bytes()
    assert project['meta']['model_format'] == 'modded_entity'
    assert project['resolution'] == dict(width=128,height=128)
    assert struct.unpack('>II',atlas[16:24]) == (128,128)
    assert base64.b64decode(project['textures'][0]['source'].split(',')[1]) == atlas
    cubes = {cube['uuid']:cube for cube in project['elements']}
    assert len(cubes) == len(project['elements'])
    assert set(model) == {group['name'] for group in project['outliner']}
    occupied = set()
    for group in project['outliner']:
        joint = model[group['name']]
        px,py,pz = joint['pivot']
        assert group['origin'] == [-px,24-py,pz]
        for ref,box in zip(group['children'],joint['boxes'],strict=True):
            cube = cubes.pop(ref)
            x,y,z,w,h,d,u,v = box
            assert cube['origin'] == group['origin']
            assert cube['uv_offset'] == [u,v] and cube['box_uv']
            assert min(w,h,d)>0 and min(u,v)>=0 and u+2*(w+d)<=128 and v+d+h<=128
            rect = {(i,j) for i in range(u,u+2*(w+d)) for j in range(v,v+d+h)}
            assert not rect.intersection(occupied)
            occupied.update(rect)
            corners = [-px-x-w,24-py-y-h,pz+z,-px-x,24-py-y,pz+z+d]
            assert all(abs(a-b)<.0001 for a,b in zip(cube['from']+cube['to'],corners,strict=True))
    assert not cubes
    return len(project['elements'])


if __name__ == '__main__':
    projects = sorted(src.glob('*.bbmodel'))
    names = {p.stem for p in projects}
    assert names and names == {p.stem for p in mesh.glob('*.json')} == {p.stem for p in skin.glob('*.png')}
    count = sum(check(p) for p in projects)
    print(f'{len(names)} models, {count} cubes. Pivots, UV regions, atlases and bounds match.')
