"""The watch, the Copper Star and the weavers' quarter. D-R01 only."""

from math import cos, radians, sin

from workshop import ATLAS, GEO, PAIR, Figure, paint, write


def portrait(f, who, y, w, h, depth, nose):
    q = f.node("face", "head")
    skin = "skin_" + who
    q("portrait", 0, y, 0, w, h, depth, skin, north="face_" + who)
    q("nose", 0, y - h * 0.115, -depth / 2 - 0.23, *nose, skin, rx=-9)
    for t, s in PAIR:
        q("ear_" + s, t * w * 0.51, y - 0.5, 0.15, 0.84, 1.65, 1.25, skin)


def boot(f, t, s, w, high, color, trim):
    x = f.origins["shin_" + s][0]
    q = f.node("shoe_" + s, "shin_" + s, (x, 1.65, 0))
    q("sole", x, 0.31, -0.65, w, 0.62, 5.85, "tar")
    q("welt", x, 0.7, -0.65, w - 0.04, 0.27, 5.76, trim, around="seam")
    q("vamp", x, 1.26, -0.75, w - 0.18, 1.1, 5.45, color)
    q("instep", x, 1.93, -0.95, w - 0.35, 0.9, 3.78, color, rx=14)
    # Same bind origin, but the cuff and buckle follow the shin, not ankle counter-rotation.
    q = f.node("shaft_" + s, "shin_" + s, f.origins["shoe_" + s])
    q("quarters", x, (high + 1) / 2, 0.06, w - 0.55, high - 1, 4.12, color)
    q("turnover", x, high - 0.32, 0.04, w - 0.06, 1.06, 4.57, color, t * 3)
    q("strap", x, high - 1.08, 0.02, w - 0.27, 0.61, 4.38, trim, -t * 4)
    q("clasp", x + t * (w * 0.5 - 0.69), high - 1.12, -2.22, 0.89, 0.89, 0.37, "brass")
    q("clasp_pin", x + t * (w * 0.5 - 0.64), high - 1.12, -2.44, 0.45, 0.34, 0.18, "bark")


def fist(f, t, s, size, material):
    x, y, z = f.origins["grip_" + s]
    q = f.node("hand_" + s, "lower_" + s, (x, y + 1.3, 0))
    q("knuckles", x, y, z + 0.12, size, 2.65, 3.09, material)
    q("thumb", x - t * (size * 0.5 - 0.08), y + 0.35, z - 0.78, 0.9, 1.37, 1.61, material, t * 9)
    for j in range(2):
        q("fingers", x, y + 0.21 - j * 0.9, z - 1.37, size - 0.21, 0.78, 0.47, material)


def satchel(q, x, y, z, w, h, color):
    q("case", x, y, z, w, h, 1.65, color)
    q("flap", x, y + h * 0.25, z - 0.86, w + 0.12, h * 0.58, 0.34, "russet", north="seam")
    q("loop", x, y - 0.3, z - 1.07, 0.7, h * 0.59, 0.25, "bark")
    q("stud", x, y - 0.24, z - 1.24, 0.45, 0.44, 0.21, "brass")


