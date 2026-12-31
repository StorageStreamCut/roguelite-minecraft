"""Paired orders, voussoirs and finials for the Kingdom hall and postern."""

from quarry import Unit


def column(order, section):
    dark = order == "pier"
    name = "Столп дозора" if dark else "Колонна капеллы"
    en = "Watch pier" if dark else "Chapel column"
    parts = {"base": ("база", "plinth"), "shaft": ("ствол", "shaft"), "cap": ("капитель", "capital")}
    body, shadow, trim, metal, stone = (
        ("slate", "basalt", "ash", "brass", "ruby") if dark else ("chalk", "ash", "pale", "silver", "lapis")
    )
    u = Unit(order + "_" + section, name + " · " + parts[section][0], en + " · " + parts[section][1], particle=body)
    if section == "base":
        u.group("Stepped plinth")
        u.tier(0, 1.9, 16 if dark else 14.5, shadow)
        u.tier(1.9, 0.65, 15.4 if dark else 14, trim)
        u.tier(2.55, 1.15, 14.4 if dark else 13.2, body)
        u.tier(3.7, 5.8, 13.3 if dark else 11.6, shadow)
        u.tier(9.5, 0.75, 14.35 if dark else 12.5, trim)
        u.tier(10.25, 0.55, 13.85 if dark else 12, metal)
        u.octagon(10.8, 1.9, 6.6 if dark else 5.2, body)
        u.octagon(12.7, 0.9, 6.1 if dark else 4.7, shadow)
        u.octagon(13.6, 1.4, 6 if dark else 4.55, trim)
        u.octagon(15, 1, 5.25 if dark else 4, shadow)
        u.group("Recesses and bronze feet")
        z = 1.23 if dark else 2.12
        u.compass("Recess", 8, 6.6, z, 7.9, 5.4, 0.48, body + ".bars")
        for s in (-1, 1):
            u.compass("Lug", 8 + s * (5.68 if dark else 4.83), 6.57, z + 0.02, 1.7, 5.65, 1.84, trim)
            u.compass("Inset", 8 + s * 2.7, 6.52, z - 0.28, 0.65, 3.8, 0.34, metal)
        u.compass("Armature", 8, 6.6, z - 0.36, 2.95, 3.96, 0.6, metal)
        u.compass("Jewel", 8, 6.6, z - 0.76, 1.95, 2.89, 0.38, stone)
    if section == "shaft":
        u.group("Compound pier" if dark else "Reeded column")
        u.octagon(0, 16, 5.13 if dark else 3.65, shadow)
        if dark:
            for a in (4.4, 11.6):
                for b in (4.4, 11.6):
                    u.c("Engaged shaft", a, 8, b, 2.55, 16, 2.55, body)
            for s in (-1, 1):
                u.compass("Rib", 8 + 2.42 * s, 8, 2.81, 1.18, 16, 1.6, trim)
            u.compass("Dark fillet", 8, 8, 2.58, 2.65, 16, 1.58, body)
            u.compass("Gilt line", 8, 8, 1.73, 0.42, 16, 0.22, metal)
        else:
            for x in (-1, 1):
                u.compass("Reed", 8 + 1.91 * x, 8, 4.78, 1.34, 16, 1.49, body)
            u.compass("Flute", 8, 8, 4.23, 1.52, 16, 1.4, trim)
            for x in (5.27, 10.73):
                for z in (5.27, 10.73):
                    u.c("Bundled reed", x, 8, z, 1.42, 16, 1.42, trim)
            u.compass("Fillet", 8, 8, 3.48, 0.5, 16, 0.24, metal)
    if section == "cap":
        u.group("Neck and abacus")
        r = 5.45 if dark else 4.3
        u.octagon(0, 1, r, shadow)
        u.octagon(1, 0.7, r + 0.36, metal)
        u.octagon(1.7, 1.42, r + 0.65, trim)
        u.octagon(3.12, 3.18, r + 0.21, body)
        u.octagon(6.3, 1.7, r + 0.58, body)
        u.tier(8, 3.55, 13.18 if dark else 11.4, shadow)
        u.tier(11.55, 1.18, 14.55 if dark else 13.1, trim)
        u.tier(12.73, 0.67, 15.16 if dark else 13.6, metal)
        u.tier(13.4, 1.65, 16 if dark else 14.4, body)
        u.tier(15.05, 0.95, 15.4 if dark else 14, shadow)
        u.group("Crockets")
        z = 1.14 if dark else 2
        for s in (-1, 1):
            u.compass("Leaf stalk", 8 + s * 3.1, 7.02, z + 0.68, 1.4, 6.5, 1.27, body)
            u.compass("Leaf fold", 8 + s * 3.8, 8.35, z + 0.33, 1.15, 4.76, 1.5, trim)
            u.compass("Scroll", 8 + s * 4.44, 10.07, z + 0.13, 2.41, 1.72, 1.65, metal)
            u.compass("Bud", 8 + s * 2.05, 9.12, z + 0.19, 0.63, 2.62, 0.84, metal)
        u.compass("Lance", 8, 7.06, z + 0.4, 2.17, 6.95, 1.56, trim)
        u.compass("Setting", 8, 8.53, z - 0.34, 2.92, 4.3, 1.04, metal)
        u.compass("Medallion", 8, 8.53, z - 0.84, 1.84, 2.62, 0.33, stone)
    return u


