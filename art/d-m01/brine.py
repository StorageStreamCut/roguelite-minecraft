"""D-M01 · hand-drawn trims and seeded wool, water marks, oxides and pitted metal."""

from math import cos, sin
from random import Random
from PIL import Image, ImageDraw

COLORS = dict(ash='898981', slate='606669', twill='505354', soot='373a3c', braid='a58b60',
              tar='262429', hide='48322c', bark='774e36', brass='997045', gold='c39654',
              iron='414449', steel='676963', wrap='928673', bone='829083', void='181723', frost='8efff5')
METAL = {'iron', 'steel', 'brass', 'gold'}
CLOTH = {'ash', 'slate', 'twill', 'soot', 'wrap', 'braid'}


def tile(key, width, height, face, motif, seed):
    rng = Random(seed)
    w, h = width, height
    image = Image.new('RGB', (w, h))
    base = bytes.fromhex(COLORS[key])
    phase = rng.random() * 6
    wet = [rng.uniform(-.042, .042) for _ in range((w + 2) // 3)]
    oxide = {(x, y): rng.random() for x in range(w // 3 + 1) for y in range(h // 4 + 1)}
    metal = key in METAL
    cloth = key in CLOTH
    leather = key in ('bark', 'hide', 'tar')
    for y in range(h):
        for x in range(w):
            u, v = (x + .5) / w, (y + .5) / h
            edge = min(x, w - 1 - x, y, h - 1 - y)
            value = rng.gauss(0, 4.8) + (7 if face == 'up' else -12 if face == 'down' else 0)
            value += 10 * (.55 - v) + 2.2 * sin(1.7 * x + y * .4)
            rgb = list(base)
            patch = oxide[x // 3, y // 4]
            if cloth:
                # Narrow highlights on the ridges of hanging folds, deeper at the waterline.
                p = phase + x * .51 + sin(v * 5 + phase) * .56 + 1.52 * v * cos(phase + x * .28)
                value += (8 * cos(p) - 4 * cos(p * 2) + 4 * sin(x * .2 + phase)) * (.53 + v)
                value += 5 * sin(.66 * y + .12 * x + 1.5 * cos(x * .25)) + ((y - x) % 3 - 1) * 3
                if edge == 0:
                    value += 9 if x == 0 or y == 0 else -14
                if motif == 'tide':
                    line = .59 + .085 * cos(phase + 8 * u) + wet[x // 3]
                    if v > line:
                        rgb = [r * k for r, k in zip(rgb, (.55, .65, .66))]
                        value += 6 * cos(x * 1.36) + (12 if v > .94 else 0)
                    if abs(v - line) < .036:
                        value += rng.uniform(9, 37)
            if leather:
                value += 6 * cos(phase + .18 * x + .52 * y) + 11 * (patch - .5)
                value -= 9 * (edge < 2)
                if edge == 0 and rng.random() < .7:
                    value += 25
            if metal:
                value += 15 * sin(v * 6 + phase) + 6 * sin(x * .23 + y * .45)
                if patch < .25 or rng.random() < .07:
                    rgb = (103, 55, 33) if key in ('iron', 'steel') else (61, 95, 82)
                    value -= 9
                if edge == 0:
                    value += rng.uniform(23, 65) if x == 0 or y == 0 else -20
                elif edge == 1:
                    value -= 17
            if key == 'bone':
                value += 12 * cos(x * .85 + v * 2 + phase) + 22 * (patch - .5)
                if edge == 0:
                    value -= 17
            image.putpixel((x, y), tuple(max(5, min(255, round(r + value))) for r in rgb))
    d = ImageDraw.Draw(image)
    shadow, light, stain, brass = '#271f20', '#cfb98d', '#563022', '#b28451'

    def line(points, color, size=1):
        d.line([(round(a * (w - 1)), round(b * (h - 1))) for a, b in points], fill=color, width=size)

    def stud(x, y, radius=1):
        a, b = round(x * (w - 1)), round(y * (h - 1))
        d.rectangle((a - radius, b - radius, a + radius, b + radius), shadow)
        d.point((a, b), light)
        d.point((a, b + 1), brass)

    if motif in ('seam', 'harness', 'rim', 'sole', 'tide') and min(w, h) >= 5:
        cross = w >= h or motif in ('rim', 'sole', 'tide')
        length, size = (w, h) if cross else (h, w)
        for a in ([size - 3] if motif in ('rim', 'sole', 'tide') else [1, size - 2]):
            for i in range(length):
                if rng.random() > .12:
                    d.point((i, a) if cross else (a, i), shadow if motif != 'tide' else '#474c48')
                if i % 4 in (0, 1) and rng.random() > .17:
                    b = a - 1 if a > 1 else a + 1
                    d.point((i, b) if cross else (b, i), '#b59870' if leather else '#a6a797')
    if motif == 'harness' and max(w, h) > 12:
        for t in (.17, .79):
            stud(t, .5) if w > h else stud(.5, t)
    if motif == 'gate':
        # Faded embroidery of a portcullis; negative keyhole at the centre.
        for thick, ink in [(4, '#302724'), (2, '#ab8755')]:
            line([(.29, .42), (.5, .22), (.71, .42), (.71, .75), (.5, .94), (.29, .75), (.29, .42)], ink, thick)
            for a in (.37, .5, .63):
                line([(a, .4), (a, .76)], ink, thick)
            for b in (.47, .63):
                line([(.32, b), (.68, b)], ink, thick)
        d.ellipse((w * .41, h * .4, w * .58, h * .61), fill=shadow, outline=light)
        line([(.5, .57), (.5, .73)], shadow, 5)
        for i in range(w * h // 15):
            d.point((rng.randrange(w), rng.randrange(h)), '#525558')
    if motif == 'plate':
        d.rectangle((2, 2, w - 3, h - 3), fill=shadow, outline='#dab976')
        line([(.1, .5), (.64, .5)], brass, 2)
    if motif == 'lock':
        d.ellipse((w * .3, h * .2, w * .7, h * .56), fill=shadow)
        line([(.5, .45), (.5, .82)], shadow, 2)
    if motif in ('buttons', 'flap'):
        line([(.12, .56), (.5, .84), (.88, .56)] if motif == 'flap' else [(.5, 0), (.5, 1)], shadow, 2)
        for b in ([.77] if motif == 'flap' else [.15, .38, .61, .84]):
            stud(.5, b)
    if motif == 'rivets':
        for a in (.17, .5, .83):
            stud(a, .47)
    if motif == 'tally':
        for a in (.26, .47, .68):
            line([(a, .19), (a, .72)], brass, 2)
        line([(.1, .7), (.86, .28)], light)
    if motif == 'lacing':
        for i in range(4):
            for s in (-1, 1):
                line([(.5 + s * .24, .16 + i * .17), (.5 - s * .24, .33 + i * .17)], '#936442', 2)
                stud(.5 + s * .24, .16 + i * .17)
    if motif == 'wind':
        for i in range(4):
            line([(0, i * .34), (1, i * .34 - .31)], '#645544', 2)
            line([(0, i * .34 + .07), (1, i * .34 - .24)], '#baa98c')
    if motif == 'face':
        for s in (-1, 1):
            p = .5 + s * .2
            d.ellipse(((p - .18) * w, .2 * h, (p + .18) * w, .5 * h), fill='#0c151b', outline='#333537')
            line([(p, .39), (p + s * .035, .64)], '#4b756e', 2)
            line([(p + s * .04, .45), (p + s * .06, .72)], '#33413e')
    if motif == 'eye':
        line([(.24, .21), (.85, .21)], '#e4ffff', 2)
    if motif == 'nail':
        d.rectangle((1, h - 4, w - 2, h - 2), '#b9baa0')
    if motif == 'knuckle':
        for p in (.19, .49, .8):
            line([(p, .38), (p, .8)], '#565349')
    if metal or leather or cloth:
        for _ in range(int(w * h / 105)):
            x, y = rng.randrange(w), rng.randrange(h)
            n = rng.randrange(1, 5)
            if cloth:
                d.line((x, y, x - 1, y + n), '#494540' if rng.random() < .66 else '#9c9888')
            else:
                d.line((x, y, x + n, y - 1), rng.choice((light, stain, shadow)))
    return image


def paint(f):
    # Faces are independent, including the back of the apron and both sides of the hood.
    for density in range(72, 39, -1):
        patches = []
        for i, (_, label, _, color, motifs, box) in enumerate(f.parts):
            x, y, z = box['size']
            for face, a, b in zip(('north', 'south', 'east', 'west', 'up', 'down'),
                                  (x, x, z, z, x, x), (y, y, y, y, z, z)):
                motif = motifs.get(face, motifs.get('around') if face not in ('up', 'down') else None)
                k = density * (.122 if color in METAL or motif in ('face', 'gate') else .1)
                patches.append((max(3, round(a * k)), max(3, round(b * k)), color, face, motif,
                                f'{i}:{label}:{face}', box['uv']))
        x = y = row = 0
        places = []
        for patch in sorted(patches, key=lambda p: (-p[1], -p[0])):
            width, height = patch[:2]
            if x + width + 2 > 512:
                y += row
                x = row = 0
            row = max(row, height + 2)
            places.append((x + 1, y + 1, patch))
            x += width + 2
        if y + row <= 512:
            break
    assert y + row <= 512
    atlas = Image.new('RGB', (512, 512), '#191922')
    for x, y, (w, h, key, face, motif, seed, uv) in places:
        image = tile(key, w, h, face, motif, seed)
        for i in (-1, 1, 0):
            for j in (-1, 1, 0):
                atlas.paste(image, (x + i, y + j))
        uv[face] = [x, y, x + w, y + h]
    print(len(places), 'faces;', density / 10, 'px/u;', sum(p[0] * p[1] for p in patches), 'texels')
    return atlas
