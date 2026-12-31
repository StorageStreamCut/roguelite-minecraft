"""A knight keeping his last oath, the lantern bearer and the burial stones."""

from relic import Relic


def plinth():
    p = Relic("plinth", "Постамент клятвы", "Vow pedestal", particle="rain")
    p.group("Square steps")
    for y, h, w, m in (
        (0, 1.8, 16, "coal"),
        (1.8, 0.5, 15.6, "grey"),
        (2.3, 1.1, 14.4, "rain"),
        (3.4, 0.45, 13.4, "green"),
        (3.85, 8.35, 12.5, "rain"),
        (12.2, 0.6, 13.3, "green"),
        (12.8, 1.05, 14.4, "grey"),
        (13.85, 1.55, 15.65, "rain"),
        (15.4, 0.6, 15.2, "grey"),
    ):
        p.tier(y, h, w, m)
    p.group("Pilasters")
    for x in (2.12, 13.88):
        for z in (2.12, 13.88):
            p.c("Angle iron", x, 8, z, 1.26, 8.7, 1.26, "green")
            for y in (4.72, 11.4):
                p.c("Quoin", x, y, z, 1.84, 1.3, 1.84, "grey")
    p.group("Dedicatory tablet")
    p.c("Recess", 8, 8, 1.6, 8.24, 6.6, 0.6, "coal")
    p.c("Letters", 8, 8, 1.21, 7.53, 5.92, 0.38, "gilt", faces={"north": "gilt.script"})
    for x in (4.65, 11.35):
        for y in (5.5, 10.5):
            p.stud(x, y, 0.94, "green", 0.45)
    p.c("Rear seal", 8, 8, 14.29, 4.2, 4.2, 0.78, "grey", 45)
    p.c("Rear boss", 8, 8, 14.77, 2.4, 2.4, 0.42, "green", 45)
    return p


def sallet(p, y, z, *, fallen=False):
    """Four courses of a beaked helm. The open visor is a real recess."""
    shell, rim, plate = ("mail", "gilt", "tin") if fallen else ("grey", "gilt", "ivory")
    p.group("Visor and aventail")

    def c(name, x, j, k, w, h, d, m, t=0, **kw):
        p.c(name, x, y + j, z + k, w, h, d, m, t, **kw)

    c("Back of skull", 8, 3.54, 0.87, 6.16, 6.36, 5.5, shell)
    c("Neck guard", 8, 1.7, 2.34, 6.92, 2.4, 3.44, shell, rot=("x", -22.5))
    c("Crown", 8, 6.65, 0.32, 5.26, 1.52, 5.75, shell)
    c("Comb", 8, 7.4, 0.44, 1.28, 0.86, 5.65, rim)
    c("Shadow in visor", 8, 3.78, -1.98, 5.36, 2.7, 2.85, "coal")
    c("Browband", 8, 5.47, -2.61, 6.42, 1.27, 1.93, plate)
    c("Gold fillet", 8, 5.13, -3.62, 6.59, 0.48, 0.39, rim)
    c("Vents", 8, 2.28, -2.61, 4.71, 2.89, 2.14, shell, faces={"north": shell + ".mask"})
    c("Nasal", 8, 3.3, -3.81, 0.92, 4.81, 0.71, rim)
    c("Keel", 8, 1.39, -3.83, 0.64, 1.72, 0.84, plate)
    c("Brow stone", 8, 5.61, -4.04, 1.24, 1.24, 0.42, "ox" if fallen else "green", 45)
    for s in (-1, 1):
        c("Temple", 8 + s * 2.88, 3.76, -0.77, 1.21, 4.84, 4.2, shell)
        c("Cheek", 8 + s * 2.63, 2.17, -2.96, 1.13, 3, 1.54, plate, -22.5 * s)
        c("Pivot", 8 + s * 3.47, 4.5, -0.88, 0.84, 1.79, 1.79, rim, rot=("x", 45))
        c("Slant of eye", 8 + s * 1.52, 4.73, -3.66, 2.22, 0.41, 0.38, rim, 22.5 * s)
    if fallen:
        p.group("Torn horsehair crest")
        c("Saddle", 8, 8, 0.35, 1.84, 1.23, 3.64, "rust")
        c("Blood plume", 8, 9.73, -0.17, 1.54, 3.46, 3.12, "ox", rot=("x", 22.5))
        c("Curl", 8, 11.13, 2.07, 1.42, 1.89, 4.5, "ox", rot=("x", -22.5))
        c("Plume tail", 8, 10.31, 4.93, 1.33, 2.15, 3.93, "ox", rot=("x", 45))
        c("Broken tip", 8, 8.47, 6.16, 1.17, 2.35, 1.89, "ox", rot=("x", 22.5))
    else:
        p.group("Winged crest")
        for s in (-1, 1):
            c("High quill", 8 + s * 3.82, 6.39, 0.38, 1.17, 5.37, 1.3, plate, -22.5 * s)
            c("Low quill", 8 + s * 4.77, 5.28, 0.56, 1.01, 4.07, 1.12, shell, -45 * s)
            c("Gilded quill", 8 + s * 4.07, 6.53, -0.23, 0.38, 4.3, 0.52, rim, -22.5 * s)