def spring(left):
    s = 1 if left else -1
    u = Unit(
        "arch_spring_" + ("left" if left else "right"),
        "Пята арки · " + ("−X" if left else "+X"),
        "Arch springer · " + ("−X" if left else "+X"),
        tall=True,
    )

    def x(v):
        return v if left else 16 - v

    # Moving from the post to the key, the arc steepens in two successive cuts.
    u.group("Spring block")
    u.c("Shelf", x(1.6), 2.1, 8, 3.2, 4.2, 12.25, "basalt")
    u.c("Torus", x(1.99), 3.7, 8, 3.98, 1, 13.68, "ash")
    u.two("Gilt return", x(1.96), 2.72, 1.16, 3.72, 0.59, 0.65, "brass")
    u.group("Voussoirs")
    for x0, y0, w, h, a in (
        (2.78, 8.45, 6.52, 10.95, 22.5),
        (7.22, 16.58, 7.15, 8.85, 45),
        (13.05, 22.41, 7.26, 7.79, 45),
    ):
        # Right-rising lines are clockwise around Z in model space.
        u.c("Wedge", x(x0), y0, 8, w, h, 11.2, "slate", -s * a)
        u.two("Raised wedge", x(x0), y0, 2.08, w - 0.29, h - 0.33, 0.98, "ash", -s * a)
    u.group("Mouldings")
    for a, x0, y0, l in ((22.5, 2.81, 8.4, 11.19), (45, 9.9, 19.37, 17.92)):
        from math import cos, sin, radians

        for shift, width, m, z in [
            (-3.12, 1.5, "basalt", 1.85),
            (-2.87, 0.53, "brass", 0.91),
            (2.99, 1.52, "slate", 1.72),
            (3.06, 0.53, "pale", 0.84),
        ]:
            dx = shift * cos(radians(a))
            dy = -shift * sin(radians(a))
            u.two("Order", x(x0 + dx), y0 + dy, z, width, l, 1.22 if width > 1 else 0.55, m, -s * a)
    for a, b in [(2.85, 8.2), (7.28, 16.52), (13.14, 22.44)]:
        u.both_gems(x(a), b, 1.16, 2.24, 1, "ruby")
    return u


def keystone():
    u = Unit("arch_key", "Замок большой арки", "High keystone")
    u.group("Crown of the arch")
    for s in (-1, 1):
        a, b = 8 + 4.14 * s, 13.07
        u.c("Crown wedge", a, b, 8, 7.14, 12.12, 11.26, "slate", 45 * s)
        u.two("Raised wedge", a, b, 2.1, 6.73, 11.85, 0.88, "ash", 45 * s)
        for offset, w, z, m in [
            (-2.2, 1.46, 1.76, "basalt"),
            (-2.19, 0.54, 0.91, "brass"),
            (2.12, 1.5, 1.79, "slate"),
            (2.16, 0.54, 0.82, "pale"),
        ]:
            u.two("Crown archivolt", a + offset * s, b + offset, z, w, 12.7, 1.17 if w > 1 else 0.56, m, 45 * s)
    u.group("Pendant and key")
    u.c("Key", 8, 11.5, 8, 5.48, 10.64, 12.56, "basalt")
    u.c("Pendant", 8, 6.66, 8, 3.55, 3.55, 11.88, "brass", 45)
    u.two("Tablet", 8, 12.42, 1.5, 5.49, 8.52, 1.94, "slate")
    u.two("Seal", 8, 11.67, 0.88, 6.1, 6.1, 1.24, "brass", 45)
    u.two("Shadow", 8, 11.67, 0.45, 4.62, 4.62, 0.76, "jet", 45)
    u.both_gems(8, 11.67, 0.45, 3.53, 0.41, "ruby", "pale")
    return u


