"""Two hanging silhouettes, a wall bracket and a portable light. No animated entities."""
from workshop import Prop


def candle(m, x, y, z, h, w=1.36, side=1):
    m.centered("Drip pan", (x,y+.21,z), (w+1.12,.42,w+1.12), "bronze")
    m.centered("Ferrule", (x,y+.59,z), (w+.4,.48,w+.4), "gold")
    m.centered("Beeswax", (x,y+.76+h/2,z), (w,h,w), "wax")
    end = y+.76+h
    m.centered("Wax run", (x+w*.21*side,end-h*.26,z-w*.5), (.31,h*.6,.23), "foam")
    m.centered("Wick", (x,end+.18,z), (.22,.42,.22), "wick")
    m.centered("Flame", (x,end+.85,z), (.83,1.08,.82), "flame", lit=True)
    m.centered("Tongue", (x+side*.12,end+1.55,z), (.47,.86,.46), "flame", lit=True, rot=("z",-side*22.5))


def link(m, x, y, z, east=False):
    for k in (-1,1):
        m.centered("Eye edge", (x if east else x+.68*k, y, z+.68*k if east else z),
                   (.51,2.52,.51), "iron")
        m.centered("Eye bar", (x,y+1.2*k,z), (.48,.49,1.82) if east else (1.82,.49,.48), "iron")


def crown():
    m = Prop("crown_chandelier", "Люстра «Венец»", "Coronet chandelier", "ceiling",
             tall=True, light=15, gui=.61, particle="iron")
    m.group("Ceiling rose")
    m.centered("Rose", (8,31.54,8), (4.72,.92,4.72), "iron", rot=("y",45), faces={"down":"rosette"})
    m.centered("Nut", (8,30.77,8), (2.91,.73,2.91), "bronze")
    link(m,8,29.3,8)
    link(m,8,27.22,8,True)
    m.centered("Head", (8,25.39,8), (3.3,1.97,3.3), "iron")
    m.centered("Band", (8,25.8,8), (3.59,.61,3.59), "gold")
    m.group("Four slings")
    for s in (-1,1):
        for axis in (0,2):
            # Real straps at 22.5 degrees. A forged sleeve at each join.
            rot = ("z",s*22.5) if axis == 0 else ("x",-s*22.5)
            for i in range(5):
                y = 8.67+i*3.67
                p = [8,y,8]
                p[axis] += s*(8.66-(y-6.75)*.414214)
                m.centered("Iron stay", p, (.51,4.04,.5), "iron", rot=rot)
                p[1] += 1.18
                p[axis] -= s*.49
                m.centered("Turnbuckle", p, (.82,1.05,.82), "bronze" if i == 2 else "iron", rot=rot)
    m.group("Hammered octagon")
    for i, (sx,sz) in enumerate(((1,0),(1,1),(0,1),(-1,1),(-1,0),(-1,-1),(0,-1),(1,-1))):
        diag = sx*sz != 0
        radius = 6.12355 if diag else 8.66
        x,z = 8+sx*radius, 8+sz*radius
        rot = ("y",45*sx*sz) if diag else None
        for y,h,depth,mat in ((4.91,.42,1.26,"bronze"), (5.99,1.74,1.02,"iron"), (7.045,.37,1.32,"gold")):
            size = (depth,h,7.23) if sz == 0 else (7.23,h,depth)
            m.centered("Hoop", (x,y,z), size, mat, rot=rot)
        # At each seam a diamond applique hides both cut edges.
        dx, dz = [(8.66,3.587),(3.587,8.66),(-3.587,8.66),(-8.66,3.587),
                  (-8.66,-3.587),(-3.587,-8.66),(3.587,-8.66),(8.66,-3.587)][i]
        m.centered("Tie", (8+dx,5.86,8+dz), (1.94,3.34,1.94), "bronze", rot=("y",22.5))
        m.centered("Cap", (8+dx,4.02,8+dz), (1.47,1.02,1.47), "gold",rot=("y",45))
        m.centered("Jewel", (8+dx,3.07,8+dz), (.91,1.2,.91), "garnet",rot=("y",45))
        m.group("Eight lights")
        candle(m, 8+dx,7.53,8+dz, 2.74+(i%3)*.51, 1.45, (-1)**i)
        m.group("Hammered octagon")
    m.group("Pendant")
    m.centered("Rod", (8,18.05,8), (.78,12.88,.78), "bronze")
    for y in (22.5,16.9,12):
        m.centered("Bead", (8,y,8), (1.34,1.24,1.34), "gold",rot=("y",45))
    lantern(m,8,3.31,8)
    return m


