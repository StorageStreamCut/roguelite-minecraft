"""D-R02. Portrait miniatures, knots, heraldry and textiles on the second sheet."""

from random import Random

from paint import colors, pigment, rgb
from PIL import ImageDraw

colors.update(
    mulberry="64304a",
    fig="412539",
    coral="b24532",
    madder="852e25",
    leaf="536739",
    spruce="283e32",
    sage="879260",
    lake="20516a",
    marine="192d45",
    lapis="304e83",
    sun="d29642",
    gold="f1c775",
    parchment="e6cd97",
    smoke="66554a",
    bronze="a45835",
    copper="d18352",
    charcoal="302b30",
    grape="773e63",
    lilac="a76b86",
    herb="597455",
    apple="bc3c28",
    fresh="a3b352",
    cloud="f4e3bf",
    silver="c8beb0",
)

# complexion, brows, iris, eye height, distance from centre, brow shape, mouth
FACES = {
    "amber": ("a76342", "452027", "597064", 15, 8, "one", "smirk"),
    "ember": ("ae6950", "362026", "948660", 15, 7, "low", "firm"),
    "wind": ("ce8f62", "5a3223", "386272", 16, 8, "arch", "soft"),
    "salt": ("b78363", "d2c1a8", "596777", 15, 7, "wise", "firm"),
    "tide": ("83432f", "311d1e", "c18545", 14, 8, "one", "grin"),
    "rose": ("e0a37b", "7f4025", "467163", 16, 8, "arch", "smile"),
    "reed": ("b97c58", "472927", "754226", 15, 7, "high", "round"),
    "pearl": ("88503b", "2e1920", "788d8a", 16, 8, "one", "soft"),
    "honey": ("d6976f", "6f3f31", "80502a", 15, 7, "wise", "smile"),
    "rain": ("cc8867", "493438", "395076", 15, 8, "low", "smirk"),
    "sable": ("965b42", "33222a", "628055", 15, 7, "arch", "grin"),
    "stone": ("97664d", "918276", "513326", 16, 8, "wise", "soft"),
}
for name, data in FACES.items():
    colors["skin_" + name] = data[0]


