"""The Dyers' Watch, Grey Noon. Run with Python 3.12 + Pillow from any directory.

Java ModelPart coordinates: +y down, -z forward, 16 units/block. Each paint
string is a face viewed from outside, one character per texel, / starts a row.
No random noise, resampling, external models or textures.
"""
import base64
import json
import uuid
from itertools import combinations
from pathlib import Path

from PIL import Image, ImageColor


ROOT = Path(__file__).resolve().parent
JSON = ROOT / 'export/figures/soldier.json'
PNG = ROOT / 'export/textures/entity/soldier.png'
BB = ROOT / 'soldier.bbmodel'
PIVOTS = dict(body=[0, 0, 0], head=[0, 0, 0], right=[-6, 2, 0], left=[6, 2, 0],
              step_r=[-2, 12, 0], step_l=[2, 12, 0], cloak=[0, 1, 2.4])


def ramp(keys, values):
    return dict(zip(keys, (ImageColor.getrgb('#' + c) for c in values.split()), strict=True))


INK = {
    **ramp('0123456789', '100f19 191b27 252935 303847 414e60 56677a 75899a 9babaf bed0cb e3e6d4'),
    **ramp('abcdefg', '311722 481b28 642331 852c38 a83d41 c6594d d47c5e'),  # madder
    **ramp('hijklmn', '201821 36232a 51312e 704236 935834 b77745 ce9360'),  # leather / oxide
    **ramp('pqrst', '60402e 946433 c08a47 e0b76b f7d68b'),                 # beaten brass
    **ramp('XYZ', 'ae391a ff830d ffe487'),                                # embers
}
MATERIALS = dict(iron='1234567', black='0123445', silver='2345678', brass='ipqqrst',
                 hide='hiijklm', cloth='aabcdef', lining='haabbcd', mail='0112233')


def net(w, h, d):
    """(x, y, width, height) in the box-UV island, no mirroring."""
    return dict(W=(0, d, d, h), N=(d, d, w, h), E=(w+d, d, d, h),
                S=(w+2*d, d, w, h), U=(d, 0, w, d), D=(w+d, 0, w, d))