def small_chandelier():
    m = Prop("cross_chandelier", "Люстра «Четыре огня»", "Four-light pendant", "ceiling",
             light=13, particle="bronze")
    m.group("Ceiling rose")
    m.centered("Rose", (8,15.51,8), (4.29,.98,4.29), "bronze",rot=("y",45), faces={"down":"rosette"})
    link(m,8,13.8,8)
    link(m,8,11.8,8,True)
    m.group("Spindle")
    m.centered("Knop", (8,10.03,8), (2.15,1.39,2.15), "gold",rot=("y",45))
    m.centered("Shaft", (8,6.52,8), (1.34,6.11,1.34), "iron")
    m.centered("Waist", (8,6.96,8), (2.1,2.05,2.1), "bronze",faces={"north":"rosette","south":"rosette"})
    m.centered("Hub", (8,3.11,8), (3.55,2.5,3.55), "bronze",rot=("y",45))
    m.centered("Point", (8,1.16,8), (1.7,1.94,1.7), "gold",rot=("y",45))
    m.group("Four scrolled branches")
    for s in (-1,1):
        for axis in (0,2):
            p = [8,3.45,8]
            p[axis] += s*3.27
            rot = ("z",22.5*s) if axis == 0 else ("x",-22.5*s)
            size = (5.74,.94,.94) if axis == 0 else (.94,.94,5.74)
            m.centered("Branch",p,size,"bronze",rot=rot)
            p[axis] += s*2.15
            p[1] = 4.93
            m.centered("Cup holder",p,(1.41,1.88,1.41),"iron")
            candle(m,p[0],5.86,p[2],3.05+(.7 if axis == 0 else 0),1.49,s)
    return m


def lantern(m, x, y, z):
    for h, width, tall, mat in ((.3,2.04,.6,"gold"),(.87,3.36,.62,"iron"),(1.38,4.96,.52,"bronze"),
                                (6.28,5.25,.59,"bronze"),(6.91,4.36,.7,"iron"),
                                (7.54,3.21,.58,"iron"),(8.13,1.78,.6,"gold")):
        m.centered("Stepped cap",(x,y+h,z),(width,tall,width),mat)
    m.centered("Amber panes", (x,y+3.8,z), (3.92,4.44,3.92), "glass",lit=True,omit=("up","down"))
    for s in (-1,1):
        for t in (-1,1):
            m.centered("Mullion", (x+s*1.98,y+3.81,z+t*1.98), (.51,4.51,.51), "iron")
            m.pin(x+s*1.98,y+3.86,z+t*1.98,size=.62)


def sconce():
    m = Prop("wall_lantern", "Настенный фонарь", "Amber wall lantern", "wall", light=14, particle="iron")
    m.group("Wall plate")
    m.centered("Back", (8,10.2,15.39), (3.16,9.43,1.22), "iron",faces={"north":"scales"})
    for y in (6.65,13.38):
        m.centered("Plate end", (8,y,15.28), (3.36,3.36,1.32), "bronze",rot=("z",45))
        m.pin(8,y,14.46,size=.9)
    m.group("Forged crook")
    m.centered("Beam", (8,13.37,9.34), (1.18,1.31,10.66), "iron")
    m.centered("Scroll", (8,10.93,12.07), (.88,.96,6.48), "bronze",rot=("x",45))
    m.centered("Nose", (8,13.45,4.53), (1.61,1.61,1.68), "gold",rot=("x",45))
    link(m,8,11.43,5.81)
    m.group("Lamp")
    lantern(m,8,1.94,5.81)
    m.centered("Finial", (8,1.32,5.81), (1.21,1.36,1.21), "iron",rot=("y",45))
    return m


def candles():
    m = Prop("candle_dish", "Подсвечник на три свечи", "Three-wick candle dish", "surface",
             light=11, gui=1.32, particle="bronze")
    m.group("Saucer")
    m.disc("Foot",8,0,8,6.5,.49,"iron")
    m.disc("Reflector",8,.49,8,9,.62,"bronze")
    m.disc("Dish",8,1.11,8,8.42,.26,"gold")
    m.group("Handle")
    for z in (6.92,9.08):
        m.centered("Loop", (13.26,1.32,z), (2.72,.59,.56), "bronze")
    m.centered("Handle", (14.51,1.34,8), (.63,.71,2.49), "gold")
    m.group("Three tapers")
    candle(m,6.19,1.37,9.21,5.49,1.91)
    candle(m,9.7,1.37,9.24,3.9,1.86,-1)
    candle(m,8,1.37,5.89,6.74,1.69)
    return m
