"""Interchangeable parts for the quay fit. Coordinates in sixteenths, front -Z."""

from math import cos, radians, sin

from figures import boot, fist, portrait, satchel
from workshop import PAIR, Figure


def frame(key):
    return Figure(key, 6.18, 2.12, 23, 12.35, 16.25, 11.8)


def body(f):
    for t, s in PAIR:
        q = f.at("thigh_" + s)
        q("hose", t * 2.12, 9.35, 0, 4.12, 6.65, 4.26, "ink")
        q = f.at("shin_" + s)
        q("calf", t * 2.34, 4.3, 0, 3.32, 4.6, 3.62, "ink")


def face(f, key):
    nose = {
        "amber": (1.36, 1.8, 1.27),
        "ember": (1.75, 1.5, 1.24),
        "wind": (1.01, 1.35, 0.91),
        "salt": (1.2, 1.94, 1.45),
        "tide": (1.66, 1.45, 1.08),
        "rose": (1, 1.2, 0.92),
        "reed": (1.19, 1.71, 1.1),
        "pearl": (1.44, 1.3, 0.92),
        "honey": (1.53, 1.36, 1.13),
        "rain": (1.28, 1.48, 1.02),
        "sable": (1.36, 1.65, 1.21),
        "stone": (1.45, 1.82, 1.33),
    }[key]
    portrait(f, key, 26.78, 7.42, 7.4, 6.98, nose)
    skin = "skin_" + key
    q = f.node("neck", "torso")
    q("neck", 0, 22.85, 0, 4.64, 2.6, 4.58, skin)
    for t, s in PAIR:
        fist(f, t, s, 2.77 if key in ("rose", "pearl", "wind") else 3.02, skin)


def hair(f, key):
    color = {
        "van_dyke": "coal",
        "fork": "beard",
        "bob": "tawny",
        "sage": "grey",
        "crop": "coal",
        "bun": "ginger",
        "page": "curl",
        "loop": "coal",
        "curls": "ash",
        "queue": "beard",
        "silver": "grey",
        "shag": "blonde",
    }[key]
    q = f.node("hair", "head")
    long = key in ("bob", "page", "shag", "loop")
    q("nape", 0, 26.9 if long else 27.77, 3.02, 7.75, 7.4 if long else 5.84, 1.48, color)
    q("crown", 0, 30.02, 0, 7.78, 1.61, 7.44, color)
    for t, _ in PAIR:
        q("temple", t * 3.64, 28.64, 0.02, 0.87, 3.56, 6.96, color)
        if long:
            q("side_lock", t * 3.68, 25.93, -2.35, 1.09, 5.45 + t * 0.61, 2.04, color, t * 3)
            q("side_wave", t * 3.71, 25.1, 2.15, 1.48, 4.2, 3.56, color, t * 6)
        if key in ("fork", "sage", "van_dyke", "silver"):
            beard = "ash" if key == "fork" else color
            q("whisker", t * 1.52, 25.05, -3.72, 3.11, 0.83, 1.09, beard, -t * 11)
            if key != "van_dyke":
                q("jaw", t * 3.26, 24.7, -1.32, 1.52, 2.78, 4.7, color, t * 9)
                q("sideburn", t * 3.65, 26.74, -2, 0.84, 3.64, 2.24, beard)
                q("chin", t * 1.44, 23.19, -3.16, 3.1, 1.78, 2.4, color)
            else:
                q("waxed_tip", t * 3.23, 25.14, -3.73, 1.05, 0.58, 0.77, color, t * 26)
        if key in ("curls", "crop", "silver"):
            for j in range(3):
                q(
                    "curl",
                    t * (3.52 + 0.16 * (j % 2)),
                    28.57 - 0.44 * (j % 2),
                    -2.62 + j * 2.4,
                    1.73,
                    1.98,
                    2.36,
                    color,
                    t * (9 - j * 10),
                )
    if key == "fork":
        for t, _ in PAIR:
            q("plait", t * 1.29, 22.21, -4.01, 2.12, 3.04, 1.78, color, -t * 6, 13)
            q("ferrule", t * 1.44, 21.31, -4.32, 1.82, 0.71, 1.63, "brass", -t * 6, 13)
            q("grey_wisp", t * 1.38, 22.55, -4.94, 0.45, 1.48, 0.29, "ash", -t * 6, 13)
    if key == "sage":
        q("beard", 0, 22.19, -4.03, 4.63, 3.13, 1.82, "grey", rx=17)
        q("point", 0, 20.28, -4.68, 2.84, 1.68, 1.48, "silver", rx=15)
    if key == "van_dyke":
        q("goatee", 0, 23.22, -3.65, 2.48, 1.73, 1.23, color, rx=10)
        q("tip", 0, 22.16, -3.95, 1.64, 0.95, 0.97, color, rx=11)
    if key in ("bun", "loop", "queue"):
        for t, _ in PAIR:
            q("sweep", t * 1.89, 29.12, -3.38, 4.17, 1.32, 1.29, color, -t * 16)
            q("wisp", t * 3.49, 27.57, -3.08, 0.68, 2.31 + t * 0.73, 0.94, color, t * 8)
        q("tie", 0, 28.27, 3.99, 3.66, 2.37, 1.77, "blood" if key == "queue" else "ochre")
        if key == "queue":
            for j in range(4):
                q(
                    "tail",
                    0.19 * (-1) ** j,
                    27.18 - j * 1.47,
                    4.47,
                    2.57 - j * 0.24,
                    1.99,
                    1.93,
                    color,
                    (-1) ** j * 12,
                )
        else:
            q("knot", 0, 29.33, 4.82, 4.67, 4.12, 3.18, color, -11)
            q("coil", 0.16, 29.7, 5.73, 2.86, 4.14, 2.14, color, 19)
            if key == "loop":
                for t, _ in PAIR:
                    q("loop", t * 2.36, 26.05, 3.66, 1.6, 4.45, 1.39, color, -t * 21)
                    q("clasp", t * 1.73, 24.64, 3.74, 1.09, 0.6, 1.45, "brass")
    if long or key == "curls":
        for j in range(3):
            q(
                "fringe",
                -2.41 + 2.33 * j,
                29.08 + (0.48 if j == 1 else 0),
                -3.48,
                2.58,
                1.75 if key == "shag" else 1.32,
                0.94,
                color,
                12 - j * 4,
            )


def plume(q, x, y, z, color):
    for j in range(4):
        q(
            "quill",
            x + j * 0.71,
            y + j * 0.96,
            z + j * 0.32,
            1.56 if j in (1, 2) else 0.88,
            1.65,
            0.49,
            color if j < 3 else "cloud",
            -32 - j * 7,
        )
    q("shaft", x + 0.87, y + 1.1, z - 0.29, 0.22, 4.3, 0.32, "sun", -39)


