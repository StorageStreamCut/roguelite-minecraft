"""Original pixel materials for the Copper Star workshop. No input textures."""
from math import hypot, sin
from random import Random
from PIL import Image, ImageDraw, ImageColor

# Hand ramps, darkest to brightest. The bottom two shades share violet shadows.
RAMPS = {
    "oak":      "402432 60302a 813f29 9f552d b66e39 d08b49 e9aa5d",
    "pine":     "542d29 793e2c 975632 b36a38 c78043 dea25a f3c47b",
    "walnut":   "271c2a 3d2429 562e26 6d3b2b 844a30 a3663a c38952",
    "bog":      "1b1622 291e27 392630 482e30 583637 764535 955737",
    "inlay":    "16252b 19383d 205054 266361 357870 529589 7ab5a0",
    "oxblood":  "34192a 521e30 742432 942e35 af4036 c45c42 e38055",
    "leather":  "351623 52212c 772b2e 913732 a84837 be5a41 dc8654",
    "cloth":    "101d2d 152e3f 1b4250 205a62 287575 3e8b81 65ab93",
    "linen":    "605044 8e795d ad956c cdb881 e1cd91 eddfa8 f9efcb",
    "iron":     "131521 202232 2c3041 3a4050 4c5766 687686 929eaa",
    "steel":    "263040 404c63 61728a 8297a9 a7bbc7 c4d6d5 e6f0e2",
    "gold":     "54292a 844327 a05a28 c58636 e3aa4d f7d471 ffe9a6",
    "bronze":   "39232b 573024 794126 97572f b6793e d49650 e9b766",
    "pewter":   "292637 424356 5b5e66 7f807b 989b92 b9bba5 dcdac3",
    "aqua":     "10232e 123843 13545c 1a7375 319385 60b5a1 9ddabe",
    "garnet":   "321024 51132e 8c1f37 b83741 e15149 ff9363 ffe094",
    "ceramic":  "5b4751 796367 a48875 c7a579 ddc28e f1dca7 fff1cf",
    "wax":      "734030 a0673d bb8951 dcb872 edd390 ffe6ac fff2cc",
    "foam":     "906542 ab854b d4a859 ecc875 f5df95 ffedba fff8dd",
    "ember":    "8a2318 c4421b f9781b ffa726 ffd449 fff193 fffddd",
    "wick":     "160f1c 201520 2c1822 402121 663121 993e1c f58324",
    "wine":     "250f1e 451328 641432 851735 ae2341 de4148 f57b62",
    "broth":    "522125 7e3020 973819 b34b1b d36328 e68038 f1a443",
    "bread":    "7b3b20 98461e b85d25 d37b2b e6973b f9b84e ffe28b",
    "sage":     "253123 3c4625 56632d 737b32 989739 b1b34d d1cf68",
}
RAMPS = {key: [ImageColor.getrgb("#" + c) for c in value.split()] for key, value in RAMPS.items()}
SPECIAL = {"runner", "napkin", "crest", "saddle", "knot", "bar", "etched", "rim",
           "flame", "glass", "stew", "fuller", "tavern", "armoury", "loaf", "plate",
           "shield", "gilt", "ale", "rosette", "cut", "binding", "pommel", "scales"}
WOOD = {"oak", "pine", "walnut", "bog", "oxblood", "inlay"}
METAL = {"gold", "iron", "bronze", "pewter", "steel", "aqua", "garnet", "ceramic"}


