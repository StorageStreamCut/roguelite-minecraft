"""Handed hinged doors and the counterweighted iron portcullis."""

from quarry import Unit


def door(solar):
    u = Unit(
        "vesper_door" if solar else "vigil_door",
        "Дверь солнечной капеллы" if solar else "Дверь ночного дозора",
        "Vesper door" if solar else "Vigil door",
        "door",
        tall=True,
        particle="merlot" if solar else "ebony",
    )
    timber, edge, metal, gem = ("merlot", "ebony", "brass", "ruby") if solar else ("ebony", "jet", "silver", "lapis")

    def relief(name, x, y, z, w, h, d, m, a=0):
        for side in (-1, 1):
            u.c(name, x, y, 14.5 + side * z, w, h, d, m, a)

    u.group("Rebated stiles")
    for x in (1, 15):
        for y in (8, 24):
            u.c("Hinge stile", x, y, 14.5, 2, 16, 2.52, edge)
    for i in range(6):
        x = 3 + i * 2
        u.c("Quarter sawn rail", x, 8, 14.5, 2, 16, 2.22, timber, v=i)
        u.c("Head board", x, 30.5, 14.5, 2, 3, 2.22, timber, v=i + 1)
        if i in (0, 5) or solar:
            u.c("Vertical", x, 22.5, 14.5, 2, 13, 2.22, timber, v=i + 2)
    u.group("Hood and bead")
    for s in (-1, 1):
        for x, w, z, m in ((6.59, 0.48, 1.33, metal), (5.11, 0.57, 1.31, edge)):
            relief("Applied rail", 8 + s * x, 7.6, z, w, 12.59, 0.42, m)
        relief("Pointed inset", 8 + s * 4.68, 20.44, 1.37, 1.37, 9.82, 0.79, edge)
        relief("Ogee", 8 + s * 2.52, 27.23, 1.4 + 0.03 * s, 1.45, 7.72, 0.81, edge, 45 * s)
        relief("Inlay", 8 + s * 5.15, 20.45, 1.85, 0.45, 10.05, 0.29, metal)
        relief("Inlay", 8 + s * 2.74, 27.79, 1.87 + 0.03 * s, 0.48, 7.93, 0.32, metal, 45 * s)
        relief("Boss", 8 + s * 4.71, 24.54, 1.92, 1.63, 1.63, 0.66, metal, 45)
    if solar:
        u.group("Rose window")
        relief("Glow", 8, 22.07, 1.21, 5.92, 5.92, 0.52, "ruby", 45)
        for s in (-1, 1):
            for t in (-1, 1):
                relief(
                    "Floral edging",
                    8 + 2.17 * s,
                    22.07 + t * 2.17,
                    1.57 + 0.04 * s * t,
                    0.82,
                    6.65,
                    0.45,
                    metal,
                    45 * s * t,
                )
        for a in range(0, 180, 45):
            # Two diagonals and a cross meet on a central stud.
            if a == 90:
                relief("Spoke", 8, 22.07, 1.74, 8.05, 0.47, 0.54, "jet")
            else:
                relief("Spoke", 8, 22.07, 1.76, 0.46, 7.89 if a == 0 else 5.94, 0.55, "jet", a if a != 135 else -45)
        relief("Rosette", 8, 22.07, 2.01, 2.42, 2.42, 0.65, "brass", 45)
        relief("Core", 8, 22.07, 2.34, 1.53, 1.53, 0.39, "sunfire", 45)
    else:
        u.group("Open grille")
        for x in (4.38, 6.25, 8, 9.75, 11.62):
            u.c("Iron bar", x, 22.5, 14.5, 0.57, 13.21, 1.19, "silver")
        for y in (17.2, 21.5, 25.89, 28.5):
            u.c("Cross rail", 8, y, 14.5, 8.38, 0.68, 1.56, "basalt")
            for x in (6.25, 9.75):
                relief("Link", x, y, 0.94, 0.87, 0.87, 0.62, "brass", 45)
        relief("Seal", 8, 21.53, 1.11, 3.48, 3.48, 0.76, "silver", 45)
        relief("Sapphire", 8, 21.53, 1.54, 2.31, 2.31, 0.45, "lapis", 45)
    u.group("Foot panel")
    for s in (-1, 1):
        for t in (-1, 1):
            relief(
                "Lozenge",
                8 + s * 2.16,
                7.67 + 2.16 * t,
                1.45 + 0.04 * s * t,
                0.82,
                6.85,
                0.56,
                metal if solar else "slate",
                45 * s * t,
            )
    for dx, dy in ((0, 4.27), (0, -4.27), (4.27, 0), (-4.27, 0)):
        relief("Stud", 8 + dx, 7.67 + dy, 1.82, 0.91, 0.91, 0.48, "brass" if solar else "silver", 45)
    relief("Escutcheon", 8, 7.65, 1.66, 3.27, 3.27, 0.85, edge if solar else metal, 45)
    relief("Jewel", 8, 7.65, 2.08, 1.86, 1.86, 0.68, gem, 45)
    u.group("Hinges")
    for i, y in enumerate((1.02, 14.5, 30.81)):
        u.c("Cross brace", 8, y, 14.5, 15.95, 1.72, 3.12, "jet")
        relief("Strap", 5.27, y, 1.65, 10.43, 0.68, 0.39, metal)
        relief("Spear", 10.21, y, 1.79, 1.39, 1.39, 0.45, metal, 45)
        u.c("Barrel", 0.63, y, 14.5, 1.23, 2.38 if i else 1.97, 3.83, "slate")
        for x in (1.63, 4.84, 8.23, 14.94):
            relief("Bolt", x, y, 1.94, 0.62, 0.62, 0.53, "pale")
        if i == 1:
            for s in (-1, 1):
                relief("Scroll", 8.65, y + 1.06 * s, 1.64, 0.71, 3.16, 0.5, metal, 45 * s)
    u.group("Handle")
    relief("Lock", 13.08, 16.75, 1.78, 2.92, 4.52, 0.83, "jet")
    relief("Pin", 13.08, 17.74, 2.39, 1.18, 1.18, 0.88, metal, 45)
    for dx in (-0.98, 0.98):
        relief("Ring", 13.08 + dx, 16.67, 2.98, 0.42, 1.79, 0.4, metal)
    for dy in (-1.02, 1.02):
        relief("Ring", 13.08, 16.67 + dy, 2.98, 2.3, 0.46, 0.41, metal)
    return u


