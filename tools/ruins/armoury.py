"""Broken infantry equipment. No inventories or weapons can be collected here."""

from relic import Relic


def trestle(p):
    p.group("Charred oak frame")
    for x in (1.63, 14.37):
        p.c("Sledge", x, 1.18, 9.07, 2.77, 2.36, 10.28, "char")
        p.c("Heel", x, 1.32, 2.71, 3.04, 2.64, 2.44, "mail")
        p.c("Upright", x, 10.16, 9.79, 1.93, 17.05, 2.21, "oak")
        p.c("Brace", x, 5.51, 11.69, 1.44, 8.48, 1.71, "char", rot=("x", -22.5))
        for y in (4.72, 15.28, 18.42):
            p.c("Iron tie", x, y, 9.74, 2.31, 1.69, 2.69, "rust" if y == 4.72 else "mail")
            p.stud(x, y, 8.22, "gilt")
        p.c("Point", x, 19.86, 9.79, 1.68, 1.68, 1.77, "green", 45)
        p.c("Ratchet", x, 4.35, 6.17, 1.8, 1.53, 4.77, "mail")
    p.c("Upper beam", 8, 15.21, 9.62, 13.43, 2.86, 2.21, "char", faces={"south": "char.knot"})
    p.c("Lower beam", 8, 4.59, 9.68, 12.15, 2.46, 2.33, "oak")
    p.c("Cradle", 8, 2.94, 6.09, 12.97, 1.67, 4.58, "char")
    p.c("Lip", 8, 4.02, 4.14, 15.55, 2.07, 1.19, "oak")
    p.c("Shoe", 8, 3.15, 3.54, 15.76, 0.81, 0.92, "mail")
    for x in (2.01, 13.99):
        p.stud(x, 4.42, 3.43, "gilt", 0.73)


def blades():
    p = Relic("blades", "Клинки разорённой стражи", "Swords of the fallen watch", tall=True, particle="char")
    trestle(p)
    for i, (x, h, m) in enumerate(((3.69, 16.91, "rust"), (8, 21.64, "gilt"), (12.31, 17.57, "green"))):
        p.group(("Broken sword", "Ceremonial greatsword", "Hunting knife")[i])
        hero = i == 1
        w = 3.19 if hero else 1.89
        p.c("Grip in rack", x, 15.41, 7.23, w + 1, 1.42, 2.67, "mail")
        p.c("Stop", x, 15.19, 5.95, w + 0.93, 0.69, 1.39, "rust")
        p.band(
            "Blade", 3.41, h - 3.41, w, 1.09, "tin", x=x, z=6.28, faces={"north": "mail" if not hero else "tin"}
        )
        p.band("Fuller", 4.56, h - 5.22, w * 0.32, 1.38, "green" if hero else "coal", x=x, z=6.28)
        p.c("Quillons", x, h, 6.26, 6.96 if hero else 4.65, 0.89, 1.34, m)
        p.c("Crosspiece", x, h, 6.11, w * 0.82, w * 0.82, 1.89, "mail", 45)
        p.c("Cabochon", x, h, 5.01, w * 0.52, w * 0.52, 0.81, "aqua" if hero else "gilt", 45)
        grip = 6.42 if hero else (3.17 if i == 0 else 4.27)
        p.band("Grip", h + 0.35, grip, 1.36 if hero else 1.01, 1.26, "ox" if hero else "char", x=x, z=6.24)
        for j in range(3):
            p.c("Wire", x, h + 0.91 + j * (grip - 0.88) / 2, 6.21, 1.54 if hero else 1.15, 0.42, 1.36, m)
        y = h + grip + 1.23
        a = 2.71 if hero else 1.74
        p.c("Pommel", x, y, 6.24, a, a, 1.66, m, 45)
        if hero:
            p.c("Jewel", x, y, 5.34, 1.59, 1.59, 0.66, "aqua", 45)
            for s in (-1, 1):
                p.c("Wing", x + 3.46 * s, h + 0.84, 6.28, 1.03, 3.19, 1.39, "gilt", -s * 45)
                p.c("Tine", x + 2.99 * s, h + 1.54, 6.29, 0.58, 2.99, 1.12, "tin", -s * 22.5)
            p.rose(x, 18.71, 5.41, 1.51, "gilt", "green")
    return p


