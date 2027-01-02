"""D-M01 · The lock keeper. Rest geometry in sixteenths; front is -Z."""

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'tools/npc'))
import workshop as w
from brine import paint

KEY = 'drowned_jailer'
ATLAS = KEY + '.png'
EXPORT = HERE / 'export'


class Jailer(w.Figure):
    def __init__(self):
        self.name = KEY
        self.nodes, self.origins, self.show, self.parts = {}, {}, {}, []
        self.node('root', None, w.ZERO)
        self.node('torso', 'root', (0, 15.2, 0))
        self.node('chest', 'torso', (0, 21, -.25))
        self.node('head', 'chest', (0, 27.6, -3.3))
        self.node('belt', 'torso', (0, 16.3, 0))
        self.node('back', 'chest', (0, 25.8, 2.3))
        self.node('tails', 'torso', (0, 16.3, 2.45))


def legs(f, s, side):
    x = s * 2.12
    t, k = 'thigh_' + side, 'shin_' + side
    q = f.node(t, 'root', (x, 15.2, 0))
    q('breeches', x, 11.98, .04, 3.36, 6.94, 3.62, 'soot')
    q('knee fold', x, 9, -.05, 3.2, 1.76, 3.44, 'twill', rz=s * 5)
    q('front coat', x - s * .28, 12.83, -2.13, 3.42, 5.97, .61, 'twill', rx=4, rz=s * 3, north='seam')
    q('slit', x + s * .98, 11.91 + s * .59, -2.55, 1.32, 6.62, .29, 'ash', rz=s * 5, rx=5, north='tide')
    q('thread', x + s * 1.32, 9 + s * .59, -2.83, .44, 1.98, .18, 'ash', rz=s * 5)
    q('turned facing', x - s * 1.42, 13 + s * .42, -2.52, .52, 5.52, .2, 'braid', rz=s * 2)
    q('vent', x + s * 1.73, 12.54, .12, .61, 6.63, 4.69, 'ash', rz=s * 5, around='tide')
    q('split hem', x + s * 2.12, 9.47, .82, .46, 2.39, 1.58, 'twill', rz=s * 4)
    q = f.node(k, t, (x, 8.25, 0))
    q('knee', x, 8.11, -.02, 2.84, 2.04, 3.05, 'soot')
    q('puttee', x, 7.6, -.1, 3.08, 1.02, 3.22, 'wrap', rz=s * -7)
    for bone in ('shaft_', 'shoe_'):
        f.node(bone + side, k, (x, 1.75, 0))
    q = f.at('shaft_' + side)
    q('wader', x, 4.54, 0, 2.96, 5.3, 3.24, 'hide', north='lacing')
    q('rolled top', x, 6.64, -.02, 3.4, 1.24, 3.63, 'bark', rz=s * 4, around='rim')
    q('strap', x, 3.18, 0, 3.22, .79, 3.42, 'bark', rx=8)
    q('clasp', x + s * 1.62, 3.26, -.47, .32, .89, 1.28, 'brass', rx=8)
    q = f.at('shoe_' + side)
    q('heel', x, 1.46, -.19, 3.34, 2.18, 3.55, 'hide')
    q('vamp', x, 1.17, -2.21, 3.46, 1.52, 2.52, 'bark', rx=-7, around='rim')
    q('hobnails', x, .32, -.96, 3.57, .64, 5.37, 'tar', around='sole')


