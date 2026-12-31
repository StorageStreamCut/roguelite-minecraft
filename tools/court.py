"""Original court figures for the block positions in kingdom_rooms.py. Run with Pillow 13."""
from retinue import Figure


def dummy():
    # Coordinates are relative to the centre of the target cube. Keep the whole scoring face clear.
    f = Figure('dummy', '434766 98333d d9a355 f2cd87', dict(body=(0,0,0), head=(0,-8,0)))
    b = f.box
    b('body','wood',-13,-6,2,26,4,4)
    for sign in (-1,1):
        x = sign*10.5
        b('body','metal',x-2.5,-8,-3,5,5,7)
        b('body','gold',x-2.5,-4,-3.15,5,1,1)
        b('body','wood',x-1.5,-3,-1,3,10,3)
        b('body','leather',x-2,3,-1.5,4,3,4)
        b('body','gold',x-.5,3,-1.7,1,2,1)
        b('head','light',sign*2-1,-3.9,-4.7,2,1,1)
        b('head','metal',sign*3.8-1,-5,-4.3,2,4,8)
    b('body','cloth',-6,8,-8.25,12,4,1)
    b('body','cloth',-3,11,-8.25,6,6,1)
    b('body','gold',-1,10,-8.4,2,5,1)
    b('head','wood',-4,-8,-4,8,8,8)
    b('head','void',-4,-4,-4.4,8,2,1)
    b('head','metal',-5,-9,-5,10,5,10)
    b('head','gold',-5,-5,-5.1,10,1,1)
    b('head','gold',-.5,-7,-5.2,1,6,1)
    b('head','cloth',-1,-12,-2,2,3,6)
    b('head','cloth',-1,-11,4,2,5,3)
    f.export()


# Garment, cuffs, embroidery and eye colours. Cuboids use the same local axes as the kingdom guard.
PEOPLE = {
    'guard':     '526580 384c75 efbc67 80def9',
    'smith':     '493d50 a74a33 ffb054 ffd890',
    'keeper':    '597080 226569 deb174 8cf3df',
    'tailor':    '5c416e 994677 f4c978 f1afee',
    'innkeeper': '624155 8c3946 e9ac68 b9e3be',
    'herald':    '45375b 7253a0 e5c786 adcbff',
}