def pikes():
    p = Relic("pikes", "Пики и топор дозора", "Watch pikes and axe", tall=True, particle="char")
    trestle(p)
    for j, (x, end) in enumerate(((3.32, 24.49), (7.81, 26.35), (12.48, 22.72))):
        p.group(("Boar spear", "Long pike", "Bearded axe")[j])
        p.band("Staff", 3.53, end - 3.53, 1.18, 1.26, "oak", x=x, z=6.53)
        p.c("Keeper", x, 15.38, 7.36, 2.1, 1.72, 2.79, "mail")
        p.stud(x, 15.38, 5.9, "rust", 0.85)
        for y in (5.76, end - 1.42, end - 0.58):
            p.c("Wire", x, y, 6.53, 1.54, 0.59, 1.57, "rust" if j == 2 else "gilt")
        if j == 2:
            p.c("Socket", x, end, 6.55, 2.08, 4.78, 1.91, "mail")
            p.c("Spur", x - 1.43, end + 1.23, 6.63, 2.84, 0.93, 1.28, "tin", 22.5)
            p.c("Forging", x + 1.61, end + 0.7, 6.52, 2.65, 3.37, 1.23, "mail")
            p.c("Edge", x + 2.89, end + 0.52, 6.49, 1.08, 5.36, 1.1, "tin")
            p.c("Beard", x + 2.18, end - 1.69, 6.47, 1.19, 3.45, 1.03, "tin", -22.5)
            p.stud(x, end + 0.92, 5.49, "gilt", 0.93)
        else:
            p.c("Blade", x, end + 2.07, 6.52, 1.77, 4.42, 0.97, "tin")
            p.c("Point", x, end + 4.22, 6.51, 1.22, 1.22, 1.02, "tin", 45)
            p.c("Ridge", x, end + 1.71, 5.98, 0.49, 4.17, 0.54, "mail")
            p.c("Leaf", x, end + 0.61, 6.51, 2.31, 2.31, 1.06, "tin", 45)
            p.c("Spike", x, end + 4.64, 6.49, 0.62, 1.39, 0.76, "tin")
            if j == 0:
                for s in (-1, 1):
                    p.c("Barb", x + s * 1.35, end - 0.94, 6.45, 0.78, 3.21, 1.38, "mail", -s * 45)
                p.c("Scarf", x - 0.78, end - 3.07, 6.76, 1.94, 4.83, 1.19, "ox", -22.5)
    p.group("Round buckler")
    p.c("Field", 8, 9.13, 4.12, 8.19, 8.17, 0.95, "pine", faces={"north": "pine.stag"})
    p.c("Field bevel", 8, 9.13, 4.22, 7.74, 7.74, 1.06, "green", 45)
    p.ring("Rim", (8, 9.13, 3.74), 5.24, 0.94, 1.57, "gilt", count=16)
    p.ring("Ebon band", (8, 9.13, 3.41), 4.61, 0.71, 1.27, "mail", count=16)
    for dx, dy in ((0, 5), (0, -5), (-5, 0), (5, 0)):
        p.stud(8 + dx, 9.13 + dy, 2.87, "tin", 0.81)
    return p