def coat(f):
    q = f.at('torso')
    q('wasted waist', 0, 18.49, -.02, 6.26, 6.82, 4.04, 'twill', rx=-4, north='seam')
    q('pelvis', 0, 15.4, 0, 7.35, 2.21, 4.45, 'soot')
    q = f.at('chest')
    q('ribcage', 0, 23.87, -1.16, 7.49, 6.99, 4.8, 'twill', rx=-16, north='buttons')
    q('crooked nape', -.29, 27.09, -.6, 8.53, 4.56, 5.5, 'soot', rz=-7, rx=-17)
    q('yoke', -.15, 27.72, -.62, 10.72, 2.84, 6.54, 'ash', rz=-8, rx=-8)
    q('right lapel', -3.17, 25.09, -3.8, 2.57, 5.34, .88, 'ash', rx=-14, rz=26, north='seam')
    q('left lapel', 3.56, 24.85, -3.65, 2.38, 5.77, .74, 'slate', rx=-15, rz=-18, north='tide')
    q('sling over ribs', -1.93, 23.24, -3.73, 1.55, 7.02, .51, 'bark', rx=-14, rz=37, north='harness')
    q('stud plate', -1.42, 22.49, -3.8, 1.92, 1.69, .31, 'iron', rx=-14, rz=37, north='plate')
    q('baldric', 2.35, 23.36, -3.62, .78, 6.03, .44, 'hide', rx=-15, rz=-36, north='harness')
    q = f.at('torso')
    q('cross belt', 1.27, 19.21, -2.6, 1.55, 5.21, .51, 'bark', rx=-9, rz=37, north='harness')
    q('tension strap', -1.01, 19.26, -2.71, .81, 5.43, .49, 'hide', rx=-11, rz=-39, north='harness')
    q('square hasp', .21, 20.46, -3.21, 1.74, 2.01, .41, 'brass', rz=-6, north='lock')
    q = f.at('belt')
    q('girdle', 0, 16.61, 0, 7.91, 1.93, 5.53, 'hide', around='harness')
    q('belt tongue', -1.38, 16.41, -2.93, 4.94, 1.08, .41, 'bark', rz=-4, north='harness')
    q('keeper', .68, 16.49, -3.19, 2.22, 1.74, .39, 'brass', rz=-4, north='plate')
    q('hanging strap', -1.08, 14.14, -2.95, .7, 4.02, .26, 'bark', rz=-8, rx=6, north='harness')
    q('purse', 3.58, 15.99, -1.85, 2.45, 3.44, 2.54, 'hide', rz=6, ry=-18)
    q('flap', 3.98, 16.52, -3, 2.52, 1.94, .48, 'bark', rz=6, ry=-18, north='flap')
    q('purse stud', 4.05, 16.13, -3.3, .5, .52, .28, 'brass', ry=-18)
    q = f.at('back')
    q('rain cape', -.28, 24.96, 2.08, 9.51, 7.28, 1.41, 'twill', rz=-6, rx=-10, south='gate')
    q('storm fold', -3.99, 23.9, 2.87, 2.54, 8.41, .73, 'ash', rz=-10, rx=-11, south='tide')
    q('wet cord', -2.91, 23.94, 3.14, .45, 7.82, .36, 'braid', rz=-9, rx=-11)
    q('outer fold', 3.47, 24.14, 2.81, 2.15, 6.28, .74, 'slate', rz=8, rx=-9, south='tide')
    q('shred', 2.84, 21.95, 3.23, .65, 5.69, .4, 'slate', rz=5, rx=-9)
    q('leather crosspiece', 0, 27.59, 2.77, 9.39, 1.12, .66, 'bark', rz=-7, south='harness')
    q('back buckle', .59, 27.54, 3.21, 2.16, 1.59, .27, 'brass', rz=-7, south='plate')
    q = f.at('tails')
    q('back apron', -.1, 13.77, 2.72, 7.95, 6.78, .86, 'soot', rx=-8, south='seam')
    for i, (x, length, width, tilt) in enumerate([(-3.17, 7.18, 2.6, -6), (-1.15, 10.22, 2.24, -4),
                                                  (.51, 8.48, 1.23, 1), (2.47, 6.77, 2.7, 11)]):
        z = 3.14 + length * .095 + (i % 2) * .32
        q('salt tail', x, 15.94 - length / 2, z, width, length, .44, ('slate', 'ash', 'twill', 'slate')[i],
          rz=tilt, rx=-12, south='tide')
        q('fray', x + .28, 16.12 - length, z + length * .097, width * .44, 2.21, .28, 'twill', rz=tilt, rx=-10)


