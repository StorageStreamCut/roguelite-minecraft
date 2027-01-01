"""Broken court of the abbey. All springers stay outside the 3/4/3 hall socket."""

from relic import Relic


def foot():
    p = Relic("foot", "Пята монастырской колонны", "Cloister column foot", particle="rain")
    p.group("Square base")
    for y, h, w, m in (
        (0, 1.56, 16, "rain"),
        (1.56, 0.63, 15.8, "lichen"),
        (2.19, 1.23, 14.68, "grey"),
        (3.42, 0.84, 13.21, "coal"),
        (4.26, 4.92, 12.3, "rain"),
        (9.18, 1.12, 13.83, "grey"),
    ):
        p.tier(y, h, w, m)
    p.group("Paterae")
    p.compass("Copper rail", 8, 5.08, 1.82, 11.44, 0.84, 0.83, "green")
    p.compass("Seal", 8, 7.26, 1.72, 4.18, 3.98, 1.01, "coal")
    p.both_gems(8, 7.21, 1.04, 2.52, 0.68, "green", "gilt")
    for x in (2.32, 13.68):
        for z in (2.32, 13.68):
            p.c("Buttress", x, 6.78, z, 2.17, 5.32, 2.17, "grey")
            p.c("Holdfast", x, 8.35, z, 2.44, 1.24, 2.44, "green")
    p.group("Mouldings")
    for y, h, r, m in (
        (10.3, 1.56, 7, "rain"),
        (11.86, 0.75, 6.46, "green"),
        (12.61, 1.82, 5.98, "grey"),
        (14.43, 1.57, 5.51, "rain"),
    ):
        p.octagon(y, h, r, m)
    return p


def shaft():
    p = Relic("flute", "Каннелированный ствол", "Fluted shaft", particle="rain")
    p.group("Shaft")
    p.octagon(0.68, 14.66, 5.12, "rain")
    for x in (5.82, 10.18):
        p.compass("Raised arris", x, 8, 3.19, 1.57, 15.44, 1.49, "grey")
    p.compass("Deep flute", 8, 8, 2.94, 1.74, 15.82, 0.38, "coal")
    p.compass("Copper inlay", 8, 8, 2.74, 0.61, 15.83, 0.38, "green")
    for x in (4.28, 11.72):
        for z in (4.28, 11.72):
            p.c("Corner roll", x, 8, z, 1.47, 15.52, 1.47, "rain", rot=("y", 45))
    p.group("Joints")
    p.octagon(0, 0.68, 5.51, "lichen")
    p.octagon(15.34, 0.66, 5.51, "grey")
    return p


def fracture():
    p = Relic("break", "Расколотый ствол", "Fractured shaft", particle="rain")
    p.group("Crumbling pillar")
    p.octagon(0, 1.08, 5.75, "grey")
    p.octagon(1.08, 3.31, 5.25, "rain")
    # Uneven diagonal failure surface and a single protruding old bronze dowel.
    for j, (x, y, z, w, d) in enumerate(
        (
            (4.42, 12.1, 7.25, 2.81, 5.21),
            (7.02, 9.42, 5.37, 2.57, 3.52),
            (9.6, 7.05, 6.7, 2.97, 6.89),
            (11.81, 5.82, 8.83, 1.83, 5.67),
            (6.74, 11.73, 9.78, 4.51, 4.44),
            (9.8, 8.14, 11.64, 2.31, 2.07),
        )
    ):
        p.band(
            "Sheared stone",
            4.31 - j * 0.04,
            y - 4.31 + j * 0.04,
            w,
            d,
            ("rain", "grey", "rain")[j % 3],
            x=x,
            z=z,
            faces={"up": "lichen" if j % 2 else "grey"},
        )
    p.c("Fracture", 5.04, 11.97, 8, 3.74, 3.28, 6.89, "grey", -22.5)
    p.c("Spall", 8.13, 10.37, 8.91, 2.73, 2.91, 4.62, "rain", -45)
    p.c("Lost flute", 5.65, 5.56, 3.37, 1.79, 10.43, 1.42, "grey")
    p.c("Lost flute", 10.29, 3.28, 3.22, 1.53, 5.24, 1.19, "lichen")
    p.c("Dowel", 7.74, 9.41, 6.8, 1.16, 7.98, 1.39, "green", -22.5)
    p.c("Torn dowel", 9.62, 13.53, 6.82, 1.14, 2.44, 1.32, "rust", -45)
    p.c("Moss", 3.44, 6.99, 10.26, 1.45, 7.18, 2.23, "lichen")
    return p


