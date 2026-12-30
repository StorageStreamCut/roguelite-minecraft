"""Last Citadel • visual props for the nine server-selected events and the merchant's stall."""
from reliquaries import dais
from retinue import Figure

def offer(name, colour, light):
    return dais(name, '3e354e '+colour+' d5a357 '+light, 13)

def candles(f):
    for x in (-5,4):
        f.box('base','gold',x,-8,2,1,6,1)
        f.box('base','bone',x,-11,2,1,3,1)
        f.box('base','light',x,-13,2,1,2,1)

def sacrifice():
    f=offer('evt_01','8e253f','ff3c46')
    candles(f)
    b=f.box
    b('base','gold',-2,-6,-2,4,1,4)
    b('base','gold',-1,-9,-1,2,3,2)
    b('base','cloth',-3,-11,-3,6,2,6)
    b('base','gold',-4,-12,-4,8,1,8)
    b('base','light',-3,-12.1,-3,6,1,6)
    b('core','light',-1,-4,-1,2,2,2)
    b('core','cloth',-.5,-5,-.5,1,1,1)
    f.export()

def contract():
    f=offer('evt_02','992437','ff6763')
    b=f.box
    candles(f)
    b('core','bone',-4,-5,-.5,8,10,1)
    for y in (-6,4):
        b('core','wood',-6,y,-1,12,2,2)
        b('core','gold',-5,y,-1.2,10,2,2)
    for i,w in enumerate((6,4,5,3)):
        b('core','void',-3,-3+i*1.35,-.65,w,1,1)
    b('core','cloth',.5,1,-1.35,3,3,1)
    b('core','light',1.5,2,-1.55,1,1,1)
    f.export()

def forge():
    f=offer('evt_03','52404b','ffa33d')
    b=f.box
    b('base','cloth',-3,-9,-3,6,4,6)
    b('base','light',-4,-8,-3.1,8,1,6)
    b('base','metal',-6,-12,-3,12,3,6)
    b('base','silver',-7,-13,-3.5,14,1,7)
    b('base','metal',-9,-12,-2,3,2,4)
    b('core','wood',-.5,-4,-1,8,1,2)
    b('core','metal',-2.5,-6,-2,4,5,4)
    b('core','gold',-2.6,-5,-2.1,4,1,4)
    b('core','light',-2.5,-2,-2.1,4,1,4)
    f.export()

def mirror():
    f=offer('evt_04','235d86','94fcff')
    b=f.box
    for s in (-1,1):
        b('base','metal',s*5-1,-14,-1,2,11,2)
        b('base','gold',s*5-1.5,-14.5,-1.5,3,3,3)
    b('core','gold',-4,-5,-1,8,10,2)
    b('core','gold',-3,-6,-1,6,12,2)
    b('core','cloth',-3,-4,-1.15,6,8,1)
    for i in range(4):
        b('core','light',1-i,-3+i,-1.4,1,2,1)
    b('core','light',-1,-7,-1,2,2,2)
    f.export()

def challenge():
    f=offer('evt_05','9a3552','ffbd5b')
    b=f.box
    for s in (-1,1):
        x=s*2.5
        b('base','silver',x-1,-14,-.5,2,9,1)
        b('base','gold',x-2.5,-15,-1,5,1,2)
        b('base','cloth',x-.5,-18,-.5,1,3,1)
        b('base','gold',x-1,-19,-1,2,1,2)
    b('core','metal',-4,-3,-4,8,6,2)
    b('core','gold',-3,3,-4,6,1,2)
    b('core','gold',-2,4,-4,4,1,2)
    b('core','gold',-3,-1,-4.25,6,1,1)
    b('core','gold',-.5,-3,-4.3,1,7,1)
    b('core','light',-1,-1.5,-4.5,2,2,1)
    f.export()

