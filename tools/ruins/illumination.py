"""An illuminated psalter, two houses and their funerary marks, drawn on the UV islands."""

from PIL import ImageDraw


def insignia(im, subject, ramps, cx, cy, size):
    """Stamp the device in a square of size pixels. Master grid is 32 × 32."""
    draw = ImageDraw.Draw(im)
    gold, pearl, gem = ramps["gilt"], ramps["ivory"], ramps["aqua"]
    shadow = ramps["coal"][0]

    def points(*pts):
        return [(round(cx + (x - 16) * size / 32), round(cy + (y - 16) * size / 32)) for x, y in pts]

    def stroke(color, *pts, width=1):
        draw.line(points(*pts), color, width=max(1, round(width * size / 32)), joint="curve")

    def fill(color, *pts):
        draw.polygon(points(*pts), color)

    def cut(x, y, w, h, color):
        fill(color, (x - w, y), (x, y - h), (x + w, y), (x, y + h))

    if subject == "stag":
        for sign in (-1, 1):

            def m(x, y, sign=sign):
                return 16 + sign * x, y

            # Branching tines behind the forehead and the long dark nose.
            for c, offset, width in ((shadow, 1, 3), (pearl[5], 0, 2)):
                stroke(c, m(3, 17 + offset), m(10, 10 + offset), m(10, 4 + offset), m(8, 2 + offset), width=width)
                stroke(c, m(9, 11 + offset), m(14, 8 + offset), m(14, 4 + offset), width=width)
                stroke(c, m(6, 14 + offset), m(5, 9 + offset), m(6, 6 + offset), width=width)
            stroke(pearl[7], m(4, 15), m(10, 9), m(10, 5))
            fill(pearl[5], m(4, 16), m(12, 14), m(9, 18), m(4, 19))
            fill(shadow, m(7, 17), m(10, 15), m(8, 17))
            fill(pearl[6 if sign < 0 else 4], m(0, 13), m(5, 16), m(6, 20), m(3, 24), m(2, 29), m(0, 30))
            stroke(shadow, m(1, 22), m(4, 19), m(5, 19), width=2)
            stroke(gem[4], m(2, 21), m(4, 20))
            stroke(pearl[7], m(0, 19), m(1, 26))
        cut(16, 7, 2, 4, gold[6])
        cut(16, 17, 2, 3, gold[2])
        cut(16, 17, 1, 2, gem[5])
        stroke(shadow, (15, 28), (17, 28), width=2)
    elif subject == "crown":
        fill(shadow, (2, 9), (10, 15), (16, 5), (21, 15), (30, 8), (26, 24), (7, 24))
        for s in (-1, 1):

            def m(x, y, s=s):
                return 16 + s * x, y

            fill(gold[5], m(2, 20), m(8, 20), m(11, 14), m(6, 17), m(1, 8), m(0, 12), m(3, 15), m(1, 17))
            fill(gold[6], m(6, 17), m(13, 10), m(10, 20), m(7, 20))
            stroke(gold[7], m(11, 16), m(13, 10), m(7, 15))
            stroke(gold[5], m(2, 22), m(10, 22), width=2)
            stroke(gold[7], m(2, 21), m(10, 21))
            stroke(gold[4], m(5, 25), m(5, 27))
            cut(*m(13, 7), 1.6, 2, gold[6])
            cut(*m(7, 17), 1, 1, shadow)
        cut(16, 5, 2.3, 4.1, gold[6])
        cut(16, 5, 1, 2, pearl[7])
        stroke(shadow, (14, 9), (17, 14), (14, 18), (17, 23), width=2)
        cut(16, 27, 1.8, 3.6, ramps["coalred"][5])
        cut(16, 27, 1, 1.2, pearl[6])
    elif subject == "skull":
        fill(shadow, (5, 8), (9, 4), (22, 4), (27, 9), (26, 21), (22, 22), (22, 28), (10, 28), (10, 23), (5, 20))
        fill(
            pearl[5], (6, 9), (10, 5), (22, 5), (26, 9), (25, 19), (21, 21), (21, 26), (11, 26), (11, 21), (7, 19)
        )
        stroke(pearl[7], (7, 10), (10, 6), (21, 6))
        for s in (-1, 1):
            cut(16 + 5 * s, 15, 3.9, 3.6, shadow)
            stroke(shadow, (16 + s * 4, 17), (16 + s * 2, 14), width=2)
            stroke(pearl[3], (16 + s * 5, 20), (16 + s * 8, 18))
            stroke(shadow, (16 + s * 2, 23), (16 + s * 2, 27))
        cut(16, 20, 1.5, 2, shadow)
        stroke(shadow, (16, 24), (16, 27))
        stroke(pearl[2], (14, 5), (16, 8), (14, 10), (16, 13))
    elif subject == "sun":
        for k in (3, 5):
            stroke(gold[k], (4, 16), (16, 4), (28, 16), (16, 28), (4, 16), width=6 if k == 3 else 3)
        stroke(gold[6], (16, 0), (16, 32), width=2)
        stroke(gold[6], (1, 16), (31, 16), width=2)
        cut(16, 16, 6, 9, gold[1])
        cut(16, 16, 4, 6, gem[4])
        cut(15, 14, 2, 2, gem[7])
    else:
        raise ValueError(subject)


