"""Double-sided wayfinding signs and static armoury displays. No equippable weapons."""
from workshop import Prop


def sign(tavern=True):
    m = (Prop("tavern_sign", "Вывеска «Медная звезда»", "Copper Star sign", "wall") if tavern
         else Prop("armory_sign", "Вывеска оружейной", "Armoury sign", "wall"))
    m.group("Forked wall bracket")
    m.box("Backplate", (6.91,7.27,14.87), (9.09,15.92,16), "iron", faces={"north":"scales"})
    for y in (8,14.26):
        m.centered("Flange", (8,y,15.37), (3.53,1.14,1.22), "bronze")
        for x in (6.91,9.09):
            m.pin(x,y,14.71,size=.43)
    m.centered("Arm", (8,14.37,8), (1.05,1.18,14.71), "walnut", faces={"east":"knot","west":"knot"})
    m.centered("Spike", (8,14.32,1.09), (1.58,1.58,1.58), "gold",rot=("x",45))
    m.centered("Knee", (8,12.5,13.13), (.68,1.01,4.78), "iron",rot=("x",45))
    for z in (3.52,10.18):
        m.centered("Hanger", (8,14.33,z), (1.36,1.57,.96), "bronze")
        for k in (-1,1):
            m.centered("Loop", (8,12.39,z+.47*k), (.46,2.52,.38), "iron")
            m.centered("Link", (8,12.39+k*1.14,z), (.48,.41,1.29), "iron")
    m.group("Painted board")
    material = "inlay" if tavern else "oxblood"
    motif = "tavern" if tavern else "armoury"
    m.centered("Field", (8,6.99,6.85), (1.5,8.48,11.38), material, faces={"east":motif,"west":motif})
    for z in (1.09,12.61):
        m.centered("Frame", (8,7.02,z), (1.91,8.24,.75), "walnut")
        for y in (3.55,10.4):
            m.centered("Clamp", (8,y,z), (2.12,1.13,.97), "gold")
    m.centered("Header", (8,11.22,6.85), (1.88,.8,11.39), "walnut")
    if tavern:
        m.centered("Rail", (8,2.78,6.85), (1.88,.84,11.63), "walnut")
        m.centered("Drop", (8,2.07,6.85), (1.38,.68,7.62), "inlay")
        m.centered("Gilt drop", (8,1.58,6.85), (1.42,.37,5.21), "gold")
    else:
        for i, width in enumerate((10.62,8.7,6.3,3.54)):
            m.centered("Escutcheon", (8,2.61-i*.6,6.85), (1.52,.6,width), "oxblood")
            for s in (-1,1):
                m.centered("Edge", (8,2.6-i*.6,6.85+s*width/2), (1.86,.6,1.12), "bronze")
        m.centered("Point", (8,.41,6.85), (1.92,.77,2.49), "gold")
    for s in (-1,1):
        m.group("Relief A" if s == 1 else "Relief B")
        def emblem(title, u,y,w,h,mat, depth=.15, angle=0, layer=0):
            x = 8+s*(.73+depth/2+layer)
            m.centered(title,(x,y,6.85-s*u),(depth,h,w),mat,rot=("x",angle*s))
        if tavern:
            emblem("Handle",2.05,6.68,1.81,2.68,"gold",depth=.31)
            emblem("Handle void",2.11,6.68,.78,1.43,"inlay",depth=.13,layer=.31)
            emblem("Tankard",-.4,6.59,3.69,4.05,"ale",depth=.59)
            for y in (4.72,7.91):
                emblem("Band",-.41,y,4.02,.58,"gold",depth=.7)
            emblem("Foam",-.39,8.75,4.45,1.06,"foam",depth=.74)
            emblem("Crest",-.8,9.37,2.31,.61,"foam",depth=.6)
            emblem("Drop",-1.27,8.06,.64,1.41,"foam",depth=.34,layer=.64)
            emblem("Rose",-.34,6.26,1.61,1.61,"rosette",depth=.21,layer=.59,angle=45)
        else:
            for k in (-1,1):
                depth = .25 if k == 1 else .48
                emblem("Blade",.48*k,7.51,.97,7.2,"steel",depth=depth,angle=-45*k)
                emblem("Point",3*k,10.03,.69,.69,"steel",depth=depth+.02)
                emblem("Quillon",-2.13*k,4.9,3.05,.57,"gold",depth=depth+.05,angle=-45*k)
                emblem("Grip",-2.86*k,4.17,.54,1.94,"binding",depth=depth,angle=-45*k)
                emblem("Pommel",-3.49*k,3.56,.84,.84,"gold",depth=depth+.08,angle=45)
            emblem("Boss",0,6.97,1.63,1.63,"gold",depth=.42,layer=.39,angle=45)
            emblem("Stone",0,6.97,.91,.91,"garnet",depth=.24,layer=.78,angle=45)
    return m