def knight():
    p = Relic("oath", "Изваяние последнего рыцаря", "Knight of the last oath", tall=True)
    p.group("Chipped cloak and greaves")
    p.octagon(0, 1, 7.2, "rain")
    p.c("Cloak", 8, 10.85, 12.5, 9.5, 19.65, 2.85, "rain")
    p.c("Stone hem", 8, 3.54, 13.51, 10.84, 4.81, 2.55, "rain")
    for s in (-1, 1):
        x = 8 + 2.53 * s
        p.c("Pleated fold", 8 + 3.49 * s, 10.46, 14.06, 1.37, 18.3, 1.39, "grey")
        p.c("Sabaton", x, 1.97, 6.62, 3.91, 1.94, 6.69, "grey")
        p.c("Toe cap", x, 2.17, 3.88, 4.05, 1.44, 1.68, "ivory")
        p.c("Greave", x, 5.95, 7.33, 3.14, 7.59, 3.81, "grey")
        p.c("Crest", x, 5.12, 5.37, 1.07, 5.03, 0.86, "ivory")
        p.c("Poleyn", x, 7.86, 5.28, 2.76, 2.76, 1.6, "rain", 45)
        p.c("Knee cap", x, 7.99, 4.46, 1.75, 1.75, 0.31, "grey", 45)
        p.c("Thigh", x, 10.73, 7.8, 4, 5.45, 4.9, "rain")
        p.c("Tasset", x + s * 0.79, 11.77, 6.96, 3.18, 5.02, 5.53, "grey", s * 22.5)
        for j in range(2):
            p.c("Lame", x + s * (1.18 - 0.38 * j), 10.57 + j, 4.11, 3.36, 0.71, 0.67, "ivory", s * 22.5)
    p.group("Breastplate and brass trimmings")
    p.c("Tabard", 8, 10.4, 4.97, 4.22, 7.78, 1.03, "green")
    p.c("Tabard point", 8, 6.53, 5, 2.95, 2.95, 0.88, "green", 45)
    p.c("Waist", 8, 14.66, 8.13, 8.5, 6.8, 6.38, "rain")
    for i in range(3):
        p.c("Waist plate", 8, 13.08 + 1.23 * i, 7.13, 9.71 - 0.31 * i, 1.15, 6.51, "grey" if i else "gilt")
    p.c("Cuirass", 8, 18.42, 7.42, 10.22, 5.27, 6.93, "grey")
    p.c("Collar", 8, 21.23, 8.07, 7.36, 1.49, 6.82, "rain")
    p.c("Gorget", 8, 21.81, 7.83, 6.52, 0.68, 6.45, "gilt")
    for s in (-1, 1):
        p.c("Chevron", 8 + s * 2.12, 19.58, 3.74, 4.57, 1.66, 1.18, "ivory", s * 22.5)
        p.c("Upper arm", 8 + s * 5.58, 16.79, 7.11, 3.15, 6.33, 4.83, "rain")
        for j in range(3):
            p.c(
                "Pauldron",
                8 + s * (5.63 - 0.12 * j),
                18.43 + j * 1.18,
                7.32,
                4.32 - j * 0.31,
                1.24,
                6.8 - 0.38 * j,
                ("gilt", "grey", "ivory")[j],
                -s * 22.5,
            )
        p.c("Vambrace", 8 + s * 4.29, 15.87, 4.69, 3.34, 5.59, 3.28, "grey", -45 * s)
        p.c("Cuff", 8 + s * 3.23, 17.01, 3.8, 3.68, 1.07, 4.12, "gilt", -45 * s)
        p.c("Gauntlet", 8 + s * 1.64, 17.45, 2.97, 2.68, 2.79, 3.15, "ivory")
        for k in range(3):
            p.c("Knuckle", 8 + s * 1.76, 16.67 + k * 0.78, 1.38, 1.86, 0.63, 0.54, "grey")
    sallet(p, 22.02, 8.05)
    p.group("Votive sword")
    p.c("Pommel", 8, 20.32, 2.34, 1.99, 1.99, 1.87, "gilt", 45)
    p.c("Pommel jewel", 8, 20.32, 1.28, 1.12, 1.12, 0.51, "green", 45)
    p.c("Grip", 8, 17.09, 2.22, 1.13, 5.39, 1.32, "rain")
    p.c("Straight quillon", 8, 14.58, 2.23, 8.82, 1.08, 1.57, "gilt")
    for s in (-1, 1):
        p.c("Wing of guard", 8 + s * 4.59, 14.95, 2.23, 2.08, 0.94, 1.58, "gilt", 45 * s)
    p.c("Blade", 8, 8.68, 2.18, 2.29, 11.12, 1.34, "ivory")
    p.c("Fuller", 8, 9.14, 1.49, 0.55, 10, 0.26, "green")
    p.c("Point", 8, 2, 2.17, 1.18, 2.32, 1.12, "ivory")
    p.rose(8, 14.48, 1.4, 1.74)
    return p


