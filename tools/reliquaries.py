"""Last Citadel. Original interactive scenery, Java units, model anchor at floor y=24."""
from retinue import Figure

def chest(tier, palette):
    f = Figure('chest_'+tier, palette, dict(base=(0,24,0), lid=(0,16,5)))
    b = f.box
    b('base','metal',-7,-8,-5,14,7,10)
    b('base','cloth',-7.15,-7,-5.15,14,5,10)
    b('base','gold',-7.5,-2,-5.5,15,1,11)
    b('base','void',-6,-8.15,-4,12,1,8)
    for x in (-5.5,4.5):
        b('base','gold',x,-8,-5.4,1,8,11)
        for z in (-5,3):
            b('base','metal',x-.5,-2,z,2,2,2)
        b('lid','gold',x,-4,-10.4,1,4,11)
    b('lid','metal',-7,-3,-10,14,3,10)
    b('lid','cloth',-6.5,-4,-9,13,1,8)
    b('lid','gold',-7.5,-1,-10.5,15,1,11)
    b('lid','gold',-1.5,-1,-11,3,4,1)
    b('lid','light',-.5,.2,-11.2,1,2,1)
    if tier != 'bronze':
        for s in (-1,1):
            b('lid','gold',s*3-1,-3,-10.3,2,2,1)
            b('base','light',s*3-.5,-6,-5.4,1,2,1)
            b('lid','gold',s*6-.5,-5,-7,1,3,4)
    if tier == 'gold':
        b('lid','gold',-3.5,-5,-7,7,2,3)
        for i in (-3,0,3):
            b('lid','gold',i-.5,-7,-7,1,2,2)
        b('lid','light',-1,-6,-7.3,2,2,1)
        for i in range(-4,5,2):
            b('base','gold',i-1,-9,-3,2,1,3)
    f.export()

def gate():
    f = Figure('waygate', '343452 175364 e4af59 86ffff', dict(base=(0,24,0), star=(0,13,0)))
    b = f.box
    for s in (-1,1):
        x=s*8
        b('base','metal',x-2,-4,-2,4,4,4)
        b('base','gold',x-2.5,-5,-2.5,5,1,5)
        b('base','metal',x-1.5,-18,-1.5,3,13,3)
        b('base','light',x-.5,-17,-1.65,1,11,1)
        for y in (-10,-18):
            b('base','gold',x-2,y,-2,4,1,4)
        for i in range(4):
            x=s*(7-2*i)
            b('base','metal',x-1.5,-21-2*i,-1.5,3,3,3)
            b('base','gold',x-1,-20-2*i,-1.65,2,1,1)
        for i in range(4):
            b('base','light',s*6-.5,-8-3*i,-.5,1,1,1)
    b('base','gold',-1.5,-29,-2,3,5,4)
    b('base','light',-.5,-28,-2.2,1,3,1)
    b('star','light',-1,-4,-.5,2,8,1)
    b('star','light',-4,-1,-.6,8,2,1)
    b('star','gold',-1.5,-1.5,-1,3,3,2)
    b('star','light',-.5,-.5,-1.2,1,1,1)
    f.export()

def dais(name, palette, height):
    f = Figure(name, palette, dict(base=(0,24,0), core=(0,24-height,0)))
    b = f.box
    b('base','metal',-6,-2,-6,12,2,12)
    b('base','gold',-5,-3,-5,10,1,10)
    b('base','metal',-4,-5,-4,8,2,8)
    return f

def rites():
    f = dais('obelisk','383858 272140 e8b359 b380ff',18)
    b = f.box
    b('base','cloth',-3,-14,-3,6,9,6)
    for i in (-3,2):
        for j in (-3,2):
            b('base','gold',i,-14,j,1,9,1)
    for z in (-3.15,2.15):
        b('base','light',-.5,-12,z,1,5,1)
        b('base','light',-1.5,-10,z-.05,3,1,1)
    b('base','metal',-3.5,-15,-3.5,7,1,7)
    b('core','light',-1.5,-1.5,-1.5,3,3,3)
    b('core','gold',-.5,-3,-.5,1,6,1)
    f.export()
    f = dais('breach','332338 4c274b a4446b ff648d',12)
    b = f.box
    for s in (-1,1):
        for i in range(6):
            x=s*(5-abs(i-2))
            b('core','cloth',x-1,-8+i*3,-1,2,3,2)
            b('core','light',x-.5,-8+i*3,-1.3,1,2,1)
    for i in (-1,0,1):
        b('core','light',i*2-.5,-5+abs(i)*2,-.5,1,10-abs(i)*4,1)
    f.export()
    f = dais('sanctum','435061 8c313e f3bf5b 7dffe3',14)
    b = f.box
    b('base','cloth',-4,-9,-4,8,4,8)
    b('base','gold',-6,-10,-6,12,1,12)
    for x in (-5,4):
        for z in (-5,4):
            b('base','gold',x,-14,z,1,4,1)
            b('base','light',x,-15,z,1,1,1)
    b('core','light',-2,-2,-2,4,4,4)
    b('core','gold',-3,-.5,-3,6,1,6)
    b('core','light',-1,-4,-1,2,8,2)
    f.export()

if __name__ == '__main__':
    chest('bronze','57332d 803d26 d48b52 ffd893')
    chest('silver','354559 223d59 bdcfe2 77edff')
    chest('gold','703e26 60223b f8bd42 ff8091')
    gate()
    rites()