def portrait(im, name):
    skin, brow, iris, y, spacing, shape, smile = FACES[name]
    ink = "321b20"
    d = ImageDraw.Draw(im)

    def bar(x, y, length, color, shade=0, thickness=1):
        d.rectangle((x, y, x + length - 1, y + thickness - 1), rgb(color, shade))

    for x in range(32):
        bar(x, 0, 1, skin, -26, 4 + abs(x - 16) // 5)
        if name in ("ember", "tide", "rain"):
            for j in range(24 - abs(x - 16) // 4, 32):
                bar(x, j, 1, skin, -16 - (x * 7 + j * 3) % 17)
    for t in (-1, 1):
        x = (15 if t < 0 else 16) + t * spacing
        bar(x - 4, y - 3, 9, skin, -21, 6)
        bar(x - 3, y - 1, 7, "f0d7b6", 0, 3)
        bar(x - 2, y - 1, 4, iris, 0, 3)
        bar(x - 1, y - 1, 2, ink, 0, 3)
        bar(x - 3, y - 2, 7, ink)
        bar(x - 3, y + 2, 6, skin, -30)
        if shape == "low":
            bar(x - 3, y - 1, 7, ink)
        bar(x - 1, y if shape == "low" else y - 1, 1, "fff6da")
        for j in range(-4, 5):
            n = t * j
            dy = {
                "low": (4 - n) // 3,
                "one": abs(n - 1) // 3 + t,
                "arch": abs(n - 1) // 3,
                "high": abs(n) // 2 - 1,
                "wise": (n + 4) // 3,
            }[shape]
            bar(x + j, y - 6 + dy, 1, brow, 0, 1 if n > 2 or shape == "arch" else 2)
        if shape == "wise":
            bar(x - 3, y + 3, 6, skin, -31)
            bar(x - 2, y + 4, 4, skin, 7)
            bar(x - 1, 6, 6, skin, -18)
            bar(x + 5 * t, y + 1, 1, skin, -37)
        if name in ("wind", "rose", "honey", "pearl", "sable"):
            bar(x + 4 * t, y - 3, 1, ink)
            bar(x - 3, y + 4, 6, "b95242" if name != "pearl" else "974332", 8)
            bar(x - 2, y + 5, 4, skin, -12)
        if name in ("rose", "wind", "rain"):
            for dx, dy in ((-3, 5), (1, 3), (0, 6), (3, 5), (-1, 4)):
                bar(x + t * dx, y + dy, 1, skin, -42)
        if name == "ember":
            for j in range(10):
                bar(x - 4 + (j * 7 % 10), y + 4 + j % 3, 2, "644338", -j)
    if name in ("pearl", "amber"):
        bar(24, 23, 1, ink)
    if name == "rain":
        for j in range(12):
            if j not in (6, 7, 8, 9):
                bar(6 + j // 3, 7 + j, 1, "9e4936")
                bar(7 + j // 3, 7 + j, 1, "ebb285")
    bar(13, 26, 6, skin, -33)
    bar(14, 27, 4, skin, 11)
    if smile == "round":
        bar(13, 24, 6, ink, 0, 3)
        bar(14, 24, 4, "ecd9b2")
    elif smile == "grin":
        bar(11, 24, 10, ink, 0, 3)
        bar(12, 24, 8, "f6dcb9")
        bar(14, 26, 5, "a05141")
    else:
        bar(11, 25, 10, "60282a" if smile != "firm" else ink)
        if smile in ("smile", "smirk"):
            bar(21, 24, 1, ink)
            bar(10, 24 if smile == "smile" else 25, 1, ink)
        if smile == "soft":
            bar(13, 26, 6, "b15a4a")


def tile(color, w, h, side, seed, motif):
    extra = {
        "damask",
        "soot",
        "stripe",
        "oath",
        "petal",
        "seal",
        "ruler",
        "grain",
        "music",
        "letter",
        "crossing",
        "scales",
        "rune",
        "berry",
    }
    if not (motif in extra or (motif or "").startswith("face_")):
        return pigment(color, w, h, side, seed, motif)
    im = pigment(color, w, h, side, seed)
    if motif.startswith("face_"):
        portrait(im, motif[5:])
        return im
    rng = Random(seed)
    d = ImageDraw.Draw(im)
    if motif in ("damask", "oath", "petal", "crossing"):
        accent = {"damask": "sun", "oath": "lake", "petal": "cloud", "crossing": "lilac"}[motif]
        for x in range(w):
            d.point((x, h - 2), rgb(accent))
            d.point((x, h - 6), rgb(accent, -15))
            d.point((x, h - 5 + abs(x % 6 - 3)), rgb(accent, 10))
            if x % 6 == 3:
                d.point((x, h - 3), rgb("gold"))
        for j in range(3, h - 7, 6):
            for x in range(2 + j // 6 % 2 * 3, w, 6):
                d.point((x, j), rgb("sun" if motif == "damask" else color, 18))
                d.point((x - 1, j + 1), rgb(color, -15))
                d.point((x + 1, j + 1), rgb(color, -15))
    elif motif == "stripe":
        for y in range(1, h, 5):
            d.rectangle((0, y, w, y + 1), rgb("lake"))
            d.line((0, y + 2, w, y + 2), rgb("marine"))
    elif motif == "soot":
        for x in (1, w - 2):
            for y in range(1, h, 3):
                d.line((x, y, x, y + 1), rgb("cord", -18))
        for _ in range(w * h // 10):
            x = rng.randrange(2, w - 2)
            y = rng.randrange(2, h)
            d.line((x, y, x + 1, y - 1), rgb(rng.choice(["charcoal", "bark", "smoke"]), -8))
        for _ in range(9):
            d.point((rng.randrange(w), rng.randrange(h)), rgb("copper", 3))
    elif motif == "ruler":
        for y in range(1, h, 3):
            d.line((0, y, 2 if y % 9 == 1 else 1, y), rgb("bark"))
    elif motif == "grain":
        for x in range(1, w, 5):
            d.line((x, 0, x + 1, h), rgb(color, -24))
        for y in range(1, h, 3):
            d.line((0, y, w, y), rgb(color, 12))
    elif motif == "letter":
        for y in range(2, h - 2, 3):
            d.line((2, y, w - rng.randint(2, 5), y), rgb("bark"))
            d.point((w // 2, y), rgb("parchment"))
    else:
        glyph = {
            "seal": ["..###..", ".#...#.", "#..#..#", "#.###.#", "#..#..#", ".#...#.", "..###.."],
            "rune": [
                "...#...",
                "..#.#..",
                ".#...#.",
                "#..#..#",
                ".#.#.#.",
                "..###..",
                "...#...",
                "..###..",
                "...#...",
            ],
            "scales": ["...#...", "#######", ".#.#.#.", "#.###.#", "##.#.##", "...#...", "..###.."],
            "music": ["..#####", "..#...#", "..#...#", "..#..##", ".##..##", "###....", "##....."],
            "berry": ["..#..", "...#.", ".###.", "#####", ".###."],
        }[motif]
        for j, line in enumerate(glyph):
            for i, pixel in enumerate(line):
                if pixel == "#":
                    d.point(((w - len(line)) // 2 + i, (h - len(glyph)) // 2 + j), rgb("gold", 6))
    return im