def helm():
    p = Relic("helm", "Брошенный шлем гвардии", "Discarded guard helm", particle="mail")
    sallet(p, 0.068, 6.62, fallen=True)
    p.group("Broken laurel")
    for s in (-1, 1):
        p.c("Laurel stem", 8 + 4.4 * s, 5.49, 6.61, 1.47, 4.61, 1.67, "gilt", -s * 22.5)
        p.c("Laurel leaf", 8 + 5.25 * s, 5.35, 6.84, 2.88, 1.21, 1.38, "green", s * 45)
        if s == 1:
            p.c("Single tine", 13.65, 8.11, 6.75, 1.13, 2.93, 1.03, "gilt", -22.5)
    p.c("Fallen tine", 2.4, 0.61, 4, 1.59, 1.22, 4, "gilt", rot=("y", 22.5))
    p.c("Nail", 2.35, 0.48, 7.53, 1.12, 0.96, 1.12, "rust", rot=("y", 45))
    return p


def mourner():
    p = Relic("mourner", "Плакальщица с огнём", "Keeper of the last light", tall=True, light=8, particle="ivory")
    p.group("Funerary robe")
    p.octagon(0, 1.35, 7.44, "rain")
    p.octagon(1.35, 1.18, 6.77, "ivory")
    p.c("Skirt", 8, 8.35, 8.45, 9.43, 12.41, 7.58, "grey")
    p.c("Stole", 8, 8.61, 4.52, 4.07, 12.89, 1.41, "green", faces={"north": "green.glyphs"})
    p.c("Bust", 8, 16.28, 8.56, 8.27, 8.5, 6.21, "ivory")
    p.c("Girdle", 8, 13.04, 8, 9.53, 1.32, 7.23, "gilt")
    p.c("Back fold", 8, 11.38, 11.61, 8.67, 18.22, 2.96, "ivory")
    for s in (-1, 1):
        for j in range(3):
            p.c(
                "Veil pleat",
                8 + s * (2.62 + 1.4 * j),
                7.98 - j * 0.4,
                5.08 + j * 0.94,
                1.68,
                11.3 - j * 0.9,
                2.03,
                "ivory" if j != 1 else "grey",
            )
        p.c("Splayed hem", 8 + s * 5.2, 5.12, 8.72, 2.39, 6.37, 5.6, "ivory", 22.5 * s)
        p.c("Mantle", 8 + s * 4.85, 13.04, 9.73, 2.63, 13.1, 5.17, "grey")
        p.c("Rear pleat", 8 + s * 2.7, 10.43, 13.15, 1.84, 16.46, 1.37, "grey")
        p.c("Wing corbel", 8 + s * 5.38, 18.01, 11.2, 5.24, 5.16, 4.84, "ivory")
        p.c("Sleeve", 8 + s * 4.76, 16.62, 6.94, 3.54, 6.47, 4.12, "ivory", -22.5 * s)
        p.c("Draped wrist", 8 + s * 3.94, 14.4, 4.6, 3.38, 5.18, 3.29, "grey", -22.5 * s)
        p.c("Cuff", 8 + s * 3.48, 15.87, 3.66, 2.98, 1.43, 2.36, "gilt", s * 22.5)
        p.c("Palm", 8 + s * 2.51, 16.65, 3.26, 2.74, 1.69, 2.6, "ivory", s * 22.5)
    p.group("Openwork nimbus")
    p.ring("Bronze halo", (8, 24.49, 13.46), 6.49, 1.19, 1.2, "gilt", count=16)
    p.ring("Patina", (8, 24.49, 13.48), 5.66, 0.47, 1.01, "green", count=16)
    for x, y in ((8, 30.82), (1.54, 24.49), (14.46, 24.49)):
        p.c("Halo mount", x, y, 12.78, 1.5, 1.5, 0.9, "green", 45)
        p.stud(x, y, 12.19, "aqua", 0.8)
    p.group("Cowl")
    p.c("Veil", 8, 23.89, 9.48, 8.06, 9.38, 6.74, "ivory")
    p.c("Inner hood", 8, 23.66, 6.08, 6.69, 6.88, 3.57, "coal")
    p.c("Stone brow", 8, 23.16, 4.93, 4.84, 4.79, 1.84, "grey", rot=("x", -22.5))
    p.c("Chin", 8, 21.51, 4.69, 3.12, 1.79, 1.73, "ivory")
    p.c("Cowl peak", 8, 28.21, 7.69, 4.91, 2.45, 8.3, "ivory")
    p.c("Hood seam", 8, 28.61, 3.6, 3.08, 0.79, 0.84, "green")
    for s in (-1, 1):
        p.c("Hood slope", 8 + s * 2.82, 26.8, 7.19, 3.08, 4.4, 8.33, "ivory", 45 * s)
        p.c("Folded hood", 8 + s * 3.86, 23.46, 6.44, 2.2, 7.16, 6.33, "ivory", 22.5 * s)
        p.c("Hood binding", 8 + s * 3.34, 23.48, 3.09, 0.57, 7.32, 0.81, "green", 22.5 * s)
        p.c("Upper binding", 8 + s * 2.33, 26.75, 2.98, 0.61, 3.55, 0.97, "green", 45 * s)
        p.c("Closed eye", 8 + s * 1.17, 23.26, 3.74, 1.45, 0.42, 0.49, "coal", s * 22.5)
        p.c("Tear", 8 + s * 1.47, 22.53, 3.72, 0.38, 1.46, 0.34, "green")
    p.c("Hood clasp", 8, 27.32, 2.88, 1.26, 1.26, 0.79, "gilt", 45)
    p.group("Cup of embers")
    p.c("Foot", 8, 16.03, 3.01, 3.22, 0.91, 3.21, "green")
    p.c("Cup", 8, 16.79, 3.03, 4.32, 0.84, 3.8, "green")
    p.c("Rim", 8, 17.41, 3.02, 5.21, 0.57, 4.74, "gilt")
    p.c("Ghost light", 8, 18.86, 3.1, 2.14, 2.14, 2.14, "soul", 45, lit=True)
    p.c("Wisp", 8.37, 20.01, 3.2, 1.06, 2.66, 1.09, "aqua", -22.5, lit=True)
    return p


