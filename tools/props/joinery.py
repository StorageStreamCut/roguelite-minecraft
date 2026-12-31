"""Tavern joinery. The cross and lozenge motifs repeat on the service and ironwork."""
from workshop import Prop


def trestle():
    m = Prop("trestle_table", "Трапезный стол с дорожкой", "Refectory table", "table")
    m.group("Pegged trestles")
    for x in (3, 13):
        m.centered("Cross foot", (x, 1.65, 8), (2.5, 1.4, 12.5), "walnut", v=x)
        for z in (3, 13):
            m.centered("Heel", (x,.55,z), (2.7,1.1,2.4), "bog", v=z)
            m.centered("Bronze shoe", (x,1.4,z), (2.62,.45,2.1), "bronze")
        m.centered("Shoulder", (x,10.9,8), (2.6,2.3,12), "walnut", faces={"west":"knot","east":"knot"})
        m.centered("King post", (x,6.1,8), (2,8.2,3.4), "oak", v=x)
        for y in (2.8, 9.4):
            m.centered("Collar", (x,y,8), (2.45,.95,4), "bog")
            m.centered("Binding", (x,y,8), (2.56,.38,4.1), "bronze")
        for z, k in ((4.85, 1), (11.15,-1)):
            m.centered("Knee", (x,8.2,z), (1.5,5.25,1.55), "walnut", rot=("x", -45*k))
    m.box("Tusk tenon", (.75,3.9,7), (15.25,5.45,9), "walnut", faces={"east":"cut","west":"cut"})
    for x in (1.35,14.65):
        m.centered("Key", (x,4.65,8), (.62,2.65,.97), "pine")
    m.group("Quarter sawn oak")
    for i in range(4):
        z = .5+i*3.75
        m.box(f"Board {i+1}", (0,12,z), (16,14,z+3.72), "oak" if i != 2 else "pine",
              faces={"east":"cut","west":"cut"}, v=i)
        for x in (3,13):
            m.centered("Rose head", (x,14,z+1.5), (.5,.09,.5), "iron")
    m.group("Star runner")
    m.box("Twill", (5.1,14,.46), (10.9,14.09,15.54), "cloth", faces={"up":"runner"})
    for z, side in ((.35,"north"), (15.65,"south")):
        m.centered("Border", (8,11.67,z), (5.8,4.84,.22), "cloth", faces={side:"runner"})
        for i in range(7):
            m.centered("Fringe", (5.55+.81*i,9.12,z), (.4,.63+(i%2)*.34,.2), "gold")
    return m


def round_table():
    m = Prop("round_table", "Круглый стол на резной ноге", "Cooper’s round table", "table")
    m.group("Claw feet")
    for axis in (0,2):
        for s in (-1,1):
            foot = [8,.79,8]
            foot[axis] += s*4.8
            m.centered("Foot", foot, (2.6,1.58,2.6), "bog")
            m.centered("Foot cap", (foot[0],1.53,foot[2]), (2.7,.5,2.7), "bronze")
            p = [8,2.38,8]
            p[axis] += s*3
            length = [2.05,1.96,2.05]
            length[axis] = 5.2
            m.centered("Scalloped splay", p, length, "walnut",
                       rot=("z",-s*22.5) if axis == 0 else ("x",s*22.5))
    m.group("Turned pedestal")
    m.box("Carved shaft", (6.4,2,6.4), (9.6,12.25,9.6), "inlay")
    for y, h, width, material in ((3.1,1.12,4.9,"walnut"), (4.22,.68,4.3,"gold"),
                                   (5.0,1.2,3.65,"bog"), (8.5,.75,3.85,"bronze"),
                                   (9.25,1.45,4.75,"walnut"), (10.7,1.3,6.5,"bog")):
        m.centered("Turning", (8,y+h/2,8), (width,h,width), material,
                   rot=("y",45) if y == 5 else None)
    for x in (5, 11):
        m.centered("Top rail", (x,11.73,8), (1.85,1.45,10), "walnut")
    m.group("Coopered top")
    lengths = [7.6, 12, 14.4, 15.6, 14.4, 12, 7.6]
    for i, size in enumerate(lengths):
        z = 8+(i-3)*2.18
        m.centered("Oak stave", (8,13.15,z), (size,1.7,2.153), "pine" if i in (0,3,6) else "oak",
                   faces={"east":"cut","west":"cut"}, v=i)
        m.centered("Rim binding", (8,12.81,z), (size+.08,.55,2.18), "bronze")
        for s in (-1,1):
            m.centered("Plug", (8+s*(size/2-.8),14,z), (.42,.05,.42), "bog")
    m.centered("Inlaid compass", (8,14.025,8), (3.5,.05,3.5), "gold", faces={"up":"rosette"}, rot=("y",45))
    return m