def headwear(f, key):
    q = f.node("headwear", "head")
    if key == "chaperon":
        q("crown", -0.66, 31.03, 0.05, 8.44, 2.31, 7.95, "mulberry", 7)
        q("roll", 0, 29.86, 0, 9.55, 1.81, 8.65, "ochre", 5, around="damask")
        q("fold", 0.49, 30.65, 0, 8.84, 1.24, 8.72, "sun", -7)
        q("tail", -4.42, 27.36, 2.27, 1.6, 6.13, 3.54, "ochre", -6)
        q("fringe", -4.72, 24.66, 2.27, 1.7, 0.81, 3.68, "sun", -6)
        q("pin", 1.84, 30, -4.48, 1.62, 1.62, 0.5, "brass", 45)
        q("stone", 1.84, 30, -4.83, 0.91, 0.91, 0.35, "lagoon", 45)
    elif key in ("band", "kerchief"):
        c = "madder" if key == "band" else "lake"
        q("wrap", 0, 29, 0, 8.42, 1.41, 7.99, c, -4, around="seam")
        q("knot", 3.77, 28.72, 3.92, 1.71, 1.81, 1.79, c, 27)
        for t, _ in PAIR:
            q("tails", 3.58 + t * 0.84, 27.1, 4.36, 1.22, 3.38 + t, 0.97, c, 22 * t)
        if key == "kerchief":
            q("cap", 0, 30.22, 0, 8.28, 1.71, 7.93, "lake")
    elif key == "ranger":
        q("brim", 0, 29.15, -0.02, 12.71, 0.67, 10.77, "spruce", -4)
        q("felt", 0, 30.43, 0, 8.84, 2.57, 8.13, "leaf", -4)
        q("peak", -0.65, 32, 0.57, 6.77, 1.16, 6.41, "leaf", 8)
        q("hatband", 0, 29.87, 0, 9.22, 0.83, 8.34, "bark", -4)
        q("turn", 5.79, 29.46, 0, 2.25, 0.6, 10.74, "leaf", 47)
        plume(q, 4.23, 30.1, -3.56, "coral")
        q("button", 4.32, 30.08, -3.95, 1.1, 1.1, 0.52, "brass", 45)
    elif key == "hood":
        q("hood", 0, 30.31, 0.49, 9.59, 2.99, 9.17, "marine")
        q("ridge", 0, 31.8, 1.6, 7.49, 1.48, 7.31, "lake")
        q("cowl", 0, 26.56, 4.38, 9.63, 6.46, 2.41, "marine", rx=9)
        for t, _ in PAIR:
            q("veil", t * 4.53, 26.33, 0.61, 1.52, 7.18, 8.52, "marine", t * 5)
            q("binding", t * 4.31, 26.34, -3.8, 0.83, 6.82, 0.77, "linen", t * 6)
            q("arch", t * 2.27, 29.51, -3.93, 4.87, 0.87, 1.09, "linen", -t * 17)
        q("keystone", 0, 30.36, -4.18, 1.27, 1.27, 0.73, "brass", 45)
    elif key == "mariner":
        q("band", 0, 29.12, 0, 8.86, 1.33, 8.03, "oil", around="seam")
        q("brim", 0, 28.83, -4.11, 8.84, 0.54, 2.92, "tar", rx=-9)
        q("cap", 0, 30.57, 0.3, 9.69, 2.08, 8.79, "marine", -3)
        q("crown", 0.39, 31.52, 0.33, 7.79, 0.84, 7.43, "ink", -3)
        q("badge", 0, 29.97, -4.16, 1.39, 1.39, 0.42, "brass", 45)
        for t, _ in PAIR:
            q("braid", t * 2.15, 29.43, -4.09, 3.91, 0.31, 0.43, "sun", t * 7)
    elif key == "watchcap":
        q("wool", 0, 30, 0, 8.76, 2.71, 8.24, "coral", 2, around="thread")
        q("turnup", 0, 28.91, 0, 9.03, 1.39, 8.54, "madder", 2, around="seam")
        q("slouch", 1.12, 31.35, 0.96, 7.23, 1.31, 6.54, "coral", -8)
        q("patch", -2.34, 29.01, -4.35, 1.74, 1.01, 0.23, "linen", -6)
    elif key == "wreath":
        q("circlet", 0, 29.83, 0, 8.18, 0.64, 7.86, "spruce", -5)
        for j in range(5):
            x = -3.28 + j * 1.62
            q("leaf", x, 29.74 - x * 0.09, -4, 1.78, 0.79, 0.52, "leaf", 22 * (-1) ** j)
            if j in (0, 1, 4):
                q("flower", x, 29.85 - x * 0.09, -4.37, 1.09, 1.09, 0.43, "cloud", 45)
                q("heart", x, 29.85 - x * 0.09, -4.67, 0.55, 0.55, 0.28, "sun")
    elif key in ("plumes", "bonnet"):
        c = "garnet" if key == "plumes" else "grape"
        q("band", 0, 29.59, 0, 8.66, 1.18, 8.14, "blood", -6, around="seam")
        q("brim", -0.61, 30.64, 0, 10.18, 1.63, 8.73, c, 6)
        q("crown", -0.96, 31.61, 0.24, 7.87, 1.28, 7.65, c, 10)
        q("brooch", 3.48, 29.65, -4.34, 1.45, 1.45, 0.55, "brass", 45)
        if key == "plumes":
            plume(q, 3.69, 30.25, -4.08, "sun")
            plume(q, 2.92, 30.67, -3.61, "linen")
    elif key == "pins":
        for t, _ in PAIR:
            q("needle", t * 1.93, 30.39, 5, 0.28, 7.27, 0.39, "brass", -t * 47)
            q("pearl", t * 4.4, 32.67, 5, 0.9, 0.92, 0.91, "cloud", 34)
            q("drop", t * 3.98, 25.11, -0.52, 0.45, 1.33, 0.42, "brass")
            q("pearl", t * 3.98, 24.37, -0.52, 0.74, 0.74, 0.73, "cream", 45)
    elif key == "coif":
        q("linen", 0, 30.12, 0.68, 8.52, 1.99, 7.61, "flax", 4, rx=-7)
        q("fold", 0.31, 31.03, 1.38, 7.62, 1.46, 6.51, "cream", 9, rx=-8)
        q("border", 0, 30.07, 0, 9.11, 1.32, 8.84, "lagoon", -4, rx=-3, around="seam")
        q("selvedge", 0, 30.64, -0.02, 9.16, 0.32, 8.97, "cream", -4, rx=-3)
        q("folded_linen", -0.36, 31.12, -0.07, 8.46, 1.07, 7.98, "flax", -4, rx=-3)
        q("back", 0.19, 28.46, 3.49, 8.54, 4.77, 2.12, "linen", rx=9)
        q("knot", 1.06, 26.77, 4.83, 2.41, 1.85, 1.68, "cream", 23)
        for t, _ in PAIR:
            q("ties", 1.06 + t * 1.41, 25.77, 5.19, 1.45, 3.32, 0.91, "flax", t * 39, south="weft")
    elif key == "toque":
        q("band", 0, 29.81, 0, 8.66, 2.36, 8.01, "flax", 2, around="seam")
        q("top", -0.21, 31.74, 0, 9.45, 2.68, 8.7, "cloud", 4)
        for j in range(4):
            q(
                "puff",
                -3.7 + 2.35 * j,
                32.04 + (0.62 if j in (1, 2) else 0),
                0,
                2.62,
                2.62,
                8.78 + j * 0.1,
                "cream",
                10 - j * 6,
            )
    else:
        raise ValueError(key)


