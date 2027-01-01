"""Two carts. The long wagon is split along its spine and at both axles."""

from math import cos, radians, sin

from relic import Relic


def wheel(p, x, z, r, sign):
    """The outside of the tyre touches Y=0, hub face points away from the bed."""
    p.group("Spoked wheel")
    y = r + 0.5
    p.ring("Iron tyre", (x, y, z), r, 0.99, 1.87, "mail", count=16)
    p.ring("Felloe", (x, y, z), r - 0.91, 1.27, 1.71, "oak", count=16)
    for i, t in enumerate((0, 45, 90, 135)):
        p.c(
            "Spoke",
            x,
            y,
            z,
            1.02 if t < 90 else 2 * r - 2.37,
            2 * r - 2.37 if t < 90 else 1.02,
            1.07 + i * 0.04,
            "char" if i % 2 else "oak",
            t if t < 90 else t - 90,
        )
    for i in range(8):
        t = radians(i * 45)
        p.stud(x + cos(t) * (r - 0.92), y + sin(t) * (r - 0.92), z + sign * 0.88, "gilt", 0.52)
    p.c("Hub", x, y, z, 3.54, 3.54, 2.52, "char", 45)
    p.c("Boss", x, y, z + 1.23 * sign, 2.68, 2.68, 0.78, "rust")
    p.c("Axle pin", x, y, z + 1.68 * sign, 1.57, 1.57, 0.82, "gilt", 45)


