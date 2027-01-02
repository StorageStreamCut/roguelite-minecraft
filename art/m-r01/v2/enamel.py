"""Four texels per model unit. Small face paintings for the Dyers' Watch, revision II.

Light is a cool broken reflection from the upper left. Work down from large
facets to forged seams, then nicks. Use the same cloth pattern across folds.
"""
from math import sin, cos, hypot
from random import Random
from PIL import Image, ImageDraw


def tint(color, value):
    return tuple(max(4,min(245,int(c+value))) for c in color)


def dab(im, x, y, light, color=None):
    if 0 <= x < im.width and 0 <= y < im.height:
        im.putpixel((x,y),tint(color or im.getpixel((x,y)),light))


def stud(im, x, y, brass=False):
    c = (126,99,66) if brass else (98,100,96)
    for dx,dy,v in [(-1,0,-55),(0,1,-62),(1,0,-66),(0,-1,-34),(0,0,18),(-1,-1,35)]:
        dab(im,x+dx,y+dy,v,c)


def scar(im, x, y, length, sign=-1):
    for t in range(length):
        a,b = x+sign*((t*2)//3), y+t
        dab(im,a,b,-29 if t else -13)
        if t != length-1:
            dab(im,a-sign,b,37 if t < 2 else 16)


def bloom(im, x, y, size, rng):
    # A patch of porous oxide has a dark pit, ochre lip and scattered pinholes.
    for i in range(size):
        for j in range(size):
            if hypot(i-size*.48,j-size*.4) > size*(.25+.38*rng.random()):
                continue
            dab(im,x+i,y+j,rng.choice((-16,-5,4,8))+(12 if j==0 else 0),
                (85,59,44) if i+j<size else (63,48,40))


def hammer(im, x, y, scale=1):
    """A low spot in the steel: dark upper wall, narrow lip catching skylight."""
    for dy, row in enumerate(('  --  ', ' -##- ', '-##o. ', ' .o++ ', '   .  ')):
        for dx, mark in enumerate(row):
            if mark != ' ':
                dab(im, x+dx, y+dy, {'-':-15, '#':-27, 'o':-9, '.':10, '+':34}[mark]*scale)


def articulated(im, joint, name, face, rng):
    """Pick out working edges where the limb falls into the street's shadow."""
    w,h=im.size
    outside='E' if joint in ('left','step_l') else 'W'
    if face not in ('N',outside):
        return
    d=ImageDraw.Draw(im)
    light, mid, dark=(132,136,132),(93,97,97),(32,35,37)
    if name=='bell':
        # Scalloped roll, crushed just above the armpit. Keep the sword arm plain.
        d.line([(0,6),(4,8),(9,9),(w-6,8),(w-1,5)],dark)
        d.line([(1,7),(4,9),(7,9)],mid)
        d.line([(w-6,9),(w-2,7)],(84,82,76))
        if face==outside:
            hammer(im,6,2)
            stud(im,w-5,4)
    elif name=='cap':
        d.line([(1,0),(2,4),(4,7),(8,9)],dark)
        d.line([(2,0),(3,3),(5,6)],mid)
        hammer(im,6,4,.8)
    elif name=='bracer':
        # Articulated vambrace. Intentionally break the polished edge in two.
        d.line([(2,1),(4,6),(8,10),(13,8)],dark)
        d.line([(3,1),(5,5)],mid)
        d.line([(6,7),(8,9),(10,8)],(110,113,110))
        if face==outside:
            d.line([(11,1),(10,4),(8,6)],(75,78,78))
            stud(im,3,8)
    elif name=='knuckles' and face==outside:
        for i,x in enumerate((1,5,9)):
            top=1 if i==1 else 2
            d.line([(x-1,top+3),(x-1,top),(x+1,top-1),(x+2,top+3)],dark)
            d.line([(x,top+1),(x+1,top)],light)
            d.point((x,top+2),mid)
    elif name=='poleyn':
        d.polygon([(2,2),(7,0),(11,2),(8,4),(4,5)],(88,93,94))
        d.line([(3,3),(7,1),(8,1)],light)
        d.line([(2,4),(7,7),(12,4),(15,2)],dark)
        d.line([(7,6),(11,4)],mid)
        if face=='N' and joint=='step_r':
            scar(im,10,1,5)
    elif name=='tasset' and face=='N':
        d.line([(1,2),(2,10),(5,13),(9,14),(14,10)],dark)
        d.line([(2,3),(3,9),(5,11)],mid)
        d.line([(9,13),(12,11)],(73,74,73))
        if joint=='step_l':
            hammer(im,8,5)
    elif name=='greave':
        # Thin planes read in silhouette even when the boot is nearly black.
        if face=='N':
            d.polygon([(2,4),(4,4),(3,15),(2,11)],(84,89,90))
            d.line([(4,4),(4,9),(3,11)],light)
            d.line([(4,13),(4,15)],(103,106,103))
            if joint=='step_l':
                hammer(im,5,10,.85)
        else:
            d.line([(3,3),(5,8),(4,16)],(81,84,85))
            stud(im,w-4,5)
            bloom(im,1,13,5,rng)


def plate(im, name, mat, face, rng):
    w,h = im.size
    # Rolled shoulders read as one shape across the separate lames. The
    # strongest reflection runs diagonally, never as a bright top line.
    base = {'iron':(69,73,75), 'black':(47,51,54), 'silver':(88,91,90),
            'brass':(104,80,52)}[mat]
    lift = {'U':13,'D':-23,'S':-6,'E':-3,'W':1,'N':0}[face]
    bias = {'sallet':5,'cheek_E':3,'cheek_W':2,'brow':-6,'bell':5,
            'lame_upper':3,'lame_lower':-11,'greave':-8,'knuckles':-7,
            'ventail':-7,'bevor':-6,'cap':1,'mantle':8,'nasal':6}.get(name,0)
    center = rng.uniform(.16,.56)
    slope = rng.choice((-.38,.34,-.51,.5))
    if name in ('bell','mantle','lame_upper','lame_lower'):
        center,slope = .4,.26
    if name in ('greave','nasal','keel','skull','bevor'):
        center,slope = .47,.09
    for y in range(h):
        for x in range(w):
            u,v = (x+.5)/w,(y+.5)/h
            t = u-center+slope*(v-.5)*min(1,h/w)
            facet = (16 if -.18<t<.02 else 4 if -.35<t<.16 else -6 if t<.36 else -15)
            if -.09<t<.015 and .16<v<.74:
                facet += 11
            value = lift+bias+facet+int((1-v)*3)*4-7
            if y >= h-1 and h>=6:
                value -= 14
            if x in (0,w-1) and w>=7:
                value -= 9
            if mat=='brass':
                value = value*.68 + (7 if x%5==1 else -4)
            patch = int(2.4*sin(x*.58+y*.21)+3.2*cos(y*.67-x*.14))
            dab(im,x,y,value+patch+rng.choice((-2,0,0,0,1,3)),base)
    if min(w,h)<4 or face=='D':
        return
    # Interrupted worn edges. Alternate rims deliberately have no glints.
    for _ in range(1+(w*h)//150):
        vertical = rng.random()<.62
        limit = h if vertical else w
        start = rng.randrange(limit-2)
        for n in range(min(limit-start, rng.randint(2,5))):
            a,b = (0,start+n) if vertical else (start+n,0)
            dab(im,a,b,rng.choice((12,24,31,39)))
    if min(w,h)>=7 and mat!='brass':
        if rng.random()<.42:
            bloom(im,rng.choice((0,w-4)),rng.randrange(h-3),rng.choice((3,4)),rng)
        if rng.random()<.7:
            scar(im,rng.randint(3,w-3),rng.randint(1,h-4),rng.randint(2,4),rng.choice((-1,1)))
    if name in ('tasset','bracer','lame_upper','cap','rerebrace') and face in 'NEW':
        stud(im,2 if face=='W' else w-3,2)
    if name in ('greave','tasset','poleyn') and face=='N':
        d=ImageDraw.Draw(im)
        middle=w//2
        d.line([(middle-1,1),(middle-2,h//2),(middle-2,h-2)],(101,104,103))
        d.line([(middle,2),(middle-1,h//2),(middle-1,h-1)],(42,46,49))
        if name=='greave':
            bloom(im,rng.choice((1,w-5)),h-6,5,rng)
            scar(im,middle+3,rng.randint(3,8),rng.randint(3,5))
    if name in ('bell','mantle') and face in 'NESW':
        stud(im,2,h-3,True)
        if name=='bell':
            stud(im,w-3,h-3)
            if face in 'NE':
                scar(im,11,1,7)
                scar(im,13,1,4)
                bloom(im,w-6,0,4,rng)
    if name=='standing_rim' and face in 'WE':
        d=ImageDraw.Draw(im)
        d.line([(0,1),(5,1),(9,3),(w-1,3)],(97,78,53))
        stud(im,3,5)


def helmet(im, name, face, rng):
    d=ImageDraw.Draw(im)
    w,h=im.size
    if name=='oculus':
        # Two receding coals in the cut. Leave most of the slit empty.
        d.rectangle((0,0,w,h),(11,11,13))
        if face=='N':
            for x in range(w):
                v = 2+int(10*abs((x-13.5)/14))
                d.line((x,1,x,6),tint((7,7,10),v//2))
            for x,y,side in [(8,4,-1),(19,4,1)]:
                d.line([(x-3,y),(x+3,y)],(53,29,22))
                d.line([(x-1,y+1),(x+2,y+1)],(41,23,19))
                d.line([(x-side,y),(x+side,y),(x+2*side,y-1)],(135,55,28))
                d.point((x,y),(196,100,47))
                d.point((x+side,y),(166,71,32))
        return
    if name=='sallet' and face in 'NEWS':
        if face=='N':
            # Cold rolled, hammered dome. A dent breaks the plane above the right eye.
            d.polygon([(0,0),(13,0),(9,3),(4,4),(0,4)],(83,88,89))
            d.line([(1,0),(8,0),(10,1)],(122,123,117))
            d.polygon([(19,1),(25,2),(22,5),(18,4)],(51,54,55))
            d.line([(19,4),(22,5),(24,4)],(93,96,95))
            d.line([(14,0),(13,5)],(46,50,51));d.line([(15,0),(14,5)],(116,121,120))
            scar(im,7,1,5);scar(im,9,1,3)
        for a in (3,w-4):
            stud(im,a,3)
        if face in 'WE':
            bloom(im,18,1,6,rng)
    if name=='brow' and face=='N':
        d.line([(0,2),(10,2),(15,3),(22,2),(31,2)],(29,32,33))
        for x1,x2 in ((1,3),(6,9),(17,19),(25,26)):
            d.line((x1,1,x2,1),(111,115,111))
        d.line((11,0,9,3),(39,36,34))
        d.line((12,0,10,3),(119,110,98))
    if name=='ventail' and face=='N':
        for i,x in enumerate((3,7,10,17,20,24)):
            v=2 if i in (1,4) else 1
            d.line((x,v,x,v+3),(18,21,22)); d.line((x+1,v,x+1,v+2),(27,30,33))
            d.point((x+1,v+4),(96,99,97))
        d.line([(0,5),(6,6),(12,7)],(39,42,42));scar(im,26,1,4)
        d.line([(20,6),(24,5),(26,3)],(80,84,83))
        for x in (1,26):
            dab(im,x,2,40)
    if name.startswith('cheek') and face==name[-1]:
        u=4 if face=='E' else w-5
        d.line([(u,0),(u,9),(w//2,17)],(27,30,33),2)
        d.line([(u+1,0),(u+1,9),(w//2+1,17)],(81,85,86))
        d.rectangle((u-2,5,u+2,10),(37,36,33));stud(im,u,7,True)
        stud(im,w//2,15);bloom(im,11,1,5,rng)
    if name=='nasal' and face=='N':
        d.line((1,0,1,h-2),(118,121,118));d.line((3,0,3,h-1),(38,40,42))
        stud(im,2,3);scar(im,2,9,3)


def breast(im, name, face, rng):
    d=ImageDraw.Draw(im)
    if name=='keel_cuirass' and face=='N':
        # Centre folds back into two large, differently polished cheek planes.
        d.polygon([(1,6),(8,3),(14,4),(14,10),(8,15),(2,12)],(77,82,84))
        d.polygon([(3,6),(11,5),(7,11),(2,10)],(92,96,97))
        d.polygon([(18,4),(31,0),(31,12),(25,17),(18,14)],(52,56,57))
        d.line([(2,12),(9,16),(15,18),(22,14),(28,10)],(39,42,44))
        d.line([(3,13),(9,17),(14,19)],(96,98,94))
        for x,y in [(3,10),(27,13),(23,16)]:stud(im,x,y)
        scar(im,11,6,7);scar(im,13,8,4);bloom(im,2,13,5,rng)
        hammer(im,23,7)
        d.line([(29,6),(28,10),(26,11)],(95,97,94))
        d.line([(5,14),(8,16),(10,16)],(123,124,115))
    # Continuous oxhide baldric in plate-local coordinates, including the ridge.
    if face=='N' and name in ('keel_cuirass','keel','plackart','fauld'):
        x0,y0={'keel_cuirass':(0,0),'keel':(14,7),'plackart':(2,19),'fauld':(1,25)}[name]
        for y in range(im.height):
            for x in range(im.width):
                q=x+x0+int((y+y0)*.92)-26
                if -1<=q<=7:
                    c=[(35,31,28),(52,36,28),(102,72,50),(76,48,35),(81,51,37),
                       (73,46,32),(59,39,30),(31,27,25),(33,34,35)][q+1]
                    if q==4 and (y+y0)%5 in (1,2):c=(119,88,62)
                    dab(im,x,y,rng.choice((-3,0,2)),c)
        if name=='keel_cuirass':
            # Iron keeper sunk into the hide. The tongue is tarnished, not gold.
            d.line([(16,9),(20,13),(24,9),(20,5),(16,9)],(32,30,27),2)
            d.line([(17,9),(20,6),(23,9)],(129,121,102))
            d.line([(18,10),(20,12),(22,10)],(83,80,73))
            d.line([(20,9),(22,8)],(114,97,75))
            stud(im,12,18,True)
    if name in ('buckle','lozenge_clasp') and face=='N':
        w,h=im.size
        d.rectangle((0,0,w-1,h-1),outline=(52,43,34))
        d.rectangle((1,1,w-2,h-2),outline=(135,108,73),fill=(45,36,29))
        if name=='buckle':
            d.line((2,3,7,3),(91,72,51));d.line((7,3,8,2),(155,128,91))
        else:
            d.polygon([(3,1),(6,3),(4,6),(1,4)],(82,65,44));d.point((3,3),(164,133,80))


def hide(im, name, face, rng):
    w,h=im.size
    for y in range(h):
        for x in range(w):
            # Dry folded grain, dark at the lower and turned-under edges.
            t=5*sin(.6*x+.14*y)+4*cos(.85*y+.22*x)+rng.randrange(-3,4)
            t+=8 if face=='U' else -12 if face=='D' else 0
            t-=12 if min(x,w-1-x,y,h-1-y)==0 else 0
            dab(im,x,y,t,(72,45,33) if name!='boot' else (49,38,32))
    d=ImageDraw.Draw(im)
    if name=='glove' and face in 'NSWE':
        for x in (3,7,11):
            d.line([(x,3),(x,7),(x-1,10)],(34,24,21))
            d.line((x+1,4,x+1,6),(105,74,56))
        d.line([(0,2),(6,1),(13,2)],(45,30,24))
        for x in (1,5,9,13):
            d.line([(x,5),(x+1,4)],(117,80,57))
            d.line([(x,6),(x+1,5)],(43,29,23))
            dab(im,x,9,19)
    if name=='boot' and face in 'NEWS':
        d.rectangle((0,h-3,w,h),(27,26,24))
        for i in range(w):
            if rng.random()<.55:dab(im,i,h-4,13)
        for x in range(1,w-1,4):dab(im,x,h-5,23)
    if name in ('girdle','purse','knee_strap','baldric_end') and face in 'NEWS':
        for i in range(1,w-1,4):d.line((i,1,i+1,1),(114,85,57))
        if name=='girdle':
            for i in range(4,w-2,7):d.rectangle((i,3,i+1,4),(31,26,21))
        elif name=='purse':
            d.line([(0,3),(4,5),(7,3)],(33,25,21));stud(im,4,5,True)
    if name=='tang':
        for i in range(-3,w,5):d.line((i,0,i+2,h-1),(33,23,20))


def arch():
    # Broken gate of the dyers: doubled ribs, open arch, a missing east pier.
    art=Image.new('L',(36,46));d=ImageDraw.Draw(art)
    for pts in [[(5,34),(5,23),(9,19),(12,15),(18,10),(24,16),(29,21),(29,27)],
                [(9,34),(9,25),(14,20),(18,16),(22,21),(25,24),(25,30)],
                [(5,30),(10,30)],[(25,27),(29,27)],[(3,37),(12,37)],[(23,35),(29,35)]]:
        d.line(pts,1,width=2)
    d.polygon([(18,7),(21,11),(18,15),(15,11)],2)
    d.line([(18,20),(18,26),(16,28),(18,31),(20,28),(18,26)],1)
    d.rectangle((27,31,28,33),fill=1);d.rectangle((5,26,6,27),fill=0)
    d.point([(9,33),(22,15),(16,11)],0)
    return art


DEVICE=arch()


def wool(im, joint, name, bounds, face, rng):
    w,h=im.size
    x0,y0,_,width,_,_=bounds[:6]
    origin=round((4.92-x0-width)*4),round((y0+.34)*4)
    for y in range(h):
        for x in range(w):
            i,j=origin[0]+x,origin[1]+y
            if joint=='cloak':
                # Fluted drape: wind pulls the folds progressively to one side.
                s=i-.049*j+1.7*sin(.064*j+.21*i)
                tone=int((12*sin(.55*s)+7*cos(.97*s)+5*cos(.19*j+.14*i))/4)*4
                tone+= {'pleat':10,'crest_fold':9,'fold_return':4,'selvedge':-8,
                        'tail_crease':7,'fray':-13,'rag':-17,'rag_inner':-14}.get(name,0)
                tone+= {'S':0,'U':9,'D':-24,'N':-23,'E':-18,'W':-11}[face]
                tone-=max(0,10-j)*2+max(0,j-43)*.29
                if name=='gather':tone+=12*(y//3)-7
                base=(96,43,50)
                if j>46+4*sin(i):base=(89,45,46)
                if j>54+4*cos(i*.46):base=(82,47,44)
                if face=='S':
                    # The ridge turns into a bleached yarn; a dark return on one side
                    # ties the colour to the relief rather than the rectangular UVs.
                    if name in ('pleat','crest_fold','tail_crease','fold_return'):
                        ridge=1+int(.96+sin(.23*j))
                        if x==ridge and j%13 not in (0,1,6):tone+=17
                        if x==w-1:tone-=12
                    if j>39:
                        wear=y-h+int(2*sin(i*2.7)+2*cos(i*.5))
                        if -5<=wear<0 and (i+j)%3:
                            base=(112,71,61)
                        if (i+int(j*.13))%9==0 and rng.random()<.6:tone+=14
                if face=='S' and 0<=i<36 and 0<=j<46:
                    stitch=DEVICE.getpixel((i,j))
                    if stitch and rng.random()>.075:
                        base=(135,104,78) if stitch==1 else (143,116,91)
                        tone=int(tone*.68)-(9 if (i+j)%3==0 else 0)
                    elif i in (1,33) and j%5 in (0,1,2):tone+=14
                if y>=h-2 and j>39 and rng.random()>.28:
                    base=(113,78,59);tone+=rng.randint(-8,14)
            else:
                # Accumulated pleats around the neck, crest fibres run lengthwise.
                base=(107,43,47) if name!='armpit' else (49,31,32)
                if joint=='head':
                    tone=6*sin(x*.86+y*.51)+8*cos(y*.6)+4*(x%3)-8
                else:
                    t=y-int(1.3*sin(.25*x)+.14*x)
                    tone=[-12,-8,3,13,8,2,-7][t%7]+int(6*sin(x*.5))
                if face=='D':tone-=18
                if face=='U':tone+=8
            tone+=rng.choice((-4,-2,0,0,0,1,4))+(2 if (x+y)%3==1 else 0)
            dab(im,x,y,tone,base)
    if joint=='cloak' and face=='S':
        d=ImageDraw.Draw(im)
        if name=='broken_arch':
            d.line([(13,36),(16,35),(17,38),(21,39)],(56,32,32))
            for x in (14,16,19):d.line((x,35+(x-14)//2,x-1,37+(x-14)//2),(131,88,66))
        if name=='long_fly':
            # Ladder darn down the free edge, finished in a single loose thread.
            d.line([(9,6),(8,10),(10,16),(9,24)],(51,28,30))
            for x,y in ((8,8),(8,11),(9,14),(10,18),(9,21)):
                d.line((x-1,y,x+1,y-1),(134,86,71))
            d.line([(9,21),(10,24),(10,26)],(114,68,60))
        if name=='fork':
            d.line([(8,h-1),(7,h-5),(8,h-9),(6,h-12)],(51,28,28))
            d.line([(9,h-1),(8,h-5),(9,h-9)],(128,80,69))
        if origin[1]+h>46:
            for k in range(max(1,w//5)):
                x=rng.randrange(w);y=h-1-rng.randrange(3)
                for n in range(rng.randrange(2,7)):
                    dab(im,x,y-n,-21);dab(im,x+1,y-n,15)


def face_art(joint,name,material,bounds,face,w,h):
    rng=Random('/'.join(('grey-noon',joint,name,face)))
    im=Image.new('RGB',(w,h))
    if material in ('cloth','lining'):
        wool(im,joint,name,bounds,face,rng)
    elif material=='mail':
        for y in range(h):
            for x in range(w):
                q=(x+(y//3%2)*2)%4
                a=((1,11,10,0),(-5,2,5,-3),(-8,-6,-4,-7))[y%3][q]
                dab(im,x,y,a+rng.randint(-3,3),(35,35,36))
    elif material=='hide':
        hide(im,name,face,rng)
    else:
        plate(im,name,material,face,rng)
        if joint in ('left','right','step_l','step_r'):
            articulated(im,joint,name,face,rng)
    if joint=='head' and material not in ('cloth','lining'):
        helmet(im,name,face,rng)
    if joint=='body':
        breast(im,name,face,rng)
    if material=='silver' and face in 'EW':
        d=ImageDraw.Draw(im)
        for x in range(w):
            k=x if face=='W' else w-1-x
            for y in range(h):
                brightness=4*int(3*cos(.3*k+.2*y))+(0 if y<2 else -17 if y<h//2 else 10)
                if y>=h-2:
                    brightness=41+int(14*cos(k*.31))-(32 if k in (12,13,26) else 0)
                dab(im,x,y,brightness+rng.randint(-3,3),(98,101,101))
        if name=='blade':
            d.line((3,3,w-4,3),(53,57,58));scar(im,15,6,5);scar(im,18,7,3)
            bloom(im,27 if face=='E' else 3,2,5,rng)
            x=4 if face=='E' else w-8
            d.line([(x,8),(x,6),(x+2,4),(x+4,6),(x+4,7)],(47,45,43))
            d.point((x+2,7),(61,57,53))
            d.line([(x+1,8),(x+1,6),(x+2,5)],(145,140,128))
            d.line([(10,0),(15,0),(16,1)],(144,146,142))
            d.line([(23,8),(25,5),(28,1)],(132,134,133))
    return im
