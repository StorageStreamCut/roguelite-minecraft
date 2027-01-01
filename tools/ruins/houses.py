"""Paired tattered textiles and repoussé plaques for the two houses."""

from relic import Relic


def banner(crown):
    name = "crown" if crown else "stag"
    p = Relic(
        "banner_" + name,
        "Штандарт расколотой короны" if crown else "Вымпел белого оленя",
        "Sundered crown banner" if crown else "White hart pennant",
        "wall",
        tall=True,
        particle="ox" if crown else "pine",
    )
    dye, metal, hem = ("ox", "gilt", "rope") if crown else ("pine", "tin", "ivory")
    p.group("Hanger")
    p.c("Wall shoe", 8, 28.76, 15.23, 4.23, 4.29, 1.54, "mail")
    p.c("Bracket", 8, 29.61, 12.76, 1.54, 1.49, 4.57, metal)
    p.c("Rod", 8, 29.4, 10.43, 14.61, 1.35, 1.31, "char")
    for x in (1, 15):
        p.c("Finial", x, 29.44, 10.39, 1.36, 1.36, 1.63, metal, 45)
    p.c("Topaz", 8, 30.01, 10.96, 2.77, 2.77, 1.54, metal, 45)
    p.c("Boss", 8, 30.04, 9.78, 1.63, 1.63, 1.22, "green" if crown else "gilt", 45)
    for x in (2.68, 5.65, 10.35, 13.32):
        p.c("Sleeve", x, 28.98, 10.51, 1.47, 2.69, 2.1, dye)
        p.c("Thread", x, 29.83, 9.4, 1.52, 0.62, 0.34, hem)
    p.group("Figured cloth")
    p.c(
        "Woven field",
        8,
        18.42,
        10.82,
        12.35,
        19.01,
        1.04,
        dye,
        faces={"north": dye + "." + name, "south": dye + "." + name},
    )
    for s in (-1, 1):
        p.c("Pleated edge", 8 + s * 6.14, 18.35, 11.31, 1.08, 19.21, 1.33, dye)
        p.c("Braid", 8 + s * 6.33, 18.34, 10.58, 0.44, 19.26, 0.52, hem)
    p.group("Torn streamers")
    heights = (
        (5.49, 3.83, 5.18, 7.44, 8.41, 6.69, 1.78, 4.08, 3.57)
        if crown
        else (8.61, 6.92, 4.13, 5.11, 2.66, 3.06, 5.89, 6.79, 7.32)
    )
    for i, h in enumerate(heights):
        x, z = 2.24 + i * 1.44, 10.78 + 0.23 * (i % 3)
        p.c("Ragged strip", x, 8.99 - h / 2, z, 1.44, h, 1.08, dye)
        if i not in (2, 6):
            p.c("Worn trim", x, 9.52 - h, z - 0.57, 1.38, 0.59, 0.29, hem)
        if i in (0, 4, 8):
            p.c("Loose thread", x, 8.99 - h, z, 0.42, 0.71, 0.64, hem)
    return p


def crest(crown):
    key = "crown" if crown else "stag"
    p = Relic(
        "arms_" + key,
        "Герб расколотой короны" if crown else "Герб белого оленя",
        "Sundered crown relief" if crown else "White hart relief",
        "wall",
        particle="gilt" if crown else "green",
    )
    p.group("Bent heater shield")
    metal, ground = ("gilt", "ox") if crown else ("tin", "pine")
    p.c("Wall plate", 8, 8.14, 15.06, 8.92, 9.36, 1.88, "char")
    p.c("Shield", 8, 9.42, 13.86, 12.49, 9.67, 1.42, ground)
    p.c("Point", 8, 5.71, 13.97, 7.69, 7.69, 1.33, ground, 45)
    p.c("Header", 8, 14.2, 13.31, 13.76, 0.94, 1.94, "mail")
    p.c("Top bead", 8, 14.71, 13.11, 13.38, 0.74, 1.67, metal)
    for s in (-1, 1):
        p.c("Edge band", 8 + s * 6.31, 9.39, 13.22, 0.84, 9.87, 1.97, "mail")
        p.c("Edge bead", 8 + s * 6.73, 9.47, 13.18, 0.44, 9.91, 1.86, metal)
        p.c("Turned edge", 8 + s * 3.09, 3.21, 13.26, 0.85, 7.92, 1.94, metal, -s * 45)
        for y in (5.71, 10.08, 13.66):
            p.stud(8 + s * 6.31, y, 12.16, metal, 0.59)
    if crown:
        p.group("Crown in two halves")
        for s in (-1, 1):
            # Two misaligned halves, dark fracture between them.
            j = 0.39 if s == 1 else -0.18
            p.c("Crown band", 8 + 2.42 * s, 6.83 + j, 11.98, 4.07, 1.86, 2.48, "gilt")
            p.c("Beaded edge", 8 + 2.42 * s, 5.67 + j, 11.96, 4.21, 0.69, 2.71, "gilt")
            p.c("High point", 8 + 1.57 * s, 9.33 + j, 11.87, 1.33, 5.34, 1.91, "gilt", s * 22.5)
            p.c("Flank", 8 + 4.03 * s, 8.56 + j, 11.95, 1.44, 4.58, 2.19, "gilt", -s * 22.5)
            p.c("Finial", 8 + 4.94 * s, 11.31 + j, 11.97, 1.41, 1.41, 1.89, "ivory", 45)
            p.c("Rivet", 8 + 2.97 * s, 6.82 + j, 10.68, 1.13, 1.13, 0.77, "green", 45)
        p.c("High finial", 8, 13.08, 11.99, 2.14, 2.14, 1.73, "gilt", 45)
        p.stud(8, 13.08, 11, "ivory", 1.24)
        p.c("Falling ruby", 8, 3.42, 12.18, 1.91, 1.91, 1.81, "gilt", 45)
        p.c("Beryl", 8, 3.43, 11.23, 1.21, 1.21, 0.56, "coalred", 45)
    else:
        p.group("White hart")
        p.c("Forehead", 8, 7.48, 12.01, 4.19, 4.6, 2.79, "ivory")
        p.c("Long muzzle", 8, 5.63, 10.92, 2.21, 4.31, 2.21, "ivory")
        p.c("Nose", 8, 3.63, 10.01, 1.91, 1.41, 1.58, "coal")
        for s in (-1, 1):
            p.c("Cheek", 8 + s * 1.58, 6.32, 11.21, 1.41, 3.44, 1.61, "ivory", -s * 22.5)
            p.c("Eye", 8 + s * 1.51, 7.19, 10.31, 1.38, 0.63, 0.36, "coal", s * 22.5)
            p.c("Ear", 8 + s * 3.22, 8.17, 11.91, 3.38, 1.19, 1.39, "ivory", s * 22.5)
            p.c("Antler", 8 + s * 3.46, 10.82, 11.14, 1.01, 5.4, 1.28, "bone", -s * 45)
            p.c("Tip", 8 + s * 5.61, 13.81, 11.12, 0.93, 3.68, 1.16, "ivory", -s * 22.5)
            p.c("Inner prong", 8 + s * 2.88, 12.23, 11.04, 0.83, 4.73, 1.11, "bone", s * 22.5)
            p.c("Tine", 8 + s * 5.8, 11.06, 11.19, 0.73, 3.46, 1.19, "bone", -s * 45)
        p.rose(8, 10.93, 11.85, 1.92, "gilt", "aqua")
    return p


def designs():
    return [banner(True), banner(False), crest(True), crest(False)]