def hood(f):
    q = f.at('head')
    # The face sits well inside a hood, with a solid shadow under the overhang.
    q('sack', 0, 31.3, -3.51, 6.92, 6.5, 5.52, 'slate', rx=5, rz=-3)
    q('sunken face', 0, 30.47, -5.87, 5.91, 5.39, 2.61, 'void', north='face')
    q('waterlogged crown', -.28, 34.21, -4.11, 7.39, 2.26, 6.75, 'ash', rx=-7, rz=-5, up='seam')
    q('overhang', -.15, 33.46, -7.08, 7.56, 1.54, 2.29, 'slate', rz=-5, rx=-13, north='seam')
    q('piped edge', -.09, 32.91, -8.11, 6.72, .49, .48, 'braid', rz=-5, rx=-12)
    q('crest seam', -.41, 35.27, -4.08, .49, .36, 6.57, 'slate', rx=-7, rz=-5)
    q('cowl train', -.44, 32.83, -.46, 5.97, 3.88, 2.33, 'slate', rz=3, rx=-24, south='seam')
    q('cowl knot', -.89, 31.36, 1.02, 3.41, 1.81, 1.94, 'hide', rx=-24, rz=-9, south='harness')
    q('lappet', -1.31, 29.9, 1.89, 2.18, 3.22, .88, 'slate', rz=-9, rx=-19, south='tide')
    for s, side in w.PAIR:
        q('hood return', s * 3.21, 30.74, -5.08, 1.22, 6.75, 5.77, 'slate', rz=s * 7, rx=-6, around='tide')
        q('hood rim', s * 2.93, 30.48, -7.86, .62, 5.67, .64, 'ash', rz=s * 8, rx=-6, north='seam')
        q('soaked dog ear', s * 3.59, 27.67 - s * .58, -6.78, .92, 3.3, 1.83, 'twill', rz=-s * 4, rx=10)
        q('cheekbone', s * 1.57, 29.79, -7.25, 1.46, .76, .58, 'bone', rz=s * 18)
        q('brow', s * 1.24, 31.9, -7.26, 2.04, .54, .49, 'soot', rz=s * 12)
        q('cold eye', s * 1.23, 31.1, -7.21, 1.08 if s < 0 else .83, .43, .24, 'frost', rz=s * 7, north='eye')
        q('muzzle strap', s * 2.17, 29.12, -7.5, 1.58, .82, .41, 'bark', rz=s * 11, north='harness')
    q('bridge', 0, 30.3, -7.33, .74, 1.37, .59, 'bone', rx=6)
    q('gag', 0, 28.76, -7.34, 3.91, 2.04, .76, 'tar', rx=-6)
    for i in range(-2, 3):
        q('grating', i * .73, 28.65, -7.81, .33, 1.86, .36, 'iron', rx=-6)
    q('upper jaw', 0, 29.59, -7.98, 4.03, .41, .42, 'iron', north='rivets')
    q('chin', 0, 27.81, -7.74, 3.97, .51, .46, 'brass', north='rivets')


def arms(f, s, side):
    high = s < 0
    y = 26.75 if high else 25.79
    x = s * 5.86
    q = f.node('upper_' + side, 'chest', (x, y, -1.51))
    q('sleeve', s * 6.31, y - 3, -1.82, 3.27, 6.62, 3.73, 'twill', rz=s * 8, rx=6)
    q('mantle', s * 5.88, y + .19, -1.48, 5.15, 3.93, 6.62, 'ash', rz=-s * 18, rx=-5, around='seam')
    q('double fold', s * 6.74, y - 1.87, -1.62, 4.75, 2.26, 6.14, 'slate', rz=-s * 14, around='tide')
    q('epaulette', s * 7.39, y + .42, -1.58, 1.49, 3.64, 6.89, 'bark', rz=-s * 15, rx=-4, around='harness')
    q('tack', s * 7.41, y + .34, -5.01, .84, .84, .36, 'brass', rz=-s * 15)
    q('torn sleeve', s * 6.82, y - 4.04, -1.92, 3.71, 2.4, 4.37, 'ash', rz=s * 10, rx=5, around='tide')
    q('drape', s * 8.39, y - 4.29, -.63, .56, 4.4 if high else 5.66, 2.54, 'slate', rz=s * 2, around='tide')
    if high:
        q('folded storm collar', -4.94, 28.78, -1.31, 5.23, 2.34, 6.27, 'slate', rz=21, rx=-6, around='seam')
        q('collar cord', -4.65, 29.54, -1.42, 4.03, 1.03, 6.64, 'braid', rz=21, rx=-6)
    else:
        q('company tab', 6.18, 23.42, -4.25, 2.43, 3.66, .54, 'soot', rz=-9, north='tally')
    y -= 6.26
    pitch = 29 if high else 8
    z = -2.18
    q = f.node('lower_' + side, 'upper_' + side, (s * 6.79, y, z))

    def fore(label, dist, wid, length, depth, mat, **kw):
        q(label, s * (6.79 + .075 * dist), y - math.cos(math.radians(pitch)) * dist,
          z - math.sin(math.radians(pitch)) * dist, wid, length, depth, mat, rx=pitch, rz=s * 4, **kw)

    fore('elbow', .32, 2.84, 2.31, 3.03, 'soot')
    fore('gaunt arm', 3.23, 2.29, 5.99, 2.42, 'bone')
    fore('bindings', 2.32, 2.82, 2.64, 2.96, 'wrap', around='wind')
    fore('wet band', 3.23, 2.93, .62, 3.04, 'hide')
    fore('manacle', 5.48, 3.06, 1.94, 3.16, 'iron', around='rivets')
    for a in (4.64, 6.27):
        fore('bead', a, 3.28, .39, 3.37, 'brass' if high else 'steel')
    y -= math.cos(math.radians(pitch)) * 6.8
    z -= math.sin(math.radians(pitch)) * 6.8
    x = s * 7.29
    q = f.node('grip_' + side, 'lower_' + side, (x, y, z))
    q('hand', x, y - .59, z - .15, 2.56, 1.91, 2.16, 'bone', rx=8, north='knuckle')
    for i in (-1, 0, 1):
        q('finger', x + i * .79, y - 1.57, z - .94, .64, (1.52 if high else 2.58) - abs(i) * .33, .81,
          'bone', rx=-19 if high else -9, rz=i * 4, north='nail')
    q('thumb', x - s * 1.15, y - .99, z + .28, .91, 1.97, 1.16, 'bone', rz=-s * 14)
    if high:
        keys(f, x, y - 1.76, z - .31)
    else:
        q = f.at('lower_l')
        q('swivel', 8.97, y + 1.21, z + .24, 1.21, 1.24, 1.14, 'steel', rz=-12)
        chain(f, 9.41, y + 1.12, z + .22)