def grate(teeth):
    u = Unit(
        "gate_teeth" if teeth else "gate_grate",
        "Зубцы герсы" if teeth else "Решётка герсы",
        "Portcullis teeth" if teeth else "Portcullis grille",
        "iron",
        particle="slate",
    )
    u.group("Forged bars")
    for x in (4, 12):
        start = 7.52 if teeth else 0
        u.c("Bar", x, (16 + start) * 0.5, 8, 1.79, 16 - start, 2.13, "basalt")
        u.two("Tempered edge", x - 0.38, (16 + start) * 0.5, 6.94, 0.37, 16 - start, 0.29, "silver")
        if teeth:
            u.c("Collar", x, 8.07, 8, 3.42, 1.48, 3.53, "brass")
            u.c("Point", x, 5.78, 8, 3.14, 3.14, 2.49, "silver", 45)
            u.c("Lance", x, 4.52, 8, 2.14, 3.86, 2.52, "slate")
            u.c("Tip", x, 1.73, 8, 1.12, 3, 1.51, "silver")
            u.two("Blood groove", x, 4.77, 6.68, 0.56, 4.29, 0.34, "jet")
    for y in (12,) if teeth else (4, 12):
        u.c("Brace", 8, y, 8, 16, 1.42, 2.91, "slate")
        for x in (4, 12):
            u.two("Lozenge", x, y, 6.51, 2.37, 2.37, 1.12, "jet", 45)
            u.two("Bolt", x, y, 5.83, 1.27, 1.27, 0.56, "brass", 45)
    if not teeth:
        for s in (-1, 1):
            for t in (-1, 1):
                u.c("Bent strap", 8 + 2 * s, 8 + 2 * t, 8, 0.69, 5.53, 1.23, "brass", 45 * s * t)
    return u