def paint(key, w, h, variation):
    """Paint one UV island at its final pixel density. The seed belongs to this cut."""
    r = Random(f"copperstar/{key}:{w}x{h}:{variation}")
    base = {
        "runner": "cloth", "napkin": "linen", "saddle": "leather", "knot": "walnut",
        "crest": "inlay", "bar": "inlay", "flame": "ember", "glass": "ember",
        "tavern": "inlay", "armoury": "oxblood", "stew": "broth", "loaf": "bread",
        "etched": "bronze", "rim": "ceramic", "plate": "ceramic", "shield": "inlay",
        "fuller": "steel", "gilt": "gold", "ale": "oak", "rosette": "gold",
        "cut": "pine", "binding": "leather", "pommel": "garnet", "scales": "iron",
    }.get(key, key)
    ramp = RAMPS[base]
    image = Image.new("RGB", (w, h))
    px = image.load()
    d = ImageDraw.Draw(image)
    x1, y1 = w - 1, h - 1
    cx, cy = x1 // 2, y1 // 2
    vertical = h > w
    length, width = (h, w) if vertical else (w, h)
    rings = [r.choice([-1, 0, 0, 0, 0, 1]) for _ in range(width + 8)]
    mx, my = r.randrange(length), r.randrange(width)
    for y in range(h):
        for x in range(w):
            a, b = (y, x) if vertical else (x, y)
            shade = 3 + r.choice((0,) * 14 + (1, -1))
            if base in WOOD:
                bend = sin(a * .21 + variation) * .63 + sin(a * .08 + b * .27) * .82
                rr = hypot((a - mx) * .45, b - my)
                if width > 6 and rr < 3.5:
                    shade = (0, 2, 4, 2)[int(rr)]
                else:
                    shade += rings[int(4 + b + bend)]
                    if sin(b * 2.67 + bend + a * .04) > .84:
                        shade -= 1
            if base in METAL:
                shade += (1 if b < width * .36 else -1 if b > width * .72 else 0)
                if (a + b // 2 + variation) % 17 in (2, 3):
                    shade += 1
                if base == "aqua" and (x + 1) % 7 == 0:
                    shade += 1
            if base in ("cloth", "linen") and (x + y) % 4 == 1:
                shade -= 1
            if base == "leather" and min(x, y, x1 - x, y1 - y) < 2:
                shade -= 1
            if base == "wax":
                shade += (1 if y < h * .33 or x == w // 3 else 0)
            if base == "foam":
                shade = r.choice((4, 4, 5, 5, 6)) - (1 if y > .72*h else 0)
            if key == "flame":
                shade = 2 + int(3.9*y / h) + (abs(x - cx) <= .24*w)
            if key == "glass":
                shade = 2 + round(3 * (1 - abs(x - x1/2)/w - abs(y - y1/2)/h))
                shade += r.choice((0, 0, 0, 1))
            if key == "fuller":
                shade = (6, 4, 3, 1, 2, 4, 5, 6)[x * 8 // w] + (y % 9 == 2)
            if key == "binding":
                shade -= 2 if (x + y * 2) % 7 < 2 else 0
            if key == "cut":
                shade = 3 + (int(hypot(x - mx, y - my)) % 3 == 2)
            if key not in {"flame", "fuller"}:
                if y == y1 and h > 2 or x == x1 and w > 2:
                    shade -= 2 if min(h, w) > 4 else 1
                elif y == 0 or x == 0:
                    shade += 1
            px[x, y] = ramp[max(0, min(6, shade))]

    gold, iron, ivory, blue, red = [RAMPS[s] for s in ("gold", "iron", "ceramic", "cloth", "oxblood")]
    def star(u, v, radius, fg, bg):
        for dx, dy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
            d.polygon([(u, v+dy*radius), (u+dx, v+dy),
                       (u+dx*radius, v), (u, v)], fill=fg if dx == dy else bg)
        if radius >= 4:
            for i, j in ((-1,-1), (-1,1), (1,-1), (1,1)):
                d.point((u+i*2, v+j*2), fg)
        d.point((u, v), ivory[6])

    def border(k, color):
        if 2*k < min(w, h):
            d.rectangle([k, k, x1-k, y1-k], outline=color)

    if key in {"runner", "napkin", "saddle"}:
        trim = gold if key != "napkin" else blue
        border(0, ramp[1])
        border(1, trim[4])
        for x in range(3, x1-2, 3):
            for y in (3, y1-3):
                d.line((x, y, x+1, y), fill=trim[5])
        for y in range(3, y1-2, 3):
            for x in (3, x1-3):
                d.line((x, y, x, y+1), fill=trim[5])
        if key == "saddle":
            for y in range(7, h-5, 5):
                for x in range(7+(y % 2)*5, w-5, 10):
                    d.line((x-2,y-2,x+2,y+2), ramp[2])
                    d.line((x-2,y+2,x+2,y-2), ramp[2])
                    d.point((x, y+1), ramp[5])
                    d.point((x, y), ramp[0])
        if key == "runner" and w > 10:
            for y in range(cy % 12, h, 12):
                if y < 5 or y > h - 6:
                    continue
                d.line([(cx, y-5), (cx+5, y), (cx, y+5), (cx-5, y), (cx, y-5)], blue[5])
                star(cx, y, 3, gold[4], gold[5])
    if key in {"bar", "crest", "shield", "tavern", "armoury"}:
        for i in range(0, w, 7):
            d.line((i, 1, i, y1-1), ramp[1])
            d.line((i+1, 1, i+1, y1-1), ramp[4])
        border(0, ramp[0])
        border(1, gold[3])
        border(2, ramp[1])
        if key in {"crest", "shield", "bar"}:
            size = max(2, min(cx, cy)-3)
            d.line([(cx,cy-size), (cx+size,cy), (cx,cy+size),
                    (cx-size,cy), (cx,cy-size)], gold[4])
            star(cx, cy, max(2, size-2), gold[4], gold[6])
        for k in (-1, 1):
            # Two mirrored ears of barley curving toward the central relief.
            for j in range(0, min(cy, cx-2)):
                x = cx + k * (cx - 3 - int((j - cy * .6)**2 * .04))
                y = cy + cy//2 - j
                if 2 < x < x1-2 and 3 < y < y1-2:
                    d.point((x, y), gold[4])
                    if j % 3 == 0:
                        d.line((x, y, x-k*2, y-2), gold[5])
                        d.point((x+k, y-1), gold[3])
            if key in {"tavern", "armoury"}:
                star(cx+k*(cx-6), 6, 2, gold[4], gold[5])
    if key in {"knot", "etched", "gilt", "rim", "rosette"}:
        bright = blue[3] if key == "rim" else gold[5]
        for i in range(length):
            j = min(width-1, abs((i % 8)-4) * width // 5)
            for s in (j, width-1-j):
                d.point((s, i) if vertical else (i, s), bright)
        if key == "rosette":
            star(cx,cy,max(1,min(cx,cy)),gold[6],gold[2])
    if key == "glass":
        for u in (-w, 0, w):
            d.line((u, cy, u+cx, -2, u+w, cy, u+cx, h+1, u, cy), gold[2])
        border(0, gold[1])
        star(cx, cy, max(1,min(cx,cy)-2), "#fffdd0", "#fff284")
    if key in {"stew", "loaf"}:
        for _ in range(w*h//10):
            x, y = r.randrange(w), r.randrange(h)
            if key == "stew":
                c = r.choice([gold[5], RAMPS["sage"][5], "#9e321b", "#dd5d1c", "#e7b666"])
                d.rectangle([x, y, x+1, y+1], c)
            else:
                d.point((x,y), r.choice((gold[1], ivory[4])))
        if key == "loaf":
            for x in range(2, w, 5):
                d.line((x-1, y1-1, x+1, 1), gold[2], 2)
                d.line((x, y1-1, x+2, 1), ivory[4])
    if key == "plate":
        border(1, blue[2])
        border(2, gold[4])
        star(cx, cy, min(cx,cy)//2, blue[4], blue[3])
    if key == "ale":
        for a in range(0, w, max(3, w//5)):
            d.line((a, 0, a, y1), ramp[1])
            d.line((a+1, 0, a+1, y1), ramp[5])
    if key == "scales":
        for y in range(1, h, 4):
            for x in range(-2+(y//4%2)*3, w, 6):
                d.line((x, y, x+2, y+2, x+3, y+2, x+5, y), iron[1])
                d.line((x+1, y, x+2, y+1, x+3, y+1), iron[5])
    if key == "pommel":
        star(cx, cy, max(cx,cy), red[5], gold[4])
    return image