def guard():
    f = Figure("guard", 6.46, 2.26, 23.4, 12.5, 16.27, 11.75)
    portrait(f, "g", 27.1, 7.5, 7.45, 7.05, (1.32, 1.64, 0.98))
    q = f.node("hair", "head")
    q("crop", 0, 27.86, 2.95, 7.7, 6.3, 1.81, "beard")
    q("chin", 0, 23.62, -2.54, 5.87, 1.49, 2.61, "beard")
    for t, _ in PAIR:
        q("jaw", t * 3.35, 24.7, -1.32, 1.16, 2.33, 4.62, "beard", -t * 6)
    q = f.node("headwear", "head")
    # Open kettle helm, raised comb, angled four-piece brim and a repaired cheek guard.
    q("skull", 0, 30.25, 0, 8.67, 3.53, 8.13, "iron", north="plate")
    q("crown", 0, 32.04, 0, 6.65, 0.97, 6.63, "steel")
    q("comb", 0, 32.54, 0, 0.87, 0.46, 6.86, "blue")
    q("strap", 0, 30.68, -0.02, 0.89, 3.1, 8.32, "steel")
    q("rim", 0, 29.35, 0, 9.18, 1.03, 8.62, "oil")
    for t, _ in PAIR:
        q("eave", t * 4.85, 28.5, 0, 2.1, 0.68, 9.23, "blue", -t * 20)
        q("eave", 0, 28.5, t * 4.53, 10.96, 0.7, 2.06, "steel", rx=t * 20)
        q("ventail", t * 4.02, 26.21, 0.65, 0.91, 4.75, 5.78, "mail")
        q("cheek", t * 3.76, 26.58, -2.62, 1.04, 4.28, 1.39, "blue", -t * 6)
        q("hinge", t * 3.67, 25.07, -3.4, 0.45, 0.45, 0.28, "pewter")
        q("pin", t * 2.35, 29.31, -4.35, 0.46, 0.42, 0.25, "pewter")
    q("brow_pin", 0, 29.37, -4.35, 0.65, 0.65, 0.24, "brass", 45)
    q("nape", 0, 26, 3.77, 8.21, 4.89, 0.83, "mail")
    q("neck_lame", 0, 24.96, 4.21, 8.75, 1.56, 0.64, "iron", rx=12, south="plate")
    q = f.at("torso")
    q("hauberk", 0, 17.68, 0, 9.03, 10.48, 5.52, "mail")
    q = f.node("coat", "torso")
    q("cuirass", 0, 19.08, 0, 9.49, 7.55, 6.01, "iron", around="plate")
    q("plackart", 0, 16.16, 0, 9.6, 2.09, 6.28, "blue", around="plate")
    q("tabard", 0, 18.83, -0.01, 6.8, 8.52, 6.71, "garnet", north="tower", south="tabard")
    q("collar", 0, 22.87, 0.12, 9.29, 1.61, 7.33, "blood")
    q("scarf", 0, 23.37, 0.1, 8.45, 1.21, 7.83, "garnet", -4)
    q("gorget", 0, 21.97, -0.06, 7.84, 0.85, 7.19, "steel")
    q = f.node("waist", "belt")
    q("girdle", 0, 14.06, 0, 9.63, 1.65, 7.14, "bark", around="seam")
    q("buckle", 0.07, 14.06, -3.7, 2.51, 1.8, 0.45, "pewter")
    q("buckle_inset", 0.07, 14.06, -3.96, 1.72, 0.87, 0.15, "sable")
    q("tongue", 0.58, 14.06, -4.08, 1.45, 0.24, 0.19, "edge")
    satchel(q, 3.61, 13.13, -3.49, 2.58, 3.1, "hide")
    q("tag", -3.63, 13.42, -3.75, 0.82, 2.39, 0.53, "oak", 6)
    q("tag_rivet", -3.63, 13.8, -4.07, 0.46, 0.44, 0.16, "brass")
    for t, s in PAIR:
        x = f.origins["thigh_" + s][0]
        q = f.at("thigh_" + s)
        q("hose", x, 9.54, 0, 4.29, 6.6, 4.69, "ink")
        q = f.node("skirt_" + s, "thigh_" + s)
        q("chain", x, 11.38, 0, 4.44, 3.91, 5.83, "mail")
        for j in range(2):
            q(
                "tasset",
                t * (4.03 + 0.23 * j),
                12.1 - j * 1.35,
                0,
                2.02,
                1.57,
                6.21 + j * 0.2,
                "iron" if j else "blue",
                -t * 6,
                north="plate",
            )
        q("split_tabard", t * 1.68, 10.61, -0.11, 3.17, 5.94, 6.74, "garnet", t * 2, north="tails", south="tails")
        boot(f, t, s, 4.56, 5.87, "sable", "hide")
        q = f.at("shin_" + s)
        q("greave", x + t * 0.22, 4.14, -2.19, 3.76, 3.36, 0.86, "iron", north="plate")
        q("poleyn", x + t * 0.22, 6.21, -2.24, 4.25, 2.34, 1.4, "blue", north="plate")
        q("keel", x + t * 0.22, 5.91, -3, 0.46, 2.28, 0.36, "steel")
        x = t * 6.46
        q = f.node("sleeve_" + s, "upper_" + s)
        q("sleeve", x, 19.24, 0, 3.55, 6.21, 4.24, "mail")
        q("padded_roll", x, 20.89, 0, 4.1, 3.83, 5.05, "blood")
        for j in range(3):
            q(
                "lame",
                x + t * (0.49 - 0.15 * j),
                19.93 + j * 1.28,
                0,
                4.21 + 0.17 * j,
                1.51,
                5.55 + 0.33 * j,
                ("iron", "blue", "steel")[j],
                -t * (10 - j * 2),
                north="plate",
                south="plate",
            )
        q("rolled_edge", x + t * 0.14, 23.21, 0, 4.3, 0.46, 5.95, "edge", -t * 6)
        q = f.node("cuff_" + s, "lower_" + s)
        q("vambrace", x, 14.93, 0, 3.58, 4.01, 4.13, "iron", north="plate")
        q("couter", x, 16.32, 0.3, 3.94, 1.53, 4.76, "blue")
        q("strap", x, 13.71, 0, 3.79, 1, 4.36, "hide", -t * 4)
        q("stitch", x, 13.08, 0, 3.81, 0.39, 4.47, "edge")
        fist(f, t, s, 3.04, "sable")
    # Keep the ferrule on the ground with a bent elbow in the static display.
    ang = radians(41)
    hand_y = 21.8 + (16.27 - 21.8 - 4.52 * cos(ang) + 0.4 * sin(ang)) * cos(radians(13))
    q = f.node("watch_spear", "grip_r")

    def pole(label, y, w, h, d, mat, off=0, angle=0):
        q(label, -6.46 + off, y - hand_y + 11.75, -0.4, w, h, d, mat, angle)

    pole("ash_pole", 16, 0.79, 31.7, 0.79, "oak")
    pole("ferrule", 0.82, 1.04, 1.64, 1.04, "steel")
    pole("socket", 30.93, 1.19, 3.48, 1.2, "iron")
    pole("binding", 28.36, 1.06, 2.21, 1.08, "garnet", 0)
    pole("ring", 29.42, 1.4, 0.49, 1.32, "brass")
    pole("leaf", 34.21, 2.39, 4.12, 0.57, "steel")
    for t, _ in PAIR:
        pole("blade", 36.49, 0.88, 3.73, 0.45, "edge" if t < 0 else "blue", t * 0.46, t * 15)
    pole("spine", 34.85, 0.43, 6.13, 0.78, "pewter")
    f.show.update(
        upper_r=(0, 0, -13),
        lower_r=(41, 0, 0),
        grip_r=(-41, 0, 0),
        watch_spear=(0, 0, 13),
        upper_l=(-6, 0, 6),
        lower_l=(18, 0, -6),
        head=(1, -6, 0),
    )
    return f