def chair():
    m = Prop("gothic_chair", "Стул с ажурной спинкой", "Tracery chair", tall=True, gui=.84)
    m.group("Legs & stretchers")
    for x in (3.6,12.4):
        for z in (3.8,12.2):
            m.centered("Leg", (x,3.9,z), (1.52,7.4,1.6), "walnut", v=int(x+z))
            m.centered("Heel cap", (x,.55,z), (1.79,1.1,1.83), "bog")
            m.centered("Turned cuff", (x,1.25,z), (1.68,.37,1.77), "bronze")
        m.centered("Low brace", (x,3,8), (1.08,1.08,8.2), "oak", v=int(x))
    m.box("Footrest", (4.14,2.46,3.27), (11.86,3.6,4.36), "walnut")
    m.group("Leather seat")
    m.box("Shaped apron", (2.6,6.25,2.75), (13.4,7.75,13.25), "bog", faces={"north":"knot"})
    m.box("Seat", (2,7.75,2), (14,8.56,13.4), "oak")
    m.box("Welting", (2.36,8.56,2.25), (13.64,8.94,11.82), "bronze")
    m.box("Tufted oxhide", (2.55,8.94,2.42), (13.45,9.66,11.64), "leather", faces={"up":"saddle"})
    for x in (3.1,5.55,8,10.45,12.9):
        m.pin(x,9.08,2.4,size=.38)
    m.group("Tracery")
    for x, direction in ((3.6,1),(12.4,-1)):
        m.centered("Stile", (x,14.21,12.54), (1.66,11.35,1.71), "walnut")
        for y in (10.2, 18.6):
            m.centered("Bead", (x,y,12.54), (1.95,.61,1.99), "bronze")
        m.centered("Finial", (x,20.18,12.54), (1.64,1.64,1.64), "gold", rot=("y",45))
        m.centered("Crook", (8-2.28*direction,19.5,12.54), (5.43,1.4,1.4), "oak", rot=("z",22.5*direction))
        m.centered("Lattice", (8-1.6*direction,15.92,12.55), (1.05,4.7,1), "oak", rot=("z",-45*direction))
        m.centered("Lattice", (8-1.6*direction,12.73,12.55), (1.06,4.71,1.01), "oak", rot=("z",45*direction))
    m.centered("Sill", (8,10.86,12.6), (8.43,1.2,1.32), "walnut", faces={"north":"knot","south":"knot"})
    m.centered("Crest", (8,19.26,12.53), (2.95,2.95,1.84), "bronze", rot=("z",45))
    m.centered("Oxblood stone", (8,19.26,12.53), (1.95,1.95,2.04), "garnet", rot=("z",45))
    return m


def stool():
    m = Prop("bar_stool", "Барный табурет", "Alehouse stool")
    m.group("Raked legs")
    for s in (-1,1):
        for z in (4.7,11.3):
            x = 8+s*3.54
            m.centered("Raked leg", (x,4.8,z), (1.33,9.65,1.5), "walnut", rot=("z",22.5*s))
            m.centered("Shoe", (8+s*5.15,.62,z), (1.74,1.24,1.72), "iron")
            m.centered("Lace", (8+s*5.05,1.17,z), (1.72,.38,1.65), "bronze")
        m.centered("Side rail", (8+4.15*s,3.26,8), (1,.95,6.64), "oak")
    for z in (4.7,11.3):
        m.centered("Foot rail", (8,3.2,z), (9.5,1.05,1.04), "walnut")
        m.centered("Worn brass", (8,3.36,z), (5.8,1.01,1.15), "bronze")
    m.group("Seat")
    m.disc("Frame",8,8.7,8,10.6,1.36,"oak")
    m.disc("Piping",8,10.06,8,11,.39,"gold")
    m.disc("Cushion",8,10.45,8,10.58,.96,"leather")
    m.centered("Embossed pad", (8,11.495,8), (6.8,.17,6.8), "leather", faces={"up":"saddle"},rot=("y",45))
    for k in (-1,0,1):
        for s in (-1,1):
            m.pin(8+k*1.65,10.79,8+s*5.26,size=.38)
            m.pin(8+s*5.26,10.79,8+k*1.65,size=.38)
    return m