def wagon(rear, near):
    kind = "axle" if rear else "bed"
    p = Relic(
        kind + ("_near" if near else "_far"),
        ("Задняя ось" if rear else "Передок повозки") + (" · −Z" if near else " · +Z"),
        ("Rear axle" if rear else "Wagon bed") + (" · near" if near else " · far"),
        tall=True,
        particle="char",
        light=7 if near and not rear else 0,
    )
    # Local depth v runs from the outside wheel to the centre seam at v=16.
    s = -1 if near else 1

    def z(v):
        return v if near else 16 - v

    def c(label, x, y, distance, w, h, d, m, **opts):
        p.c(label, x, y, z(distance), w, h, d, m, **opts)

    x = 7.79 if rear else 8.19
    r = 6.43 if rear else 5.32
    wheel(p, x, z(2.42), r, s)
    p.group("Running gear")
    c("Axletree", x, r + 0.5, 9.54, 2.68, 2.7, 12.92, "char")
    c("Spring", x, 7.44, 7.62, 8.04, 1.76, 3.02, "mail")
    c("Spring strap", x, 7.52, 7.64, 1.96, 2.67, 3.22, "rust")
    c("Stringer", 8, 8.235, 8.53, 16, 2.13, 3.15, "char")
    c("Stringer", 8, 8.28, 14.45, 16, 1.81, 2.1, "oak")
    p.group("Plank siding")
    for j in range(4):
        c("Bed plank", 8, 9.91, 6.2 + j * 2.8, 16, 1.22, 2.8, "oak", v=j)
    for j in range(3):
        c("Board", 8, 11.86 + 2.49 * j, 5.45, 16, 2.39, 1.41, "oak" if j != 1 else "char", v=j)
    c("Top rail", 8, 18.565, 5.48, 16, 1.06, 1.84, "mail")
    c("Gilt edging", 8, 19.33, 5.51, 16, 0.47, 1.93, "gilt")
    for j in (2.24, 13.89):
        c("Upright", j, 14.04, 5.39, 1.56, 10.32, 2.36, "char")
        c("Vertical strap", j, 14.94, 4.14, 1.62, 8.77, 0.57, "mail")
        for y in (11.57, 15.38, 18.46):
            p.stud(j, y, z(3.79), "gilt", 0.58)
    if rear:
        p.group("Tail gate and strongbox")
        for j in range(3):
            c("Tail board", 1.04, 11.86 + j * 2.47, 11.26, 1.31, 2.39, 9.48, "char" if j == 1 else "oak")
        c("Tail hinge", 0.64, 12.07, 8.73, 1.23, 4.28, 1.68, "mail")
        c("Tail lock", 0.42, 16.76, 14.14, 0.79, 1.77, 3.14, "gilt")
        c("Chest", 8.06, 14.67, 12.41, 10.89, 8.3, 7.18, "ox")
        c("Chest lid", 8.07, 19.65, 12.27, 11.37, 1.66, 7.46, "char")
        c("Chest lid", 8.08, 21.01, 12.83, 10.71, 1.06, 6.34, "ox")
        c("Chest belt", 8.06, 20.31, 11.53, 10.99, 2.29, 1.22, "gilt")
        c("Buckle", 2.59, 17.92, 12.27, 0.77, 3.32, 2.34, "gilt")
        p.group("Sewn half tilt")
        # A strip on one slope is missing. Both edges share a common crown at the Z seam.
        cloth = "linen"
        c("Canvas", 8.48, 21.38, 5.5, 15.04, 3.63, 1.11, cloth)
        c("Canvas", 8.48, 26.26, 8.62, 15.04, 1.19, 9.34, cloth, rot=("x", s * 45))
        c("Canvas", 8.48, 29.39, 13.83, 15.04, 1.21, 4.34, cloth)
        for j in (1.42, 8.43, 15.28):
            c("Hoop", j, 21.01, 5.13, 1.09, 4.51, 1.51, "ox")
            c("Hoop", j, 26.39, 8.51, 1.09, 1.76, 9.74, "ox", rot=("x", s * 45))
            c("Hoop", j, 29.62, 13.89, 1.09, 1.81, 4.22, "ox")
            c("Hook", j, 19.83, 4.66, 1.35, 1.46, 1.14, "gilt")
        c(
            "Draped badge",
            8.12,
            19.32,
            3.92,
            6.74,
            7.32,
            0.68,
            "ox",
            faces={"north" if near else "south": "ox.crown"},
        )
        c("Fringe", 8.11, 15.73, 3.84, 7.14, 0.55, 0.81, "gilt")
    else:
        p.group("Forward bow and bench")
        c("Seat", 12.02, 18.91, 11.24, 5.81, 1.21, 9.52, "char")
        c("Seat cushion", 11.92, 19.98, 11.64, 5.32, 0.93, 8.72, "ox")
        c("Seat post", 13.07, 14.45, 10.13, 2.41, 8.15, 2.43, "oak")
        c("Canvas", 3.42, 21.64, 5.5, 6.84, 3.35, 1.12, "linen")
        c("Canvas", 3.42, 26.26, 8.62, 6.84, 1.19, 9.34, "linen", rot=("x", s * 45))
        c("Canvas", 3.42, 29.39, 13.83, 6.84, 1.21, 4.34, "linen")
        c("Front bow", 6.91, 21.01, 5.16, 1.33, 4.51, 1.51, "char")
        c("Front bow", 6.91, 26.39, 8.51, 1.33, 1.79, 9.74, "char", rot=("x", s * 45))
        c("Front bow", 6.91, 29.62, 13.89, 1.33, 1.81, 4.22, "char")
        c("Hook", 6.91, 19.73, 4.39, 1.55, 1.31, 1.36, "gilt")
        for j in range(2):
            c("Parcel", 4.92, 12.66 + 4.38 * j, 12.13, 6.98, 4.32, 7.43, "linen" if j != near else "pine")
            c("Twine", 4.84, 12.71 + 4.38 * j, 12.16, 7.21, 4.38, 1.35, "rope")
        if near:
            p.group("Cab lamp")
            c("Lamp post", 12.44, 21.39, 5.4, 1.32, 6.98, 1.22, "mail")
            c("Bracket", 12.44, 24.54, 3.94, 1.04, 1.08, 4.26, "gilt")
            c("Lamp handle", 12.44, 23.57, 2.52, 0.62, 1.62, 0.65, "mail")
            c("Lamp", 12.44, 21.15, 2.52, 2.27, 3.23, 2.27, "sunfire", lit=True)
            for x1 in (11.26, 13.62):
                for v in (1.34, 3.7):
                    c("Lamp pin", x1, 21.15, v, 0.44, 3.44, 0.44, "mail")
            for y in (19.29, 23.01):
                c("Lamp cap", 12.44, y, 2.52, 3.43, 0.59, 3.39, "gilt")
        else:
            c("Spare rope", 12.44, 16.21, 3.41, 1.33, 5.8, 1.66, "rope")
            p.ring("Hawser", (12.21, 16.57, z(2.53)), 2.51, 0.92, 1.12, "rope")
    return p