def pinnacle():
    u = Unit("arch_spire", "Пинакль дозора", "Watch pinnacle", tall=True)
    u.group("Tower")
    for y, h, d, m in (
        (0, 1.7, 13, "slate"),
        (1.7, 1.1, 11.5, "ash"),
        (2.8, 11.6, 9.3, "basalt"),
        (14.4, 1.15, 10.9, "slate"),
        (15.55, 0.65, 11.52, "brass"),
        (16.2, 1.2, 11.8, "ash"),
    ):
        u.tier(y, h, d, m)
    for x in (3.77, 12.23):
        for z in (3.77, 12.23):
            u.c("Turret", x, 8.56, z, 1.62, 11.65, 1.62, "ash")
            u.c("Crocket", x, 18.64, z, 1.86, 3.6, 1.86, "slate")
            u.c("Flame", x, 21.13, z, 0.85, 1.84, 0.85, "brass")
    u.compass("Niche", 8, 8.84, 3.24, 4.48, 8.62, 0.62, "jet")
    u.compass("Fillet", 8, 8.72, 2.92, 1.21, 6.29, 0.57, "brass")
    u.compass("Inset", 8, 10.71, 2.54, 2.86, 2.89, 0.57, "ruby")
    u.group("Spire")
    for y, h, r, m in [
        (17.4, 2.29, 4.62, "basalt"),
        (19.69, 2.96, 3.84, "slate"),
        (22.65, 0.66, 3.65, "brass"),
        (23.31, 2.25, 2.68, "ash"),
        (25.56, 2.02, 1.69, "slate"),
    ]:
        u.octagon(y, h, r, m)
    u.tier(27.58, 1.2, 3.2, "brass")
    u.tier(28.78, 1.27, 1.96, "ruby")
    u.tier(30.05, 1.95, 0.79, "brass")
    return u


def finial():
    u = Unit("arch_finial", "Навершие солнечной арки", "Sun gable finial")
    u.group("Inverted fleurs")
    u.c("Pedestal", 8, 3.08, 8, 5.23, 6.13, 9.16, "basalt")
    u.c("Belt", 8, 5.98, 8, 6.24, 1.34, 10.04, "ash")
    u.c("Fleur", 8, 8.45, 8, 2.93, 4.76, 6.07, "brass")
    for s in (-1, 1):
        u.c("Branch", 8 + 3 * s, 5.42, 8, 1.54, 7.8, 4.85, "brass", -s * 45)
        u.c("Bud", 8 + 6 * s, 8.37, 8, 2.34, 2.34, 5.2, "pale", 45)
        u.two("Raised shaft", 8 + 1.23 * s, 4.52, 2.96, 0.68, 5.93, 0.77, "brass")
    u.c("Head", 8, 11.73, 8, 4.32, 4.32, 5.43, "brass", 45)
    u.both_gems(8, 11.73, 5.21, 2.8, 0.82, "ruby", "pale")
    u.c("Thorn", 8, 14.82, 8, 0.64, 2.33, 1.46, "brass")
    return u


def lancet(tip):
    if tip:
        u = Unit("lancet_tip", "Вершина стрельчатой арки", "Lancet apex", particle="chalk")
        u.group("Crest")
        for s in (-1, 1):
            u.c("Coping", 8 + 3.99 * s, 1.68, 8, 5.42, 11.76, 8.74, "chalk", s * 45)
            u.two("Silver bead", 8 + 3.98 * s, 1.69, 3.52, 1.22, 11.49, 1.18, "silver", s * 45)
        u.c("Finial", 8, 6.11, 8, 4.36, 8.06, 9.07, "ash")
        u.c("Collar", 8, 9.76, 8, 5.06, 1.41, 9.79, "pale")
        u.c("Lily", 8, 12.17, 8, 3.96, 3.96, 6.16, "silver", 45)
        u.both_gems(8, 12.17, 4.84, 2.34, 0.83, "lapis")
        return u
    u = Unit("lancet_hood", "Свод узкой арки", "Lancet hood", particle="chalk")
    u.group("Lancet")
    for s in (-1, 1):
        x = 8 + 6.21 * s
        u.c("Lower spring", x, 5.6, 8, 4.81, 9.91, 9.58, "chalk", 22.5 * s)
        u.c("Lower stone", 8 + s * 7.5, 1, 8, 4, 2, 10.8, "ash")
        u.c("Upper spring", 8 + 2.56 * s, 11.2, 8, 4.62, 7.38, 9.56, "pale", 45 * s)
        for k, m, z in ((-1, "ash", 3.06), (1, "silver", 2.99)):
            u.two("Moulding", x + s * k * 1.72, 5.54 + k * 0.67, z, 0.88, 9.98, 0.85, m, s * 22.5)
            u.two("Moulding", 8 + s * (2.56 + 1.33 * k), 11.2 + k * 1.33, z, 0.86, 7.48, 0.84, m, s * 45)
    u.c("Key", 8, 11.8, 8, 4.91, 7, 10.32, "ash")
    u.both_gems(8, 11.68, 2.57, 3.38, 1.06, "lapis", "silver")
    return u


def designs():
    return [column(order, section) for order in ("pier", "spire") for section in ("base", "shaft", "cap")] + [
        spring(True),
        spring(False),
        keystone(),
        pinnacle(),
        finial(),
        lancet(False),
        lancet(True),
    ]