def rack_frame(m, top):
    m.group("Freestanding frame")
    for s in (-1,1):
        x = 8+s*6.43
        m.centered("Foot", (x,1.04,8.08), (2.58,1.76,10.84), "walnut",v=int(x))
        for z in (3.44,12.7):
            m.centered("Shoe", (x,.79,z), (2.77,1.58,1.65), "iron")
            m.pin(x,1.96,z,size=.46)
        m.centered("Post", (x,top/2+1.49,8.64), (1.95,top,2.42), "walnut",v=int(x))
        m.centered("Buttress", (x,3.8,11.32), (1.36,5.49,1.35), "oak",rot=("x",-45))
        m.centered("Head cap", (x,top+1.76,8.64), (2.4,.84,2.78), "bronze")
        m.centered("Spike", (x,top+2.52,8.64), (1.62,.8,1.62), "gold",rot=("y",45))
        for y in (3.5,top-.58):
            m.centered("Ferrule", (x,y,8.64), (2.21,1.61,2.66), "iron")
            m.pin(x,y,7.13)
    m.centered("Low rail", (8,3.36,8.7), (11.94,2.2,1.75), "bog",faces={"south":"knot"})
    m.centered("Top rail", (8,top-.78,8.55), (11.96,2.46,1.94), "oak",faces={"south":"knot"})
    m.centered("Trough", (8,2.29,5.88), (14.69,1.29,3.97), "oak")
    m.centered("Front rail", (8,3.25,4.25), (14.28,1.76,.94), "bog",faces={"north":"knot"})
    m.centered("Front bead", (8,4.27,4.24), (14.65,.43,1.12), "bronze")
    for x in (1.8,14.2):
        m.pin(x,3.22,3.71)


def swords():
    m = Prop("sword_rack", "Стойка с мечами", "Sword rack", tall=True, gui=.74)
    rack_frame(m,16.72)
    for i, x in enumerate((3.27,8,12.73)):
        m.group(f"Blade {i+1}")
        y = (17.62,19.1,17.62)[i]
        w = (1.37,1.74,1.46)[i]
        gem = ("garnet","aqua","garnet")[i]
        hilt = ("pewter","gold","bronze")[i]
        m.centered("Slotted stop", (x,15.83,6.55), (2.98,1.61,2.36), "leather")
        m.centered("Frog", (x,15.74,5.23), (2.52,.79,.53), "iron")
        for side in (-1,1):
            m.pin(x+side*.92,15.74,4.91,size=.32)
        m.box("Fullered steel", (x-w/2,2.91,5.48), (x+w/2,y,6.31), "steel",
              faces={"north":"fuller","south":"fuller"})
        m.centered("Rain guard", (x,y-.91,5.83), (w+.34,1.42,1.1), "iron",faces={"north":"scales"})
        m.centered("Quillons", (x,y,5.83), (3.92,.68,1.08), hilt)
        for k in (-1,1):
            m.centered("Stop", (x+k*1.81,y-.26,5.83), (.66,1.12,1.06), hilt,rot=("z",-22.5*k))
        m.centered("Hilt jewel", (x,y,5.72), (1.25,1.25,1.45), gem,rot=("z",45))
        grip = 5.29 if i == 1 else 4.07
        m.centered("Grip", (x,y+.39+grip/2,5.83), (.86,grip,.88), "binding" if i != 2 else "inlay")
        for dy in (1.12,grip+.23):
            m.centered("Grip wire", (x,y+dy,5.83), (1.02,.46,1.02), hilt)
        m.centered("Pommel", (x,y+grip+1,5.83), (1.48,1.43,1.31), hilt,rot=("z",45))
        m.centered("Cabochon", (x,y+grip+1,5.16), (.83,.83,.44), gem,rot=("z",45))
    return m