def feast():
    f=offer('evt_08','753c30','9def64')
    b=f.box
    b('base','cloth',-5,-9,-5,10,4,10)
    b('base','wood',-7,-10,-6,14,1,12)
    b('base','gold',-4,-11,-4,8,1,8)
    b('base','metal',-3,-13,-3,6,2,6)
    b('base','light',-2.5,-13.1,-2.5,5,1,5)
    for x,z in [(-2,1),(0,-1),(2,2)]:
        b('core','light',x,-3+x/2,z,1,1,1)
    b('base','bone',-6,-13,-2,2,3,2)
    b('base','gold',4,-12,1,2,2,3)
    f.export()

def exchange():
    f=offer('evt_10','324672','62fff8')
    b=f.box
    b('base','gold',-1,-18,-1,2,13,2)
    b('base','gold',-7,-17,-.5,14,1,1)
    for s,colour in [(-1,'light'),(1,'cloth')]:
        x=s*5
        for dx in (-2,1):
            b('base','metal',x+dx,-16,-.5,1,7,1)
        b('base','gold',x-2.5,-9,-2.5,5,1,5)
        b('core',colour,x-1,0,-1,2,3,2)
        b('core',colour,x-.5,-1,-.5,1,1,1)
    f.export()

def blessings():
    f=offer('evt_11','563781','ffe891')
    b=f.box
    for x,colour in [(-4,'cloth'),(0,'light'),(4,'silver')]:
        d=2 if x==0 else 0
        b('base','metal',x-1.5,-9-d,-1.5,3,6+d,3)
        b('base','gold',x-1.5,-10-d,-1.5,3,1,3)
        b('core',colour,x-1.5,-1-d,-1.5,3,3,3)
        b('core',colour,x-.5,-3-d,-.5,1,6,1)
    f.export()

def shop():
    f=Figure('merchant','353046 722641 d49e58 88ffdc',dict(base=(0,24,0),core=(0,10,0),hood=(0,2,7)))
    b=f.box
    # The visitor deals with a masked travelling merchant at the counter.
    b('base','cloth',-4,-23,4,8,22,6)
    b('base','metal',-5,-12,3,10,12,8)
    b('base','gold',-4.5,-15,3.8,9,2,6)
    b('base','metal',-5,-23,3,10,3,8)
    b('base','gold',-1,-23,2,2,3,1)
    for x in (-7,4):
        b('base','cloth',x,-22,4,3,10,5)
        b('base','gold',x,-15,3.7,3,2,5)
        b('base','leather',x,-13,1,3,3,5)
    b('hood','cloth',-5,-9,-5,10,10,10)
    b('hood','void',-4,-7,-5.2,8,6,1)
    b('hood','gold',-5,-8,-5.4,10,1,1)
    b('hood','gold',-1,-9,-5.6,2,3,1)
    b('hood','light',-.5,-8,-5.7,1,1,1)
    for x in (-3,1):
        b('hood','light',x,-5,-5.4,2,1,1)
    b('hood','metal',-4,-3,-5.5,8,3,1)
    b('hood','gold',-3,-2,-5.7,6,1,1)
    b('base','wood',-8,-10,-4,16,10,8)
    b('base','gold',-8.5,-10,-4.5,17,1,9)
    b('base','cloth',-4,-10.2,-4.7,8,8,9)
    b('base','gold',-4,-3,-4.8,8,1,1)
    for x in (-7,6):
        b('base','metal',x,-10,-4.5,1,10,9)
        b('base','gold',x,-13,1,1,3,1)
        b('base','light',x,-15,1,1,2,1)
    for x,z in [(-5,-2),(-3,1),(3,-1),(4,1)]:
        b('base','gold',x,-11.2,z,2,1,2)
    b('core','gold',-2,-2,-.5,4,4,1)
    b('core','light',-1,-1,-.6,2,2,1)
    f.export()

if __name__=='__main__':
    for scene in [sacrifice, contract, forge, mirror, challenge, feast, exchange, blessings, shop]:
        scene()
    # EVT-12 deliberately masquerades as the ordinary bronze chest before the fight.
