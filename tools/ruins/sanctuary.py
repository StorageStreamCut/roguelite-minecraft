"""An empty sanctuary. These are lights and static carvings, never objective markers."""

from relic import Relic


def wick(p, x, y, z, h, diameter=1.33):
    p.c("Wax taper", x, y + h / 2, z, diameter, h, diameter, "wax")
    p.c("Wax drip", x + 0.22, y + h * 0.63, z - diameter * 0.49, 0.47, h * 0.51, 0.43, "wax")
    p.c("Wick", x, y + h + 0.32, z, 0.29, 0.71, 0.29, "coal")
    p.c("Candle flame", x, y + h + 1.12, z, 0.95, 1.21, 0.93, "sunfire", 45, lit=True)
    p.c("Tip", x + 0.12, y + h + 1.8, z, 0.41, 1.03, 0.44, "sunfire", -22.5, lit=True)


def votive():
    p = Relic("votive", "Поминальные свечи", "Memorial candles", light=12, particle="green")
    p.group("Copper tray")
    p.octagon(0, 1.27, 6.51, "rain")
    p.octagon(1.27, 0.53, 5.75, "gilt")
    p.octagon(1.8, 1.69, 5.12, "green")
    p.octagon(3.49, 0.72, 6.17, "gilt")
    p.octagon(4.21, 0.41, 5.61, "wax")
    p.group("Uneven tapers")
    for x, z, h, d in (
        (8.41, 10.88, 8.94, 2.25),
        (5.09, 9.86, 5.29, 1.78),
        (10.67, 8.18, 6.67, 1.92),
        (7.51, 7.63, 4.59, 2.17),
        (5.11, 5.95, 6.48, 1.63),
        (9.82, 5.29, 2.44, 2.29),
    ):
        wick(p, x, 4.6, z, h, d)
    p.c("Melt", 7.01, 3.8, 2.49, 0.79, 1.91, 0.73, "wax")
    p.c("Melt", 9.15, 3.43, 2.46, 0.63, 2.61, 0.71, "wax")
    return p


def chalice():
    p = Relic("chalice", "Чаша безмолвия", "Chalice of silence", tall=True, light=12, particle="green")
    p.group("Base of the font")
    for y, h, w, m in ((0, 1.46, 15.92, "rain"), (1.46, 0.69, 14.45, "green"), (2.15, 1.43, 13.43, "grey")):
        p.tier(y, h, w, m)
    for y, h, r, m in (
        (3.58, 0.82, 6.81, "gilt"),
        (4.4, 1.27, 5.81, "rain"),
        (5.67, 1.14, 4.63, "grey"),
        (6.81, 5.69, 4.06, "green"),
        (12.5, 0.56, 4.53, "gilt"),
        (13.06, 1.26, 5.18, "rain"),
    ):
        p.octagon(y, h, r, m)
    p.compass("Engraved column", 8, 9.74, 4.03, 1.65, 5.61, 0.61, "gilt")
    p.both_gems(8, 9.64, 3.6, 2.59, 0.78, "aqua", "rain")
    p.group("Basin")
    for y, h, r, m in (
        (14.32, 1.36, 5.58, "green"),
        (15.68, 1.85, 6.82, "rain"),
        (17.53, 1.21, 7.26, "green"),
        (18.74, 0.72, 7.83, "gilt"),
        (19.46, 1.38, 7.44, "green"),
        (20.84, 0.52, 7.84, "gilt"),
    ):
        p.octagon(y, h, r, m)
    p.octagon(21.36, 0.18, 6.57, "aqua")
    for s in (-1, 1):
        for x in (3.66, 12.34):
            p.c("Flame tongue", x, 21.98, 8 + 4.83 * s, 1.82, 4.14, 1.83, "green", rot=("x", s * 22.5))
            p.c("Gilded point", x, 24.09, 8 + 5.73 * s, 1.44, 1.62, 1.32, "gilt", 45)
        for x in (1.19, 14.81):
            p.c("Spike", x, 22.17, 8 + 1.82 * s, 1.33, 3.94, 1.44, "green")
    p.two("Median", 8, 17.89, 1.41, 3.71, 3.71, 1.02, "gilt", 45)
    p.both_gems(8, 17.89, 0.81, 2.64, 0.75, "aqua", "rain")
    p.group("Frozen ghost fire")
    for i, (x, y, z, w, h, d, t) in enumerate(
        (
            (8.05, 22.56, 7.81, 4.06, 4.65, 4.09, 45),
            (6.22, 24.49, 8.43, 2.33, 5.31, 2.36, 22.5),
            (9.77, 25.39, 7.87, 2.39, 6.72, 2.57, -22.5),
            (9.27, 28.24, 8.01, 1.79, 6, 1.78, 22.5),
            (7.64, 24.46, 6.05, 1.67, 5.41, 1.42, 22.5),
            (5.76, 28.43, 8.15, 1.21, 1.21, 1.21, 45),
        )
    ):
        p.c("Soul", x, y, z, w, h, d, "soul" if i % 2 == 0 else "aqua", t, lit=True)
    return p