def wing(left):
    label = "left" if left else "right"
    p = Relic(
        "wing_" + label,
        "Крыло плакальщицы · " + ("−X" if left else "+X"),
        "Mourner’s wing · " + label,
        tall=True,
        particle="ivory",
    )
    s = -1 if left else 1

    def quill(name, x, y, z, w, h, d, m, t=0):
        p.c(name, 8 + s * (x - 8), y, z, w, h, d, m, t * s)

    p.group("Pinion")
    quill("Corbel", 2.01, 18.47, 11.33, 4.02, 5.19, 4.55, "ivory")
    quill("Blade bone", 6.39, 21.04, 11.59, 4.31, 11.51, 3.88, "grey", -45)
    quill("Shoulder", 3.41, 18.13, 9.23, 3.05, 6.57, 2.15, "green", 45)
    quill("Clasp", 3.41, 18.75, 8.01, 2.64, 2.64, 0.81, "gilt", 45)
    quill("Carved seed", 3.41, 18.75, 7.57, 1.65, 1.65, 0.53, "green", 45)
    p.group("Long primary feathers")
    for j in range(5):
        x, y, h = [
            (12.11, 24.67, 14.42),
            (12.62, 19.73, 10.8),
            (11.11, 15.13, 9.6),
            (9.17, 11.41, 8.5),
            (6.61, 9.12, 7.72),
        ][j]
        # The right wing has lost the ends of two primaries.
        if not left and j in (0, 2):
            h -= 3.14
            y -= 0.78
        t = -22.5 if j == 0 else (22.5 if j < 3 else 0)
        quill("Flight feather", x, y, 11.27 - j * 0.51, 2.43, h, 2.81, "ivory", t)
        quill("Shaft", x - 0.13, y, 9.84 - j * 0.51, 0.51, h * 0.84, 0.58, "grey", t)
        if left or j not in (0, 2):
            quill(
                "Gilded barb", x + (0.17 if not t else 0.15), y, 9.46 - j * 0.51, 0.33, h * 0.59, 0.31, "gilt", t
            )
    p.group("Overlapping coverts")
    for j in range(4):
        x, y = 5.18 + 1.83 * j, 13.89 + 2.46 * j
        quill("Covert", x, y, 8.05 - j * 0.3, 2.42, 7.62, 1.93, "grey", 22.5)
        quill("Feather vane", x - 0.43, y + 0.21, 7.05 - j * 0.3, 1.41, 6.43, 0.95, "ivory", 22.5)
    for j in range(3):
        quill("Upper fillet", 4.45 + j * 2.67, 20.07 + j * 2.34, 8.99, 2.17, 5.08, 1.29, "ivory", -45)
    return p