def shoes(f, key):
    for t, s in PAIR:
        x = f.origins["shin_" + s][0]
        if key in ("fold", "iron", "gaiters"):
            color, trim = {"fold": ("hide", "russet"), "iron": ("sable", "oil"), "gaiters": ("bark", "cord")}[key]
            boot(f, t, s, 4.38, 6.24 if key == "fold" else 5.32, color, trim)
            if key == "iron":
                q = f.at("shoe_" + s)
                q("steel_toe", x, 1.24, -2.91, 4.34, 1.09, 1.64, "iron", rx=7, north="plate")
                q("nail", x + t * 1.56, 1.23, -3.76, 0.36, 0.34, 0.15, "edge")
            if key == "gaiters":
                q = f.at("shaft_" + s)
                for j in range(2):
                    q("puttee", x, 4.85 + j * 0.94, 0.08, 4.41, 1.09, 4.62, "linen", t * (7 - j * 11))
        else:
            q = f.node("shoe_" + s, "shin_" + s, (x, 1.65, 0))
            clog = key == "clogs"
            c = {"clogs": "oak", "pumps": "blood", "slip": "sable"}[key]
            q("sole", x, 0.36, -0.72, 4.21, 0.72, 5.98, "cord" if clog else "tar")
            q("vamp", x, 1.28, -0.71, 4.12, 1.16, 5.81, c)
            q("heel", x, 2.19, 0, 3.92, 1.61, 4.09, c)
            q("tongue", x, 2, -2.19, 3.73, 0.78, 2.27, c, rx=21)
            q("band", x, 2.07, -2.67, 3.94, 0.6, 0.61, "hide" if clog else "brass", rx=20)
            if key == "pumps":
                q("rose", x, 2.03, -3.03, 1.25, 1.25, 0.48, "red", 45)
                q("tack", x, 2.03, -3.39, 0.59, 0.58, 0.26, "sun")


def tunic(f, main, sleeve, lining, cuff, *, width=8.42, motif=None, cut="plain"):
    q = f.node("coat", "torso")
    q("doublet", 0, 17.76, 0, width, 10.77, 5.34, main, north=motif, south=motif)
    q("blouse", 0, 20.09, 0.04, width + 0.31, 5.12, 5.56, main, north=motif, south=motif)
    for t, s in PAIR:
        x = t * 6.18
        a = f.node("sleeve_" + s, "upper_" + s)
        a("arm", x, 19.02, 0, 3.43, 6.24, 4.18, sleeve, around="stripe" if cut == "striped" else None)
        if cut == "puff":
            a("puff", x, 20.21, 0, 4.51, 4.23, 5.16, sleeve, t * 4)
            for i in (-1, 1):
                a("slash", x + i * 0.98, 20.23, -2.61, 0.57, 3.75, 0.21, lining, -i * 8)
            a("binding", x, 18.37, 0, 4.28, 0.81, 5.21, cuff)
        elif cut == "mantle":
            a("mantle", x, 20.77, 0, 4.37, 3.42, 5.52, lining, t * 7, around="weft")
        else:
            a("roll", x, 17.11, 0, 3.96, 1.62, 4.66, lining, -t * 4, around="seam")
        a = f.node("cuff_" + s, "lower_" + s)
        a("forearm", x, 14.64, -0.11, 3.29, 4.02, 3.97, lining if cut == "rolled" else sleeve)
        a("wristband", x, 13.61, -0.11, 3.51, 1.72, 4.21, cuff, around="seam")
        if cut in ("rolled", "striped"):
            a("winding", x, 15.18, -0.11, 3.58, 0.83, 4.37, cuff, t * 8)
            a("fastener", x + t * 1.15, 13.53, -2.29, 0.55, 0.55, 0.22, "brass", 45)
    return q


def belt(f, color="bark", metal="brass", width=9.16):
    q = f.node("waist", "belt")
    q("belt", 0, 13.93, 0, width, 1.52, 6.45, color, around="seam")
    q("buckle", 0, 13.98, -3.36, 2.39, 1.73, 0.46, metal)
    q("opening", 0, 13.98, -3.67, 1.49, 0.85, 0.21, "sable")
    q("pin", 0.57, 13.98, -3.86, 1.14, 0.26, 0.24, metal)
    for t, _ in PAIR:
        q("keeper", t * 2.85, 13.96, 0.01, 0.61, 1.77, 6.69, "hide")
    return q


def skirts(f, color, length, motif, *, full=False, split=False):
    for t, s in PAIR:
        q = f.node("skirt_" + s, "thigh_" + s)
        width = 4.38 if full else 4.16
        c = color[0 if t < 0 else 1] if isinstance(color, tuple) else color
        q("panel", t * (width / 2 + 0.09), 13.48 - length / 2, 0, width, length, 5.23, c, around=motif)
        if full:
            q("pleat", t * 4.32, 13.13 - length / 2, 0.14, 1.09, length - 0.77, 5.11, c, t * 8, around=motif)
            q("flounce", t * 2.69, 14.42 - length, 0.02, 5.23, 2.49, 5.8, c, around=motif)
        if split:
            q("piping", t * 0.42, 13.47 - length / 2, -0.09, 0.46, length, 5.38, "sun")


def straps(q, color="bark"):
    for t, _ in PAIR:
        q("shoulder_strap", t * 2.89, 18.92, -0.03, 1.04, 8.53, 5.98, color, -t * 8, north="seam")
        q("clasp", t * 2.92, 19.05, -3.11, 1.28, 0.93, 0.38, "brass")
        q("tab", t * 2.93, 19.11, -3.36, 0.65, 0.49, 0.16, "hide")


def lapels(q, color, width=1.38, z=-2.98):
    for t, _ in PAIR:
        q("lapel", t * 1.71, 20.39, z, width, 6.49, 0.66, color, -t * 27)