def polearms():
    m = Prop("polearm_rack", "Стойка караула", "Watch polearm stand", tall=True, gui=.64)
    rack_frame(m,17.65)
    m.group("Ash shafts")
    for x,h in ((3.85,23.41),(11.3,21.5)):
        m.box("Shaft", (x-.52,2.91,5.51), (x+.52,h,6.53), "pine")
        m.centered("Loop", (x,16.88,6.23), (1.98,1.4,2.89), "binding")
        m.pin(x,16.88,4.69)
        for y in (5,19.42,h-.53):
            m.centered("Ferrule", (x,y,6.02), (1.23,.89,1.24), "bronze")
    m.group("Winged spear")
    m.centered("Socket", (3.85,23.87,6.02), (1.44,1.92,1.42), "iron")
    m.centered("Lugs", (3.85,24.07,6.02), (4.09,.61,1.08), "gold")
    m.centered("Leaf", (3.85,26.67,6.02), (2.22,4.24,.91), "steel",faces={"north":"fuller","south":"fuller"})
    m.centered("Point", (3.85,28.76,6.02), (1.56,1.56,.89), "steel",rot=("z",45))
    m.centered("Ridge", (3.85,29.36,6.02), (.63,1.93,.7), "steel")
    m.group("Poleaxe")
    m.centered("Socket", (11.3,23.26,6.03), (1.81,3.6,1.66), "iron",faces={"north":"rosette"})
    m.centered("Spike", (11.3,26.18,6.02), (.95,2.62,.94), "steel")
    m.centered("Point", (11.3,27.53,6.02), (.72,.72,.74), "steel",rot=("z",45))
    m.centered("Fluke", (9.43,23.56,6.02), (2.31,1.02,.84), "steel",rot=("z",22.5))
    m.centered("Blade", (13.58,23.39,6.02), (3.38,2.77,1.02), "iron",faces={"north":"scales"})
    m.centered("Edge", (15.25,23.34,6.02), (1.04,4.48,.87), "steel")
    for k in (-1,1):
        m.centered("Beak", (14.18,23.33+k*2.08,6.01), (2.62,1.42,.97), "steel",rot=("z",45*k))
        m.centered("Face", (14.13,23.33+k*1.43,6.01), (2.15,1.03,1.11), "iron",rot=("z",45*k))
    m.group("Embossed shield")
    for i, width in enumerate((10.81,12.34,12.34,10.75,8.26,5.6,2.93)):
        y = 15.18-1.6*i
        m.centered("Plank", (8,y,4.18), (width-.9,1.6,1.45), "oxblood",v=i)
        for s in (-1,1):
            m.centered("Rim", (8+s*width/2,y,4.13), (.9,1.6,1.78), "bronze")
            m.pin(8+s*width/2,y,3.14,size=.4)
    m.centered("Crest rail", (8,16.13,4.13), (11.63,.67,1.82), "gold")
    m.centered("Star field", (8,11.61,3.43), (6.26,6.26,.39), "inlay",faces={"north":"shield"},rot=("z",45))
    for a in (-1,1):
        m.centered("Sun ray", (8,11.58,3.11), (7.02,.76,.53), "gold",rot=("z",45*a))
    m.centered("Boss", (8,11.58,2.91), (3.04,3.04,1.04), "bronze",rot=("z",45))
    m.centered("Rose", (8,11.58,2.25), (2.25,2.25,.78), "rosette")
    return m
