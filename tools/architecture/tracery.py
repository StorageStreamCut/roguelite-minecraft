"""Translucent vitreous layers and raised, two-sided stone tracery in model units."""

from math import cos, sin, radians
from quarry import Unit


def lancet(j):
    u = Unit(
        ("nocturne_foot", "nocturne_mid", "nocturne_head")[j],
        "Витраж «Ноктюрн» · " + ("основание", "середина", "венец")[j],
        "Nocturne · " + ("sill", "panel", "head")[j],
        "glass",
        particle="lapis",
    )
    u.group("Cobalt glass")
    name = f"vit_night_0_{j}_"
    u.c("Moonlit pane", 8, 8, 8, 16, 16, 0.47, "jet", faces={"north": name + "n", "south": name + "s"})
    u.group("Shafts")
    for s in (-1, 1):
        u.c("Shaft", 8 + s * 7.27, 8, 8, 1.46, 16, 6.35, "jet")
        u.two("Bead", 8 + s * 7.1, 8, 4.81, 0.59, 16, 0.68, "silver")
        u.two("Came", 8 + s * 6.28, 8, 7.36, 0.71, 16, 1.34, "slate")
        if j == 2:
            u.two("Pointed arch", 8 + s * 3.13, 11.02, 6.53, 1.18, 10.64, 2.44, "ash", s * 45)
            u.two("Hood", 8 + s * 3.42, 11.42, 5.17, 0.54, 10.81, 0.61, "silver", s * 45)
            u.two("Foil", 8 + s * 4.85, 4.39, 7.15, 0.42, 4.64, 0.77, "silver", s * 22.5)
            u.two("Foil", 8 + s * 2.7, 7.27, 7.14, 0.42, 4.52, 0.8, "silver", s * 45)
    if j == 2:
        u.c("Crown", 8, 15.46, 8, 16, 1.08, 7.68, "basalt")
        u.both_gems(8, 14.33, 4.66, 1.87, 0.77, "lapis", "silver")
    if j == 1:
        for x in (1, 15):
            u.two("Knot", x, 11, 4.59, 1.54, 1.54, 1.09, "brass", 45)
    if j == 0:
        u.c("Sill", 8, 0.83, 8, 16, 1.66, 8.02, "ash")
        u.c("Drip", 8, 1.82, 8, 16, 0.5, 7.23, "silver")
    return u


def rose(i, j):
    u = Unit(f"rose_{i}{j}", f"Витраж «Солнечная роза» · {i}/{j}", f"Sun rose · {i}/{j}", "glass", particle="ruby")
    u.group("Sunrise")
    name = f"vit_rose_{i}_{j}_"
    u.c("Ruby and amber pane", 8, 8, 8, 16, 16, 0.47, "jet", faces={"north": name + "n", "south": name + "s"})
    u.group("Surround")
    if i != 1:
        s = i - 1
        u.c("Reveal", 8 + 7.25 * s, 8, 8, 1.5, 16, 7.12, "basalt")
        u.two("Casing", 8 + 7.01 * s, 8, 4.42, 0.61, 16, 1.32, "ash")
        u.two("Cord", 8 + 6.32 * s, 8, 5.97, 0.45, 16, 2.41, "brass")
        if j in (1, 2):
            u.two("Foliage", 8 + 6.88 * s, 7.86, 3.54, 1.71, 1.71, 0.9, "brass", 45)
    if j == 3:
        u.c("Cornice", 8, 15.33, 8, 16, 1.34, 8.13, "slate")
        u.two("Edge", 8, 15.41, 3.89, 16, 0.46, 0.54, "brass")
    if j == 0:
        u.c("Sill", 8, 1.02, 8, 16, 2.04, 8.92, "slate")
        u.c("Cordon", 8, 2.15, 8, 16, 0.62, 8.18, "brass")
        u.two("Mullion", 8, 12.76, 6.85, 0.54, 8.24, 1.34, "brass")
        for s in (-1, 1):
            u.c("Mullion", 8 + 7.38 * s, 10.88, 8, 1.19, 16.9, 4.23, "basalt")
            u.two("Lower tracer", 8 + 4.25 * s, 20.44, 6.16, 0.94, 9.79, 1.25, "slate", 45 * s)
            u.two("Bead", 8 + 4.02 * s, 19.87, 5.58, 0.44, 9.31, 0.94, "brass", 45 * s)
    u.group("Sixteen-sided rose")

    def ring_segment(a, r, width, depth, z, mat):
        t = radians(a)
        px, py = 24 + r * cos(t), 42.33 + r * sin(t)
        if int(px // 16) != i or int(py // 16) != j:
            return
        w, h = width, r * 0.3981 + 0.04
        angle = a % 180
        if 45 < angle <= 135:
            w, h = h, w
            angle -= 90
        elif angle > 135:
            angle -= 180
        u.two("Moulded ring", px - 16 * i, py - 16 * j, z, w, h, depth, mat, angle)

    for k in range(16):
        a = k * 22.5
        ring_segment(a, 19.39, 1.46, 2.31, 6.73, "basalt")
        ring_segment(a, 18.79, 0.52, 1.12, 5.42, "brass")
        ring_segment(a, 7.3, 0.52, 1.19, 7.2, "brass")
        px, py = 24 + 19.2 * cos(radians(a)), 42.33 + 19.2 * sin(radians(a))
        if k % 2 == 0 and int(px // 16) == i and int(py // 16) == j:
            u.both_gems(px - 16 * i, py - 16 * j, 5.16, 1.83, 0.87, "ruby" if k % 4 == 0 else "lapis")
    return u


def designs():
    return [rose(x, y) for y in range(4) for x in range(3)] + [lancet(j) for j in range(3)]