def miniature(im, pattern, ramps, rng, base):
    w, h = im.size
    draw = ImageDraw.Draw(im)
    cx, cy = w // 2, h // 2
    dark, gold, p = ramps["coal"], ramps["gilt"], ramps[base]
    if pattern in ("stag", "crown"):
        accent = gold if pattern == "crown" else ramps["ivory"]
        for d, col in ((1, dark[0]), (2, accent[4]), (4, accent[3])):
            draw.rectangle((d, d, w - 1 - d, h - 1 - d), outline=col)
        if h > w * 1.35:
            cy = h * 0.43
            for y in (8, h - 9):
                for x in range(cx % 8 + 4, w - 4, 8):
                    draw.line((x, y - 2, x, y + 2), accent[6])
                    draw.line((x - 1, y, x + 1, y), accent[5])
            # Woven chevrons beneath the device.
            for y in (h - 25, h - 21):
                draw.line((5, y, cx, y + 9, w - 6, y), accent[5])
                draw.line((5, y + 1, cx, y + 10, w - 6, y + 1), dark[1])
            for x in (8, w - 9):
                for y in range(14, h - 16, 9):
                    draw.point((x, y), accent[6])
        insignia(im, pattern, ramps, cx, cy, min(w - 7, h - 8))
        for _ in range(w * h // 145):
            x, y = rng.randrange(3, w - 3), rng.randrange(3, h - 3)
            draw.line((x, y, x + 1, y + 1), p[rng.choice([2, 4])])
    elif pattern == "knot":
        for x in range(cx % 10 - 10, w + 1, 10):
            draw.line((x, cy, x + 5, cy - 2, x + 10, cy, x + 5, cy + 2, x, cy), gold[4])
            draw.point((x + 5, cy), gold[7])
    elif pattern in ("seal", "script", "skull"):
        draw.rectangle((1, 1, w - 2, h - 2), outline=p[1])
        draw.rectangle((2, 2, w - 3, h - 3), outline=p[5])
        stop = 5
        if pattern != "script":
            d = min(w - 4, h - 4 if pattern == "skull" else int(h * 0.6))
            insignia(im, "skull" if pattern == "skull" else "crown", ramps, cx, d / 2 + 2, d)
            stop = int(d) + 4
        for y in range(stop, h - 3, 4):
            for x in range(5, w - 6, 4):
                if rng.randrange(7):
                    draw.line((x, y + 2, x, y, x + 2, y + rng.randint(0, 2)), p[1])
                    draw.point((x + 1, y + 2), p[5])
    elif pattern == "glyphs":
        glow = ramps["aqua"]
        # Three successive chisel marks of the lost alphabet.
        for j, shape in enumerate(
            (
                [(-1, -1), (0, 0), (1, -1), (1, 0), (0, 1), (-1, 0), (-1, -1)],
                [(1, 0), (0, -1), (-1, 0), (1, 0), (0, 1)],
                [(-1, 0.8), (0, -1), (1, 0.8), (-1, 0.8), (0, 0)],
            )
        ):
            y = h * (1 + 2 * j) / 6
            r = 0.32 * min(w, h / 3)
            pts = [(round(cx + u * r), round(y + v * r)) for u, v in shape]
            draw.line(pts, dark[0], width=3)
            draw.line(pts, glow[5], width=1)
            draw.point((cx, round(y)), glow[7])
    elif pattern in ("recto", "verso"):
        ink = ramps["ox"][1]
        draw.rectangle((1, 1, w - 2, h - 2), outline=gold[3])
        if pattern == "recto":
            insignia(im, "sun", ramps, cx, h * 0.35, min(w - 3, h * 0.58))
        else:
            draw.rectangle((2, 3, 5, 7), fill=ramps["ox"][4])
            draw.line((3, 4, 4, 4, 4, 6), gold[7])
        for y in range(int(0.67 * h) if pattern == "recto" else 4, h - 2, 3):
            for x in range(7 if y < 9 else 3, w - 3, 2):
                if rng.choice([1, 1, 1, 0]):
                    draw.line((x, y, x + 1, y + rng.randrange(2)), ink)
    elif pattern == "mask":
        for y in range(2, h - 1, 3):
            for x in range(2 + y % 2, w - 1, 3):
                draw.point((x, y), dark[0])
                draw.point((x, y + 1), p[5])
    else:
        raise ValueError(pattern)