def outfit(f, key):
    if key in ("broker", "factor"):
        velvet, trim = ("mulberry", "linen") if key == "broker" else ("teal", "smoke")
        q = tunic(f, velvet, "fig", velvet, "sun", width=8.95, motif="damask", cut="mantle")
        q("silk", 0, 19.31, -2.98, 3.22, 7.61, 0.48, "ochre", north="damask")
        for t, _ in PAIR:
            q("fur", t * 2.65, 19.34, -3.25, 1.56, 8.92, 0.95, trim, -t * 8)
            q("ermine", t * 3.93, 22.26, -0.05, 2.48, 1.96, 7.7, trim, -t * 13)
            q("chain", t * 1.22, 19.58, -3.67, 2.82, 0.35, 0.29, "brass", t * 23)
        q("pendant", 0, 18.8, -3.94, 1.55, 1.55, 0.44, "patina", 45)
        q("yoke", 0, 21.85, 3.14, 8.28, 2.53, 1.4, trim)
        belt(f, "sable", width=9.45)
        skirts(f, velvet, 7.66, "damask", split=True)
    elif key in ("forge", "apprentice"):
        heavy = key == "forge"
        q = tunic(
            f,
            "charcoal",
            "smoke" if heavy else "linen",
            "bark",
            "sable",
            width=9.46 if heavy else 8.61,
            cut="rolled",
        )
        straps(q, "russet")
        leather = "hide" if heavy else "russet"
        q("bib", 0, 17.74, -3.19, 7.67, 7.04, 0.63, leather, north="soot")
        for t, s in PAIR:
            q("rivet", t * 3.09, 20.57, -3.62, 0.55, 0.55, 0.23, "brass")
            q("cross", 0, 18.63, 3.19 + t * 0.14, 0.94, 10.34, 0.25, "russet", t * 37)
            a = f.at("sleeve_" + s)
            a("pad", t * 6.31, 20.6, 0, 4.2, 3.35, 5.18, leather, t * 6, around="seam")
            if t < 0 and heavy:
                a("guard", -6.54, 21.57, 0.05, 4.68, 2.64, 5.81, "iron", -9, around="plate")
                a("rim", -6.72, 20.41, 0.05, 4.78, 0.54, 5.96, "steel", -9)
        belt(f, "sable", "pewter", 9.81)
        q = f.node("apron", "belt")
        q("apron", 0, 10.31, -3.13, 8.61, 6.49, 0.72, leather, rx=4, north="soot")
        q("patch", 2.19, 9.23, -3.68, 3.42, 2.83, 0.31, "bark", 5, north="seam")
        q("hem", 0, 7.12, -3.37, 8.77, 0.77, 0.8, "charcoal", around="seam")
    elif key in ("wayfarer", "pilgrim"):
        c, trim = ("leaf", "ochre") if key == "wayfarer" else ("lake", "garnet")
        q = tunic(f, "bark", c, "spruce", "hide", cut="mantle")
        straps(q)
        q("cape", -1.23, 19.22, 3.2, 9.67, 7.51, 0.77, c, -7, south="weft")
        q("mantle", -1.85, 20.61, -3.19, 7.55, 4.17, 0.82, c, 15, north="hem")
        q("scarf", 0, 22.7, 0.02, 9.43, 1.87, 7.21, trim, 4)
        q("knot", 2.66, 22.08, -3.57, 2.38, 1.66, 1.16, trim, 21)
        q("tail", 3.11, 19.97, -3.49, 1.86, 4.37, 0.61, trim, 11, north="seam")
        q("compass", -0.49, 19.82, -3.76, 1.96, 1.96, 0.51, "brass", 45)
        q("dial", -0.49, 19.82, -4.11, 1.25, 1.25, 0.28, "parchment", 45)
        q("north", -0.49, 19.82, -4.31, 0.31, 1.07, 0.16, "red", 27)
        belt(f)
        skirts(f, c, 4.26, "weft")
    elif key == "vigil":
        q = tunic(f, "marine", "lake", "marine", "linen", cut="mantle")
        q("cassock", 0, 18.5, 0, 4.55, 8.21, 5.91, "lapis", north="rune", south="rune")
        for t, s in PAIR:
            q("stole", t * 2.76, 18.55, 0, 1.93, 8.99, 6.34, "linen", -t * 4, around="oath")
            a = f.at("cuff_" + s)
            a("bell", t * 6.18, 14.44, 0, 4.36, 3.75, 4.93, "marine", around="weft")
        belt(f, "cord")
        skirts(f, "marine", 10.29, "weft", full=True)
        for t, s in PAIR:
            f.at("skirt_" + s)("stole_tail", t * 2.45, 9.72, -3.06, 1.94, 7.54, 0.38, "linen", t * 3, north="oath")
        q("hood_tail", 0, 20.32, 3.46, 5.71, 5.4, 0.58, "lake", 45, south="rune")
    elif key in ("wharf", "barge"):
        q = tunic(f, "flax", "linen", "flax", "hide", width=9.05, motif="stripe", cut="striped")
        q("sash", 0, 15.11, 0, 9.44, 1.74, 6.16, "coral", 2)
        q("tail", 3.54, 11.19, -2.82, 1.6, 5.02, 0.44, "madder", 7, north="seam")
        q("baldric", 0.43, 18.8, -0.03, 1.55, 11.02, 5.99, "bark", -38, north="seam")
        q("toggle", 0.44, 18.85, -3.11, 1.94, 0.96, 0.4, "brass", -38)
        q("neckerchief", 0, 22.69, 0, 8.73, 1.43, 6.49, "madder", -4)
        if key == "barge":
            q("oilskin", -2.11, 19.08, 0.01, 4.92, 7.78, 6.25, "ochre", around="seam")
        belt(f, "hide", "pewter", 9.54)
        for t, s in PAIR:
            a = f.node("breeches_" + s, "thigh_" + s)
            a("trousers", t * 2.36, 10.11, 0, 4.56, 6.37, 4.78, "marine")
            a("turnup", t * 2.36, 7.39, 0, 4.64, 1.11, 4.99, "lake", t * 3)
    elif key in ("garden", "guest", "stitch"):
        c, trim, hem = {
            "garden": ("leaf", "spruce", "petal"),
            "guest": ("coral", "blood", "damask"),
            "stitch": ("grape", "teal", "crossing"),
        }[key]
        q = tunic(f, trim, "cream", c, trim, width=7.91, cut="puff")
        q("bodice", 0, 18.18, -0.03, 5.37, 7.64, 5.84, c, north="lace", south=hem)
        lapels(q, trim, 1.16)
        q("ruff", 0, 22.56, 0, 7.92, 1.14, 6.42, "linen", 2, around="seam")
        belt(f, "hide", width=8.67)
        skirts(f, c, 8.86 if key != "stitch" else 7.54, hem, full=True)
        for t, s in PAIR:
            a = f.at("skirt_" + s)
            a("overskirt", t * 2.88, 10.77 - t * 0.43, -0.02, 3.47, 5.58 + t * 0.86, 5.72, trim, t * 9, around=hem)
        if key == "stitch":
            for t, length in ((-1, 5.95), (1, 9.54)):
                q("tape", t * 2.41, 22.89 - length / 2, -3.49, 1.11, length, 0.29, "gold", t * 4, north="ruler")
                q("end", t * (2.41 + 0.033 * length), 23.07 - length, -3.51, 1.19, 0.58, 0.38, "brass")
            q("tape_loop", 0, 21.76, 3.15, 5.91, 1.02, 0.38, "gold", south="ruler")
    elif key == "joiner":
        q = tunic(f, "bark", "sage", "linen", "hide", width=9.37, cut="rolled")
        q("shirt", 0, 18.7, -2.94, 4.34, 8.14, 0.52, "sage", north="lace")
        lapels(q, "russet", 1.54, -3.32)
        q("collar", 0, 22.67, 0.02, 9.41, 1.24, 6.14, "oak", around="seam")
        for t, side in PAIR:
            a = f.at("sleeve_" + side)
            a("shoulder", t * 6.37, 20.82, 0, 4.47, 3.67, 5.08, "hide", t * 5, around="seam")
            for j, (dx, dy) in enumerate(((-1.3, 0.46), (-0.27, 0.08), (0.96, 0.88), (0.52, -0.53))):
                a(
                    "shaving",
                    t * (6.37 + dx),
                    20.82 + dy,
                    -2.57,
                    0.81 - j * 0.1,
                    0.23,
                    0.21,
                    "cord",
                    t * (j * 27 - 20),
                )
            q("dart", t * 2.88, 18.52, 2.97, 0.68, 7.51, 0.42, "oak", -t * 11, south="seam")
        belt(f, "sable", width=9.79)
        skirts(f, "hide", 3.64, "seam")
    elif key == "song":
        q = tunic(f, "plum", "grape", "mulberry", "cord", width=7.85, cut="plain")
        q("jerkin", 0, 18.32, -2.91, 4.24, 7.62, 0.41, "fig", north="music")
        q("cloak", 0, 15.55, 3.61, 9.78, 14.43, 1.06, "herb", rx=-5, south="petal")
        q("cowl", 0, 22.63, 0.18, 9.09, 1.71, 7.18, "sage", -6)
        for t, side in PAIR:
            q(
                "fold",
                t * 3.21,
                20.63 - t * 0.43,
                -3.07,
                3.46,
                4.71 + t * 0.85,
                1.09,
                "herb",
                -t * 28,
                north="petal",
            )
            a = f.at("sleeve_" + side)
            a("mantle", t * 6.1, 21.05, 0, 4.33, 3.15, 5.78, "herb", -t * 9, around="petal")
        q("clasp", 1.43, 21.55, -3.77, 1.91, 1.91, 0.61, "copper", 45)
        q("heart", 1.43, 21.55, -4.18, 1.02, 1.02, 0.38, "patina", 45)
        belt(f)
        skirts(f, "plum", 4.71, "damask", split=True)
    elif key == "crier":
        a, b = "garnet", "lapis"
        q = tunic(f, "ink", a, b, "sun", cut="puff")
        for t, s in PAIR:
            q("livery", t * 2.18, 18.74, 0, 4.35, 8.54, 6.03, a if t < 0 else b, south="tabard")
            q("braid", t * 3.86, 18.72, -0.05, 0.41, 8.52, 6.17, "sun")
            f.at("sleeve_" + s)("epaulette", t * 6.14, 22, 0.02, 4.74, 0.91, 5.59, "brass", -t * 9)
        q("arms", 0, 18.85, -0.01, 4.97, 6.99, 6.43, "blood", north="tower", south="tower")
        q("collar", 0, 22.71, 0, 8.54, 1.24, 6.88, "linen", around="thread")
        belt(f, "sable")
        skirts(f, (b, a), 4.94, "damask", split=True)
    elif key == "canvas":
        q = tunic(f, "linen", "flax", "cord", "hide", width=9.36, cut="rolled")
        q("v", 0, 20.48, -2.94, 3.53, 5.29, 0.42, "oak", north="lace")
        q("sash", 0, 15.55, 0.02, 9.57, 2.14, 5.81, "madder", 2, around="seam")
        straps(q, "bark")
        belt(f, "sable", width=9.77)
        for t, side in PAIR:
            a = f.at("sleeve_" + side)
            a("reinforcement", t * 6.37, 21.29, 0, 4.65, 2.33, 5.32, "bark", -t * 9, around="seam")
            a = f.at("cuff_" + side)
            a("glove", t * 6.18, 11.84, -0.32, 3.36, 2.98, 3.71, "hide", north="seam")
            a("thumb", t * 4.74, 12.17, -1.16, 1.21, 1.66, 1.92, "russet", t * 9)
            a("welt", t * 6.18, 13.11, -0.22, 3.86, 0.68, 4.46, "russet")
        skirts(f, "smoke", 3.62, "seam")
    elif key == "tarcoat":
        q = tunic(f, "marine", "ink", "oil", "ochre", width=9.22, cut="mantle")
        q("coat", 0, 18.59, -0.09, 8.86, 8.84, 5.89, "oil")
        q("collar", 0, 22.88, 0, 10.08, 1.73, 7.22, "ochre", -2)
        lapels(q, "blue", 1.72, -3.14)
        q("storm_flap", 0, 19.34, 3.23, 9.58, 5.89, 0.91, "iron", south="seam")
        for t, _ in PAIR:
            for j in range(3):
                q("button", t * 2.77, 19.62 - j * 1.83, -3.29, 0.63, 0.63, 0.51, "brass")
        belt(f, "bark", width=9.68)
        skirts(f, "oil", 7.31, "seam", full=True, split=True)
    elif key in ("oilcloth", "tea"):
        tea = key == "tea"
        c, trim = ("fig", "lilac") if tea else ("lake", "ochre")
        q = tunic(
            f,
            "plum" if tea else "pine",
            "sage" if tea else "linen",
            "mulberry" if tea else "lagoon",
            c,
            width=9.2 if tea else 8.52,
            cut="rolled",
        )
        q("shawl", 0, 22.49, 0.08, 8.73, 1.63, 6.46, trim, -4, around="seam")
        straps(q, trim)
        q("bib", 0, 17.96, -3.09, 6.69, 6.66, 0.64, c, north="berry" if tea else "crossing")
        for t, _ in PAIR:
            q("fastening", t * 2.86, 20.71, -3.51, 0.6, 0.6, 0.38, "brass")
            q("tie", t * 1.34, 12.32, 3.47, 1.09, 3.96, 0.54, trim, t * 37)
        belt(f, trim, width=9.52)
        skirts(f, "plum" if tea else "pine", 7.54, "seam")
        a = f.node("apron", "belt")
        a("lap", 0, 9.87, -3.03, 8.58, 7.43, 0.64, c, north="petal" if tea else "weft")
        a("pocket", -1.77, 10.96, -3.57, 3.33, 2.91, 0.51, "mulberry" if tea else "marine", north="seam")
        if not tea:
            a("rag", 3.36, 10.92, -3.51, 2.02, 5.46, 0.71, "flax", 7, north="stripe")
        else:
            for j in range(2):
                a("tea_tin", 1.71 + j * 1.52, 12.17, -3.98, 1.39, 2.19, 1.43, "bronze" if j else "teal")
                a("lid", 1.71 + j * 1.52, 13.17, -3.98, 1.47, 0.51, 1.51, "brass")
    elif key == "clerk":
        q = tunic(f, "lake", "marine", "teal", "brass", width=7.97)
        q("front", 0.4, 18.47, -2.93, 5.22, 8.22, 0.45, "lake", north="damask")
        q("collar", 0, 22.62, 0, 7.04, 1.51, 6.44, "cream", around="thread")
        for j in range(4):
            q("frog", 0.44, 21.48 - j * 1.78, -3.33, 2.66, 0.35, 0.39, "cord")
            q("button", 1.46, 21.48 - j * 1.78, -3.64, 0.62, 0.62, 0.25, "brass")
        belt(f, "sable")
        skirts(f, "lake", 6.26, "damask", split=True)
    elif key == "kitchen":
        q = tunic(f, "linen", "cream", "flax", "lagoon", width=9.18, cut="rolled")
        q("jacket", 0.64, 18.51, -2.91, 6.68, 8.29, 0.41, "cream", 3, north="seam")
        for t, _ in PAIR:
            for j in range(3):
                q("button", t * 2.16 + 0.61, 20.86 - j * 2.2, -3.26, 0.59, 0.58, 0.31, "bark")
            q("ties", t * 1.6, 12.06, 3.18, 1.25, 4.13, 0.57, "flax", t * 31)
        q("scarf", 0, 22.61, 0, 8.32, 1.53, 6.45, "red", -4)
        q("knot", 1.27, 21.79, -3.3, 1.84, 1.64, 1.34, "madder", 34)
        q("tail", 1.87, 20.17, -3.44, 1.35, 2.64, 0.69, "red", 20)
        belt(f, "lagoon", width=9.56)
        q = f.node("apron", "belt")
        q("apron", 0, 9.95, -2.91, 9.07, 6.84, 0.71, "cream", north="apron")
        q("pocket", -1.32, 10.53, -3.44, 4.53, 2.59, 0.36, "flax", north="seam")
        q("checked_cloth", 3.39, 11.55, -3.37, 2.08, 5.74, 0.51, "lagoon", -4, north="hem")
    else:
        raise ValueError(key)


