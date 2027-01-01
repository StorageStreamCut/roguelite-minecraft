"""Hand-forged hoops, alternately turned links, cages and a pair of empty shackles."""

from relic import Relic


def link(p, x, y, z, side=False, mat="mail", scale=1):
    """Elongated link with a real hole. Consecutive links interleave in Y."""
    for s in (-1, 1):
        p.c(
            "Bend",
            x,
            y + s * 1.94 * scale,
            z,
            (0.85 if side else 2.95) * scale,
            0.83 * scale,
            (2.95 if side else 0.85) * scale,
            mat,
        )
        p.c(
            "Link",
            x if side else x + s * 1.05 * scale,
            y,
            z + s * 1.05 * scale if side else z,
            0.86 * scale,
            3.09 * scale,
            0.86 * scale,
            mat,
        )


def chain():
    p = Relic("chain", "Цепь под сводом", "Vault chain", "chain", particle="mail")
    p.group("Ceiling fixing")
    p.c("Bearing", 8, 15.46, 8, 5.63, 1.08, 5.63, "mail", rot=("y", 45))
    p.c("Staple", 8, 14.47, 8, 2.38, 1.69, 2.61, "rust")
    p.group("Alternating links")
    for j in range(5):
        link(p, 8, 2.355 + 2.72 * j, 8, bool(j % 2), "rust" if j == 2 else "mail")
    return p


def lock(p, x, y, z, small=False):
    k = 0.74 if small else 1
    p.c("Hinge pin", x, y + 1.93 * k, z, 0.63 * k, 2.47 * k, 1.54 * k, "rust")
    p.c("Lock body", x, y, z, 3.08 * k, 3.06 * k, 1.37 * k, "gilt")
    p.c("Keyhole", x, y + 0.32 * k, z - 0.71 * k, 0.99 * k, 0.99 * k, 0.32 * k, "coal", 45)
    p.c("Slot", x, y - 0.39 * k, z - 0.73 * k, 0.53 * k, 1.31 * k, 0.36 * k, "coal")


def cage(standing):
    if standing:
        p = Relic("cage", "Клетка для ворона", "Raven cage", particle="mail")
        p.group("Cage foot")
        p.octagon(0, 1.13, 6.31, "char")
        p.octagon(1.13, 0.69, 6.58, "rust")
        height, radius, bottom = 10.1, 5.38, 1.82
    else:
        p = Relic("gibbet", "Темничная клетка", "Hanging gibbet", "hanging", tall=True, particle="mail")
        p.group("Dished base")
        p.octagon(0.34, 1.53, 4.59, "rust")
        p.octagon(1.87, 1.29, 6.57, "mail")
        height, radius, bottom = 20.59, 6.51, 3.16
    p.group("Bent hoops")
    top = bottom + height
    for i, y in enumerate((bottom, top)):
        p.ring("Hoop", (8, y, 8), radius, 1.38, 1.44, "mail", axis="y")
        p.ring("Belt", (8, y + 0.04, 8), radius + 0.65, 0.32, 0.56, "rust" if not i else "gilt", axis="y")
    if not standing:
        p.ring("Middle course", (8, 12, 8), radius, 0.97, 0.92, "rust", axis="y")
    p.group("Upright bars")
    for s in (-1, 1):
        l = 8 + s * radius
        for offset in (-2.32, 0, 2.32):
            if s != -1 or offset:
                p.c("Grille", 8 + offset, bottom + height / 2, l, 0.72, height, 0.78, "mail")
            p.c("Grille", l, bottom + height / 2, 8 + offset, 0.78, height, 0.72, "mail")
        for t in (-1, 1):
            p.c(
                "Corner",
                8 + s * radius * 0.71,
                bottom + height / 2,
                8 + t * radius * 0.71,
                0.86,
                height,
                0.86,
                "rust" if s + t == 0 else "mail",
                rot=("y", 45),
            )
    p.group("Hasp and door")
    y = 6.63 if standing else 12.02
    z = 8 - radius
    p.c("Latch", 8, y, z, 5.69, 1.29, 0.94, "rust")
    p.c("Bar", 8, bottom + height / 2, z + 0.01, 0.73, height, 0.87, "mail")
    for x in (5.66, 10.34):
        for j in (bottom + 2.12, top - 2.06):
            p.c("Collar", x, j, z, 1.14, 1.06, 1.11, "rust")
        p.stud(x, y, z - 0.56, "gilt", 0.55)
    lock(p, 8, y - 1.11, z - 0.54, standing)
    p.group("Crown and bail")
    if standing:
        p.octagon(12.16, 0.83, 5.48, "mail")
        p.octagon(12.99, 0.64, 3.77, "rust")
        p.ring("Handle", (8, 14.38, 8), 1.19, 0.67, 0.91, "gilt")
    else:
        for s in (-1, 1):
            p.c("Bent rib", 8 + s * 3.89, 26.26, 8, 7.88, 1.22, 1.57, "mail", -s * 45)
            p.c("Bent rib", 8, 26.26, 8 + s * 3.89, 1.57, 1.29, 7.88, "rust", rot=("x", s * 45))
        p.c("Crown", 8, 28.96, 8, 4.29, 1.52, 4.29, "mail", rot=("y", 45))
        p.c("Collar", 8, 29.88, 8, 2.78, 0.74, 2.81, "gilt")
        p.ring("Suspension eye", (8, 30.365, 8), 1.31, 0.65, 0.82, "mail", axis="x")
    return p


