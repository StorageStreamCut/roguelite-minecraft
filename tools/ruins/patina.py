"""Original pixel materials. Values go from occlusion to chipped edge, with cool half tones."""

from math import cos, sin
from random import Random

from illumination import miniature
from PIL import Image, ImageColor, ImageDraw
from stonepaint import paint as citadel_paint

RAMPS = {
    # Old marble, wet limestone, blue granite, soot and bone.
    "ivory": "393344 514856 726468 90817b b09f8b ccbea4 e7dcbe fff4d9",
    "grey": "191a27 302d3c 454353 555968 6b727b 889698 acb8ad d6d8be",
    "rain": "121421 212330 313442 404656 545e6d 737f87 91a49d c0cbb6",
    "coal": "090d18 121520 1c1e2d 282936 353848 4c5265 626d7a 99aba9",
    "bone": "342331 574042 795d50 a18468 c7a579 e7ca93 f6e2b4 fff6d8",
    "lichen": "19202a 233334 354641 4c5d4c 69775b 8b9063 abb079 ddd49c",
    # Metals and encrusted copper.
    "gilt": "2f1e28 4d2e29 6b402d 915932 b57c41 d79e51 f1cb7c fff0b2",
    "green": "122028 172e35 204047 2d5859 3d7771 62a690 89cab0 c9f3cb",
    "mail": "12111e 211e2a 302d3b 43404e 5d5c68 797e88 a5aaac cddbd1",
    "tin": "181a2c 2e3046 40435c 575f74 75869a a2b6bf d4ded5 fdfae3",
    "rust": "231722 39212a 542d2a 743e2d 995333 b17242 c59457 dfbe7a",
    # Timbers, wax and fabrics.
    "oak": "231723 39212a 4f2c2a 683f31 8a5439 a8724f c59a6c e5bd7b",
    "char": "110f19 251820 36232b 4a3031 62423c 84604d a17c59 c8a678",
    "rope": "2d1f24 462e2a 6a4836 8a6142 ae8759 d0a667 e7c284 f8e1ae",
    "ox": "1f0f1f 391324 59182b 7e2032 a4333e c14e45 e37754 f9b675",
    "pine": "091720 0f252d 12363b 174b4b 24625b 428575 77a68a a6c498",
    "linen": "302130 473341 61474a 826353 9e8064 c6a172 e8bf86 ffdeaa",
    "wax": "654135 8b5d41 ad7b4c c69158 dca86a f0ce88 ffe4b0 fff7d9",
    "aqua": "10232f 16434a 1c6265 298a82 4bbbb0 7decd2 bcffe3 f0fff6",
    "soul": "185f6a 218d88 26aba1 41d6bd 7fefd4 a8ffe9 e6ffeb ffffff",
    "coalred": "3c1020 751b26 9e2127 cc3a25 ee672a ffaa38 ffdf84 fffaca",
}
R = {k: [ImageColor.getrgb("#" + c) for c in colors.split()] for k, colors in RAMPS.items()}
ROCK = {"ivory", "grey", "rain", "coal", "bone", "lichen"}
METAL = {"gilt", "green", "mail", "tin", "rust"}
WOOD = {"oak", "char", "rope"}
CLOTH = {"ox", "pine", "linen"}