def ring(q, name, x, y, z, radius, thickness, depth, color, sides=8):
    for j in range(sides):
        angle = j * 360 / sides
        q(
            name,
            x + radius * sin(radians(angle)),
            y + radius * cos(radians(angle)),
            z,
            2 * (radius + thickness / 2) * sin(radians(180 / sides)) / cos(radians(180 / sides)) + 0.02,
            thickness,
            depth,
            color,
            -angle,
        )


def cargo(f, key):
    q = f.node(key, "back")
    if key in ("pack", "postbag"):
        q("flap", 0, 18.31, 5.77, 8.87, 8.08, 4.49, "hide", south="seam")
        q("satchel", 0, 19.99, 7.62, 9.1, 4.04, 1.39, "russet", south="seam")
        for t, _ in PAIR:
            q("strap", t * 2.87, 18.37, 8.39, 0.87, 7.29, 0.47, "bark")
            q("buckle", t * 2.87, 18.48, 8.71, 1.39, 1.15, 0.29, "brass")
            q("tongue", t * 2.87, 18.49, 8.96, 0.64, 0.68, 0.25, "hide")
            q("sidebag", t * 4.77, 16.61, 5.21, 1.65, 4.23, 3.27, "bark")
        if key == "pack":
            q("blanket", 0, 22.43, 6.49, 11.77, 3.51, 3.62, "ochre", south="weft")
            for t, _ in PAIR:
                q("roll", t * 5.96, 22.43, 6.49, 0.43, 2.56, 2.64, "sun")
                q("loop", t * 3.46, 22.43, 6.49, 1.14, 3.86, 3.92, "bark")
        else:
            q("seal", 0, 20.11, 8.64, 2.67, 2.67, 0.69, "garnet", 45, south="seal")
    elif key == "hawser":
        for j in range(3):
            ring(
                q,
                "rope",
                -0.21,
                17.68,
                4.62 + 0.18 * j,
                4.79 - j * 1.04,
                1.05,
                1.36,
                ("cord", "linen", "cord")[j],
                10,
            )
        q("lashing", -0.29, 21.52, 4.39, 2.14, 3.37, 2.53, "hide", south="thread")
        q("end", 2.62, 14.21, 5.37, 0.98, 6.05, 0.95, "cord", -18)
        q("whip", 1.84, 11.81, 5.37, 1.16, 1.54, 1.12, "blood", -18)
    elif key == "ledger":
        q("binding", 0.19, 17.19, 3.98, 6.54, 7.45, 1.83, "bark", south="scales")
        q("pages", 0.21, 17.19, 4, 6.58, 7.01, 1.08, "parchment", around="thread")
        q("spine", -2.87, 17.19, 4.04, 1.16, 7.63, 2.18, "russet")
        for t, _ in PAIR:
            q("corner", 2.69, 17.19 + t * 3.06, 4.92, 1.47, 1.33, 0.38, "brass")
        q("belt", 0, 15.18, 4.93, 7.12, 1.04, 0.45, "hide")
    elif key == "shears_case":
        q("case", 0, 17.84, 4.59, 7.62, 5.66, 2.77, "teal", south="crossing")
        for j, c in enumerate(("lilac", "sun", "grape")):
            x = -2.58 + j * 2.56
            q("spool", x, 20.85, 4.83, 2.02, 2.7 + j * 0.59, 2.17, c, around="thread")
            q("spool_end", x, 22.24 + j * 0.295, 4.83, 2.28, 0.51, 2.4, "oak")
        q("tab", 0, 18.91, 6.19, 1.43, 3.08, 0.51, "hide")
        q("stud", 0, 17.93, 6.52, 0.66, 0.66, 0.24, "brass")
    elif key == "lute":
        q("soundbox", -0.9, 15.83, 5.09, 6.68, 6.71, 3.37, "oak")
        q("belly", -0.9, 15.83, 6.79, 6.17, 6.08, 0.46, "cord")
        q("shoulder", -0.9, 19.28, 5.09, 4.96, 1.63, 2.83, "oak")
        q("foot", -0.9, 12.41, 5.09, 4.96, 1.31, 2.88, "oak")
        q("hole", -0.9, 16.65, 7.12, 2.61, 2.46, 0.33, "tar", 45)
        q("neck", -0.9, 23.19, 6.24, 1.73, 10.76, 1.42, "bark")
        q("bridge", -0.9, 14.05, 7.08, 3.69, 0.74, 0.48, "bark")
        for t, _ in PAIR:
            q("string", -0.9 + t * 0.39, 20.83, 7.41, 0.15, 13.42, 0.16, "cream")
            for j in range(3):
                q("peg", -0.9 + t * 1.11, 28.27 - j * 0.88, 6.3, 0.81, 0.52, 0.59, "brass")
    else:
        raise ValueError(key)