def stakes():
    p = Relic("stakes", "Рогатки и колья", "Sharpened stakes", particle="char")
    p.group("Splayed stakes")
    for i, (x, h, z) in enumerate(
        ((2.49, 10.64, 8.21), (6.08, 14.14, 7.32), (9.83, 11.86, 8.13), (13.48, 12.73, 7.59))
    ):

        def stave(name, j, w, d, mat, x=x, z=z, i=i):
            p.c(name, x, j, z, w, d, w if i % 2 else w * 0.91, mat, rot=("x", -22.5), origin=(x, 6, z))

        stave("Charred stake", h / 2 + 0.035, 2.52, h - 0.04, "char" if i % 2 else "oak")
        stave("Hewn end", h - 0.34, 2.09, 1.59, "oak")
        stave("Fresh cut", h + 1.04, 1.26, 1.67, "rope")
        stave("Point", h + 2.03, 0.62, 0.91, "rope")
        stave("Binding", 7.36, 2.81, 0.87, "rope")
    p.group("Bracing")
    for s in (-1, 1):
        p.c("A-frame", 8 + 5.25 * s, 4.89, 10.02, 2.39, 9.33, 2.58, "char", rot=("x", -22.5))
        p.c("Strut", 8 + 5.25 * s, 1.06, 9.63, 2.72, 2.12, 8.56, "oak")
    p.c("Cross rail", 8, 5.63, 6.03, 15.98, 2.63, 2.25, "char")
    for x in (2.43, 6.09, 9.84, 13.55):
        p.c("Lashing", x, 5.65, 5.59, 0.66, 3.54, 1.93, "rope", 22.5)
        p.c("Lashing", x, 5.71, 5.43, 0.63, 3.61, 1.94, "rope", -22.5)
    return p


def mantlet():
    p = Relic("mantlet", "Осадный щит короны", "Royal mantlet", tall=True, particle="oak")
    p.group("Wheeled timber wall")
    for j in range(5):
        h = (20.36, 23.04, 25.61, 22.64, 18.76)[j]
        x = 2.13 + 2.94 * j
        p.band("Scarred board", 2.32, h, 2.88, 2.32, "oak" if j % 2 else "char", x=x, z=5.1)
        p.band("Iron cap", 2.32 + h, 1.13, 2.92, 2.66, "mail", x=x, z=5.1)
    for y in (4.39, 18.84):
        p.c("Rail", 8, y, 6.49, 15.76, 2.53, 2.34, "char")
        p.c("Binding", 8, y, 3.82, 15.89, 1.91, 0.73, "mail")
        for x in (1.72, 5.41, 10.64, 14.27):
            p.stud(x, y, 3.31, "gilt", 0.85)
    for x in (2.47, 13.53):
        p.c("Rest", x, 1.51, 8.13, 2.63, 2.82, 14.14, "char")
        p.c("Brace", x, 8, 9.53, 1.87, 14.56, 2.04, "oak", rot=("x", -22.5))
        for z in (2.54, 13.76):
            p.c("Foot binding", x, 1.53, z, 2.99, 3.06, 1.27, "rust")
        p.c("Mantlet strap", x, 11.73, 3.92, 1.31, 13.28, 0.68, "rust")
    p.group("Coronation shield")
    p.c("Pavise", 8, 12.71, 3.46, 9.12, 12.32, 1.36, "ox", faces={"north": "ox.crown"})
    p.c("Point", 8, 6.9, 3.52, 6.29, 6.29, 1.29, "ox", 45)
    p.c("Gilt rim", 8, 18.91, 3.02, 10.31, 0.84, 1.22, "gilt")
    for s in (-1, 1):
        p.c("Angled rim", 8 + s * 2.39, 4.55, 3.12, 0.78, 6.91, 1.13, "gilt", -45 * s)
        p.c("Rim", 8 + s * 4.74, 12.77, 3.11, 0.87, 12.42, 1.27, "gilt")
    p.stud(8, 6.74, 2.56, "green", 1.82)
    p.c("Chamfer", 8, 25.48, 3.99, 3.36, 3.36, 0.98, "mail", 45)
    p.rose(8, 25.41, 3.39, 1.83)
    p.group("Broken arrows")
    for x, y, z in ((1.72, 16.33, 2.45), (12.51, 20.24, 2.36), (13.67, 15.8, 2.54)):
        p.c("Shaft", x, y, z, 0.39, 0.39, 4.42, "rope", rot=("x", 22.5))
        p.c("Fletching", x, y + 0.68, z - 1.42, 0.97, 0.45, 1.51, "pine", rot=("x", 22.5))
    return p