def epitaph():
    p = Relic("epitaph", "Забытая эпитафия", "Forgotten epitaph")
    p.group("Fractured limestone")
    p.band("Foundation", 0, 1.44, 15.2, 8.94, "rain")
    p.band("Eroded plinth", 1.44, 1.04, 13.43, 7.36, "grey")
    p.band("Slab", 2.48, 9.52, 10.22, 4.52, "grey")
    p.band("Pediment", 12, 1.48, 9.07, 4.29, "grey")
    p.band("Crest", 13.48, 1.15, 6.54, 4.02, "grey")
    p.c("Lost corner", 4.66, 12.76, 8.21, 1.78, 2.77, 3.98, "lichen", 45)
    p.c("Dedication", 8, 8.12, 5.5, 8, 10.03, 0.82, "rain", faces={"north": "rain.seal"})
    p.c("Small crown", 8, 14.07, 5.95, 2.48, 2.48, 0.93, "green", 45)
    p.stud(8, 14.07, 5.33, "gilt", 1.21)
    for s in (-1, 1):
        p.c("Edge", 8 + s * 4.68, 6.28, 5.81, 0.94, 7.66, 1.32, "lichen")
        p.c("Cap", 8 + s * 4.68, 10.61, 5.8, 1.29, 1.17, 1.6, "grey")
    p.c("Moss", 10.55, 2.11, 4.21, 3.67, 1.53, 1.12, "lichen")
    p.c("Moss", 12.17, 2.76, 4.72, 1.52, 1.46, 1.8, "lichen")
    return p