def innkeeper():
    f = Figure("innkeeper", 7.12, 2.45, 22.14, 11.19, 15.32, 11.13)
    portrait(f, "i", 25.89, 8.53, 7.81, 7.44, (1.93, 1.49, 1.32))
    q = f.node("hair", "head")
    q("bald_pate", 0, 29.87, 0.12, 7.82, 0.52, 6.93, "skin_i")
    q("nape", 0, 26.77, 3.17, 8.9, 5.34, 2.56, "ginger")
    q("curls", 0, 28.83, 2.47, 8.48, 2.08, 3.53, "tawny")
    for t, _ in PAIR:
        q("side_hair", t * 4.12, 27.01, 1.15, 1.46, 4.77, 4.98, "ginger")
        q("temple", t * 4.17, 28.27, -0.82, 1.12, 1.78, 3.21, "tawny", -t * 5)
        q("whisker", t * 3.93, 25.98, -2.37, 1.01, 3.79, 2.22, "ginger", t * 5)
        q("grey", t * 4.39, 26.67, -2.47, 0.45, 2.71, 2.36, "grey", t * 6)
        q("moustache", t * 1.41, 24.21, -4.06 + t * 0.04, 3.03, 1.12, 1.36, "tawny", -t * 12)
        q("curl", t * 2.88, 23.88, -3.86, 1.36, 1.34, 1.53, "ginger", t * 26)
        q("tip", t * 3.53, 24.43, -3.82, 1.01, 0.73, 1.06, "blonde", t * 24)
        q("side_curl", t * 3.21, 24.65, 3.44, 2.76, 1.46, 2.4, "ginger", -t * 11)
    q("tie", 0, 25.11, 4.41, 2.39, 1.48, 1.45, "pine")
    q("tail", 0.16, 23.58, 4.65, 2.91, 2.07, 1.82, "tawny", 8)
    q = f.at("torso")
    q("shirt", 0, 16.65, 0, 10.02, 10.97, 6.62, "flax")
    q = f.node("coat", "torso")
    q("waistcoat", 0, 16.56, 0.01, 10.71, 10.12, 7.22, "pine", south="seam")
    q("belly", 0, 14.28, -0.53, 11.16, 5.46, 7.32, "teal")
    q("shirtfront", 0, 20.25, -3.57, 4.93, 3.1, 0.61, "flax", north="lace")
    q("neck", 0, 22.19, -0.22, 6.15, 1.57, 5.7, "skin_i")
    for t, _ in PAIR:
        q("lapel", t * 2.03, 20.11, -3.93, 2.24, 4.54, 0.58, "teal", -t * 31)
        q("collar", t * 2.76, 21.64, -3.07, 2.87, 1.81, 2.57, "cream", -t * 23)
        q("piping", t * 4.97, 19.33, 0.02, 0.46, 4.99, 7.61, "lagoon")
    q = f.node("bib", "torso")
    q("linen", 0, 16.44, -4.34, 7.83, 5.04, 0.63, "flax", north="bib")
    q("turned_hem", 0, 18.91, -4.44, 8.03, 0.48, 0.72, "cream")
    for t, _ in PAIR:
        q("neckband", t * 3.37, 20.34, -4.2, 1.02, 3.82, 0.63, "hide", -t * 9)
        q("tack", t * 3.17, 18.83, -4.93, 0.69, 0.69, 0.24, "brass", 45)
        q("shoulder", t * 3.62, 21.87, -0.01, 1.07, 0.59, 8.41, "hide")
        q("crossback", 0, 18.04, 3.84 + t * 0.17, 1.13, 10.62, 0.32, "hide", -t * 42)
    q("strap_join", 0, 18.04, 4.27, 1.66, 1.66, 0.32, "oak", 45)
    q("rivet", 0, 18.04, 4.53, 0.58, 0.58, 0.28, "brass")
    q = f.node("waist", "belt")
    q("apron_ties", 0, 13.42, -0.5, 11.45, 1.53, 8.69, "linen")
    q("knot", -0.19, 13.37, 4, 1.53, 1.66, 1.4, "flax", -15)
    for t, _ in PAIR:
        q("bow", t * 1.55, 13.61, 4.06, 2.4, 1.06, 0.83, "flax", t * 19)
        q("tie_end", t * 0.96, 11.45 + t * 0.4, 4.03, 1.06, 4.47 - t * 0.66, 0.63, "linen", t * 21)
    q = f.node("apron", "belt", (0, 13.2, -4.59))
    q("apron", 0, 9.94, -4.54, 9.81, 6.91, 0.61, "flax", rx=4, north="apron")
    q("pocket", -1.7, 10.61, -4.99, 3.52, 2.76, 0.46, "linen", rz=-4, north="seam")
    q("pocket_lip", -1.61, 11.91, -5.13, 3.73, 0.47, 0.55, "cream", -4)
    q("bar_cloth", 4.14, 10.76, -5, 2.43, 6.26, 0.86, "teal", 5, north="weft")
    q("fold", 4.01, 11.6, -5.54, 1.49, 4.44, 0.36, "lagoon", -6, north="weft")
    for t, s in PAIR:
        x = t * 2.45
        q = f.at("thigh_" + s)
        q("hose", x, 8.39, 0, 4.78, 6.89, 5.84, "bark")
        q("gather", x, 6.13, -0.09, 4.61, 1.33, 5.57, "hide", t * 4)
        q = f.at("shin_" + s)
        q("stocking", t * 2.67, 4.23, 0.04, 3.68, 3.67, 4.32, "moss")
        boot(f, t, s, 4.86, 3.48, "hide", "oak")
        x = t * 7.12
        q = f.node("sleeve_" + s, "upper_" + s)
        q("linen_sleeve", x, 18.38, 0, 4.21, 6.44, 5.26, "flax")
        q("puff", x, 19.37, 0, 4.55, 4.06, 5.46, "linen", t * 4)
        q("roll", x, 16.8, 0, 4.65, 1.97, 5.62, "flax", -t * 6)
        q("roll_lip", x, 16.18, -0.03, 4.76, 0.78, 5.77, "cream", t * 4)
        q = f.at("lower_" + s)
        q("forearm", x, 14.06, 0, 3.87, 4.22, 4.31, "skin_i")
        if t < 0:
            q = f.node("cuff_r", "lower_r")
            q("bracelet", x, 12.59, -0.04, 3.98, 1.14, 4.44, "hide", around="seam")
            q("coin", x, 12.56, -2.32, 0.91, 0.91, 0.26, "brass", 45)
        fist(f, t, s, 3.54, "skin_i")
    q = f.node("tankard", "grip_l")
    x, y = 7.12, 11.13
    # The fingers encircle the near side of the handle.
    for sign in (-1, 1):
        q("handle", x, y + 1.66 * sign, -1.91, 0.66, 0.51, 3.6, "steel")
    q("handle", x, y, -0.4, 0.61, 3.41, 0.67, "steel")
    q("oak_cup", x, y, -5.16, 3.89, 4.91, 3.85, "oak", around="staves")
    for dy in (-2.23, 0.0, 2.22):
        q("hoop", x, y + dy, -5.16, 4.17, 0.51, 4.14, "steel" if dy else "iron")
    q("froth", x, y + 2.55, -5.16, 3.66, 0.53, 3.62, "foam")
    q("foam", x + 0.69, y + 2.95, -5.75, 1.82, 0.45, 1.78, "cream")
    q("spill", x - 0.46, y + 2.41, -7.01, 1.02, 0.98, 0.83, "foam", -6)
    f.show.update(
        head=(-3, 8, -4),
        upper_l=(0, 0, 7),
        lower_l=(64, 0, 0),
        grip_l=(-64, 0, 0),
        tankard=(0, 0, -7),
        upper_r=(-7, 0, -13),
        lower_r=(26, 0, 14),
    )
    return f


