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


if __name__ == '__main__':
    dummy()