def paint(key, w, h, v=0):
    base, _, pattern = key.partition(".")
    if base not in R:
        return citadel_paint(key, w, h, v)
    ramp = R[base]
    rng = Random(f"Ashen court/{key}/{v}/{w}/{h}")
    im = Image.new("RGB", (w, h))
    put = im.load()
    draw = ImageDraw.Draw(im)
    m = min(w, h)
    off = rng.randint(0, 16)
    grain = [rng.choice([-1, 0, 0, 1]) for _ in range(m + 16)]
    for y in range(h):
        for x in range(w):
            a, b = (x, y) if w >= h else (y, x)
            t = b / m
            noise = rng.random()
            n = 3 + (noise > 0.935) - (noise < 0.055)
            if base in ROCK:
                # Broad wet veins under small patches of broken grain.
                n += round(
                    0.46 * cos(x * 0.23 - y * 0.31 + off)
                    + 0.36 * sin(y * 0.51 + x * 0.2)
                    + 0.33 * cos(x * 0.5 + y * 0.73)
                )
                if (x + 2 * y + int(3 * cos(0.33 * x))) % 25 < 2:
                    n -= int(noise < 0.52)
                if base in ("bone", "ivory"):
                    n += 1
            elif base in METAL:
                n += 2 if t < 0.21 else 1 if t < 0.55 else -1 if t > 0.82 else 0
                streak = (a + b // 2 + off) % 21
                n += (streak in (1, 2, 3)) + (streak == 2) - (streak in (6, 7, 8))
                if base == "tin":
                    n += 1
            elif base in WOOD:
                knots = 0.83 * sin(0.18 * a + b * 0.04) + 0.64 * cos(0.08 * a + b * 0.36)
                n += grain[int(5 + b + knots)]
                n += (cos(2 * b + knots) > 0.6) - (cos(2 * b + knots) < -0.45)
                if base == "rope":
                    n += 1 if (a + b // 2) % 4 < 2 else -1
            elif base in CLOTH:
                n += round(0.9 * cos(0.59 * x + 0.023 * y) + 0.44 * sin(0.31 * x - 0.04 * y))
                n -= int((x + 2 * y) % 7 == 0)
            elif base == "wax":
                n += round(1.3 * sin(3.14 * x / w) + 0.5 - y / h)
            elif base in ("aqua", "soul", "coalred"):
                n += 1 + (x < w * 0.43) + (y < h * 0.51) - 2 * (x / w + y / h > 1.48)
                if int((x + y) * 3 / m) in (1, 4):
                    n += 1
            put[x, y] = ramp[max(0, min(7, n))]
    if base in ROCK:
        for _ in range(w * h // 39):
            x, y = rng.randrange(w), rng.randrange(h)
            draw.line((x, y, x + rng.randrange(1, 4), y), ramp[rng.choice([2, 2, 5])])
            draw.point((x, y + 1), ramp[4])
        if m > 8:
            for _ in range(1 + w * h // 720):
                x, y = rng.randrange(1, w - 1), rng.randrange(h // 2)
                for j in range(rng.randint(3, max(4, int(h * 0.72)))):
                    draw.point((x + 1, y), ramp[5])
                    draw.point((x, y), ramp[1 if j < 5 else 2])
                    x += rng.choice([-1, -1, 0, 0, 1])
                    y += 1
            if base in ("rain", "grey", "lichen"):
                for _ in range(w * h // 145):
                    x, y = rng.randrange(w), rng.randrange(h)
                    for _ in range(9):
                        draw.point((x, y), R["lichen"][rng.randint(2, 5)])
                        x += rng.choice([-1, 0, 1])
                        y += rng.choice([-1, 0, 0, 1])
    if base in ("mail", "gilt", "green", "rust") and m >= 5:
        for _ in range(1 + w * h // 72):
            x, y = rng.randrange(w), rng.randrange(h)
            r = R["rust" if base in ("mail", "rust") else "green"]
            for j in range(4):
                draw.point((x, y), r[rng.randrange(2, 5)])
                x += rng.choice([0, 1])
                y += rng.choice([-1, 0, 1])
    if m >= 3 and base not in ("soul", "coalred"):
        # A directional bevel, occasionally interrupted by a nick down to bare stone.
        draw.line((0, h - 1, w - 1, h - 1, w - 1, 0), ramp[1])
        edge = 5 if base in ROCK or base in WOOD else 6
        draw.line((0, h - 2, 0, 0, w - 2, 0), ramp[edge])
        for _ in range((w + h) // 18):
            x, y = rng.randrange(w), rng.choice([0, h - 1])
            draw.point((x, y), ramp[2])
            if m > 7:
                draw.point((x + 1, y), ramp[edge])
    if pattern:
        miniature(im, pattern, R, rng, base)
    return im