def resident(name, palette):
    f = Figure(name, palette)
    b = f.box
    armoured = name == 'guard'
    f.colors.update(skin={'guard':'a47057', 'smith':'ad6442', 'tailor':'925236',
                          'keeper':'bc8760', 'innkeeper':'d99c73', 'herald':'c4825a'}[name],
                    hair={'guard':'493040', 'smith':'4d2a27', 'tailor':'291d31',
                          'keeper':'d4c6a9', 'innkeeper':'763326', 'herald':'d0a470'}[name],
                    linen='e3d3ad', ink='303049')
    robe = name in ('keeper','herald','tailor')
    b('body','cloth',-4,0,-2,8,12,4)
    b('body','metal' if armoured else 'cloth',-4.5,1,-2.5,9,6,5)
    b('body','leather',-4.5,8,-2.5,9,2,5)
    b('body','gold',-1,8,-2.8,2,2,1)
    b('body','linen',-2,.1,-2.7,4,2,1)
    if robe:
        b('body','metal',-4.5,10,-2.5,9,8,5)
        b('body','gold',-4.5,17,-2.7,9,1,1)
        b('body','cloth',-2,9,-2.9,4,10,1)
        b('body','gold',-.5,10,-3,1,8,1)
    if name in ('keeper','guard','herald'):
        b('cloak','cloth',-5,0,0,10,17,1)
        b('cloak','gold',-5,16,.1,10,1,1)
    for sign, side, leg in ((-1,'right','step_r'), (1,'left','step_l')):
        b(leg,'ink',-1.5 if robe else -2,0,-2,3 if robe else 4,10,4)
        b(leg,'leather',-2,7,-2,4,5,4)
        b(leg,'metal',-2,10,-3,4,2,4)
        b(side,'metal' if armoured else 'cloth',-2,-2,-2,4,8,4)
        b(side,'gold',-2.5,-1,-2.5,5,1,5)
        b(side,'metal' if armoured else 'linen',-2,5,-2,4,3,4)
        b(side,'leather' if armoured or name=='smith' else 'skin',-2,8,-2,4,2,4)
        b('head','void',sign*2-1,-4,-4.08,2,1,1)
        b('head','light',sign*2-.5,-4,-4.14,1,1,1)
        b('head','hair',sign*2-1,-5.3,-4.09,2,1,1)
        b('head','hair',sign*3.5-1,-6,-2,2,4,5)
    b('head','skin',-4,-8,-4,8,8,8)
    b('head','hair',-4.5,-8.5,-4.4,9,3,9)
    b('head','hair',-4,-6,2.25,8,6,2)
    b('head','hair',-1,-1.5,-4.07,2,1,1)
    if armoured:
        b('head','metal',-4.5,-9,-4.5,9,4,9)
        b('head','gold',-5,-6,-5,10,1,10)
        b('head','metal',-1,-6,-5,2,4,1)
        b('head','cloth',-1,-12,-2,2,3,7)
        b('head','cloth',-1,-11,5,2,5,2)
        b('right','wood',-.5,-14,-2,1,30,1)
        b('right','gold',-1.5,-13,-3,3,2,3)
        b('right','silver',-1.5,-18,-2.5,3,5,2)
        b('right','silver',-.5,-21,-2.5,1,3,2)
        b('left','metal',-4,2,-4,8,11,2)
        b('left','gold',-4,2,-4.2,8,1,1)
        b('left','gold',-1,4,-4.3,2,7,1)
        b('left','gold',-3,6,-4.3,6,1,1)
    elif name == 'smith':
        b('head','hair',-3,-2,-4.3,6,3,1)
        b('head','hair',-2,0,-4,4,2,2)
        b('body','leather',-3,2,-3,6,12,1)
        b('body','gold',-2.5,2,-3.3,1,1,1)
        b('body','gold',1.5,2,-3.3,1,1,1)
        b('right','wood',-.5,8,-11,1,1,14)
        b('right','metal',-2,5,-12,4,7,4)
        b('right','gold',-2,6,-12.1,4,1,1)
    elif name == 'keeper':
        b('head','cloth',-5,-10,-5,10,4,10)
        b('head','gold',-5,-7,-5.1,10,1,1)
        b('head','hair',-3,-2,-4.4,6,4,2)
        b('head','hair',-2,2,-4.4,4,3,2)
        b('left','gold',-1,8,-3,2,3,2)
        b('left','ink',-2,10,-4,4,6,4)
        b('left','light',-1.5,11,-4.15,3,4,1)
    elif name == 'tailor':
        b('head','hair',-3,-11,1,6,5,5)
        b('head','gold',-4,-7,1,8,1,5)
        b('head','cloth',-5,-2,-4.6,10,3,9)
        b('head','gold',3,-3,-5,1,3,1)
        b('right','gold',-1.5,7,-6,3,5,3)
        b('right','light',-2,8,-6.5,4,3,4)
        b('left','silver',-.5,6,-8,1,1,7)
    elif name == 'innkeeper':
        b('head','linen',-5,-9,-4,10,2,9)
        b('head','cloth',-3,-10,-1,6,2,6)
        b('body','linen',-4,8,-3,8,8,1)
        b('body','gold',-4,14,-3.15,8,1,1)
        b('left','wood',-2,5,-6,4,5,4)
        b('left','gold',-2,5,-6.1,4,1,4)
        b('left','linen',-1.5,4,-5.5,3,1,3)
    else:
        b('head','cloth',-5,-10,-5,10,4,10)
        b('head','gold',-5,-7,-5.1,10,1,1)
        b('head','linen',2,-14,0,2,5,2)
        b('body','linen',-5,4,-7,10,7,1)
        for x in (-6,4):
            b('body','wood',x,3,-7.2,2,9,2)
        for y in (5,7,9):
            b('body','leather',-3,y,-7.2,6,1,1)
    f.export()


def trophy():
    # The broken circlet turns above the reliquary, only after the Keeper shows a royal drop.
    f = Figure('circlet', '554263 89394a f8ca63 f68b95', dict(body=(0,0,0)))
    b = f.box
    for s in (-1, 1):
        b('body','metal',-6,-1,s*5.5-.5,12,3,1)
        b('body','gold',-6,1,s*5.5-.6,12,1,1)
        b('body','gold',s*5.5-.5,-1,-5,1,3,10)
        b('body','gold',s*5.5-.5,-5,-1,1,4,2)
        for t in (-1,1):
            b('body','gold',s*5-1,-4,t*5-1,2,4 if t==1 or s==-1 else 2,2)
        b('body','gold',-2,-4,s*5.5-1,4,4,2)
        b('body','gold',-1,-7,s*5.5-1,2,3,2)
        b('body','light',-1,-3,s*6.5-.5,2,2,1)
    f.export()


if __name__ == '__main__':
    dummy()
    for name,palette in PEOPLE.items():
        resident(name, palette)
    trophy()