def weaver():
    f = Figure("weaver", 5.34, 1.99, 22.72, 12.22, 16.03, 11.71)
    portrait(f, "w", 26.38, 7.07, 7.25, 6.81, (1.13, 1.06, 0.83))
    q = f.node("hair", "head")
    q("hair", 0, 27.01, 2.85, 7.73, 7.39, 2.52, "coal")
    q("crown", 0, 29.84, 0, 7.92, 1.89, 7.4, "curl")
    for t, _ in PAIR:
        q("locks", 3.42 * t, 27.04, 0.62, 1.57, 6.35, 5.48, "curl", -t * 4)
        q("fringe", 2.38 * t, 29.04, -3.25, 3.08, 1.13, 1.31, "coal", -t * 23)
        q("temple", 3.38 * t, 27.25, -2.76, 1.13, 2.99, 1.22, "curl", -t * 8)
        q("brass_earring", 3.91 * t, 24.9, -1.73, 0.55, 1.51, 0.5, "brass")
        q("drop", 3.91 * t, 24.07, -1.73, 0.7, 0.74, 0.66, "lagoon", 45)
    q("part", -0.56, 29.69, -3.65, 2.86, 1.11, 0.71, "curl", 17)
    q = f.node("headwear", "head")
    q("kerchief", 0.03, 30.27, 0.61, 8.53, 2.22, 7.86, "ochre", 5, 6)
    q("band", 0, 29.77, -3.58, 8.51, 1.05, 0.86, "marigold", 6)
    q("pleat", 0.74, 31.32, 0.94, 6.84, 1.38, 6.44, "ochre", -4)
    q("knot", 2.95, 29.56, 4.12, 2.77, 2.21, 2.53, "marigold", -18)
    q("ear", 4.64, 30.42, 4.12, 2.33, 1.28, 1.46, "ochre", 32)
    q("ribbon", 3.66, 27.76, 4.47, 1.82, 4.27, 0.86, "ochre", 13)
    q("ribbon", 4.84, 28.25, 4.31, 1.29, 3.3, 0.64, "marigold", 37)
    q("stripe", 3.96, 26.41, 4.46, 1.9, 0.41, 0.96, "rust", 13)
    q = f.at("torso")
    q("shift", 0, 17.75, 0, 7.35, 10.77, 4.96, "linen")
    q("neck", 0, 22.67, 0.03, 4.96, 2.28, 4.69, "skin_w")
    q = f.node("coat", "torso")
    q("kirtle", 0, 16.97, -0.09, 7.72, 9.11, 5.41, "dusk")
    q("bodice", 0, 19.03, -0.35, 8.03, 4.21, 5.53, "azure")
    q("lacing", 0, 16.71, -3.09, 3.15, 5.31, 0.46, "dusk", north="lace")
    q("capelet", 0, 21.32, 0.25, 10.38, 2.81, 6.68, "pine", south="weft")
    for t, _ in PAIR:
        q("wrap", t * 2.08, 20.86, -3.29 - t * 0.12, 6.24, 2.86, 0.96, "teal", t * 24, north="weft")
        q("shawl", t * 5.13, 21.04, 0, 3.66, 2.46, 6.53, "teal", -t * 24)
    q("collar", -0.1, 22.33, -0.03, 8.68, 1.55, 7.38, "lagoon", -6)
    q("sling", 2.71, 17.38, -3.51, 1.15, 7.92, 0.48, "hide", 17)
    q("return", 3.32, 16.44, 3.13, 1.01, 6.22, 0.79, "hide", 10)
    q("pin", 1.67, 20.71, -4.11, 1.82, 1.82, 0.53, "brass", 45)
    q("stone", 1.67, 20.71, -4.42, 1.09, 1.09, 0.29, "pine", 45)
    q("inlay", 1.67, 20.71, -4.59, 0.38, 0.69, 0.16, "cream", 45)
    q = f.node("braid", "torso", (-3.82, 23.61, -2.69))
    q("root_lock", -3.79, 23.55, -2.73, 1.68, 2.09, 2.18, "coal", 4, rx=31)
    for j in range(6):
        sign = (-1) ** j
        q(
            "plait",
            -3.72 + sign * 0.31 + j * 0.09,
            22.67 - j * 0.99,
            -4.03,
            1.55 - j * 0.09,
            1.61,
            1.63 - j * 0.1,
            "curl" if j % 2 else "coal",
            sign * 37,
        )
    q("wrap", -3.22, 16.85, -4.11, 1.16, 0.64, 1.23, "ochre", 9)
    q("tip", -3.1, 15.96, -4.03, 1.39, 1.34, 1.41, "curl", 8)
    q = f.node("waist", "belt")
    q("sash", 0, 13.77, 0, 8.51, 2.1, 6.05, "wool", around="weft")
    q("belt", 0, 13.36, 0, 8.86, 0.94, 6.44, "oak", -3, around="seam")
    q("buckle", -0.88, 13.4, -3.38, 1.5, 1.41, 0.39, "brass", -3)
    q("inset", -0.88, 13.4, -3.61, 0.93, 0.73, 0.16, "bark")
    q = f.node("pouch", "belt", (3.36, 13.1, -3.14))
    satchel(q, 3.62, 11.35, -3.69, 3.64, 3.53, "oak")
    for j, mat in enumerate(["red", "marigold", "lagoon"]):
        x, y = 2.59 + 1.04 * j, 13.38 + 0.28 * (j % 2)
        q("spool", x, y, -3.86, 0.72, 2.63, 0.71, "cord")
        q("silk", x, y + 0.33, -3.87, 0.96, 1.34, 0.94, mat, around="thread")
    for t, s in PAIR:
        x = t * 1.99
        q = f.at("thigh_" + s)
        q("breeches", x, 9.27, 0.11, 3.79, 6.07, 4.62, "ink")
        q = f.node("skirt_" + s, "thigh_" + s)
        q("kirtle", t * 2.31, 9.91, 0.03, 4.52, 6.06, 6.45, "dusk")
        q("wool", t * 2.84, 8.18, 0.07, 5.54, 6.4, 7.12, "azure", around="hem")
        q("flared_gore", t * 4.47, 8.74, 0.16, 1.92, 8.34, 6.79, "dusk", t * 14, around="hem")
        q(
            "outer_skirt",
            t * 2.57,
            10.17 + t * 0.86,
            0.05,
            4.88,
            5.38 - t * 1.29,
            7.54,
            "teal",
            t * 3,
            around="weft",
        )
        q("fold", t * 1.93, 10.71 + t * 0.86, -0.05, 2.07, 4.68 - t * 1.29, 7.68, "lagoon", t * 7)
        q = f.at("shin_" + s)
        q("stocking", t * 2.21, 5.07, 0.03, 3.37, 3.67, 3.88, "ink")
        boot(f, t, s, 4.04, 4.18, "bark", "russet")
        x = t * 5.34
        q = f.node("sleeve_" + s, "upper_" + s)
        q("sleeve", x, 18.33, 0, 3.51, 5.38, 4.37, "dusk")
        q("trim", x, 17.54, 0, 3.84, 1.93, 4.63, "azure")
        q = f.node("cuff_" + s, "lower_" + s)
        q("linen", x, 14.49, -0.04, 3.06, 3.29, 3.48, "flax")
        q("gather", x, 14.02, -0.03, 3.54, 1.56, 3.94, "linen", t * 6)
        q("cuff", x, 13.13, 0, 2.88, 1.24, 3.44, "teal")
        q("band", x, 13.13, 0, 2.98, 0.46, 3.54, "ochre")
        fist(f, t, s, 2.52, "skin_w")
    q = f.node("bolt", "back", (0, 18.41, 5.52))
    q("cloth", 0, 18.41, 5.52, 12.9, 3.82, 3.77, "wool", around="weft")
    q("overlap", 0, 18.17, 7.48, 12.78, 1.94, 0.46, "garnet", south="weft")
    for t, _ in PAIR:
        q("selvedge", t * 6.28, 18.41, 5.52, 0.43, 3.91, 4.07, "ochre")
        q("roll", t * 6.54, 18.41, 5.52, 0.36, 2.81, 2.95, "wool")
        q("core", t * 6.72, 18.41, 5.52, 0.31, 1.31, 1.3, "cord")
        q("leather", t * 3.86, 18.41, 5.52, 1.15, 4.16, 4.55, "bark")
        q("catch", t * 3.86, 18.51, 7.84, 1.48, 1.38, 0.36, "brass")
        q("tongue", t * 3.86, 18.79, 8.06, 0.8, 1.12, 0.23, "hide")
    f.show.update(
        head=(2, -9, 3),
        upper_r=(4, 0, -12),
        lower_r=(46, -9, 21),
        upper_l=(-12, 0, 9),
        lower_l=(19, 0, -5),
        bolt=(0, 0, 21),
    )
    return f