def drum():
    p = Relic("drum", "Поваленный барабан", "Fallen column drum", particle="grey")
    p.group("Horizontal stone")
    p.ring("Fluted drum", (8, 6.42, 8), 4.21, 2.72, 11.7, "rain", axis="x")
    p.c("Core", 8, 6.42, 8, 11.79, 7.5, 7.5, "grey")
    for x in (2.36, 13.64):
        p.ring("Fillet", (x, 6.42, 8), 5.64, 1.56, 1.94, "grey", axis="x", count=16)
        p.ring("Mortise", (x, 6.42, 8), 2.72, 2.68, 2.14, "rain", axis="x", count=16)
        p.c("Socket", x, 6.42, 8, 1.92, 2.94, 2.94, "coal", rot=("x", 45))
    p.c("Inlay", 8, 6.41, 2.48, 9.54, 0.95, 0.58, "green")
    p.c("Chipped side", 8.64, 11.83, 8.34, 6.77, 1.24, 2.03, "lichen")
    p.c("Wedge", 8.62, 1.34, 2.76, 4.59, 2.68, 3.72, "rain", rot=("y", 22.5))
    return p


def cap():
    p = Relic("cap", "Капитель с шипами", "Thorn capital", particle="rain")
    p.group("Bell")
    for y, h, r, m in (
        (0, 0.91, 5.58, "grey"),
        (0.91, 0.53, 5.72, "green"),
        (1.44, 2.47, 5.17, "rain"),
        (3.91, 1.21, 5.65, "grey"),
        (5.12, 2.48, 6.03, "rain"),
        (7.6, 1.79, 6.77, "grey"),
    ):
        p.octagon(y, h, r, m)
    for x in (3.77, 12.23):
        for z in (3.77, 12.23):
            p.c("Fleuron", x, 6.92, z, 3.82, 6.17, 3.82, "rain", rot=("y", 45))
            p.c("Apical bud", x, 8.67, z, 3.04, 3.7, 3.04, "green", rot=("y", 45))
    p.group("Broken abacus")
    p.compass("Lappet", 8, 6.62, 2.18, 2.44, 5.18, 1.79, "green")
    p.both_gems(8, 7.18, 1.25, 2.32, 0.82, "green", "gilt")
    for y, h, w, m in (
        (9.39, 1.42, 13.9, "coal"),
        (10.81, 1.13, 15.33, "grey"),
        (11.94, 2.88, 16, "rain.knot"),
        (14.82, 1.18, 15.55, "grey"),
    ):
        p.tier(y, h, w, m)
    return p


def shard():
    p = Relic("shard", "Сбитый пинакль", "Broken pinnacle", particle="rain")
    p.group("Shattered pinnacle")
    p.tier(0, 1.61, 13.35, "rain")
    p.tier(1.61, 0.91, 12.45, "green")
    p.octagon(2.52, 3.83, 5.74, "grey")
    p.octagon(6.35, 1.12, 5.1, "rain")
    for x, z, h in ((5.69, 6.68, 3.35), (7.34, 9.49, 6.78), (10.18, 7.23, 4.94), (9.91, 11, 1.01)):
        p.band("Finger", 7.04 + 0.03 * h, h, 2.99, 3.55, "rain", x=x, z=z, faces={"up": "grey"})
    p.c("Slumped tip", 7.1, 13.46, 9.73, 2.81, 2.97, 2.95, "lichen", 22.5)
    p.c("Tilted finial", 9.88, 11.93, 7.03, 1.55, 4.4, 1.46, "green", -22.5)
    p.two("Frontlet", 8, 5.34, 2.55, 3.76, 3.76, 1.14, "coal", 45)
    p.both_gems(8, 5.44, 1.74, 2.74, 0.78, "gilt", "green")
    return p


