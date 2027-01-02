"""Build the second review from the watchman's original dimensions, never its painted pixels."""
import base64
import json
from pathlib import Path
import sys
from PIL import Image

from enamel import face_art

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from forge import PIVOTS, design, net, uid, validate


def shapes():
    parts = {k: [(name, mat, bounds) for name, mat, bounds, _ in items]
             for k, items in design().items()}
    # Inset eye bed under the cast brow; the central bar still crosses the slit.
    changes = {
        'oculus': [-3.44, -5.09, -3.68, 7, 2, 1],
        'brow': [-4.05, -5.82, -4.72, 8, 1, 2],
        'nasal': [-.5, -5.65, -4.91, 1, 4, 1],
        'broken_arch': [-4.08, -.34, -.22, 9, 11, 1],
        'selvedge': [-4.35, .26, .27, 1, 12, 1],
        'torn_fly': [-3.26, 10.34, .23, 2, 4, 1],
        'fork': [-1.05, 10.13, .34, 3, 6, 1],
        'long_fly': [1.83, 10.47, .5, 3, 8, 1],
    }
    for key, group in parts.items():
        parts[key] = [(name, mat, changes.get(name, bounds)) for name, mat, bounds in group]
    parts['cloak'] += [
        # Raised ridges at three different depths and a staggered cut to the hem.
        ('pleat', 'cloth', [-2.87, 1.32, .64, 1, 11, 1]),
        ('gather', 'cloth', [-2.66, .09, .32, 5, 2, 1]),
        # Turn the embroidered rib over the cuirass as the torso twists on contact.
        # Both edges land on the cloth's quarter-unit stitch grid.
        ('fold_return', 'cloth', [.92, 1.66, -.14, 3, 10, 2]),
        ('crest_fold', 'cloth', [.72, 7.84, .49, 1, 7, 1]),
        ('tail_crease', 'cloth', [3.08, 11.7, .71, 1, 6, 1]),
        ('fray', 'lining', [-1.92, 10.04, -.03, 1, 3, 1]),
        ('short_tail', 'cloth', [-.79, 15.71, .19, 1, 2, 1]),
    ]
    parts['body'] += [('keel', 'iron', [-.54, 3.01, -2.87, 1, 3, 1])]
    return parts


def build():
    parts = shapes()
    atlas = Image.new('RGBA', (512,512))
    mesh = {k: dict(pivot=p, boxes=[]) for k,p in PIVOTS.items()}
    # Box UV has a virtual pixel per unit. Each virtual pixel is now 4x4 texels.
    rows = []
    todo = [(k, n, m, b) for k, boxes in parts.items() for n,m,b in boxes]
    for joint, name, material, bounds in sorted(todo, key=lambda item: -sum(item[3][4:6])):
        w,h,d = bounds[3:6]
        width, height = 2*(w+d), h+d
        row = next((r for r in rows if r[0]+width <= 128), None)
        if row is None:
            row = [0, sum(r[2]+1 for r in rows), height]
            rows.append(row)
        u,v = row[:2]
        assert v+height <= 128, name
        row[0] += width+1
        bounds.extend((u,v))
        for face, (dx,dy,fw,fh) in net(w,h,d).items():
            paint = face_art(joint,name,material,bounds,face,fw*4,fh*4)
            assert paint.size == (fw*4,fh*4)
            atlas.paste(paint, (4*(u+dx),4*(v+dy)))
    groups, elements = [], []
    for joint, items in parts.items():
        px,py,pz = PIVOTS[joint]
        origin = [-px,24-py,pz]
        group = dict(name=joint, origin=origin, uuid=uid(joint), children=[], isOpen=False)
        groups.append(group)
        for name, _, bounds in items:
            x,y,z,w,h,d,u,v = bounds
            mesh[joint]['boxes'].append(bounds)
            start = [round(-px-x-w,3),round(24-py-y-h,3),round(pz+z,3)]
            ref = uid(joint+'/'+name)
            group['children'].append(ref)
            elements.append({'name':name, 'from':start, 'to':[round(a+b,3) for a,b in zip(start,(w,h,d))],
                             'origin':origin, 'type':'cube', 'box_uv':True, 'uv_offset':[u,v], 'uuid':ref,
                             'faces':{f:{'texture':0} for f in ('north','south','east','west','up','down')}})
    validate(mesh)
    png = ROOT/'export/textures/entity/soldier.png'
    output = ROOT/'export/figures/soldier.json'
    for d in (png.parent, output.parent):
        d.mkdir(parents=True,exist_ok=True)
    atlas.save(png)
    texture = dict(name='soldier.png', id='0', uuid=uid('texture'), mode='bitmap', uv_width=128, uv_height=128,
                   source='data:image/png;base64,'+base64.b64encode(png.read_bytes()).decode('ascii'))
    bb = dict(meta=dict(format_version='4.10',model_format='modded_entity',box_uv=True),
              name='soldier',resolution=dict(width=128,height=128),elements=elements,outliner=groups,textures=[texture])
    for path,obj in ((output,mesh),(ROOT/'soldier.bbmodel',bb)):
        path.write_bytes((json.dumps(obj,separators=(',',':'))+'\n').encode())


if __name__ == '__main__':
    build()