def chain():
    u = Unit("gate_chain", "Цепь противовеса", "Counterweight chain", "iron", particle="jet")
    u.group("Wall and track")
    u.c("Dressed stone", 8, 8, 6, 14, 16, 12, "basalt.bars")
    for x in (2, 14):
        u.c("Guide", x, 8, 12.43, 2.03, 16, 2.87, "ash")
        u.c("Rim", x, 8, 13.62, 0.65, 16, 1.18, "brass")
    u.group("Rising links")
    for y in (4, 12):
        for x in (6.54, 9.46):
            u.c("Link", x, y, 13.41, 0.84, 5.75, 1, "silver")
        for v in (y - 2.65, y + 2.65):
            u.c("Link", 8, v, 13.42, 3.77, 0.84, 0.99, "silver")
    for y, h in ((1.24, 2.48), (8, 4.98), (14.76, 2.48)):
        u.c("Edge link", 8, y, 13.93, 1.18, h, 2.56, "brass")
    return u


def winch():
    u = Unit("gate_winch", "Ворот подъёма герсы", "Portcullis windlass", "iron", particle="slate")
    u.group("Spindle")
    u.c("Block", 8, 8, 4.52, 14, 16, 9.04, "slate")
    for x in (2, 14):
        u.c("Support", x, 8, 10, 2.18, 16, 2.75, "ash")
    u.c("Axle", 8, 8, 11.31, 4.26, 4.26, 5.63, "jet")
    u.group("Wheel")
    for s in (-1, 1):
        for t in (-1, 1):
            u.c("Wheel rim", 8 + 3.86 * s, 8 + 3.86 * t, 12.58, 1.21, 4.85, 1.46, "brass", 45 * s * t)
        u.c("Side", 8 + s * 5.45, 8, 12.56, 1.16, 4.7, 1.53, "brass")
        u.c("Felloe", 8, 8 + s * 5.45, 12.6, 4.7, 1.15, 1.52, "brass")
        u.c("Spoke", 8, 8, 12.68, 1.32, 15.82, 1.46, "ebony", 45 * s)
    u.c("Spoke", 8, 8, 12.66, 1.29, 15.52, 1.41, "ebony")
    u.c("Spoke", 8, 8, 12.66, 15.53, 1.28, 1.47, "ebony")
    u.c("Wheel boss", 8, 8, 14.36, 3.8, 3.8, 0.78, "brass", 45)
    u.c("Bolt", 8, 8, 15.08, 2.37, 2.37, 0.8, "silver")
    u.c("Handle", 12.17, 12.17, 14.47, 1.61, 1.61, 3.01, "brass", 45)
    return u


def lintel():
    u = Unit("gate_lintel", "Балка герсы", "Portcullis lintel", "iron", particle="ebony")
    u.group("Windlass casing")
    for y in (4, 12):
        u.c("Oak beam", 8, y, 8, 16, 8, 11.22, "ebony")
    for y in (1.24, 14.76):
        u.c("Rim", 8, y, 8, 16, 2.37, 12.71, "basalt")
        u.two("Gilt cord", 8, y, 1.63, 16, 0.63, 0.36, "brass")
    u.c("Brace", 8, 8, 8, 3.15, 15.14, 13.69, "jet")
    u.two("Boss", 8, 8, 1.31, 5.12, 5.12, 1.21, "silver", 45)
    u.both_gems(8, 8, 0.78, 3.84, 0.85, "ruby")
    for x in (2, 14):
        for y in (4, 12):
            u.two("Bolt", x, y, 2.16, 1.44, 1.44, 1.19, "brass")
    return u


def designs():
    return [door(True), door(False), winch(), chain(), lintel(), grate(False), grate(True)]
