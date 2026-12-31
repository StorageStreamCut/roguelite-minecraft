"""Hand-picked colour ramps, carved bands, stone, metal and dyed wool."""

from math import sin, cos
from random import Random
from PIL import Image, ImageDraw, ImageColor

from pigments import paint as old_paint
from painted_glass import glass_panel, device, pennon

# Stone shadows are violet-blue. Toffee edge lights keep the warm stone distinct at dusk.
PALETTE = {
    "slate": "141725 242839 35394d 424b60 535e72 6d7990 9ba6b7 c4cfdb",
    "basalt": "101320 1b1e2b 262a3b 30374a 414b5b 596479 7d8c99 a2b7c1",
    "ash": "272037 383249 484863 5b5e76 767e8c 959ca2 b9bfb9 e5dfc8",
    "chalk": "322536 493c4b 695a5f 8a7b73 a99e8d c7b899 ddd3b6 fff0cd",
    "pale": "3d3040 56485b 735e67 938075 b8a18a d8c39c f4e2af fff3d3",
    "jet": "0d0e19 141723 1d1c2a 262836 32364b 4a5067 6f788c 949ab0",
    "brass": "351727 55282a 793a2d a05831 c48038 e0ad53 f4d474 fff0a4",
    "silver": "19203b 2c334a 404e69 586c86 7a93ac 9fbcd0 cbe3e7 fffff0",
    "red": "290f23 47142b 631c31 852238 a73340 c64949 e37457 ffa77a",
    "blue": "10142e 141c42 1c2a5a 25417c 365595 4d72ad 759bc5 bad5d7",
    "merlot": "1d111f 311728 4a1f2c 672932 86352f a74b35 ca7744 e19856",
    "ebony": "15121e 281d2a 382432 4b2b30 653b35 814f40 a27150 d19469",
    "corsage": "1e1122 301e32 4e2c43 743342 9f4447 c76a56 eb9174 f7b793",
    "lapis": "0d1130 15215e 213887 2456a2 2f83bb 37bbd3 73e3e1 cffff0",
    "ruby": "300e24 531028 81143c aa1e46 d73542 ec6541 ff965b ffe4a2",
    "aurora": "13224f 1d458f 2775c7 32b9e8 53efff b5ffff e2fdff ffffff",
    "sunfire": "ae2817 e84e18 fc7c18 ffad29 ffd94d fff585 fffff2 ffffff",
}
PALETTE = {k: [ImageColor.getrgb("#" + x) for x in row.split()] for k, row in PALETTE.items()}


def paint(key, w, h, v=0):
    if key.startswith("vit_"):
        return glass_panel(key, w, h)
    if key.startswith("weave_"):
        return pennon(key, w, h)
    if key.startswith("blazon_"):
        return device(key, w, h)
    base = key.split(".")[0]
    if base not in PALETTE:
        return old_paint(key, w, h, v)
    ramp = PALETTE[base]
    rng = Random(f"vesper/{key}/{v}/{w}/{h}")
    image = Image.new("RGB", (w, h))
    pix = image.load()
    draw = ImageDraw.Draw(image)
    stone = base in ("basalt", "ash", "slate", "chalk", "pale", "jet")
    metal = base in ("brass", "silver")
    cloth = base in ("red", "blue")
    wood = base in ("merlot", "ebony", "corsage")
    crystal = base in ("ruby", "lapis")
    flame = base in ("aurora", "sunfire")
    tracks = [rng.choice([-1, 0, 0, 0, 1]) for _ in range(max(w, h) + 8)]

    def val(n):
        return ramp[max(0, min(7, n))]

    def spot():
        return rng.randrange(w), rng.randrange(h)

    for y in range(h):
        for x in range(w):
            a, b = (x, y) if w >= h else (y, x)
            t = b / min(w, h)
            n = 3 + rng.choice([0] * 11 + [1, -1])
            if stone:
                n += int((sin(0.39 * x + 0.28 * y) + cos(0.57 * y - 0.12 * x) + sin(x * 0.14 - y * 0.19)) * 0.53)
                if (y + x // 4) % 11 == 1 and rng.random() < 0.25:
                    n -= 1
            if metal:
                n += 2 if t < 0.24 else -1 if t > 0.7 else 1
                if (a + b // 2) % 19 in (2, 3, 4):
                    n += 1
                if (a + b // 2) % 21 in (8, 9):
                    n -= 1
            if cloth:
                n += int((cos(x * 0.5) + cos(0.8 * x + 0.2 * y)) * 0.65)
                if (x + y) % 5 == 0:
                    n -= 1
            if wood:
                wave = 2 * sin(a * 0.095 + b * 0.074) + 0.54 * cos(a * 0.37 + 0.26 * b)
                n += tracks[int(3 + b + wave)]
                n += -1 if sin(2.4 * b + wave) > 0.76 else 0
            if crystal:
                n += 1 + (x < w * 0.45) + (y < h * 0.4) - 2 * (x / w + y / h > 1.3)
                if x + y in range(int(0.34 * min(h, w)), int(0.5 * min(h, w)) + 1):
                    n = 7
            if flame:
                g = abs(x / w - 0.5) * 0.8 + abs(y / h - 0.42) * 0.76
                n = rng.choice([5, 6, 6, 6]) - int(g * 7) + int(sin(x + y * 0.55) > 0.7)
            pix[x, y] = val(n)
    if stone:
        for i in range(w * h // 34):
            x, y = spot()
            a = rng.choice([-1, -1, 1, 1, 1, 2])
            draw.line((x, y, x + rng.randrange(1, 4), y), val(3 + a))
            if a < 0:
                draw.point((x, y + 1), val(5))
        if min(w, h) > 10:
            for i in range(1 + w * h // 850):
                x, y = spot()
                for j in range(rng.randint(2, min(10, h))):
                    draw.point((x, y), val(1))
                    if j % 2 == 0:
                        draw.point((x + 1, y), val(5))
                    x += rng.choice((-1, 0, 0, 1, 1))
                    y += 1
    if ".frieze" in key and min(w, h) >= 4:
        g = PALETTE["silver" if base == "blue" else "brass"]
        k = h // 2
        for x in range(0, w, 8):
            draw.line((x, k, x + 3, k - 2, x + 6, k, x + 3, k + 2, x, k), g[4])
            draw.point((x + 3, k), g[7])
    if ".bars" in key and min(w, h) > 3:
        for x in range(w // 2 % 7, w, 7):
            draw.line((x, 0, x, h), val(1))
            draw.line((x + 1, 0, x + 1, h), val(5))
    # Carved highlights and darker joints survive the first mip levels.
    if min(w, h) >= 3 and not cloth:
        lo, hi = (1, 5) if stone or wood else (1, 6)
        draw.line((0, h - 1, w - 1, h - 1, w - 1, 0), val(lo))
        draw.line((0, h - 2, 0, 0, w - 2, 0), val(hi))
        if min(w, h) > 10 and stone:
            for _ in range(1 + (h + w) // 22):
                x = rng.randint(1, w - 2)
                draw.line((x, 0, min(w - 1, x + 1), 0), val(2))
                draw.point((x, 1), val(5))
    return image
