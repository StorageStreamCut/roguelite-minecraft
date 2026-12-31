"""Tableware. All contact surfaces start at zero, including the serving tray."""
from workshop import Prop


def mugs():
    m = Prop("ale_tankards", "Кружки с пеной", "Foaming tankards", "surface", gui=1.38)
    for i, (x,z,side) in enumerate(((5,6.35,-1),(10.75,9.3,1))):
        m.group(f"Tankard {i+1}")
        m.centered("Coaster", (x,.125,z), (4.38,.25,4.36), "leather", rot=("y", 22.5*side))
        m.centered("Staves", (x,2.38,z), (3.15,4.27,3.15), "ale")
        for y in (.63, 3.75, 4.42):
            m.centered("Hoop", (x,y,z), (3.37,.46 if y < 4 else .26,3.37), "pewter")
        for y in (1.13,3.65):
            m.centered("Handle lug", (x+side*2.08,y,z), (1.32,.56,.74), "bronze")
        m.centered("Handle", (x+side*2.73,2.38,z), (.51,2.84,.77), "pewter")
        m.centered("Seal", (x,2.37,z-1.6), (1.51,1.51,.18), "bronze", rot=("z",45),
                   faces={"north":"rosette"})
        m.group(f"Foam {i+1}")
        m.centered("Head", (x,4.76,z), (3.33,.5,3.29), "foam")
        for j, (dx,dz,b) in enumerate(((-.8,-.4,1.25), (.25,.51,1.45), (.87,-.57,.82))):
            m.centered("Froth", (x+dx*side, 5+.06*j,z+dz), (b,.53+.26*(j==i),b), "foam")
        m.centered("Spill", (x+side*.79,4.33,z-1.64), (.55,1.19,.33), "foam")
        m.centered("Drip", (x-side*.46,4.67,z+1.64), (.86,.65,.31), "foam")
    return m


def supper():
    m = Prop("supper_setting", "Похлёбка с хлебом", "Stew and bread", "surface", gui=1.14, particle="ceramic")
    m.group("Linen")
    m.box("Cloth", (.87,0,2.21), (15.13,.14,13.8), "linen", faces={"up":"napkin"})
    m.box("Fold", (1.32,.14,2.66), (3.08,.27,13.3), "cloth", faces={"up":"runner"})
    m.group("Slipware")
    x,z = 7.24, 6.72
    m.disc("Plate foot", x,.14,z,6.4,.34,"aqua")
    m.disc("Charger", x,.48,z,8.2,.37,"ceramic")
    m.disc("Bowl foot", x,.85,z,4.76,.49,"bronze")
    m.disc("Glazed bowl", x,1.34,z,5.86,1.05,"aqua")
    m.disc("Lip", x,2.39,z,6.55,.47,"rim")
    m.group("Stew")
    m.disc("Broth", x,2.86,z,5.73,.11,"stew")
    for dx,dz,s,mat in ((.1,.5,1.06,"bread"), (-1.35,-.65,.88,"broth"), (1.56,-.44,.68,"sage"),
                        (-1.67,.66,.42,"sage"),(.46,-1.23,.63,"pine"), (-.45,.19,.54,"sage")):
        m.centered("Garnish", (x+dx,3.02,z+dz), (s,.35,s*.78), mat, rot=("y",22.5))
    m.group("Bread")
    m.centered("Crust", (8.43,.88,12.35), (5.36,1.45,2.48), "bread", faces={"up":"loaf"})
    m.centered("Scored top", (8.43,1.82,12.35), (4.42,.58,2.12), "bread", faces={"up":"loaf"})
    m.group("Pewter spoon")
    m.box("Handle", (12.57,.14,3.45), (13.19,.53,10.22), "pewter")
    m.box("Grip", (12.42,.19,3.28), (13.34,.57,5.78), "walnut", faces={"up":"etched"})
    m.centered("Spoon", (12.88,.43,10.9), (1.64,.52,2.27), "pewter")
    m.centered("Well", (12.88,.7,10.87), (1.05,.05,1.58), "iron")
    return m


def carafe():
    m = Prop("wine_service", "Кувшин с кубками", "Ewer and goblets", "surface", gui=1.12, particle="aqua")
    m.group("Tray")
    m.box("Bed", (1.85,.02,2.65), (14.15,.42,13.35), "walnut", faces={"up":"bar"})
    for z in (2.68,13.32):
        m.centered("Rail", (8,.36,z), (12.6,.72,.44), "bronze")
    for x in (1.84,14.16):
        m.centered("Rim", (x,.375,8), (.44,.75,10.2), "bronze")
        side = 1 if x > 8 else -1
        for z in (6.2,9.8):
            m.centered("Lug", (x+side*.56,.72,z), (1.34,.61,.53), "gold")
        m.centered("Handle", (x+side*1.08,.71,8), (.55,.62,3.65), "bronze")
    m.group("Glazed ewer")
    x,z = 8.86,10.03
    m.centered("Pedestal", (x,.86,z), (3.71,.89,3.73), "bronze")
    m.centered("Lower lip", (x,1.4,z), (4.11,.45,4.09), "gold")
    m.disc("Belly", x,1.62,z,5.34,3.66,"aqua")
    m.disc("Shoulder", x,5.28,z,4.39,.98,"aqua")
    m.centered("Neck", (x,7.17,z), (2.4,1.82,2.38), "aqua")
    m.centered("Choker", (x,6.44,z), (2.74,.51,2.72), "rim")
    m.centered("Lip", (x,8.19,z), (2.93,.62,2.97), "gold")
    m.centered("Mouth", (x,8.51,z), (2.25,.04,2.29), "wine")
    m.centered("Pour", (x-1.82,8.16,z), (1.37,.58,1.55), "bronze", rot=("z",-22.5))
    m.centered("Handle top", (x+2.32,6.73,z), (2.54,.71,.88), "aqua", rot=("z",22.5))
    m.centered("Handle back", (x+3.68,5.66,z), (.73,3.58,.91), "aqua")
    m.centered("Handle foot", (x+3.09,3.95,z), (1.53,.81,.94), "gold")
    m.centered("Seal", (x,3.69,z-2.7), (1.81,1.81,.27), "bronze", faces={"north":"rosette"},rot=("z",45))
    m.group("Pair of cups")
    for x,z in ((4.44,6.08), (10.51,4.86)):
        m.centered("Base", (x,.65,z), (2.59,.46,2.59), "pewter")
        m.centered("Stem", (x,1.66,z), (.65,1.66,.65), "pewter")
        m.centered("Knop", (x,1.71,z), (.96,.66,.96), "gold",rot=("y",45))
        m.centered("Bowl", (x,2.65,z), (2.02,.76,2.02), "pewter")
        m.centered("Cup", (x,3.71,z), (2.67,1.43,2.68), "pewter")
        m.centered("Rim", (x,4.46,z), (2.89,.32,2.9), "gold")
        m.centered("Red wine", (x,4.63,z), (2.41,.03,2.42), "wine")
    return m