def counter(corner=False):
    m = (Prop("bar_corner", "Угол барной стойки", "Taproom corner") if corner
         else Prop("bar_counter", "Барная стойка", "Taproom counter"))
    m.group("Open shelves")
    left, right = (.4, 12.35 if corner else 15.6)
    for y in (.22,6.6,12.95):
        m.box("Shelf", (left,y,3.8), (right,y+.87,14.4), "walnut", faces={"south":"oak"}, v=int(y))
    for x in (.7, right-.5):
        m.centered("End panel", (x,7.37,9.3), (1.1,13.3,10.36), "bog", v=int(x))
    for east in ([False,True] if corner else [False]):
        m.group("East stile" if east else "Guest side")
        def carving(title, x, y, z, w, h, depth, material, front=None, angle=0):
            if east and title in {"Plinth", "Moulding", "Cornice", "Crest rail", "Foot rail"}:
                start, end = z+depth/2, x+w/2
                x, w = (start+end)/2, end-start
            pos = (16-z,y,x) if east else (x,y,z)
            size = (depth,h,w) if east else (w,h,depth)
            front_face = "east" if east else "north"
            rot = ("x",-angle) if east else ("z",angle)
            m.centered(title, pos, size, material, faces={front_face:front or material}, rot=rot)
        # Outer mitre. The second carved face butts into the first.
        x0, x1 = ((3.1,16) if east else (0,13.8)) if corner else (0,16)
        mid, span = (x0+x1)/2, x1-x0
        carving("Plinth",mid,1.04,3.52,span,2.08,2.72,"bog")
        carving("Moulding",mid,2.38,3.32,span,.6,2.59,"bronze")
        carving("Blind panel",mid,7.36,3.41,span,9.36,1.91,"walnut")
        carving("Verdigris",mid,7.78,2.41,span-3.1,9,.51,"inlay","bar")
        carving("Cornice",mid,12.97,3.2,span,1.86,3.12,"bog","knot")
        carving("Crest rail",mid,11.86,2.65,span-.34,.48,1.46,"gold")
        for s in (-1,1):
            p = mid + s*(span*.5-1.24)
            carving("Stile",p,7.21,2.12,1.81,9.4,1.64,"oak")
            carving("Foot",p,3.36,2.05,2.08,1.34,1.9,"walnut")
            carving("Fillet",p,10.95,2.08,2.1,1.22,1.88,"walnut")
            carving("Gilt stop",p,10.39,1.63,2.17,.4,1.21,"gold")
            carving("Brace",p-s*1.74,10.55,1.91,3.21,.88,1.01,"walnut",angle=-45*s)
            carving("Button",p,3.42,1.02,.52,.52,.32,"gold")
            carving("Spur",p,1.56,1.63,.8,.82,2.1,"iron")
        carving("Boss",mid,7.23,1.98,3.32,3.32,.68,"bronze","gilt",45)
        carving("Enamel",mid,7.23,1.57,2.46,2.46,.39,"oxblood","rosette",45)
        start = .84 if east else 0
        stop = (15.66 if corner and not east else 16)
        carving("Foot rail",(start+stop)/2,1.57,.79,stop-start,.78,.79,"bronze")
        carving("Foot rail polish",mid,1.57,.79,span-5,.91,.92,"gold")
    m.group("Lacquered counter")
    m.box("Shadow line", (0,13.9,.65), (15.18 if corner else 16,14.48,15.46), "walnut")
    for i in range(4):
        z = i*4
        m.box("Board", (0,14.48,z), (16,16,z+3.98), "pine" if i == 1 else "oak", v=i,
              faces={"north":"oak","east":"cut","west":"cut"})
    m.box("Lip", (0,14.09,.12), (16,14.48,.65), "gold")
    if corner:
        m.box("Mitre", (15.18,14.1,.65), (15.9,14.48,16), "gold")
        m.centered("Keystone", (12.31,16.02,3.7), (3.4,.04,3.4), "bronze", rot=("y",45), faces={"up":"rosette"})
    return m