def waist_item(f, key):
    q = f.node(key, "belt")
    if key == "purse":
        satchel(q, 3.09, 12.21, -3.84, 2.71, 3.41, "hide")
        for j in range(3):
            q("coin", -2.29 - j * 0.77, 13.28 - (j % 2) * 0.74, -3.62, 0.89, 0.91, 0.35, "brass", 45)
    elif key == "tongs":
        for t, _ in PAIR:
            q("handle", 3.22 + t * 0.58, 12.19, -4.17 + t * 0.17, 0.51, 5.35, 0.43, "iron", -t * 14)
            q("jaw", 3.16 + t * 0.42, 8.86, -4.21 + t * 0.17, 0.55, 1.83, 0.51, "steel", t * 24)
            q("tooth", 3.16 + t * 0.6, 8.06, -4.21 + t * 0.17, 0.65, 0.71, 0.54, "blue", -t * 24)
        q("rivet", 3.18, 9.91, -4.52, 0.87, 0.87, 0.38, "brass")
        q("loop", 3.23, 13.52, -4.44, 3.11, 1.26, 0.64, "russet", north="seam")
    elif key == "cushion":
        q("pad", 3.2, 12.73, -3.92, 3.18, 1.98, 1.94, "garnet", north="seam")
        for j, c in enumerate(("gold", "cream", "teal")):
            x = 2.19 + j * 0.91
            q("pin", x, 14.19, -4.35, 0.17, 1.62, 0.22, "pewter", 21 - j * 21)
            q("pinhead", x + (j - 1) * 0.25, 14.89, -4.35, 0.51, 0.51, 0.5, c, 45)
        satchel(q, -2.82, 12.19, -3.64, 3.08, 3.52, "hide")
    elif key == "wedges":
        satchel(q, -2.92, 12.22, -3.77, 3.12, 3.61, "bark")
        for j in range(3):
            x = 1.74 + j * 1.19
            q("wedge", x, 13.42 + j * 0.32, -3.92, 0.99, 4.32, 0.86, "cord" if j != 1 else "oak", 8 - j * 9, rx=6)
            q("cut", x, 11.14 + j * 0.32, -4.16, 0.64, 0.79, 0.58, "linen", 8 - j * 9)
        q("loop", 2.89, 13.08, -4.47, 4.19, 1.51, 0.53, "hide", north="seam")
        for t, _ in PAIR:
            q("stud", 2.89 + t * 1.71, 13.21, -4.85, 0.44, 0.44, 0.26, "brass")
    elif key == "keys":
        ring(q, "loop", 2.87, 12.91, -3.96, 1.16, 0.42, 0.53, "brass")
        for j in range(2):
            x = 2.46 + j * 1.05
            q("key", x, 10.74, -3.96, 0.37, 3.11 + j, 0.37, "pewter", 6 - j * 12)
            q("bit", x + 0.21, 9.54 - j * 0.5, -3.96, 0.94, 0.72, 0.44, "steel")
    elif key == "bottle":
        q("flask", 3.03, 11.83, -3.81, 2.84, 3.26, 1.98, "patina", 9)
        q("cork", 2.74, 13.74, -3.81, 1.23, 0.95, 1.23, "cord", 9)
        q("loop", 3.1, 11.55, -3.81, 3.06, 0.82, 2.13, "hide", 9)
    else:
        raise ValueError(key)