def lectern():
    p = Relic("lectern", "Аналой с псалтырью", "Psalter lectern", tall=True, particle="char")
    p.group("Carved oak")
    for y, h, w, d, m in (
        (0, 1.34, 14.77, 12.57, "char"),
        (1.34, 0.73, 13.92, 11.86, "gilt"),
        (2.07, 1.31, 12.59, 10.47, "oak"),
        (3.38, 1.64, 10.62, 8.17, "char"),
        (5.02, 9.71, 8.14, 6.44, "char"),
        (14.73, 1.32, 10.59, 8.62, "oak"),
        (16.05, 0.78, 11.02, 8.89, "gilt"),
        (16.83, 1.55, 12.48, 9.27, "char"),
    ):
        p.band("Carcass", y, h, w, d, m)
    for s in (-1, 1):
        for z in (4.72, 11.27):
            x = 8 + s * 4.22
            p.c("Column", x, 10.24, z, 1.59, 10.87, 1.54, "oak")
            for y in (5.89, 13.86):
                p.c("Fillet", x, y, z, 1.83, 1.38, 1.88, "green")
        p.c("Reading support", 8 + s * 4.15, 19.1, 10.34, 2, 4.41, 5.18, "oak")
    p.c("Embroidered fall", 8, 10.74, 4.24, 6.42, 12.19, 0.87, "ox", faces={"north": "ox.crown"})
    p.c("Fringe", 8, 4.66, 4.17, 6.76, 0.68, 1.06, "gilt")
    p.rose(8, 16.56, 3.26, 1.68)
    p.group("Inclined reading desk")

    def page(name, x, y, z, w, h, d, mat, **kw):
        p.c(name, x, y, z, w, h, d, mat, rot=("x", -22.5), origin=(8, 20.36, 8), **kw)

    page("Reading desk", 8, 20.36, 8, 15.87, 1.86, 14.61, "oak")
    page("Ledge", 8, 21.97, 1.37, 15.42, 1.78, 1.12, "char")
    page("Brass rail", 8, 22.99, 1.29, 15.48, 0.46, 1.14, "gilt")
    page("Leather boards", 8, 21.81, 8.21, 14.24, 0.82, 12.38, "ox")
    page("Spine", 8, 22.28, 8.28, 1.4, 1.85, 12.26, "char")
    p.group("Illuminated psalter")
    for s in (-1, 1):
        x = 8 + s * 3.54
        page("Gilded pages", x, 22.86, 8.23, 6.52, 1.31, 11.59, "bone")
        page("Edge", x, 23.49, 8.37, 6.63, 0.43, 11.68, "gilt")
        page(
            "Miniature",
            x,
            23.83,
            8.3,
            6.39,
            0.34,
            11.18,
            "ivory",
            faces={"up": "ivory.recto" if s == 1 else "ivory.verso"},
        )
        for z in (2.5, 14):
            page("Corner", 8 + s * 6.86, 22.23, z, 1.29, 0.94, 1.23, "green")
    page("Bookmark", 8, 23.61, 6.32, 0.78, 0.62, 9.12, "ox")
    p.c("Ribbon", 8, 18.42, 0.51, 0.73, 4.16, 0.49, "ox")
    p.stud(8, 16.56, 0.36, "gilt", 0.85)
    return p


def root():
    p = Relic("root", "Основание обелиска", "Obelisk base", particle="coal")
    p.group("Octagonal footing")
    p.tier(0, 2.02, 16, "rain")
    p.tier(2.02, 0.58, 15.79, "green")
    p.tier(2.6, 1.77, 14.16, "coal")
    for y, h, r, m in (
        (4.37, 1.32, 7.53, "grey"),
        (5.69, 0.67, 7.18, "green"),
        (6.36, 7.94, 6.12, "coal"),
        (14.3, 0.51, 6.35, "gilt"),
        (14.81, 1.19, 6.18, "rain"),
    ):
        p.octagon(y, h, r, m)
    for x in (3.19, 12.81):
        for z in (3.19, 12.81):
            p.c("Copper claw", x, 8.37, z, 2.56, 8.49, 2.56, "green", rot=("y", 45))
            p.c("Joint", x, 13.1, z, 1.82, 3.26, 1.82, "gilt", rot=("y", 45))
    p.two("Seal", 8, 10.3, 1.92, 4.6, 4.6, 0.89, "green", 45)
    p.both_gems(8, 10.31, 1.28, 3.16, 1.21, "aqua", "gilt")
    return p


