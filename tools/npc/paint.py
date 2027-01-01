"""Hand-authored pixel motifs and material ramps for the harbour figures."""

import math
from functools import lru_cache
from random import Random

from PIL import Image, ImageColor, ImageDraw

# Local pigments in mid light. Metals use a wider range than cloth.
colors = dict(
    iron="424d5a",
    blue="56687b",
    edge="8796a1",
    pewter="9fa8a7",
    steel="647381",
    oil="292f39",
    mail="39434a",
    brass="b37b44",
    patina="457274",
    clay="a04d31",
    sable="322322",
    oak="76452b",
    bark="503125",
    russet="985331",
    hide="60372a",
    tar="29232a",
    cord="b78559",
    black="23212a",
    cream="eedab3",
    linen="cbb48e",
    flax="decbab",
    garnet="812134",
    red="ac3540",
    blood="591d2b",
    plum="493042",
    teal="186160",
    lagoon="337c76",
    pine="144745",
    dusk="333754",
    ink="242b3d",
    azure="435677",
    ochre="c37b2f",
    marigold="e4a344",
    rust="913922",
    ash="7e6960",
    ginger="984627",
    tawny="b75b30",
    blonde="d89050",
    coal="30222a",
    curl="482c2a",
    skin_g="b78061",
    skin_i="d4966e",
    skin_w="96533d",
    beard="48332e",
    grey="aea08a",
    chalk="e0d7c6",
    foam="f3e3bb",
    brew="af5e1f",
    wool="6d3140",
    moss="41453a",
)
metal = set("iron blue edge pewter steel oil brass patina".split())
leather = set("sable oak bark russet hide tar cord".split())
hair = set("ginger tawny blonde coal curl ash beard grey".split())


@lru_cache(maxsize=None)
def rgb(c, light=0):
    v = ImageColor.getrgb("#" + colors.get(c, c))
    return tuple(
        max(0, min(255, round(k * (1 + light * 0.003) + light * a)))
        for k, a in zip(v, (0.75, 0.73, 0.67), strict=True)
    )


