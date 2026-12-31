"""C-R04 / second study. Bind-space box modelling in units of 1/16 block."""

from oaths import art, geo, tex, sub, json, uuid, base64, random, math, Image, ImageDraw

names = ("warrior", "mage")
# base tones for forged iron, hide, linen, wood, quartz, etc.
palette = "101015 24262a 39434c 586575 82909b b5c0c2 352520 654337 925b39 501c22 8a302d 373735 1c1b2b 353247 514763 716080 263941 3c6062 818e85 bfb69d 563529 895938 533774 9266c9 c597ff e9d8ff 875e46 aaa08f 635b54 352b29".split()
(
    void,
    black,
    iron,
    steel,
    edge,
    silver,
    hide,
    leather,
    tan,
    wine,
    red,
    mail,
    night,
    shadow,
    wool,
    fold,
    deep,
    moss,
    sage,
    flax,
    bark,
    grain,
    amethyst,
    quartz,
    violet,
    white,
    skin,
    ash,
    grey,
    brown,
) = range(len(palette))


def texture(parts, rng):
    # Separate islands with padded margins. Edge damage and seams follow actual faces.
    atlas = Image.new("RGB", (512, 512))
    pen = ImageDraw.Draw(atlas)
    x = y = row = 0
    for w, h, m, uv in sorted(parts, key=lambda p: -p[1]):
        if x + w + 2 > 512:
            x = 0
            y += row
            row = 0
        assert y + h + 2 <= 512, (y, h)
        x += 1
        y += 1
        uv.extend([x, y, x + w, y + h])
        base = bytes.fromhex(palette[m])
        phase = rng.random() * 6
        for i in range(w):
            for j in range(h):
                t = rng.gauss(0, 5)
                rim = min(i, j, w - 1 - i, h - 1 - j) == 0
                z = i + j * 0.37 + phase
                if m in (iron, steel, edge, silver):
                    t += 10 * math.sin(z * 0.47) + 6 * math.cos(z * 0.91) + rng.gauss(0, 4)
                    if rim:
                        t += (
                            rng.choice([-16, 5, 13, 27, 37])
                            if i == 0 or j == 0
                            else rng.choice([-18, -9, 2, 17])
                        )
                    if rng.random() < 0.035:
                        t -= 32
                elif m == mail:
                    t += 21 if (i + 2 * (j // 2)) % 4 == j % 2 else -12
                elif m in (leather, hide, tan):
                    t += (-16 if rim else 0) + rng.gauss(0, 6) + (17 if i == 1 and j % 3 else 0)
                elif m in (grain, bark):
                    t += 12 * math.sin(i * 1.7 + j * 0.2) + rng.gauss(0, 6)
                elif m in (quartz, violet, white, amethyst):
                    t += 22 * math.sin(z * 0.33) + 18 * (i < w * 0.26) + 20 * rim
                elif m not in (void, black):
                    t += (
                        4 * ((i + j) % 2)
                        + 7 * math.sin(i * 0.8 + j * 0.08 + phase)
                        - 12 * rim
                        + 3 * math.cos(j * 0.8)
                    )
                else:
                    t *= 0.4
                pen.point((x + i, y + j), tuple(max(2, min(255, round(c + t))) for c in base))
        if m in (steel, iron, edge, silver) and w >= 5 and h >= 5 and rng.random() < 0.62:
            for _ in range(w * h // 143 + 1):
                i = rng.randrange(w - 3)
                j = rng.randrange(h - 3)
                pen.line((x + i, y + j + 2, x + i + 2, y + j), fill="#353538")
                pen.point((x + i + 1, y + j + 2), fill="#acafa8")
        for i in (x - 1, x + w):
            atlas.paste(atlas.crop((x if i < x else i - 1, y, x + 1 if i < x else i, y + h)), (i, y))
        for j in (y - 1, y + h):
            atlas.paste(
                atlas.crop((x - 1, y if j < y else j - 1, x + w + 1, y + 1 if j < y else j)), (x - 1, j)
            )
        x += w + 1
        y -= 1
        row = max(row, h + 2)
    return atlas


def build(name):
    parts = []
    rng = random.Random(name + "-v2")
    n = None
    nodes = {}
    piv = {}
    pose = {}
    neutral = {}
    groups = {}
    elements = []

    def uid(s):
        return str(uuid.uuid5(uuid.NAMESPACE_URL, "lastcitadel/masters/" + name + "/" + s))

    def node(key, parent, pos, rot=(0, 0, 0), show=None):
        nonlocal n
        n = key
        piv[n] = pos
        nodes[n] = dict(parent=parent, offset=sub(pos, piv.get(parent, (0, 0, 0))), boxes=[])
        neutral[n] = rot
        pose[n] = show or rot
        groups[n] = dict(name=n, uuid=uid(n), origin=pos, rotation=rot, children=[], isOpen=False)
        if parent:
            groups[parent]["children"].append(groups[n])

    def q(x, y, z, a, b, c, m, r=0, rx=0, ry=0):
        size = [a, b, c]
        ctr = [x, y, z]
        rot = [rx, ry, r]
        uv = {}
        for side, w, h in zip(
            "north south east west up down".split(), [a, a, c, c, a, a], [b, b, b, b, c, c]
        ):
            uv[side] = []
            parts.append((max(1, round(w * 2.3)), max(1, round(h * 2.3)), m, uv[side]))
        ref = uid(str(len(elements)))
        groups[n]["children"].append(ref)
        nodes[n]["boxes"].append(dict(center=sub(ctr, piv[n]), size=size, rotation=rot, uv=uv))
        elements.append(
            {
                "type": "cube",
                "uuid": ref,
                "name": n + "_%03d" % len(elements),
                "origin": ctr,
                "rotation": rot,
                "from": sub(ctr, [i / 2 for i in size]),
                "to": sub(ctr, [-i / 2 for i in size]),
                "faces": {k: dict(uv=b, texture=0) for k, b in uv.items()},
            }
        )

    def riv(x, y, z):
        q(x, y, z, 0.36, 0.36, 0.26, edge)

    def held(key, hand, pos, rest, show):
        # Compensate the wrist in each static pose, so the authored tool angle is absolute.
        import numpy as np
        from render import rot

        def angles(frame, goal):
            m = rot(goal)
            k = hand
            chain = []
            while k:
                chain.append(k)
                k = nodes[k]["parent"]
            for k in reversed(chain):
                m = rot(frame[k]).T @ m
            return [
                round(math.degrees(a), 5)
                for a in (math.atan2(m[2, 1], m[2, 2]), math.asin(-m[2, 0]), math.atan2(m[1, 0], m[0, 0]))
            ]

        node(key, hand, pos, angles(neutral, rest), angles(pose, show))

    node("root", None, (0, 0, 0))
    node("torso", "root", (0, 12, 0))
    if name == "warrior":
        # Deep eight-sided cuirass, central keel and lapped belly lames.
        q(0, 17.3, 0, 10, 10, 6.3, mail)
        q(0, 20, 0, 11.5, 5.45, 7.02, iron)
        for i in range(4):
            y = 14 + i * 1.23
            w = 9.9 + i * 0.45
            d = 7.4 + 0.17 * i
            q(0, y, 0, w, 1.72, d, steel, 0, -5)
            q(0, y - 0.59, 0, w + 0.18, 0.35, d + 0.2, iron)
            for s in (-1, 1):
                riv(s * (w / 2 - 0.7), y - 0.12, -d / 2 - 0.08)
        for s in (-1, 1):
            q(s * 2.64, 20, -3.97, 5.54, 5.45, 1.72, steel, s * 8, 7, -s * 14)
            q(s * 2.88, 18.13, -4.72, 5.4, 0.55, 0.69, edge, s * 12, 0, -s * 14)
            q(s * 2.76, 20.34, 3.42, 5.5, 6.2, 1.54, steel, s * 7, -6, s * 11)
            for i in range(3):
                q(
                    s * (1.46 + 1.07 * i),
                    19.52 + 0.34 * i,
                    -5.03 + i * 0.25,
                    0.39,
                    3.44,
                    0.47,
                    iron,
                    -s * (19 + i * 4),
                    8,
                    -s * 13,
                )
            q(s * 4.53, 22.8, 0, 2.14, 1.06, 8.7, hide)
            q(s * 4.53, 21.25, 4.09, 1.62, 4.01, 0.54, leather)
            riv(s * 4.53, 20.14, 4.45)
            for i in range(3):
                q(
                    s * (3.81 + i * 0.23),
                    12.81 - i * 1.23,
                    0,
                    4.43,
                    1.82,
                    7.75 + i * 0.27,
                    iron if i % 2 else steel,
                    s * 9,
                )
                q(s * (3.87 + i * 0.23), 12.3 - i * 1.23, -4.03 - i * 0.14, 4.5, 0.36, 0.4, edge, s * 9)
                riv(s * (5.36 + i * 0.26), 12.98 - i * 1.23, -4.1 - i * 0.14)
        q(0, 20, -5.01, 0.65, 5.48, 0.93, edge, 0, 7)
        q(0, 21.9, 0, 10.54, 1.71, 9.35, iron)
        q(0, 22.83, 0, 9.78, 1.04, 9.54, edge)
        q(0, 23.4, 0, 9.13, 0.94, 8.6, black)
        q(-1, 11, -3.84, 4.25, 5, 0.65, mail, -6)
        q(-1.45, 9.61, -4.13, 2.21, 7.5, 0.44, wine, -7)
        q(-0.07, 10, -4.02, 0.8, 5.8, 0.44, red, -9)
        node("belt", "torso", (0, 13, 0))
        q(0, 13.44, 0, 10.25, 0.91, 7.91, hide)
        q(2.3, 13.41, -4.2, 1.95, 1.14, 0.5, steel)
        q(2.3, 13.41, -4.5, 1.25, 0.62, 0.18, hide)
        node("back", "torso", (0, 21, 4.4))
        q(0, 19.93, 4.34, 1.48, 6.1, 0.89, iron)
        for i in range(4):
            q(0, 17.9 + i * 1.21, 4.85, 2.31, 0.72, 0.48, steel)
        # One shoulder carries the remains of a torn standard.
        for i, h in enumerate([8, 12, 13.5, 11.3, 14.4, 9.5]):
            q(-6.3 + i * 1.03, 23 - h / 2, 5.02, 1.37, h, 0.65, [wine, red, wine, wine, red, wine][i], -5, -8)
        node("head", "torso", (0, 23.1, 0), show=(2, -6, 0))
        q(0, 27.18, 0, 8.54, 7.54, 7.96, black)
        q(0, 29.8, 0.1, 9.35, 3.38, 8.61, steel)
        q(0, 31.58, 0.18, 7.65, 1.22, 7.25, steel)
        q(0, 32.08, 0.29, 4.54, 0.74, 6, iron)
        q(0, 30.8, -0.03, 0.78, 3.99, 8.44, iron)
        q(0, 32.62, 0, 0.42, 0.44, 7.44, edge)
        q(0, 27.4, -4.26, 8.26, 1.67, 1.51, void)
        q(0, 28.64, -4.66, 9.64, 1.21, 1.62, iron, 0, 9)
        q(0, 28.17, -5.39, 9.43, 0.3, 0.46, edge)
        for s in (-1, 1):
            q(s * 2.1, 25.32, -4.05, 4.65, 3.91, 2.09, steel, s * 4, -9, -s * 18)
            q(s * 2.02, 26.76, -4.99, 4.47, 0.51, 0.44, edge, s * 4, 0, -s * 18)
            q(s * 4.26, 26.7, -0.02, 1.19, 5.72, 7.83, iron)
            q(s * 4.92, 28.42, -1.97, 0.52, 1.52, 1.49, edge)
            q(s * 4.96, 28.42, -1.97, 0.82, 0.72, 0.8, black)
            for i in range(4):
                q(
                    s * (0.82 + i * 0.8),
                    25.23 + i * 0.07,
                    -5.7 + i * 0.26,
                    0.33,
                    1.65,
                    0.27,
                    black,
                    0,
                    -9,
                    -s * 18,
                )
            for i in range(3):
                riv(s * (1.36 + 1.19 * i), 28.8, -5.51)
        q(0, 25.89, -5.62, 0.59, 3.85, 0.67, iron, 0, -7)
        q(0, 27.9, -5.24, 0.48, 1.41, 0.87, iron)
        for s in (-1, 1):
            q(2.26 * s, 29.36, -4.46, 4.56, 0.46, 0.54, edge, s * 8)
            q(2.24 * s, 29.82, -4.41, 4.41, 0.24, 0.39, iron, s * 8)
            q(3.86 * s, 28.4, 4.78, 0.77, 4.49, 0.53, iron)
            for y in (27, 29.8):
                riv(s * 3.84, y, 5.11)
        for i in range(3):
            q(0, 28.4 - i * 1.55, 4.13 + i * 0.4, 9.43, 2, 1.21, steel if i != 1 else iron, 0, -12)
        for i in range(3):
            q(-2.69 + 0.51 * i, 29.45 + 0.56 * i, -4.3, 0.22, 1.23, 0.25, black, -34)
        for s, side in [(-1, "r"), (1, "l")]:
            x = 3.54 * s
            node("thigh_" + side, "root", (x, 12, 0))
            q(x, 9, 0, 5.56, 6.32, 5.71, mail)
            node("shin_" + side, "thigh_" + side, (x, 6, 0))
            q(x, 4, 0, 4.86, 5.53, 5.62, iron)
            q(x, 3.77, -2.64, 4.24, 4.27, 1.26, steel)
            q(x, 3.7, -3.31, 0.45, 4, 0.43, edge)
            q(x, 1.08, -1, 5.42, 2.14, 8.16, hide)
            q(x, 0.42, -1, 5.65, 0.81, 8.5, black)
            for i in range(3):
                q(x, 1.47 + i * 0.36, -4.45 + i, 5.35, 1.31, 1.94, steel if i != 1 else iron, 0, -9)
            q(x, 6, -2.92, 5.56, 3.11, 2.09, steel)
            q(x, 6.23, -3.92, 4.4, 1.91, 1.06, edge)
            q(x + s * 2.74, 6, -0.86, 1.32, 3.7, 3.63, iron, -s * 19)
            for y in (3.2, 5.9):
                q(x, y, 2.54, 5.08, 0.85, 1.11, leather)
            x = s * 7.73
            node("upper_" + side, "torso", (x, 21, 0), show=(4, 0, s * 10))
            q(x, 18, 0, 4.81, 7, 5.82, mail)
            for i in range(4):
                w = 6.04 + i * 0.46 + (0.87 if s == 1 else 0)
                y = 17.44 + 1.48 * i
                d = w + 1.15
                q(x, y, 0, w, 2.23, d, iron if i % 2 == 0 else steel, -s * 12)
                q(x - s * 0.21, y - 0.81, 0, w + 0.13, 0.35, d + 0.28, edge, -s * 12)
                for u in (-1, 1):
                    riv(x + u * (w / 2 - 0.91), y - u * s * 0.51, -d / 2 - 0.16)
            if s > 0:
                q(x, 23.2, 0, 7.16, 2.49, 8.68, steel, -15)
                q(x - 2.68, 24.41, 0, 1.22, 3.8, 8.35, iron, 17)
            else:
                q(x, 22.52, 0, 5.63, 1.75, 7.04, iron, 10)
                q(x, 18.56, 0, 6.96, 1.32, 8.16, wine, 11)
            node("lower_" + side, "upper_" + side, (x, 15.8, 0), show=(31 if s < 0 else 26, 0, 0))
            q(x, 13.75, 0, 4.99, 5.41, 5.83, steel)
            q(x, 15.4, 0, 5.68, 1.71, 6.3, iron)
            q(x, 10.62, 0, 4.43, 3.89, 4.91, hide)
            for i in range(4):
                q(x, 9.8 + i * 0.83, -2.52, 4.37, 0.73, 0.89, iron if i % 2 else steel)
            node("grip_" + side, "lower_" + side, (x, 10.62, 0))
            if s < 0:
                node("sword_shield", "grip_r", (x, 10.62, 0), rot=(0, 0, 24), show=(-43, 0, 42))
                q(x, 10, 0, 1.06, 8.28, 1.17, hide)
                for i in range(11):
                    q(x, 6.69 + i * 0.67, 0, 1.21, 0.29, 1.24, leather, 12)
                q(x, 5.76, 0, 2.21, 2.21, 1.91, steel)
                q(x, 14.25, 0, 9, 1.15, 1.65, iron)
                q(x, 14.8, 0, 3.92, 1.72, 1.91, steel)
                for t in (-1, 1):
                    q(x + t * 4.08, 13.78, 0, 1.51, 2.18, 1.67, edge, -t * 23)
                    q(x + t * 1.33, 22.97, 0, 0.71, 16.35, 0.71, silver)
                    q(x + t * 0.81, 32.07, 0, 0.66, 3.42, 0.72, silver, t * 27)
                q(x, 23.13, 0, 2.48, 16.44, 1.06, edge)
                q(x, 23.16, 0, 0.58, 15.21, 1.18, steel)
                q(x, 14.25, 0, 2.34, 2.23, 2.28, iron)
                q(x, 14.25, 0, 1.21, 1.21, 2.51, edge)
                q(x, 31.62, 0, 1.57, 2.33, 0.98, edge)
            else:
                node("shield", "grip_l", (x, 10.62, 0), rot=(0, -8, 0), show=(-31, -9, -5))
                q(x, 11, -2.1, 2, 2, 5, hide)
                # Blackened heater shield. Stepped boss, structural straps, split white rook.
                for i in range(-5, 6):
                    dx = i * 1.36
                    h = 19.23 - abs(i) * 1.28
                    z = -5 + abs(i) * 0.23
                    q(x + dx, 21 - h / 2, z, 1.39, h, 1.35, iron if i % 2 else black)
                    q(x + dx, 21 - h, z, 1.46, 1.11, 1.78, edge)
                    q(x + dx, 21, z, 1.45, 1.02, 1.84, steel)
                    riv(x + dx, 20.91, z - 1)
                    riv(x + dx, 21 - h, z - 1)
                for t in (-1, 1):
                    q(x + t * 6.99, 14.65, -3.92, 0.89, 13.51, 1.82, steel)
                    for j in range(4):
                        riv(x + t * 6.95, 9.3 + 3.3 * j, -4.95)
                    q(x + t * 4.21, 15, -5.38, 0.97, 12, 1.01, wine)
                    q(x + t * 2.05, 12.7, -5.91, 1.17, 7.17, 0.46, ash)
                    q(x + t * 2.51, 16.83, -5.91, 1.61, 2.92, 0.46, ash)
                    q(x + t * 1.33, 9, -6, 0.68, 3.4, 0.45, ash, -t * 25)
                q(x, 15, -6.02, 5.64, 1.9, 0.47, ash)
                q(x, 17, -6.02, 1.37, 2.76, 0.47, ash)
                for j in range(3):
                    q(x - 2 + j * 0.87, 13.98 + j, -6.37, 0.26, 2, 0.18, black, -37)
    else:
        # Felt, layered linen and a torn travelling mantle. No cuirass or leg armour.
        q(0, 17.25, 0, 7.42, 10.8, 4.76, shadow)
        q(0, 20.15, 0, 8.14, 4.88, 5.32, wool)
        for i in range(5):
            w = 8.2 + i * 1.43
            z = 5.1 + i * 0.91
            q(0, 13.31 - i * 2.59, 0, w, 3.64, z, shadow if i < 4 else night)
        for s in [-1, 1]:
            for i in range(4):
                # pleats widen towards the ground; unequal hem
                h = [12.73, 13.84, 13.21, 12.58][i]
                x = s * (0.88 + i * 1.69)
                a = s * (2 + i * 4)
                q(x, 14.43 - h / 2, 0, 2.23, h, 9.27 - i * 0.4, [shadow, wool, shadow, night][i], a)
                q(
                    x,
                    14.42 - h / 2,
                    -4.33 + i * 0.22,
                    0.51,
                    h + 0.2,
                    0.77,
                    [wool, fold, wool, shadow][i],
                    a,
                    5,
                )
                q(x, 14.42 - h / 2, 4.37 - i * 0.22, 0.6, h, 0.6, wool, a, -6)
            for i in range(3):
                q(
                    s * (4.71 + i * 0.77),
                    8.36 - i * 0.45,
                    0.45,
                    2.39,
                    10.5 - i * 0.31,
                    8.14 - i * 0.7,
                    deep if i != 1 else moss,
                    s * (11 + i * 3),
                    0,
                    s * 8,
                )
        # Underlapping robe front, whip stitch, twisted sash, long loose end.
        q(0.12, 18.29, -2.76, 2.81, 10.31, 0.93, night, -27)
        q(-0.23, 18.34, -3.19, 0.52, 9.81, 0.45, moss, -27)
        for i in range(9):
            q(-2.18 + i * 0.43, 14.66 + i * 0.84, -3.47, 0.58, 0.17, 0.17, sage, 23)
        for i in range(3):
            q(0, 14 + i * 0.66, 0, 8.59, 1.08, 6.99, [deep, moss, deep][i], [-6, 4, -9][i])
        q(2.46, 14, -3.89, 2.51, 1.82, 1.51, moss, -18)
        q(2.1, 8.98, -4.87, 2.24, 10.52, 0.63, deep, -6, 7)
        q(3.7, 10, -4.54, 1.48, 8, 0.71, moss, 13, 9)
        for i in range(6):
            q(1.61 + i * 0.39, 3.68, -5.48, 0.21, 1.41 - i % 3 * 0.4, 0.27, sage, -6)
        for i in range(3):
            q(1.88, 4.78 + i * 0.51, -5.53, 1.72, 0.2, 0.22, sage, -6)
        node("belt", "torso", (0, 14, 0))
        q(-3.77, 12.3, -3.54, 2.68, 3.48, 1.83, hide, -13)
        q(-3.65, 13.17, -4.48, 2.84, 1.42, 0.55, leather, -13)
        q(-3.78, 12.59, -4.86, 0.41, 1.63, 0.35, tan, -13)
        node("back", "torso", (0, 21, 3))
        for i, h in enumerate([8, 10, 12, 13, 15, 14.2, 17.3, 16.7, 12.3, 13.4, 10]):
            x = i - 5
            q(
                x,
                22.5 - h / 2,
                5.02 - abs(x) * 0.13,
                1.44,
                h,
                1.13,
                [deep, moss, deep, deep][i % 4],
                (i - 5) * 2,
                -12,
            )
            q(
                x + (i - 5) * h * 0.016,
                22.95 - h,
                5.02 - abs(x) * 0.13 + h * 0.1,
                1.34,
                0.33,
                1.23,
                sage,
                (i - 5) * 2,
                -12,
            )
        # Oversized scarf across chest and back, stitched field codex.
        for i in range(3):
            q(
                0,
                20.38 + i * 1.16,
                0,
                11.07 - i * 0.95,
                2,
                7.42 - i * 0.2,
                [deep, moss, deep][i],
                [-14, -10, 8][i],
            )
        q(-1.57, 17.47, 5.65, 5.21, 6.57, 1.94, leather, -17)
        q(-1.57, 17.47, 6.64, 4.47, 5.9, 0.27, hide, -17)
        for t in [-1, 1]:
            q(-1.57 + t * 0.65, 17.47 + t * 1.99, 6.92, 5.38, 0.51, 0.27, tan, -17)
        q(-3.91, 18.11, 6.67, 0.72, 6.77, 0.78, brown, -17)
        node("head", "torso", (0, 23, 0), show=(2, 8, -3))
        q(0, 26.12, 0.23, 6.64, 6.7, 6.36, brown)
        q(0, 26, -2.68, 5.87, 4.35, 1.13, skin)
        q(0, 26.77, -3.25, 6.32, 1.51, 0.53, brown)
        q(0.06, 25.98, -3.74, 1.12, 1.69, 1.39, skin, 0, -12)
        for s in [-1, 1]:
            q(s * 1.45, 26.52, -3.55, 1.52, 0.28, 0.29, void, s * 3)
            q(s * 1.52, 26.94, -3.67, 2.18, 0.36, 0.52, grey, s * 6)
            q(s * 3.03, 24.65, -1.91, 1.13, 5.84, 2.89, grey, s * 7)
            q(s * 3.36, 24.21, 0.79, 1.31, 6.64, 3.31, ash, s * 11)
            q(s * 1.31, 24.74, -3.79, 2.97, 0.91, 1.35, ash, -s * 23)
            q(s * 1.97, 23.55, -3.18, 1.39, 3.71, 1.4, grey, -s * 13)
        for i, h in enumerate([3.3, 4.72, 6.31, 7.52, 5.3, 4.2, 2.81]):
            q(
                (i - 3) * 0.58,
                24.5 - h / 2,
                -4.24 + abs(i - 3) * 0.21,
                0.94,
                h,
                1.21,
                [grey, ash, grey, ash, flax, grey, ash][i],
                (3 - i) * 5 - 6,
                15,
            )
        q(0.03, 24.42, -4.3, 1.28, 0.33, 0.32, hide)
        # Slouched, broken point with a steep, asymmetric brim. No metal.
        node("hat", "head", (0, 28, 0), rot=(0, 0, -6), show=(0, 0, -6))
        q(0, 28.69, 0, 15.3, 0.96, 12, night)
        q(0, 29.13, 0, 13.78, 0.68, 11.56, wool)
        for s in [-1, 1]:
            q(s * 7.36, 28.51, 0.14, 3.54, 0.87, 10.11, shadow, -s * 13)
            q(s * 8.94, 28.22, 0, 1.53, 0.58, 7.35, wool, -s * 17)
            q(s * 5.79, 28.74, -5.51, 4.17, 0.85, 2.14, shadow, -s * 5, 0, -s * 28)
        q(0, 28.69, -6.26, 9.26, 0.87, 1.69, shadow)
        q(0, 28.48, 6.17, 10.52, 1.07, 2.41, shadow, 0, 14)
        q(0, 30.59, 0, 9.67, 3.91, 8.93, shadow, 7)
        q(0, 30.21, 0, 10.14, 1.32, 9.26, hide, 6)
        q(-0.51, 32.96, 0, 7.23, 3.53, 7.29, wool, -6)
        q(0.12, 35.04, 0, 5.24, 3.41, 5.5, shadow, -22)
        q(1.77, 36.73, 0.21, 4.56, 2.76, 4.13, wool, 17)
        q(4.25, 37.08, 0.02, 3.17, 1.79, 2.94, shadow, -18)
        q(6.19, 36.1, 0, 2.24, 1.24, 1.76, wool, -42)
        q(7.11, 34.98, 0, 1.03, 1.63, 1.11, shadow, -23)
        for i in range(5):
            q(-2.55 + i * 0.61, 32.39 + i * 0.52, -3.7, 0.18, 0.72, 0.23, sage, 21)
        q(-4.35, 31.6, -3.38, 0.44, 5.52, 0.37, grain, 22)
        q(-5.87, 34.6, -3.38, 1.04, 3.23, 0.42, flax, 31)
        for s, side in [(-1, "r"), (1, "l")]:
            x = 2.13 * s
            node("thigh_" + side, "root", (x, 12, 0))
            q(x, 9, 0, 3.69, 6.52, 4, night)
            node("shin_" + side, "thigh_" + side, (x, 6, 0))
            q(x, 3.81, 0, 3.7, 5, 4, hide)
            q(x, 1.14, -1.18, 4.17, 2.27, 7.85, leather)
            q(x, 0.37, -1.19, 4.42, 0.74, 8.17, hide)
            x = 5.38 * s
            node(
                "upper_" + side,
                "torso",
                (x, 21, 0),
                rot=(0, 0, s * 19),
                show=(8, 0, s * (32 if s < 0 else 26)),
            )
            q(x, 18.29, 0, 3.92, 6.86, 5.08, wool)
            q(x, 19.91, 0, 4.46, 4, 5.74, deep, -s * 7)
            q(x, 17.99, 0, 4.78, 0.44, 5.94, moss, -s * 7)
            node(
                "lower_" + side,
                "upper_" + side,
                (x, 15.72, 0),
                rot=(17, 0, 0),
                show=(51 if s < 0 else 37, 0, 0),
            )
            for i in range(4):
                q(
                    x,
                    15.8 - 1.19 * i,
                    0,
                    4.53 + i * 0.76,
                    2.22,
                    5.33 + i * 0.79,
                    [shadow, wool, shadow, wool][i],
                )
            for i in range(4):
                q(
                    x + s * (1.64 + i * 0.48),
                    13.55,
                    0.17,
                    1.06,
                    6 + i * 0.44,
                    6.68 + i * 0.38,
                    [shadow, wool, fold, shadow][i],
                    s * 17,
                )
            q(x, 11.54, 0, 7.51, 1.41, 8.61, deep)
            q(x, 11.04, 0, 7.63, 0.26, 8.78, sage)
            q(x, 10.68, 0, 6.8, 0.37, 7.38, night)
            for i in range(8):
                q(x - 3.11 + i * 0.86, 11.66, -4.34, 0.2, 0.56, 0.17, flax, (-1) ** i * 30)
            q(x, 9.85, 0, 2.73, 2.71, 2.88, brown)
            q(x, 9, -0.61, 2.91, 2.2, 2.71, hide)
            q(x - s * 1.33, 9.34, -1.16, 0.83, 1.94, 1.51, leather, -s * 20)
            if s < 0:
                for i in range(3):
                    q(x, 8.28 + i * 0.62, -1.96, 2.79, 0.49, 0.58, leather)
            else:
                for i in range(4):
                    q(
                        x - 1.1 + i * 0.76,
                        7.67 + 0.17 * abs(i - 1),
                        -1.47,
                        0.62,
                        2.44 - 0.27 * abs(i - 1),
                        1.17,
                        leather,
                        (i - 1) * 6,
                        22,
                    )
            node("grip_" + side, "lower_" + side, (x, 9, 0))
            if s < 0:
                held("staff", "grip_r", (x, 9, 0), (0, 5, 14), (-4, 8, 11))
                q(x, 10.54, 0, 1.31, 20.76, 1.41, bark, 1)
                q(x + 0.21, 0.44, 0, 1.56, 0.91, 1.66, hide)
                q(x - 0.51, 18, -0.47, 0.52, 8.91, 0.66, grain, 6)
                q(x - 0.78, 23, 0, 1.58, 7.92, 1.46, bark, 11)
                q(x - 0.66, 26.7, 0, 1.84, 3.91, 1.63, grain, -23)
                for i in range(5):
                    q(x - 0.46, 19.72 + i * 0.53, 0, 1.82, 0.43, 1.77, hide if i % 2 else tan, 8)
                # Split root cradle and irregular, uncut, translucent-looking mineral facets.
                for t in (-1, 1):
                    q(x + t * 1.62, 27.61, 0, 1.06, 5.21, 1.36, bark, -t * 41)
                    q(x + t * 3.21, 30.53, 0, 0.92, 3.61 + (t + 1) * 0.82, 1.26, grain, -t * 4)
                    q(x + t * 2.65, 31.61 + t * 0.53, 0, 0.68, 2.04, 1.08, bark, t * 31)
                q(x, 31, 0, 3.34, 5.72, 2.62, amethyst, -8, 5, 27)
                q(x + 0.36, 32.1, -0.81, 1.91, 7.63, 1.72, quartz, -13, 0, 24)
                q(x + 0.12, 32.23, -1.73, 0.68, 6.72, 0.42, violet, -13)
                q(x - 1.26, 31.4, -0.69, 1.27, 4.12, 1.67, violet, 24)
                q(x + 1.31, 30.28, -1.11, 1.46, 4.31, 1.04, quartz, -32)
                q(x + 1.35, 30.18, -1.74, 0.37, 3.75, 0.25, white, -32)
                q(x + 0.99, 35.85, -0.82, 1.02, 1.84, 1.11, violet, -23)
                q(x + 0.91, 36.04, -1.36, 0.34, 1.41, 0.27, white, -23)
    atlas = texture(parts, rng)
    atlas.save(tex / f"{name}.png")
    data = dict(
        id="lastcitadel:" + name,
        units=16,
        atlas=[512, 512],
        texture="lastcitadel:textures/entity/classes/" + name + ".png",
        nodes=nodes,
        poses=dict(neutral=neutral, presentation=pose),
    )
    bb = dict(
        meta=dict(format_version="4.10", model_format="free", box_uv=False),
        name=name,
        resolution=dict(width=512, height=512),
        elements=elements,
        outliner=[groups["root"]],
        textures=[
            dict(
                name=name + ".png",
                id="0",
                uuid=uid("tex"),
                mode="bitmap",
                source="data:image/png;base64,"
                + base64.b64encode((tex / f"{name}.png").read_bytes()).decode(),
            )
        ],
    )
    for d, f in [(data, geo / f"{name}.json"), (bb, art / f"{name}.bbmodel")]:
        f.write_text(json.dumps(d, separators=(",", ":")) + "\n", encoding="utf8")
    print(name, len(elements))


if __name__ == "__main__":
    for key in names:
        build(key)