def yoke(near):
    p = Relic(
        "yoke_" + ("near" if near else "far"),
        "Оглобля обоза" + (" · −Z" if near else " · +Z"),
        "Wagon trace" + (" · near" if near else " · far"),
        particle="oak",
    )

    def z(v):
        return v if near else 16 - v

    p.group("Trace")
    p.c("Drawbar", 7.83, 8.43, z(8.53), 15.66, 1.93, 2.34, "oak")
    p.c("Yoke", 12.24, 8.51, z(11.02), 1.85, 1.79, 9.96, "char")
    for x in (1.72, 12.27, 14.82):
        p.c("Iron band", x, 8.44, z(8.52), 1.81, 2.18, 2.64, "rust")
        p.c("Peg", x, 9.64, z(8.52), 0.87, 0.66, 0.85, "gilt", rot=("y", 45))
    p.c("Wrapping", 12.22, 8.49, z(13.45), 2.19, 2.04, 2.71, "rope")
    return p


def tumbril():
    p = Relic("tumbril", "Повозка сборщика", "Collector’s handcart", tall=True, particle="oak")
    wheel(p, 7.77, 2.19, 5.06, -1)
    wheel(p, 7.77, 13.81, 5.06, 1)
    p.group("Tray")
    p.c("Axletree", 7.77, 5.56, 8, 2.61, 2.26, 10.86, "char")
    for j in range(3):
        p.c("Bed", 8, 7.32, 5.12 + 2.88 * j, 16, 1.53, 2.88, "oak", v=j)
    for s in (-1, 1):
        for j in range(2):
            z = 8 + s * 4.11
            p.c("Side rail", 8, 9.21 + 2.47 * j, z, 15.53, 2.26, 1.22, "char" if j else "oak")
            p.c("Seat rail", 8 + s * 6.92, 9.14 + 2.47 * j, 8, 1.19, 2.34, 7.31, "oak", v=j)
            x = 1.53 + 12.91 * j
            p.c("Strut", x, 9.83, z, 1.35, 7.31, 1.46, "mail")
            for y in (7.42, 12.37):
                p.stud(x, y, 8 + s * 4.89, "gilt", 0.61)
    p.group("Small barrel")
    for y, h, r, m in (
        (8.07, 1.32, 2.62, "char"),
        (9.39, 3.46, 3.02, "oak"),
        (12.85, 4.18, 3.35, "oak"),
        (17.03, 1.93, 2.96, "char"),
    ):
        p.disc("Staves", 5.23, y, 8, 2 * r, h, m)
    for y, r in ((12.51, 3.53), (16.41, 3.59), (18.28, 3.15)):
        p.ring("Hoop", (5.23, y, 8), r - 0.34, 0.85, 1.03, "mail", axis="y")
    p.disc("Lid", 5.23, 18.96, 8, 5.28, 0.61, "oak")
    p.c("Stopper", 6, 19.75, 8.61, 1.32, 0.5, 1.23, "gilt", rot=("y", 45))
    p.group("Loose cargo")
    for j in range(2):
        p.c("Bundle", 11.51, 10.23 + j * 3.93, 8, 4.96, 3.86, 6.91, "pine" if j else "linen")
        p.c("Twine", 11.47, 10.22 + j * 3.93, 8, 5.28, 3.93, 1.18, "rope")
    return p


def shafts():
    p = Relic("shafts", "Рукояти тележки", "Handcart handles", particle="oak")
    p.group("Handles")
    for z in (4.72, 11.28):
        p.c("Ash handle", 7.86, 7.21, z, 15.72, 1.47, 1.66, "oak")
        p.c("Lashing", 13.69, 7.21, z, 3.88, 1.75, 1.86, "rope")
        p.c("Ferrule", 11.41, 7.21, z, 0.85, 1.81, 1.98, "mail")
        p.c("Leg", 2.4, 3.62, z, 1.86, 7.24, 2.05, "char")
        p.c("Shoe", 2.4, 0.74, z, 2.17, 1.24, 2.35, "mail")
        p.c("Through peg", 2.4, 7.21, z, 1.21, 2.04, 2.48, "gilt")
    p.c("Tie", 4.81, 6.76, 8, 1.45, 1.13, 7.46, "char")
    return p


def designs():
    return [
        wagon(True, True),
        wagon(True, False),
        wagon(False, True),
        wagon(False, False),
        yoke(True),
        yoke(False),
        tumbril(),
        shafts(),
    ]