def cuff(p, x, y, z, t):
    p.ring("Cuff", (x, y, z), 2.72, 1.15, 2.11, "mail", count=8)
    p.ring("Worn copper", (x, y, z - 0.97), 2.61, 0.64, 0.59, "rust")
    p.c("Buckle", x + t * 2.71, y, z - 0.12, 1.74, 2.16, 2.42, "rust")
    p.stud(x + t * 2.71, y, z - 1.26, "gilt", 0.82)
    p.c("Collar", x, y + 2.87, z, 1.84, 1.39, 2.36, "mail")
    p.stud(x, y + 3.01, z - 1.27, "gilt", 0.78)


def fetters(wall):
    if wall:
        p = Relic("manacles", "Настенные кандалы", "Wall manacles", "wall", particle="rust")
        p.group("Bolted to the wall")
        p.c("Backboard", 8, 11.38, 14.88, 15.63, 7.74, 2.24, "char")
        p.c("Mending bar", 8, 11.4, 13.61, 15.79, 1.73, 1.05, "rust")
        for x in (1.63, 14.37):
            p.c("Strap", x, 11.32, 13.37, 1.76, 8.05, 1.21, "mail")
            for y in (8.59, 14.05):
                p.stud(x, y, 12.58, "gilt", 0.72)
        for t in (-1, 1):
            x = 8 + t * 4
            p.c("Crook", x, 12.37, 11.67, 1.46, 1.56, 4.55, "mail")
            link(p, x, 11.24, 10.32, False, "rust", 0.86)
            link(p, x, 8.89, 10.32, True, "mail", 0.88)
            cuff(p, x, 4.75, 10.32, t)
    else:
        p = Relic("fetters", "Парные оковы", "Hanging fetters", "hanging", particle="rust")
        p.group("Yoke")
        p.ring("Hanging link", (8, 14.19, 8), 1.42, 0.78, 0.97, "mail", axis="x")
        p.c("Iron yoke", 8, 12.44, 8, 10.71, 1.55, 1.73, "mail")
        p.c("Socket", 8, 12.41, 8, 2.96, 2.3, 1.98, "rust")
        p.stud(8, 12.41, 6.86, "gilt", 1.14)
        for t in (-1, 1):
            x = 8 + t * 4
            link(p, x, 10.15, 8, True, "rust")
            cuff(p, x, 4.95, 8, t)
    return p


def designs():
    return [cage(False), cage(True), chain(), fetters(False), fetters(True)]