def cross():
    p = Relic("cross", "Крест затмения", "Eclipse cross", tall=True)
    p.group("Stepped grave foot")
    for y, h, w, m in (
        (0, 1.72, 15.9, "rain"),
        (1.72, 1.29, 14.4, "grey"),
        (3.01, 0.57, 13.1, "green"),
        (3.58, 4.86, 11.86, "rain"),
        (8.44, 1.41, 12.72, "grey"),
        (9.85, 0.74, 10.68, "green"),
    ):
        p.tier(y, h, w, m)
    p.c("Stone tablet", 8, 5.94, 1.84, 8.75, 4.07, 0.79, "grey", faces={"north": "grey.script"})
    p.group("Eclipse")
    p.ring("Stone wheel", (8, 23.01, 8), 5.41, 1.58, 3.27, "rain", count=16)
    p.ring("Copper edge", (8, 23.01, 6.36), 5.56, 0.43, 0.44, "green", count=16)
    p.c("Shaft", 8, 20.15, 8, 3.71, 19.5, 4.46, "grey")
    for s in (-1, 1):
        p.c("Arm", 8 + s * 4.53, 23.01, 8, 5.49, 3.54, 4.36, "grey")
    for y, w, h in ((11.55, 5.96, 2.42), (30.39, 5.57, 2.4)):
        p.c("Flared terminal", 8, y, 8, w, h, 4.8, "grey")
        p.c("Verdigris", 8, y, 5.49, w - 0.52, 0.67, 0.67, "green")
    for s in (-1, 1):
        p.c("Arm terminal", 8 + s * 7.01, 23.01, 8, 1.78, 5.44, 4.86, "grey")
        p.c("Verdigris", 8 + s * 6.92, 23.01, 5.4, 0.61, 4.93, 0.63, "green")
        p.stud(8 + s * 6.92, 23.01, 4.97, "gilt", 0.97)
    p.c("Engraved upright", 8, 21.03, 5.62, 1.23, 16.56, 0.53, "green")
    p.c("Engraved beam", 8, 23.01, 5.69, 12.32, 1.28, 0.6, "green")
    p.two("Wheel hub", 8, 23.01, 5.41, 4.6, 4.6, 1.48, "rain", 45)
    p.c("Skull", 8, 23.01, 4.45, 4.87, 4.87, 0.98, "ivory", faces={"north": "ivory.skull"})
    p.stud(8, 15.4, 5.13, "gilt", 1.42)
    return p


def slab():
    p = Relic("slab", "Плита усопшего", "Effigy slab")
    p.group("Sarcophagus")
    for y, h, w, d, m in (
        (0, 1.46, 15.6, 16, "rain"),
        (1.46, 0.63, 14.55, 15, "grey"),
        (2.09, 3.44, 13.58, 14.68, "rain"),
        (5.53, 0.61, 14.4, 15.18, "green"),
        (6.14, 1.36, 15.82, 16, "grey"),
        (7.5, 0.57, 14.69, 15, "ivory"),
    ):
        p.band("Course", y, h, w, d, m)
    p.c("Motto", 8, 3.84, 0.5, 8.12, 2.68, 0.49, "gilt", faces={"north": "gilt.knot"})
    for x in (1, 15):
        for z in (2, 8, 14):
            p.c("Strap", x, 3.77, z, 1.35, 3.47, 1.34, "green")
    p.group("Recumbent sword and shield")
    p.c("Field", 8, 8.41, 9, 7.97, 0.91, 9.31, "rain", faces={"up": "rain.crown"})
    p.c("Escutcheon point", 8, 8.28, 4.44, 5.62, 0.76, 5.62, "rain", rot=("y", 45))
    for s in (-1, 1):
        p.c("Shield rim", 8 + 4.09 * s, 8.52, 9, 0.66, 1.06, 9.97, "green")
        p.c("Rim edge", 8 + 1.98 * s, 8.51, 2.42, 0.58, 0.98, 5.76, "green", rot=("y", 45 * s))
    p.c("Top rim", 8, 8.51, 13.81, 8.44, 1.17, 0.72, "green")
    p.c("Carved blade", 8, 9.11, 6.39, 1.15, 0.88, 10.52, "ivory")
    p.c("Hilt", 8, 9.19, 12.69, 0.95, 0.94, 3.31, "rain")
    p.c("Guard", 8, 9.51, 11.41, 5.7, 0.98, 0.86, "gilt")
    p.c("Pommel", 8, 9.31, 14.42, 1.52, 1.13, 1.52, "gilt", rot=("y", 45))
    for x in (2.17, 13.68):
        p.c("Candle remnant", x, 8.93, 13.34, 1.39, 1.8, 1.51, "wax")
        p.c("Spent wick", x, 10.19, 13.34, 0.33, 0.79, 0.34, "coal")
    return p


def designs():
    return [plinth(), knight(), mourner(), wing(True), wing(False), helm(), epitaph(), cross(), slab()]