def span(left, broken=False):
    key = ("spur" if broken else "span") + ("_left" if left else "_right")
    p = Relic(
        key,
        ("Обломок арки" if broken else "Плечо арки") + (" · −X" if left else " · +X"),
        ("Broken springer" if broken else "Abbey springer") + (" · west" if left else " · east"),
        tall=True,
        particle="rain",
    )

    def c(label, x, y, w, h, d, m, t=0, z=8):
        p.c(label, x if left else 16 - x, y, z, w, h, d, m, t if left else -t)

    def twin(label, x, y, w, h, d, m, t=0, z=2.6):
        for k in (z, 16 - z):
            c(label, x, y, w, h, d, m, t, k)

    p.group("Corbel")
    bottom = 0
    for top, w, d, m in (
        (5.02, 2.48, 9.3, "rain"),
        (7.84, 3.9, 10.02, "grey"),
        (11.48, 4.32, 10.28, "rain"),
        (14.12, 5.12, 10.86, "grey"),
        (16, 6.02, 11.44, "rain"),
    ):
        c("Haunch", w / 2, (bottom + top) / 2, w, top - bottom, d, m)
        bottom = top
    c("Spring block", 4.56, 9.77, 5.88, 9.34, 9.74, "rain", -22.5)
    twin("Recessed bead", 2.32, 5.32, 1.27, 8.52, 1.04, "green", -22.5, 3.36)
    twin("Dogtooth", 3.42, 10.11, 4.28, 4.28, 1.28, "coal", 45, 2.44)
    twin("Amber mounting", 3.42, 10.11, 3.14, 3.14, 0.91, "gilt", 45, 1.62)
    twin("Copper clout", 3.42, 10.11, 1.88, 1.88, 0.83, "green", 45, 1.11)
    twin("Basal fillet", 4.86, 7.36, 0.77, 7.72, 0.92, "grey", -22.5, 3.05)
    if broken:
        p.group("Sheared joint")
        c("Last course", 4.42, 16.54, 6.79, 5.68, 10.22, "rain", -45)
        c("Cleaving stone", 6.53, 17.92, 4.78, 4.22, 8.36, "grey", -45)
        c("Fault", 5.21, 19.65, 4.41, 3.48, 5.15, "lichen", -22.5, 9.84)
        if left:
            c("High tooth", 6.16, 20.53, 2.67, 8.5, 3.28, "rain", -22.5)
            c("Jagged point", 8.44, 23.31, 1.88, 4.69, 2.66, "grey", -45)
            c("Copper tenon", 8.94, 19.77, 1.21, 7.12, 1.15, "green", -45, 5.66)
            twin("Split rib", 7.01, 16.65, 1.81, 6.03, 1.78, "green", -45, 3.29)
        else:
            c("Cracked dovel", 8.34, 17.04, 3.69, 4.14, 5.06, "grey", -45, 10.58)
            c("Hanging hook", 7.43, 13.09, 1.14, 7.55, 1.22, "rust", -22.5, 3)
            c("Broken hook", 6.64, 9.27, 1.14, 2.37, 1.28, "green", 45, 3.04)
        return p
    p.group("Pitched voussoirs")
    for i, (x, y) in enumerate(((5.78, 14.61), (9.67, 18.5), (13.67, 22.47))):
        # The end stone meets the keystone on the vertical seam at X=16.
        if i == 2:
            c("Header", 13.41, 23.45, 5.18, 9.47, 10.43, "rain")
            c("Raking bevel", 12.44, 26.35, 3.27, 5.49, 10.12, "grey", -45)
        else:
            c("Voussoir", x, y, 9.44, 5.61, 10.31 + i * 0.25, ("rain", "grey")[i], -45)
    c("Backing course", 6.82, 18.06, 5.14, 9.23, 9.73, "rain", -45)
    c("Soffit", 12.35, 17.28, 1.54, 8.77, 9.84, "coal", -45)
    twin("Mossy hood", 6.49, 20.52, 1.78, 14.82, 1.5, "lichen", -45, 2.73)
    twin("Outer moulding", 8.76, 21.12, 1.42, 16.89, 1.26, "green", -45, 2.14)
    twin("Inner moulding", 10.88, 16.24, 1.51, 12.33, 1.38, "rain", -45, 2.49)
    twin("Gilded line", 10.79, 16.41, 0.45, 12.2, 0.64, "gilt", -45, 1.68)
    for x, y in ((7.33, 15.48), (10.93, 19.08), (14.54, 22.69)):
        twin("Stone rose", x, y, 2.75, 2.75, 0.97, "rain", 0, 2.43)
        twin("Dowel", x, y, 1.79, 1.79, 0.73, "green", 45, 1.76)
        twin("Pin", x, y, 0.78, 0.78, 0.54, "gilt", 45, 1.06)
    return p