def rune():
    p = Relic("rune", "Скрижаль обелиска", "Inscribed obelisk", light=4, particle="coal")
    p.group("Inscription")
    p.octagon(0, 16, 5.37, "coal")
    for x in (4.4, 11.6):
        for z in (4.4, 11.6):
            p.c("Arris", x, 8, z, 1.72, 15.98, 1.72, "green", rot=("y", 45))
            for y in (1.09, 14.91):
                p.c("Clamp", x, y, z, 2.17, 1.15, 2.17, "gilt", rot=("y", 45))
    p.compass(
        "Runes",
        8,
        8,
        2.58,
        4.03,
        15.23,
        0.57,
        "coal",
        faces={f: "coal.glyphs" for f in ("north", "south", "west", "east")},
        lit=True,
    )
    return p


def eye():
    p = Relic("eye", "Око бездны", "Eye of the abyss", light=9, particle="green")
    p.group("Open bronze wheel")
    for y in (0, 14.61):
        p.band("Ferrule", y, 1.39, 10.38, 9.43, "rain")
        p.band("Lip", y + 0.53, 0.65, 10.94, 9.99, "gilt")
    p.ring("Casing", (8, 8, 8), 6.15, 2.1, 6.1, "green", count=16)
    p.ring("Groove", (8, 8, 8), 6.99, 0.64, 3.54, "coal", count=16)
    for z in (4.92, 11.08):
        p.ring("Filigree", (8, 8, z), 6.13, 0.53, 0.73, "gilt", count=16)
    p.group("Suspended iris")
    for s in (-1, 1):
        p.c("Hinge", 8 + s * 5.31, 8, 8, 4.69, 0.75, 0.73, "gilt")
        for j in (-1, 1):
            p.c("Eye socket", 8 + s * 2.7, 8 + j * 1.72, 8, 6.02, 1.04, 3.62, "rain", -s * j * 22.5)
            p.two("Eyelid", 8 + s * 2.64, 8 + j * 1.72, 6.07, 6.07, 0.59, 0.63, "gilt", -s * j * 22.5)
    p.c("Iris", 8, 8, 8, 4.43, 4.43, 4.39, "aqua", 45, lit=True)
    p.two("Pupil", 8, 8, 5.75, 1.29, 4.27, 0.53, "coal")
    p.two("Glint", 8.51, 9.28, 5.42, 0.84, 0.84, 0.38, "soul", 45, lit=True)
    return p


def finial(split):
    id_ = "split" if split else "point"
    p = Relic(
        id_,
        "Скол обелиска" if split else "Пика обелиска",
        "Sundered obelisk" if split else "Obelisk tip",
        particle="coal",
    )
    p.group("Socket")
    p.octagon(0, 1.85, 5.63, "rain")
    p.octagon(1.85, 0.56, 5.21, "gilt")
    p.octagon(2.41, 2.09, 4.82, "coal")
    if split:
        p.group("Split stone")
        for j, (x, z, h, w) in enumerate(
            (
                (5.41, 8.06, 10.75, 2.73),
                (6.74, 11.01, 5.06, 2.86),
                (9.82, 5.44, 3.72, 3.52),
                (10.75, 9.6, 2.08, 2.71),
            )
        ):
            p.c("Flake", x, 4.29 - j * 0.04 + h / 2, z, w, h, 3.31, "coal", faces={"up": "rain"})
            p.c("Torn vein", x, 4.34 + h * 0.43, z - 1.6, 0.41, h * 0.88, 0.46, "green")
        p.c("Open joint", 8.59, 6.9, 8.43, 1.47, 6.65, 1.71, "green", -22.5)
        p.c("Chipped facet", 8.14, 9.08, 10.43, 3.34, 2.95, 2.51, "rain", -45)
        p.c("Crystal", 6.53, 7.01, 6.45, 1.58, 4.63, 1.36, "aqua", 22.5)
    else:
        p.group("Pyramid")
        for y, h, w, m in (
            (4.5, 2.5, 7.49, "coal"),
            (7, 2.31, 6.04, "coal"),
            (9.31, 1.76, 4.89, "coal"),
            (11.07, 1.22, 3.36, "green"),
            (12.29, 1.67, 2.27, "gilt"),
            (13.96, 2.04, 1.03, "gilt"),
        ):
            p.tier(y, h, w, m)
        for x in (4.93, 11.07):
            for z in (4.93, 11.07):
                p.c("Rib", x, 6.01, z, 1.05, 4.56, 1.05, "green", rot=("y", 45))
        p.two("Chisel", 8, 6.19, 4.18, 2.9, 2.9, 0.88, "gilt", 45)
        p.two("Bezel", 8, 6.18, 3.75, 1.94, 1.94, 0.66, "aqua", 45)
    return p


def designs():
    return [chalice(), lectern(), votive(), root(), rune(), eye(), finial(False), finial(True)]
