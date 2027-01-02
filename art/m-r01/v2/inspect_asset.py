"""Verify the painted net, pivot hierarchy, atlas and frozen sample stream."""
import base64
import hashlib
import json
from pathlib import Path
import sys
import numpy as np
from PIL import Image
import recast
from enamel import DEVICE

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import forge
import motion
import contact


def check_crest(model, data):
    """Attachment overlap is intentional; covering the embroidery is not."""
    cloak = model['cloak']
    x, y, _, width = cloak['boxes'][0][:4]
    row, col = np.nonzero(np.asarray(DEVICE))
    # Sample the face that actually carries each stitch, including raised folds.
    points = []
    for dx, dy in ((.5,.5),(.01,.01),(.99,.01),(.99,.99),(.01,.99)):
        u, v = x + width - (col+dx)/4, y + (row+dy)/4
        z = np.full_like(u, -np.inf)
        for a,b,c,w,h,d,*_ in cloak['boxes']:
            mask = (a <= u) & (u <= a+w) & (b <= v) & (v <= b+h)
            z[mask] = np.maximum(z[mask], c+d)
        assert np.isfinite(z).all()
        points.append(np.stack((u,v,z), axis=-1))
    j = data['joints'].index('cloak')
    clearance = np.inf
    for name, clip in data['clips'].items():
        # Check all stitch centres and, through the fastest twist, their corners.
        samples = np.concatenate(points) if name == 'attack' else points[0]
        _, axes, _ = contact.boxes(cloak, clip, j)
        offset = np.asarray(clip['frames'])[:,6*j:6*j+3] + cloak['pivot']
        world = samples @ axes + offset[:,None,:]
        centres, body_axes, half = contact.boxes(model['body'], clip, data['joints'].index('body'))
        inverse = body_axes.transpose(0,2,1)
        local = world @ inverse
        for centre, size in zip((centres @ inverse).transpose(1,0,2), half, strict=True):
            gap = (np.abs(local-centre[:,None,:])-size).max(axis=-1)
            frame, sample = np.unravel_index(gap.argmin(), gap.shape)
            stitch = sample % len(row)
            assert gap.min() > 0, ('buried crest', name, frame, col[stitch], row[stitch])
            clearance = min(clearance, gap.min())
    print(f'Crest: {len(row)} stitch sites, minimum sampled torso clearance {clearance:.4f}')


def check():
    assert hashlib.sha256(motion.OUTPUT.read_bytes().replace(b'\r\n', b'\n')).hexdigest() == \
        '0bb59405b0d59df51798bbff14353f227ae2cc493d1a2327a20be8d427191bfa'
    png = HERE / 'export/textures/entity/soldier.png'
    assert png.exists(), 'Missing v2 atlas'
    im = Image.open(png)
    assert im.size == (512, 512) and im.mode == 'RGBA'
    bb = json.loads((HERE/'soldier.bbmodel').read_bytes())
    assert bb['meta']['model_format'] == 'modded_entity' and bb['meta']['box_uv']
    assert bb['resolution'] == dict(width=128, height=128)
    texture, = bb['textures']
    assert (texture['uv_width'], texture['uv_height']) == (128, 128)
    assert base64.b64decode(bb['textures'][0]['source'].split(',')[1]) == png.read_bytes()
    cubes = {e['uuid']: e for e in bb['elements']}
    assert len(cubes) == len(bb['elements'])
    model_path = HERE/'export/figures/soldier.json'
    model = json.loads(model_path.read_bytes())
    forge.validate(model)
    assert [g['name'] for g in bb['outliner']] == list(motion.PIVOT)
    # A complete-looking .bbmodel and PNG can both be from an earlier paint pass.
    source = recast.shapes()
    face_count = pixels = 0
    for g in bb['outliner']:
        joint = model[g['name']]
        px, py, pz = joint['pivot']
        assert g['origin'] == [-px,24-py,pz]
        for key, row, design in zip(g['children'], joint['boxes'], source[g['name']], strict=True):
            cube = cubes.pop(key)
            name, material, bounds = design
            assert cube['name'] == name and row[:6] == bounds, ('stale geometry', name)
            assert len(cube['faces']) == 6 and all(f['texture'] == 0 for f in cube['faces'].values())
            x,y,z,w,h,d,u,v = row
            assert cube['origin'] == g['origin'] and cube['box_uv'] and cube['uv_offset'] == [u,v]
            corners = [-px-x-w,24-py-y-h,pz+z,-px-x,24-py-y,pz+z+d]
            assert max(abs(a-b) for a,b in zip(corners,cube['from']+cube['to'],strict=True)) < .00001
            for side, (dx,dy,fw,fh) in forge.net(w,h,d).items():
                i,j = 4*(u+dx),4*(v+dy)
                face = im.crop((i,j,i+fw*4,j+fh*4))
                assert face.getextrema()[3] == (255,255), cube['name']
                expected = recast.face_art(g['name'], name, material, bounds, side, fw*4, fh*4)
                assert face.convert('RGB').tobytes() == expected.tobytes(), ('stale paint', name, side)
                pixels += fw*fh*16
                face_count += 1
    assert not cubes
    print('Opaque face texels:', pixels, 'faces:', face_count, 'colours:',len(im.getcolors(512**2)))
    data = json.loads(motion.OUTPUT.read_bytes())
    check_crest(model, data)
    corners = motion.geometry(model_path)
    assert motion.bake(corners) == data, 'v2 changes baked movement'
    motion.audit(data, corners)
    contact.audit(HERE)


if __name__ == '__main__':
    check()