def held(f, key, side):
    # Work in the grip's own axes. Presentation cancels the elbow's pitch.
    hand = "grip_" + side
    ox, oy, oz = f.origins[hand]
    add = f.node(key, hand)

    def q(label, x, y, z, *args, **kwargs):
        add(label, ox + x, oy + y, oz + z, *args, **kwargs)

    if key == "scales":
        q("upright", 0, -0.77, -0.61, 0.47, 5.1, 0.49, "brass")
        q("balance", 0, -3.02, -0.64, 7.72, 0.43, 0.46, "brass")
        q("pivot", 0, -3.04, -0.91, 1.1, 1.1, 0.56, "sun", 45)
        for t, _ in PAIR:
            x = t * 3.4
            for sign in (-1, 1):
                q("chain", x + sign * 0.65, -4.55, -0.64, 0.18, 3.46, 0.22, "gold", sign * 23)
            q("pan", x, -6.21, -0.64, 3.35, 0.47, 2.95, "brass")
            q("base", x, -6.59, -0.64, 2.45, 0.41, 2.14, "sun")
            q("coin", x + 0.18, -5.76, -0.64, 1.32, 0.41, 1.33, "gold", ry=25)
    elif key in ("hammer", "mallet"):
        q("haft", 0, 1, -0.37, 1.06, 9.48, 1.11, "oak")
        q("pommel", 0, -3.32, -0.37, 1.32, 0.78, 1.42, "iron")
        q("collar", 0, 3.48, -0.37, 1.47, 1.06, 1.48, "brass")
        iron = key == "hammer"
        q("head", 0, 5.24, -0.37, 5.37, 2.93, 3.31, "iron" if iron else "oak", around="plate" if iron else "seam")
        for t, _ in PAIR:
            q("cheek", t * 2.35, 5.24, -0.37, 0.88, 3.36, 3.65, "steel" if iron else "bark")
            q("face", t * 2.95, 5.24, -0.37, 0.54, 2.72, 3.08, "edge" if iron else "cord")
        q("wedge", 0, 6.78, -0.37, 1.19, 0.45, 1.26, "bark")
    elif key == "staff":
        q("staff", 0, -1.87, -0.57, 0.88, 21.68, 0.95, "oak")
        q("shoe", 0, -12.56, -0.57, 1.06, 1.04, 1.09, "iron")
        q("leather", 0, 0.49, -0.57, 1.06, 4.77, 1.12, "hide", around="thread")
        q("crook", -0.74, 9.34, -0.57, 2.59, 1.23, 1.14, "oak", -25)
        q("fork", -1.96, 9.83, -0.57, 1.32, 1.14, 1.23, "cord")
        q("band", 0, 7.73, -0.57, 1.21, 1.27, 1.29, "brass")
        q("ribbon", -1.54, 7.39, -0.54, 1.34, 3.82, 0.5, "red", -12, north="seam")
    elif key == "volume":
        q("pages", 0.1, 0.82, -2.31, 5.11, 6.15, 1.56, "parchment", around="thread")
        for t, _ in PAIR:
            q("cover", 0.1, 0.82, -2.31 + t * 0.91, 5.48, 6.49, 0.37, "blood", north="rune")
            for j in (-1, 1):
                q("corner", 0.1 + t * 2.27, 0.82 + j * 2.83, -3.47, 1, 0.91, 0.27, "brass")
        q("spine", -2.61, 0.82, -2.31, 0.75, 6.62, 2.33, "hide")
        q("bookmark", 1.06, -2.87, -2.49, 0.76, 1.99, 0.33, "red")
    elif key == "lantern":
        q("handle", 0, -1.33, 0, 0.52, 3.77, 0.59, "brass")
        q("cap", 0, -3.09, 0, 3.71, 0.68, 3.56, "iron")
        q("glass", 0, -5.25, 0, 3.03, 3.77, 2.97, "gold")
        q("foot", 0, -7.33, 0, 3.71, 0.69, 3.56, "iron")
        for t, _ in PAIR:
            for j in (-1, 1):
                q("bar", t * 1.44, -5.25, j * 1.42, 0.46, 3.97, 0.44, "oil")
        q("flame", 0, -5.34, -1.58, 1.23, 2.04, 0.26, "cloud", 13)
    elif key == "hook":
        q("crossbar", 0, -0.03, 0, 4.78, 0.92, 0.99, "oak")
        q("shank", 0, -3.16, 0.16, 0.76, 5.57, 0.89, "iron")
        q("bend", -0.78, -5.97, 0.16, 2.14, 0.87, 0.92, "steel", 26)
        q("crook", -2.31, -5.91, 0.16, 1.95, 0.76, 0.86, "steel", -32)
        q("tip", -2.99, -4.83, 0.16, 0.54, 1.67, 0.74, "edge", -5)
    elif key == "basket":
        q("grip", 0, 0.05, -0.13, 4.96, 0.68, 0.74, "cord")
        for t, _ in PAIR:
            q("handle", t * 2.59, -1.85, -0.13, 0.57, 4.13, 0.64, "cord", t * 13)
        q("willow", 0, -5.23, -0.13, 6.74, 3.75, 4.86, "cord", around="grain")
        q("rim", 0, -3.56, -0.13, 7.08, 0.68, 5.11, "oak", around="thread")
        q("base", 0, -7.21, -0.13, 6.06, 0.58, 4.42, "oak")
        for j, c in enumerate(("apple", "fresh", "apple", "sun", "coral")):
            x, z = (j % 3 - 1) * 1.92 + (j // 3) * 0.95, -1.19 + (j // 3) * 2.22
            y = -2.99 + 0.34 * (j % 2)
            q("apple", x, y, z, 1.84, 1.64, 1.91, c, j * 14 - 22)
            q("leaf", x + 0.26, y + 0.93, z, 0.98, 0.41, 0.47, "leaf", 21)
    elif key == "decree":
        q("parchment", 0, -0.37, -2.12, 5.33, 6.79, 0.37, "parchment", north="letter")
        for t, _ in PAIR:
            q("roller", 0, -0.37 + t * 3.44, -2.1, 5.97, 1.04, 1.03, "linen", around="thread")
        q("ribbon", 1.14, -3.76, -2.82, 1.08, 2.62, 0.29, "red", 5)
        q("wax", 1.04, -2.47, -3.09, 1.56, 1.56, 0.28, "garnet", 45)
    elif key == "horn":
        q("mouth", 0, 2.33, 0, 1.12, 0.57, 1.15, "sun")
        q("pipe", 0, -0.93, 0, 0.81, 6.16, 0.86, "brass")
        q("bend", 0.88, -4, 0, 2.74, 1.07, 1.09, "brass", -19)
        q("bell", 2.24, -4.71, 0, 2.01, 2.93, 2.02, "brass", 39)
        q("flare", 3.32, -6.01, 0, 3.16, 1.52, 3.16, "sun", 39)
        q("rim", 3.89, -6.69, 0, 4.26, 0.62, 4.31, "brass", 39)
    elif key == "shears":
        for t, _ in PAIR:
            ring(q, "handle", t * 1.09, -1.11, -1.92, 0.87, 0.42, 0.57, "brass")
            q("blade", t * 0.97, 2.66, -1.92 + t * 0.18, 0.64, 6.12, 0.34, "pewter", -t * 18)
            q("tip", t * 1.99, 5.82, -1.92 + t * 0.18, 0.32, 1.18, 0.33, "edge", -t * 18)
        q("screw", 0, 0.36, -2.27, 0.83, 0.81, 0.47, "brass", 45)
    elif key == "stein":
        q("grip", 0, 0, -0.45, 0.74, 3.99, 0.87, "oak")
        for t, _ in PAIR:
            q("mount", 0.93, t * 1.78, -0.45, 2.58, 0.62, 0.72, "iron")
            q("hoop", 3.89, t * 1.66, -0.45, 4.56, 0.68, 4.51, "steel")
        q("staves", 3.89, 0, -0.45, 4.31, 5.18, 4.25, "oak", around="staves")
        q("foam", 3.89, 2.61, -0.45, 4.12, 0.54, 4.11, "foam")
        q("drip", 4.69, 2.19, -2.63, 0.97, 1.33, 0.47, "cream")
    elif key == "ladle":
        q("handle", 0, 1.09, -0.61, 0.7, 9.05, 0.72, "oak")
        q("neck", 0, 5.78, -0.64, 0.61, 2.26, 0.64, "iron")
        q("bowl", 0, 7.87, -0.57, 3.13, 3.03, 1.47, "bronze")
        q("basin", 0, 7.87, -1.34, 3.06, 3.02, 0.38, "hide")
        ring(q, "lip", 0, 7.87, -1.52, 1.67, 0.54, 0.74, "copper")
        q("glint", -0.41, 6.95, -1.59, 1.19, 0.31, 0.22, "bronze", -12)
    elif key == "slate":
        q("frame", 0, 0.66, -2.03, 5.18, 6.61, 0.91, "oak", north="seam")
        q("wax", 0, 0.66, -2.54, 4.4, 5.79, 0.29, "charcoal")
        for j in range(4):
            q("tally", -1.57 + j * 0.65, 1.99, -2.75, 0.21, 1.72, 0.19, "linen", -6)
        q("cross", -0.57, 1.92, -2.87, 2.99, 0.24, 0.19, "chalk", 22)
        q("stylus", 1.68, -0.06, -2.82, 0.47, 5.01, 0.31, "cord", -9)
    elif key == "teapot":
        q("handle", 0, -0.62, 0, 4.81, 0.59, 0.66, "bark")
        for t, _ in PAIR:
            q("arch", t * 2.26, -2.13, 0, 0.46, 3.52, 0.55, "brass", 8 * t)
        q("pot", 0, -5.34, 0, 5.63, 3.62, 5.44, "bronze", around="damask")
        q("foot", 0, -7.19, 0, 4.52, 0.57, 4.57, "brass")
        q("lid", 0, -3.48, 0, 4.83, 0.67, 4.71, "copper")
        q("knob", 0, -2.94, 0, 1.09, 0.69, 1.11, "patina")
        q("spout", -3.51, -4.78, 0, 1.41, 3.27, 1.53, "copper", 43)
        q("tip", -4.64, -3.51, 0, 1.12, 1.88, 1.15, "brass", 23)
        q("rim", -4.99, -2.74, 0, 1.52, 0.51, 1.41, "bronze", 23)
    elif key == "pan":
        q("handle", 0.61, -0.1, -0.12, 6.78, 0.86, 0.86, "bark")
        q("base", 4.63, -0.89, -0.04, 5.19, 0.91, 5.36, "bronze")
        q("rim", 4.63, -0.16, -0.04, 5.98, 1.17, 5.96, "copper")
        q("inside", 4.63, 0.45, -0.04, 5.29, 0.16, 5.41, "iron")
    else:
        raise ValueError(key)