def ring(q, name, x, y, z, radius, gauge, mat, gap=()):
    for i in range(8):
        if i in gap:
            continue
        a = i * math.pi / 4
        q(name, x - radius * math.sin(a), y + radius * math.cos(a), z,
          .83 * (radius + .46 * gauge), gauge, gauge * 1.06, mat, rz=45 * i)


def keys(f, x, y, z):
    q = f.node('keyring', 'grip_r', (x, y, z))
    ring(q, 'ward ring', x, y - 2, z, 2, .49, 'brass')
    q('joint', x + 2, y - 2, z, .65, .93, .72, 'steel')
    for i, (fan, length, mat) in enumerate([(-19, 4.8, 'brass'), (0, 5.84, 'gold'), (22, 3.92, 'steel')]):
        a = math.radians(fan)
        px = x + (i - 1) * 1.36
        py = y - (3.98 if i == 1 else 3.48)
        pz = z + (i - 1) * .22
        name = ('gaol', 'floodgate', 'crypt')[i]
        q = f.node(name, 'keyring', (px, py, pz))
        # A forged bow through the carrying ring, a collar, then a stepped bit.
        for h in (-1, 1):
            q('bow side', px + .55 * h, py - .4, pz, .27, 1.29, .56, mat, ry=28)
            q('bow end', px, py - .4 + .59 * h, pz, 1.25, .28, .61, mat, ry=19)

        def bit(label, d, shift, width, height, depth):
            q(label, px + d * math.sin(a) + shift * math.cos(a), py - .94 - d * math.cos(a) + shift * math.sin(a),
              pz, width, height, depth, mat, rz=fan)

        bit('shank', (length - .94) * .5, 0, .47, length - .82, .51)
        bit('collar', .53, 0, .79, .42, .73)
        sign = -1 if i == 0 else 1
        bit('bit', length - 1.31, .53 * sign, 1.16, .49, .51)
        bit('tooth', length - 1.79, (.92 if i != 2 else .51) * sign, .4, .61, .47)
        if i == 1:
            bit('second tooth', length - 2.14, .43, .76, .38, .42)


def chain(f, x, y, z):
    for i in range(6):
        q = f.node('link_' + str(i), 'lower_l' if i == 0 else 'link_' + str(i - 1), (x, y, z))
        a = math.radians(12 if i % 2 == 0 else -65)
        for j in (-1, 1):
            q('link cheek', x + .49 * j * math.cos(a), y - .82, z - .49 * j * math.sin(a),
              .33, 1.92, .37, 'steel', ry=math.degrees(a))
            q('link bridge', x, y - .82 + .85 * j, z, 1.19, .35, .41, 'iron', ry=math.degrees(a))
        y -= 1.37
    q = f.node('broken_cuff', 'link_5', (x, y, z))
    ring(q, 'broken cuff', x, y - 1.16, z, 1.17, .53, 'iron', (4, 5))
    q('lock pin', x + 1.11, y - 1.3, z, .73, .74, .85, 'brass', rz=-8)


def build():
    f = Jailer()
    coat(f)
    hood(f)
    for s, side in w.PAIR:
        legs(f, s, side)
        arms(f, s, side)
    return f


if __name__ == '__main__':
    figure = build()
    w.ART = HERE
    w.TEX = EXPORT / 'textures/entity'
    w.TEX.mkdir(parents=True, exist_ok=True)
    atlas = paint(figure)
    atlas.save(w.TEX / ATLAS)
    figure.blockbench(atlas, ATLAS, ())
    w.write(EXPORT / 'figures' / (KEY + '.json'), dict(
        id='lastcitadel:' + KEY, units=16, atlas=atlas.size, texture='lastcitadel:textures/entity/' + ATLAS,
        nodes=figure.nodes, poses=dict(neutral=figure.show, presentation=figure.show)))