def chips():
    p = Relic("chips", "Каменная осыпь", "Loose masonry", "scatter", particle="grey")
    p.group("Masonry")
    for i, (x, z, w, h, d, m, r) in enumerate(
        (
            (5, 9.14, 6.39, 3.44, 4.62, "rain", -22.5),
            (10.91, 7.06, 6.93, 2.43, 4.84, "grey", 22.5),
            (4.69, 3.62, 4.26, 1.51, 3.61, "lichen", 45),
            (6.98, 12.83, 3.12, 1.73, 1.95, "grey", -22.5),
            (12.31, 11.83, 2.46, 1.31, 3.11, "rain", 45),
            (9.13, 2.91, 2.29, 0.89, 2.18, "rain", 22.5),
        )
    ):
        p.c("Spall", x, h / 2, z, w, h, d, m, rot=("y", r))
    p.c("Lost volute", 6.23, 3.41, 8.87, 4.46, 2.78, 3.14, "grey", 22.5)
    p.c("Copper binding", 6.23, 3.41, 8.87, 1.17, 2.98, 3.37, "green", 22.5)
    p.c("Shale", 4.87, 4.56, 9.87, 2.64, 0.77, 2.04, "lichen", rot=("y", 45))
    for j, (x, z) in enumerate(((1.54, 6.33), (2.51, 12), (12.81, 3.61), (10.1, 13.77), (14.43, 9.68))):
        p.c("Chip", x, 0.42, z, 1.36, 0.84, 1.03, "grey" if j % 2 else "rain", rot=("y", 45))
    return p


def scrap():
    p = Relic("scrap", "Сломанный клинок", "Broken sword and debris", "scatter", particle="mail")
    p.group("Discarded steel")

    def scrap_piece(label, x, y, z, w, h, d, m):
        p.c(label, x, y, z, w, h, d, m, rot=("y", 22.5), origin=(8, 0, 8))

    scrap_piece("Broken blade", 6.21, 0.38, 7.21, 6.44, 0.76, 2.17, "tin")
    scrap_piece("Fuller", 6.86, 0.8, 7.21, 5.13, 0.14, 0.53, "green")
    scrap_piece("Splinter", 3.17, 0.41, 7.91, 2.11, 0.72, 0.83, "mail")
    scrap_piece("Quillon", 9.8, 0.74, 7.21, 1.01, 1.48, 6.72, "gilt")
    scrap_piece("Grip", 12.05, 0.69, 7.21, 3.67, 1.21, 1.05, "ox")
    scrap_piece("Pommel", 14.29, 0.81, 7.21, 1.43, 1.62, 1.72, "gilt")
    scrap_piece("Emerald", 9.81, 1.28, 7.21, 1.72, 1.06, 1.62, "aqua")
    p.c("Blade tip", 5.17, 0.37, 4.03, 4.82, 0.74, 1.95, "tin", rot=("y", -22.5))
    p.group("Strap and hasp")
    p.ring("Buckle", (11.48, 0.61, 11.21), 2.29, 0.77, 1.15, "rust", axis="y")
    p.c("Tongue", 12.51, 0.85, 11.21, 2.73, 0.63, 0.61, "gilt")
    p.c("Belt", 7.68, 0.46, 12.73, 4.31, 0.92, 1.63, "char", rot=("y", 22.5))
    p.c("Broken wood", 12.23, 0.54, 4.16, 4.37, 1.08, 1.64, "oak", rot=("y", -22.5))
    return p


def designs():
    return [blades(), pikes(), stakes(), mantlet(), chips(), scrap()]
