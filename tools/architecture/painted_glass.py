"""Original lead cartoons and heraldic devices shared across the two architectural orders."""

from functools import lru_cache
from math import cos, sin, pi
from random import Random
from PIL import Image, ImageDraw, ImageOps

LEAD = "#14182b"
INK = "#221934"
GOLD = "#ffcf60"
HONEY = "#df8733"
PALE = "#fff2b1"
ICE = "#d0fff6"
MINT = "#74d2e7"
STEEL = "#739bca"


def star(d, x, y, rx, ry, c):
    a, b = max(1, rx // 4), max(1, ry // 4)
    d.polygon(
        [
            (x, y - ry),
            (x + a, y - b),
            (x + rx, y),
            (x + a, y + b),
            (x, y + ry),
            (x - a, y + b),
            (x - rx, y),
            (x - a, y - b),
        ],
        c,
    )


def sun(d, x, y, r, n=12):
    def at(k, s):
        return (round(x + r * s * cos(k * pi / n)), round(y + r * s * sin(k * pi / n)))

    for i in range(0, n * 2, 2):
        pts = [at(i - 1, 0.41), at(i, 1 if i % 4 == 0 else 0.79), at(i + 1, 0.41)]
        d.polygon(pts, PALE, INK)
        d.line((at(i, 0.4), at(i, 0.77)), GOLD)
    s = round(r * 0.5)
    d.ellipse((x - s, y - s, x + s, y + s), HONEY, INK)
    d.ellipse((x - s + 1, y - s + 1, x + s - 1, y + s - 1), GOLD)
    star(d, x, y, s - 1, s - 1, PALE)


def castle(d, x, y, k=1):
    """Three embattled towers. Centre line at x, base y."""

    def q(points):
        return [(x + u * k, y + v * k) for u, v in points]

    for dx, h in ((-8, -10), (8, -10), (0, -16)):
        pts = [
            (-3, 0),
            (-3, h + 4),
            (-4, h + 3),
            (-4, h),
            (-2, h),
            (-2, h + 2),
            (-1, h + 2),
            (-1, h),
            (1, h),
            (1, h + 2),
            (2, h + 2),
            (2, h),
            (4, h),
            (4, h + 3),
            (3, h + 4),
            (3, 0),
        ]
        d.polygon(q([(dx + u, v) for u, v in pts]), GOLD, INK)
        d.line(q([(dx - 2, h + 4), (dx - 2, -1)]), PALE, k)
        d.line(q([(dx + 2, h + 4), (dx + 2, -1)]), HONEY, k)
        d.line(q([(dx, h + 4), (dx, h + 6)]), INK, k)
    d.polygon(q([(-2, 0), (-2, -4), (0, -6), (2, -4), (2, 0)]), INK)
    d.line(q([(-12, 1), (12, 1)]), HONEY, k)


def raven(d, x, y, k=1):
    """A pale raven with swept wings. The beak points to its heraldic right."""

    def q(points):
        return [(x + u * k, y + v * k) for u, v in points]

    for s in (-1, 1):

        def wing(pts):
            return q([(u * s, v) for u, v in pts])

        d.polygon(
            wing(
                [
                    (0, 3),
                    (3, -3),
                    (7, -5),
                    (13, -11),
                    (12, -4),
                    (9, -1),
                    (12, -2),
                    (11, 1),
                    (7, 3),
                    (9, 3),
                    (6, 6),
                    (2, 6),
                ]
            ),
            ICE,
            LEAD,
        )
        d.line(wing([(3, 3), (9, -3), (11, -6)]), STEEL, k)
        d.line(wing([(4, 4), (9, 1)]), STEEL, k)
    d.polygon(
        q([(-5, -4), (-2, -7), (1, -7), (2, -5), (2, 4), (5, 10), (0, 8), (-5, 10), (-2, 4), (-2, -3)]), MINT, INK
    )
    d.line(q([(-2, -6), (0, -6), (1, -4), (0, 5)]), ICE, k)
    d.point((x - k, y - 5 * k), INK)
    d.line(q([(-5, -4), (-3, -5)]), GOLD, k)


def crescent(d, x, y, r, bg):
    d.ellipse((x - r, y - r, x + r, y + r), ICE, LEAD)
    d.ellipse((x - r // 2, y - r - 1, x + r, y + r // 2), bg)
    star(d, x + r // 2, y - r // 3, r // 3, r // 3, GOLD)


def finish(im, where):
    rng = Random("coloured-glass-" + where)
    img = im.convert("RGBA")
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, _ = px[x, y]
            if max(r, g, b) < 64:
                px[x, y] = (r, g, b, 255)
                continue
            k = rng.choice([-0.04, 0, 0, 0, 0.03, 0.07])
            k += 0.09 * sin(x * 0.53 + y * 0.66) + 0.04 * sin(x * 0.9 - y * 0.38)
            a = 186 if max(r, g, b) < 160 else 217
            if (x + y * 2) % 27 in (1, 2):
                k += 0.18
            px[x, y] = tuple(max(0, min(255, round(c * (1 + k)))) for c in (r, g, b)) + (a,)
    return img


def lattice(d, w, h, step, tones):
    for j, y in enumerate(range(0, h + step, step)):
        for i, x in enumerate(range(-(j % 2) * step, w + step, 2 * step)):
            d.polygon(
                [(x - step, y), (x, y - step), (x + step, y), (x, y + step)], tones[(j + 2 * i) % len(tones)], LEAD
            )
            d.point((x, y), MINT)


@lru_cache(None)
def rose():
    """A wheel of sixteen flame-shaped petals over a silhouetted keep."""
    im = Image.new("RGB", (144, 192), LEAD)
    d = ImageDraw.Draw(im)
    lattice(d, 144, 192, 9, ["#3b355e", "#54437a", "#294482", "#243563", "#1d6e91"])
    for a, c in ((1, LEAD), (3, HONEY), (4, LEAD), (7, LEAD)):
        d.rectangle((a, a, 143 - a, 191 - a), outline=c, width=2 if a in (1, 7) else 1)
    # The rays on the lower half run behind the wheel, into battlements.
    d.rectangle((8, 98, 135, 183), fill="#8d294e", outline=LEAD)
    tones = ["#c9493f", "#f28232", "#a8274c", "#ffac39", "#ed4933"]
    for i, x in enumerate(range(-48, 192, 12)):
        d.polygon([(72, 95), (max(8, min(x, 135)), 183), (max(8, min(x + 12, 135)), 183)], tones[i % 5], LEAD)
    for x in (10, 26, 118, 134):
        for k in (-1, 1):
            d.line((x, 106, x + 4 * k, 135, x, 161, x + 4 * k, 179), LEAD, 2)
    for i, (x, h) in enumerate([(14, 151), (31, 140), (53, 149), (92, 149), (113, 140), (130, 151), (72, 133)]):
        d.rectangle((x - 8, h, x + 8, 182), "#284a80", LEAD, 2)
        d.polygon([(x - 11, h + 2), (x, h - (16 if i != 6 else 12)), (x + 11, h + 2)], "#1b2552", LEAD)
        d.line((x - 10, h + 1, x, h - 15, x + 7, h - 1), STEEL)
        star(d, x, h - 16, 3, 5, PALE)
        for t in (h + 6, h + 16):
            for k in (-4, 0, 4):
                d.rectangle((x + k - 1, t, x + k + 1, t + 6), GOLD, LEAD)
    for x in range(8, 136, 9):
        d.rectangle((x, 169, x + 5, 178), LEAD)
    d.rectangle((8, 175, 135, 183), LEAD)
    for j, (x, y) in enumerate([(16, 17), (128, 17), (17, 104), (127, 104)]):
        star(d, x, y, 7, 10, GOLD)
        star(d, x, y, 4, 7, PALE)
    cx, cy = 72, 65
    for radius, c in [(59, LEAD), (57, HONEY), (55, LEAD), (53, "#592451"), (51, LEAD)]:
        d.ellipse((cx - radius, cy - radius, cx + radius, cy + radius), fill=c)
    for i in range(16):
        a = i * pi / 8

        def p(r, b=0):
            return (round(cx + r * cos(a + b)), round(cy + r * sin(a + b)))

        tones = (("#c8304d", "#ff7432", "#ffe07c"), ("#20439c", "#167eaf", "#76e3ef"))
        t = tones[i % 2]
        d.polygon([p(15), p(40, -0.18), p(46, -0.13), p(51), p(46, 0.13), p(40, 0.18)], t[0], LEAD)
        d.polygon([p(21), p(40, -0.105), p(46), p(40, 0.105)], t[1], LEAD)
        d.polygon([p(29), p(41, -0.04), p(44), p(41, 0.04)], t[2])
        d.line([p(47, -0.145), p(52), p(47, 0.145)], PALE)
        x, y = p(54, pi / 16)
        d.ellipse((x - 2, y - 2, x + 2, y + 2), PALE, LEAD)
    d.ellipse((50, 43, 94, 87), HONEY, LEAD, 2)
    d.ellipse((53, 46, 91, 84), "#9c2444", LEAD)
    sun(d, 72, 65, 21)
    for i in (0, 1):
        x = 5 if i == 0 else 138
        for y in range(12, 188, 12):
            d.polygon([(x - 2, y), (x, y - 3), (x + 2, y), (x, y + 3)], GOLD, LEAD)
    return finish(im, "dawn")


@lru_cache(None)
def night():
    im = Image.new("RGB", (48, 144), LEAD)
    d = ImageDraw.Draw(im)
    lattice(d, 48, 144, 6, ["#1b3974", "#275aa4", "#3d386d", "#226f90", "#2b4381"])
    for a, c in ((1, LEAD), (3, MINT), (4, LEAD)):
        d.rectangle((a, a, 47 - a, 143 - a), outline=c)
    d.polygon([(7, 86), (7, 32), (24, 9), (40, 32), (40, 86), (24, 106)], "#15406e", LEAD, 2)
    for i in range(7):
        x = 7 + 5 * i
        d.line((x, 40, 24, 90), LEAD)
    d.ellipse((9, 25, 39, 55), MINT, LEAD)
    d.ellipse((11, 27, 37, 53), "#222862", LEAD)
    crescent(d, 24, 40, 12, "#222862")
    for x, y in [(15, 54), (26, 16), (24, 86), (23, 60), (34, 80), (12, 91), (37, 102), (12, 115)]:
        star(d, x, y, 2, 4, PALE)
    raven(d, 24, 71)
    for i, x in enumerate((12, 35, 24)):
        y = 114 if i < 2 else 103
        d.rectangle((x - 6, y, x + 6, 137), "#374590", LEAD, 2)
        d.polygon([(x - 7, y + 1), (x, y - 11), (x + 7, y + 1)], LEAD)
        d.line((x - 6, y, x, y - 11, x + 6, y), ICE)
        for k in (-2, 2):
            d.rectangle((x + k - 1, y + 4, x + k + 1, y + 14), GOLD, LEAD)
    return finish(im, "dusk")


def glass_panel(key, w, h):
    _, name, x, y, side = key.split("_")
    im = rose() if name == "rose" else night()
    # X increases from right to left when the observer stands north of the glass.
    x, y = int(x) * 48, im.height - 48 * (int(y) + 1)
    part = im.crop((x, y, x + 48, y + 48))
    if side == "n":
        part = ImageOps.mirror(part)
    return part.resize((w, h), Image.Resampling.NEAREST)


def fabric(day, w, h):
    rng = Random((w << 12) + h)
    im = Image.new("RGB", (w, h))
    pix = im.load()
    rgb = (142, 30, 46) if day else (32, 57, 113)
    for y in range(h):
        for x in range(w):
            strength = 0.88 + 0.16 * cos(0.32 * x) + rng.uniform(-0.06, 0.08)
            if (x + y) % 5 == 0:
                strength -= 0.08
            pix[x, y] = tuple(int(c * strength) for c in rgb)
    return im


@lru_cache(None)
def hanging(day):
    im = fabric(day, 40, 80)
    d = ImageDraw.Draw(im)
    edge, light = (HONEY, GOLD) if day else (STEEL, MINT)
    # The hems are woven before the cloth is divided into separate rigid folds.
    for s in (-1, 1):
        for i, col in enumerate((INK, light, edge, INK)):
            x = i if s < 0 else 39 - i
            d.line((x, 0, x, 79), col)
        for j in range(5, 63, 9):
            star(d, 20 + s * 14, j, 1, 2, light)
    for add, col in [(0, INK), (1, light), (2, edge), (3, INK)]:
        d.line((4, 7 + add, 20, 13 + add, 35, 7 + add), col, 1)
        d.line((4, 52 + add, 20, 63 + add, 35, 52 + add), col, 1)
    for x in (11, 20, 29):
        star(d, x, 6, 2, 3, light)
    if day:
        sun(d, 20, 28, 12, 8)
        castle(d, 20, 49)
    else:
        crescent(d, 19, 25, 9, "#1e366e")
        raven(d, 20, 41)
    star(d, 20, 70, 3, 5, light)
    return im


def pennon(key, w, h):
    _, name, l, r, b = key.split("_")
    # UV islands cover consecutive bands of a single cartoon.
    panel = hanging(name == "dawn").crop((int(l), 0, int(r), int(b)))
    return panel.resize((w, h), Image.Resampling.NEAREST)


def device(key, w, h):
    day = key.endswith("dawn")
    im = fabric(day, 32, 32)
    d = ImageDraw.Draw(im)
    line = GOLD if day else MINT
    for a, c in [(0, INK), (1, line), (2, INK)]:
        d.rectangle((a, a, 31 - a, 31 - a), outline=c)
    if day:
        sun(d, 16, 11, 8, 8)
        castle(d, 16, 27)
    else:
        crescent(d, 16, 9, 6, "#1c3968")
        raven(d, 16, 18)
    return im.resize((w, h), Image.Resampling.NEAREST)