def key():
    p = Relic("key", "Замок затмения", "Keystone of the eclipse", particle="rain")
    p.group("Pendant keystone")
    p.c("Core", 8, 10.24, 8, 16, 6.21, 10.45, "rain")
    p.c("Head", 8, 13.99, 8, 11.69, 4.02, 10.36, "grey")
    for s in (-1, 1):
        p.c("Kicker", 8 + s * 5.18, 7.42, 8, 3.51, 4.18, 10.17, "grey", -45 * s)
        p.two("Upper band", 8 + s * 4.12, 12.18, 2.54, 1.19, 9.53, 1.72, "green", 45 * s)
    p.two("Boss", 8, 8.29, 2.43, 8.63, 8.63, 1.76, "coal", 45)
    p.two("Boss rim", 8, 8.29, 1.47, 7.18, 7.18, 1.19, "gilt", 45)
    p.two("Oxide", 8, 8.29, 0.89, 6.13, 6.13, 1.03, "green", 45)
    p.two("Eclipse", 8, 8.29, 0.42, 5.28, 5.28, 0.65, "coal", 45)
    for z in (0.27, 15.73):
        p.c("Slit", 8, 8.29, z, 1.12, 5.5, 0.51, "soul", lit=True)
    p.c("Drop", 8, 3.49, 8, 4.15, 4.15, 5.01, "gilt", 45)
    p.c("Pendant", 8, 5.96, 8, 5.3, 5.3, 7.91, "green", 45)
    return p


def crown():
    p = Relic("crown", "Терновое навершие", "Thorned gable", particle="rain")
    p.group("Three broken spines")
    p.c("Coping", 8, 0.92, 8, 11.69, 1.84, 10.27, "rain")
    p.c("Riser", 8, 3.04, 8, 8.87, 2.4, 8.61, "grey")
    p.octagon(4.24, 1.45, 4.36, "green")
    p.c("Central finial", 8, 8.16, 8, 4.12, 7.51, 4.12, "rain", rot=("y", 45))
    p.c("Spear tip", 8, 12.26, 8, 2.53, 6.12, 2.53, "grey", rot=("y", 45))
    p.c("Brass tip", 8, 15.26, 8, 1.46, 1.48, 1.46, "gilt", rot=("y", 45))
    for s in (-1, 1):
        p.c("Side horn", 8 + s * 4.56, 6.32, 8, 2.21, 9.45, 3.17, "rain", -22.5 * s)
        p.c("Broken crown", 8 + s * 6.37, 10.47, 8, 1.97, 2.2, 2.74, "green", -22.5 * s)
        p.c("Needle", 8 + s * 6.65, 11.88, 8, 1.11, 2.63, 1.41, "gilt")
    p.two("Thorn", 8, 7.73, 5.24, 3.6, 3.6, 1.72, "green", 45)
    p.both_gems(8, 7.73, 4.31, 2.48, 1.09, "aqua", "gilt")
    return p


def designs():
    return [
        foot(),
        shaft(),
        fracture(),
        drum(),
        cap(),
        shard(),
        span(True),
        span(False),
        key(),
        crown(),
        span(True, True),
        span(False, True),
    ]