def pigment(c, w, h, side, seed, motif=None):
    rng = Random(seed)
    im = Image.new("RGB", (w, h))
    put = im.load()
    key = {a: rgb(c, a) for a in range(-65, 98)}
    streak = [rng.randrange(-7, 8) for _ in range(w)]
    fleck = [[rng.randrange(-5, 6) for x in range(0, w, 2)] for y in range(0, h, 2)]
    for y in range(h):
        for x in range(w):
            a, b = (x + 0.5) / w, (y + 0.5) / h
            rim = min(y, h - 1 - y, x, w - 1 - x)
            light = rng.randint(-4, 4) + fleck[y // 2][x // 2] + (5 - 10 * b)
            if c in metal:
                light += 15 * math.cos(10 * a + b) + 10 * math.sin(5 * b) + streak[x] * 0.7
                if rim == 0:
                    light += (26 if y == 0 or x == 0 else -20) + rng.randrange(-8, 9)
                elif y == 1 and h > 5:
                    light -= 11
                if rng.random() < 0.045:
                    light += rng.choice([-30, 30])
            elif c == "mail":
                light += (15, 2, -18, 19, -9, -17)[(x + y // 2) % 3 + (y % 2) * 3]
            elif c in leather:
                light += streak[x] * 0.6 + (8 if x == 0 else 0)
                if h > 3 and y in (0, h - 1):
                    light += -14 if y else 16
                if rng.random() < 0.05:
                    light += 17
            elif c in hair:
                light += streak[x] * 1.9 + 12 * math.cos(1.7 * x - 0.18 * y) + 4 * (1 - 2 * b)
            elif c.startswith("skin"):
                light = light * 0.6 - 16 * (abs(2 * a - 1) ** 3 + (1 - b) ** 6)
            else:
                light += 2 * ((x + y) % 2) + 6 * math.cos(x * 1.1 + b)
                if w > 8:
                    light += 9 * math.sin(17 * a + 2 * b)
                if rim == 0:
                    light -= 9 if y else -5
                if y == h - 2 and h > 7:
                    light += 9
            light += {"down": -14, "up": 6}.get(side, 0)
            put[x, y] = key[max(-65, min(97, int(light)))]
    if motif:
        detail(im, motif, c, rng)
    return im


def detail(im, motif, c, rng):
    w, h = im.size
    d = ImageDraw.Draw(im)
    mid = w // 2
    if motif.startswith("face_"):
        face(im, motif[-1])
    elif motif in ("tower", "tabard", "tails"):
        for x in (1, w - 2):
            d.line((x, 0, x, h - 1), rgb("red", 9))
            for y in range(1, h, 3):
                d.point((x, y), rgb("linen", -30))
        if motif == "tower":
            # Swallow-tail tower badge from the watch. The arch is open.
            badge = [
                "##..##..##",
                "##..##..##",
                "##########",
                ".########.",
                "..######..",
                "..##..##..",
                "..##..##..",
                "..######..",
                "..######..",
                "..##..##..",
                ".###..###.",
                "####..####",
                "##########",
            ]
            for j, line in enumerate(badge):
                for i, t in enumerate(line):
                    if t == "#":
                        x, y = mid - 5 + i, (h - len(badge)) // 2 + j
                        d.point((x, y + 1), rgb("blood", -20))
                        d.point((x, y), rgb("flax", rng.randint(-16, 8)))
        if motif == "tails":
            d.line((0, h - 4, w, h - 4), rgb("linen", -30))
            for x in range(w):
                for y in range(rng.randrange(1, 5)):
                    d.point((x, h - 1 - y), rgb("blood", rng.randrange(-16, 21)))
    elif motif == "plate":
        for x in (2, w - 3):
            for y in (2, h - 3):
                d.point((x, y + 1), rgb("oil"))
                d.point((x, y), rgb("pewter"))
        for _ in range(3):
            x, y = rng.randrange(w), rng.randrange(h)
            d.line((x, y, x + 2, y - 2), rgb(c, -31))
            d.line((x, y + 1, x + 2, y - 1), rgb(c, 21))
    elif motif in ("apron", "towel", "bib"):
        for x in (1, 3, w - 4, w - 2):
            d.line((x, 0, x, h), rgb("teal" if x in (1, w - 2) else "lagoon", 10))
        if motif != "bib":
            for y in [h - 3, h - 5]:
                d.line((0, y, w, y), rgb("pine" if y == h - 3 else "lagoon", 10))
        if motif == "apron":
            for j in range(24):
                x = int(rng.gauss(0.58 * w, 0.14 * w))
                y = int(rng.gauss(0.43 * h, 0.15 * h))
                d.rectangle((x, y, x + j % 2, y + j % 3), rgb("linen", rng.randrange(-28, 4)))
    elif motif in ("weft", "hem"):
        y = h - 4
        d.line((0, y - 2, w, y - 2), rgb("pine"))
        d.line((0, y + 2, w, y + 2), rgb("ochre"))
        for x in range(w):
            d.point((x, y + abs(x % 4 - 2) - 1), rgb("linen"))
            if x % 4 == 2:
                d.point((x, y + 1), rgb("marigold"))
    elif motif == "lace":
        for i in range(2, h - 2, 4):
            for x in [-1, 1]:
                d.line((mid - 3 * x, i, mid + 3 * x, i + 3), rgb("cord", 17))
                d.point((mid - 3 * x, i), rgb("brass"))
    elif motif == "seam":
        for x in range(1, w - 1, 3):
            d.line((x, h - 2, x + 1, h - 2), rgb("cord", 6))
    elif motif == "staves":
        for x in range(1, w, 4):
            d.line((x, 0, x, h), rgb("bark"))
            d.line((x + 1, 0, x + 1, h), rgb("russet", 8))
    elif motif == "thread":
        for y in range(0, h, 2):
            d.line((0, y, w, y), rgb(c, rng.randrange(-23, -10)))
    else:
        raise KeyError(motif)


def face(im, who):
    """32 px portrait. Different eyes, hairlines, features and resting expressions."""
    assert im.size == (32, 32)
    d = ImageDraw.Draw(im)
    g, i, w = who == "g", who == "i", who == "w"
    skin = "skin_" + who
    brows, iris = {"g": ("342324", "638385"), "i": ("863f25", "63723e"), "w": ("311b20", "aa672f")}[who]
    ink = "331f21" if not w else "281821"

    def rect(x, y, r, b, color, l=0):
        d.rectangle((x, y, r, b), rgb(color, l))

    def dot(x, y, color, l=0):
        d.point((x, y), rgb(color, l))

    for k in range(32):
        top = (10 if g else 3) + abs(16 - k) // 6
        for y in range(top):
            dot(k, y, skin, -32 + 2 * y)
        if g:
            for y in range(24 - abs(k - 16) // 4, 32):
                dot(k, y, "beard", 8 + (k + y * 3) % 6 * 3)
            if k % 3 == 1:
                dot(k, 24 - abs(k - 16) // 4, skin, -30)
    for t in (0, 1):
        cx = (8 if not w else 7) + t * (15 if not w else 17)
        cy = 15 if g else 14 if i else 16
        rect(cx - 4, cy - 2, cx + 4, cy + 2, skin, -24)
        rect(cx - 3, cy - 1, cx + 3, cy + 1, "dfc3a2" if g else "f1d4b0")
        rect(cx - 2, cy - 1, cx + 1, cy + 1, iris)
        rect(cx - 1, cy - 1, cx, cy + 1, ink)
        rect(cx - 3, cy - 2, cx + 3, cy - 2, ink)
        dot(cx - 1, cy - 1, "fff4da")
        if g:
            rect(cx - 3, cy - 1, cx + 3, cy - 1, ink)
            dot(cx - 1, cy, "c8cbc2")
        rect(cx - 2, cy + 2, cx + 2, cy + 2, skin, -27)
        if w:
            dot(cx + (4 if t else -4), cy - 3, ink)
            dot(cx + (3 if t else -3), cy - 1, ink)
        for j in range(9):
            u = j if t == 0 else 8 - j
            by = cy - 6 + (u // 3 if g else (abs(u - 4) // 2 if i else abs(u - 3) // 3))
            if w and t == 1:
                by -= 1
            rect(cx - 4 + j, by, cx - 4 + j, by + (1 if (not w or 1 < j < 7) else 0), brows)
        if i:
            rect(cx - 3, cy + 3, cx + 1, cy + 3, skin, -22)
            rect(cx - 3, cy + 4, cx + 2, cy + 7, "cb7354")
            rect(cx - 2, cy + 4, cx + 1, cy + 4, "de8961")
            rect(cx - 1, 5, cx + 4, 5, skin, -14)
            dot(cx + (-5 if t == 0 else 5), cy, skin, -40)
        if w:
            for dx, dy in [(-3, 4), (-1, 3), (2, 4), (0, 5), (4, 3)]:
                dot(cx + dx, cy + dy, skin, -32)
            rect(cx - 2, cy + 6, cx + 1, cy + 6, "a95442")
    if w:
        rect(12, 25, 19, 25, "56252a")
        rect(14, 26, 18, 26, "be6b59")
        dot(20, 24, "592330")
        dot(11, 25, "762e2d")
        dot(25, 23, "412221")
    if g:
        rect(11, 25, 20, 25, ink)
        rect(13, 26, 18, 26, "99604c")
        for k in range(12):
            dot(21 + k // 4, 8 + k, "e0a57b")
            if k < 5 or k > 9:
                dot(20 + k // 4, 8 + k, "863e35")
    if i:
        rect(11, 25, 20, 26, "742e25")
        rect(13, 25, 18, 25, "ffe0b5")
        rect(12, 28, 19, 28, skin, -20)
        rect(14, 29, 17, 29, skin, 7)