if __name__ == "__main__":
    figures = [guard().fit(0.958), innkeeper().fit(0.95), weaver().fit(0.925)]
    atlas = paint(figures)
    for model in figures:
        model.export(atlas)

    names = {
        "guard": ("Стражник цитадели", "broad", ["guard_w", "guard_e"], ["watch_spear"]),
        "innkeeper": ("Тавернщик «Медной звезды»", "stocky", ["innkeeper"], ["tankard"]),
        "weaver": ("Ткачиха", "slender", [], ["bolt", "pouch"]),
    }
    sockets = ["grip_r", "grip_l", "back", "belt"]
    entries = []
    for f in figures:
        label, fit, marker, items = names[f.name]
        assert all(socket in f.nodes for socket in sockets)
        entries.append(
            dict(
                id="lastcitadel:npc/" + f.name,
                title=label,
                fit=fit,
                suggestedMarkers=marker,
                geometry="lastcitadel:figures/npc/" + f.name + ".json",
                boxes=len(f.parts),
                components={
                    k: list(filter(f.nodes.__contains__, keys))
                    for k, keys in {
                        "portrait": ["face", "hair", "headwear", "braid"],
                        "clothing": [
                            "coat",
                            "sleeve_r",
                            "sleeve_l",
                            "cuff_r",
                            "cuff_l",
                            "bib",
                            "waist",
                            "apron",
                            "skirt_r",
                            "skirt_l",
                        ],
                        "shoes": ["shoe_r", "shoe_l", "shaft_r", "shaft_l"],
                        "accessories": items,
                    }.items()
                },
                mounts={k: f.nodes[k]["parent"] for k in items},
                hideInNeutral=[k for k in items if f.nodes[k]["parent"].startswith("grip_")],
            )
        )
    write(
        GEO / "manifest.json",
        dict(
            schema=1,
            rig="lastcitadel:npc/humanoid_v1",
            unitsPerBlock=16,
            poses=["neutral", "presentation"],
            sockets=sockets,
            texture="lastcitadel:textures/entity/npc/" + ATLAS,
            atlas=atlas.size,
            figures=entries,
        ),
        pretty=True,
    )