def enamel(material, face, x, y, w, h):
    """Base tones for returns and edges. Lit bevel, broad facet, undercut."""
    if face == 'D':
        value = 1 if y == 0 else 0
    elif face == 'U':
        value = 5 if y == h-1 else 4 if x < w/2 else 3
    elif material in ('cloth', 'lining'):
        value = (3, 4, 3, 2, 2, 3, 4, 4, 3)[(x + y//5) % 9]
        value += (y == 0) - (y >= h-1) - (y >= h-3 and h > 5)
    elif material == 'mail':
        value = (1, 1, 3, 2)[(x + 2*(y//2)) % 4] + (y % 2)
    else:
        value = 3 if x < w/2 else 2
        if w >= 3 and x in (0, w-1):
            value += 1
        if y == 0:
            value += 1
        elif y == h-1:
            value -= 2
        elif y == h-2 and h >= 4:
            value += 1
    return MATERIALS[material][value]


def design():
    parts = {name: [] for name in PIVOTS}

    def box(joint, name, material, x, y, z, w, h, d, **paint):
        assert all(type(v) is int and v > 0 for v in (w, h, d))
        regions = net(w, h, d)
        for face, strokes in paint.items():
            fw, fh = regions[face][2:]
            rows = strokes.split('/')
            assert len(rows) == fh and all(len(row) == fw for row in rows), (name, face, fw, fh, rows)
        parts[joint].append((name, material, [x, y, z, w, h, d], paint))

    # The cowl flares over the chest. A baldric runs under it to the right hip.
    b = 'body'
    box(b, 'gambeson', 'mail', -3.43, 0, -2, 7, 12, 4,
        N='1111111/1223221/1222321/2112122/2312122/2232221/2221121/3222122/2122121/1121211/3322322/2112111')
    box(b, 'keel_cuirass', 'iron', -4, 1.28, -2.56, 8, 5, 5,
        N='11121111/423332jk/55464jk1/3467jk24/123kj123',
        S='23334322/45555443/34543213/23432113/11222111')
    box(b, 'plackart', 'black', -3.58, 5.93, -2.77, 7, 2, 5,
        N='65kj564/jkj3322', W='54445/21222', E='45445/22211')
    box(b, 'fauld', 'iron', -3.64, 7.58, -2.38, 7, 2, 5, N='kj35445/ih12222')
    box(b, 'baldric_end', 'hide', -3.87, 7.46, -2.94, 2, 3, 1, N='jl/rp/ji')
    box(b, 'girdle', 'hide', -3.95, 9.07, -2.69, 8, 2, 5,
        N='kkjllkkj/ihjiqiqi', S='kjjkkjkj/iiqiiiqi', E='kjjkk/iiqii', W='jjkkj/iqiii')
    box(b, 'buckle', 'brass', -1.24, 9.17, -3.11, 3, 2, 1, N='tsr/qhp')
    box(b, 'purse', 'hide', -3.79, 9.85, -3.24, 2, 3, 2, N='lk/ir/ji')
    box(b, 'neck_wrap', 'cloth', -3.89, -.48, -3.06, 8, 2, 6,
        N='cddcbbcd/deefedcb', S='bbcddedd/deedcbcc', W='bccdde/edddcb', E='ddedcc/bccded')
    box(b, 'cowl', 'cloth', -3.65, .91, -3.37, 7, 2, 2, N='dcbddee/bdeedcb')
    box(b, 'fold', 'cloth', -3.46, 2.39, -3.09, 4, 1, 1, N='cddb')
    box(b, 'lozenge_clasp', 'brass', 1.64, .56, -3.63, 2, 2, 1, N='ts/rp')

    # Sallet. The narrow bridge stands proud of both the eye slit and the bevor.
    j = 'head'
    box(j, 'coif', 'mail', -3.5, -6.39, -3.27, 7, 6, 7,
        S='1112111/2332222/3433344/2222323/3422343/2222112')
    box(j, 'sallet', 'iron', -4, -7.41, -3.93, 8, 2, 8,
        N='55667544/34456333', S='46655445/23444333',
        W='45567544/33444332', E='5466544k/343332kj')
    box(j, 'skull', 'iron', -3, -8.13, -2.85, 6, 1, 6, N='567654',
        U='344443/444554/455554/555544/566554/566654')
    box(j, 'brow', 'iron', -4.05, -5.82, -4.58, 8, 1, 2, N='76544356', W='46', E='53')
    box(j, 'oculus', 'mail', -3.44, -5.09, -3.98, 7, 2, 1,
        N='0000000/0YZ0ZY0', W='0/0', E='0/0')
    box(j, 'ventail', 'iron', -3.55, -3.22, -4.39, 7, 2, 2,
        N='4526264/2014102', W='44/23', E='43/32')
    box(j, 'bevor', 'black', -2.51, -1.49, -4.06, 5, 1, 2, N='24542')
    box(j, 'nasal', 'iron', -.5, -5.65, -4.79, 1, 4, 1, N='7/5/6/4', E='4/2/2/3', W='5/3/3/4')
    for s, side in [(-1, 'W'), (1, 'E')]:
        box(j, 'cheek_'+side, 'black', s*3.61-.5, -5.53, -3.53, 1, 5, 6,
            N='4/1/2/4/2', **{side: '456554/332343/3s2343/432342/211121' if s < 0
                             else '455654/343233/3432s3/243234/121112'})
    box(j, 'nape', 'iron', -3.6, -4.17, 2.48, 7, 3, 2, S='3456544/2334333/4545543')
    box(j, 'comb_socket', 'black', -.97, -8.55, -3.19, 2, 2, 7,
        W='454rr54/3322322', E='45rr454/2232233', N='rq/33')
    box(j, 'comb_lead', 'cloth', -.56, -9.57, -2.44, 1, 2, 4,
        W='cdee/abcc', E='eedc/ccba')
    box(j, 'broken_tooth', 'cloth', -.47, -10.28, -.68, 1, 2, 2, W='de/bc', E='ed/cb')
    box(j, 'comb_tail', 'cloth', -.65, -9.21, 1.21, 1, 2, 4, W='bded/abcc', E='dedb/ccba')
    box(j, 'frayed_end', 'lining', -.58, -8.38, 4.53, 1, 3, 1, S='d/c/a')

    # Small cap on the sword side, tall laminated bell on the other. Shoulders
    # are seated on their sockets; all the projections move with their arms.
    for s, arm, leg in [(-1, 'right', 'step_r'), (1, 'left', 'step_l')]:
        box(arm, 'sleeve', 'mail', -1.5, -1.5, -1.5, 3, 11, 3)
        box(arm, 'armpit', 'lining', -1.5-s*.76, -.94, -1.44, 3, 3, 3)
        box(arm, 'bracer', 'black', -2+s*.17, 3.36, -1.96, 4, 3, 4,
            N='4564/2342/3543', W='4454/3422/4532', E='4544/2243/2354')
        box(arm, 'wrist', 'hide', -1.55, 6.07, -1.78, 3, 1, 4, N='klj', W='jrkj', E='jkrj')
        box(arm, 'glove', 'hide', -2+s*.08, 6.77, -2.08, 4, 3, 4,
            N='kllj/ikji/jikh', W='jjkk/klkj/ihih', E='kkjj/jklk/hihi', S='jjkj/iklj/iiih')
        box(arm, 'knuckles', 'iron', s*1.93-.5, 7.15, -1.73, 1, 2, 3, W='565/232', E='655/232')

        box(leg, 'hose', 'mail', -1.5, -.57, -1.46, 3, 10, 3)
        box(leg, 'tasset', 'black', -2+s*.11, -.38, -2.31, 4, 4, 4,
            N='4345/2323/4454/2121' if s > 0 else '5343/3232/4544/1212',
            W='4434/3221/4544/2111', E='4344/1223/4454/1112')
        box(leg, 'knee_strap', 'hide', -1.54, 3.41, -2.16, 3, 2, 4, W='klrj/ijih', E='jrlk/hiji')
        box(leg, 'greave', 'iron', -1.45, 5.16, -2.08, 3, 5, 4,
            N='343/364/253/253/132', W='2344/2334/1234/jjlk/1123', E='4432/4332/4321/kljj/3211')
        box(leg, 'poleyn', 'iron', -2+s*.16, 3.77, -2.5, 4, 2, 3,
            N='5764/3432' if s > 0 else '4675/2343', W='436/232', E='634/232')
        box(leg, 'boot', 'hide', -2+s*.09, 9, -3, 4, 3, 5,
            N='4443/3222/1101', W='lkjjj/jiijk/11101', E='jjjkl/kjiij/10111', S='kjjk/ijji/1111',
            U='jjji/ijik/kllk/3434/4554')

    box('right', 'cap', 'iron', -2.21, -2.41, -2.54, 4, 3, 5,
        N='5654/4433/2322', W='55665/3344q/23233', E='45544/33333/22222')
    box('right', 'rerebrace', 'black', -2.43, .25, -2.29, 4, 2, 5,
        N='4554/3212', W='54654/32222', S='5444/2323')
    box('left', 'bell', 'iron', -1.68, -2.47, -2.94, 5, 3, 6,
        N='55677/34456/23434', E='765654/5444k3/334kj3', S='66555/54433/43322')
    box('left', 'mantle', 'iron', -1.31, -3.89, -2.45, 4, 2, 5,
        N='5675/3444', E='66554/45433', S='5654/3433')
    box('left', 'standing_rim', 'black', -.94, -4.7, -2.08, 1, 3, 4,
        N='r/4/3', E='srrq/4334/3223', W='qrrs/3433/3223')
    box('left', 'lame_upper', 'black', -1.46, .16, -2.63, 5, 2, 6,
        N='45564/22332', E='565543/334322', S='46554/23322')
    box('left', 'lame_lower', 'iron', -1.28, 1.78, -2.39, 4, 2, 5,
        N='4565/2332', E='45564/23232')

    # Chisel-backed falchion. The ferrule, guard and blade overlap the tang.
    a = 'right'
    box(a, 'tang', 'hide', -.5, 7.5, -4.27, 1, 1, 8, W='jkkjjkjk', E='kjkjjkkj')
    box(a, 'pommel', 'brass', -1.03, 7.08, 2.87, 2, 2, 2, S='sr/qp')
    box(a, 'quillon', 'black', -.98, 5.04, -4.41, 2, 6, 1, W='6/4/r/q/3/4', E='5/4/r/q/3/4',
        N='65/43/sq/rp/32/43')
    box(a, 'hook', 'brass', -.56, 10.62, -4.23, 1, 1, 2, E='rq', W='qr')
    box(a, 'blade', 'silver', -.45, 6.42, -13.12, 1, 3, 9,
        E='44555434q/5566744k3/878876765', W='q43455544/3k4476655/567678878', N='5/6/7', S='3/3/5')
    box(a, 'belly', 'silver', -.57, 9.08, -13.73, 1, 1, 4, W='6788', E='8876', N='8')
    box(a, 'chipped_point', 'silver', -.4, 6.27, -14.83, 1, 3, 2,
        E='44/56/76', W='44/65/67', N='4/5/7')
    box(a, 'point', 'silver', -.53, 6.56, -16, 1, 2, 2, N='5/8', E='55/87', W='55/78')

    # The split arch is stitched into the back panel. The right pier is broken;
    # the shorter tails and missing hem follow the same diagonal as the strap.
    c = 'cloak'
    box(c, 'broken_arch', 'cloth', -4.08, -.34, -.22, 9, 13, 1,
        S='cddccbcdc/deedbccde/cddcrbcdd/dbcsqbccd/dcrcbcscd/crccbbcrd/cqdcabcqc/bscbrcbcd/bqccrpbrc/brdcbbcqk/pqrccbrqp/cccbacbcd/bcababbcb')
    box(c, 'selvedge', 'cloth', -4.35, .26, .17, 1, 10, 1, S='e/e/d/d/c/d/c/d/c/b')
    box(c, 'torn_fly', 'cloth', -3.26, 12.34, .23, 2, 2, 1, S='cd/ab')
    box(c, 'fork', 'cloth', -1.05, 12.13, .34, 3, 4, 1, S='dcb/dcb/cba/aba')
    box(c, 'long_fly', 'cloth', 1.83, 12.47, .5, 3, 6, 1, S='bcd/cdd/cdc/bcc/bcb/bab')
    box(c, 'rag', 'lining', 3.67, 18.16, .83, 1, 2, 1, S='c/b')
    box(c, 'rag_inner', 'lining', 1.92, 18.25, .75, 1, 1, 1, S='b')
    return parts


def validate(mesh):
    """Check joint integrity in rest space, including contacts across pivots."""
    assert {j: node['pivot'] for j, node in mesh.items()} == PIVOTS
    world = {}
    occupied = set()
    for joint, node in mesh.items():
        assert node['boxes']
        for index, row in enumerate(node['boxes']):
            x, y, z, w, h, d, u, v = row
            assert all(type(n) is int for n in (w, h, d, u, v)) and min(w, h, d) > 0
            assert min(u, v) >= 0 and u+2*(w+d) <= 128 and v+h+d <= 128
            for i in range(u, u+2*(w+d)):
                for k in range(v, v+h+d):
                    assert (i, k) not in occupied
                    occupied.add((i, k))
            world[joint, index] = [(p+a, p+a+n) for p, a, n in zip(node['pivot'], (x, y, z), (w, h, d))]
    for leg in ('step_l', 'step_r'):
        boxes = mesh[leg]['boxes']
        assert max(row[1]+row[4] for row in boxes) == 12
        assert min(row[2] for row in boxes) == -3 and max(row[2]+row[5] for row in boxes) == 2
    assert min(row[2] for row in mesh['right']['boxes']) == -16
    graph = {key: set() for key in world}
    for i, j in combinations(world, 2):
        pair = list(zip(world[i], world[j]))
        overlap = [min(a[1], b[1])-max(a[0], b[0]) for a, b in pair]
        for axis, (a, b) in enumerate(pair):
            if all(n > 1e-6 for k, n in enumerate(overlap) if k != axis):
                assert min(abs(l-r) for l, r in zip(a, b)) > .025, ('coplanar', i, j, axis)
        if min(overlap) > 1e-6:
            graph[i].add(j)
            graph[j].add(i)
    # Every piece has a path to the joint through actual solid intersections.
    for part in (*PIVOTS, None):
        required = {key for key in world if part is None or key[0] == part}
        seen = set()
        queue = [min(required)]
        while queue:
            key = queue.pop()
            seen.add(key)
            queue.extend((required & graph[key])-seen)
        assert seen == required, ('unattached', required-seen)
    print(f'{len(world)} boxes, {len(world)*12} tris; {len(occupied)} / 16384 UV cells reserved')


def uid(name):
    return str(uuid.uuid5(uuid.NAMESPACE_URL, 'lastcitadel/soldier/dyers-watch/' + name))


def build():
    parts = design()
    atlas = Image.new('RGBA', (128, 128))
    mesh = {k: dict(pivot=p, boxes=[]) for k, p in PIVOTS.items()}
    # Tallest first; leave a one-texel gutter between islands, including rows.
    rows = []
    pieces = [piece for group in parts.values() for piece in group]
    for name, material, bounds, paint in sorted(pieces, key=lambda r: -sum(r[2][4:6])):
        w, h, d = bounds[3:6]
        width, height = 2*(w+d), h+d
        row = next((r for r in rows if r[0]+width <= 128), None)
        if row is None:
            row = [0, sum(r[2]+1 for r in rows), height]
            rows.append(row)
        u, v = row[:2]
        assert v + height <= 128, name
        row[0] += width+1
        bounds.extend([u, v])
        for face, (dx, dy, fw, fh) in net(w, h, d).items():
            pattern = paint.get(face, '').split('/')
            for y in range(fh):
                for x in range(fw):
                    ink = pattern[y][x] if face in paint else enamel(material, face, x, y, fw, fh)
                    atlas.putpixel((u+dx+x, v+dy+y), INK[ink])
    elements, groups = [], []
    for joint, pieces in parts.items():
        px, py, pz = PIVOTS[joint]
        origin = [-px, 24-py, pz]
        children = []
        groups.append(dict(name=joint, origin=origin, uuid=uid(joint), children=children, isOpen=False))
        for name, _, bounds, _ in pieces:
            mesh[joint]['boxes'].append(bounds)
            x, y, z, w, h, d, u, v = bounds
            start = [round(-px-x-w, 3), round(24-py-y-h, 3), round(pz+z, 3)]
            end = [round(a+n, 3) for a, n in zip(start, (w, h, d))]
            ref = uid(joint+'/'+name)
            children.append(ref)
            elements.append({'name': name, 'from': start, 'to': end, 'origin': origin,
                             'type': 'cube', 'box_uv': True, 'uv_offset': [u, v], 'uuid': ref,
                             'faces': {f: {'texture': 0} for f in ('north', 'south', 'east', 'west', 'up', 'down')}})
    validate(mesh)
    assert len({e['uuid'] for e in elements}) == len(elements)
    for folder in (PNG.parent, JSON.parent):
        folder.mkdir(parents=True, exist_ok=True)
    atlas.save(PNG)
    data = base64.b64encode(PNG.read_bytes()).decode('ascii')
    project = dict(meta=dict(format_version='4.10', model_format='modded_entity', box_uv=True),
                   name='soldier', resolution=dict(width=128, height=128), elements=elements, outliner=groups,
                   textures=[dict(name='soldier.png', id='0', uuid=uid('texture'), mode='bitmap',
                                  source='data:image/png;base64,'+data)])
    for path, obj in ((JSON, mesh), (BB, project)):
        path.write_text(json.dumps(obj, separators=(',', ':'))+'\n', encoding='utf-8', newline='\n')
        assert json.loads(path.read_bytes()) == obj
    print('Wrote:', JSON, PNG, BB, sep='\n')


if __name__ == '__main__':
    build()
