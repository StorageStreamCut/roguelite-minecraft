"""Paired wall furniture. A tower at dawn and the silver raven at night."""

from quarry import Unit


def banner(day):
    code = "dawn" if day else "dusk"
    textile, metal, jewel = ("red", "brass", "ruby") if day else ("blue", "silver", "lapis")
    u = Unit(
        "banner_" + code,
        "Знамя " + ("Зари" if day else "Ворона"),
        "Banner of " + ("Dawn" if day else "the Raven"),
        "wall",
        tall=True,
        particle=textile,
    )
    u.group("Forged brackets")
    for x in (4.17, 11.83):
        u.c("Seat", x, 29.24, 15.46, 2.38, 4.27, 1.08, "jet")
        u.c("Cradle", x, 30.23, 13.43, 1.32, 1.23, 4.2, metal)
        u.c("Dowel", x, 28.32, 14.61, 0.91, 0.91, 1.2, metal, 45)
    u.c("Crossbar", 8, 30.23, 11.71, 15.61, 1.03, 1.1, "ebony")
    for x in (1, 15):
        u.c("Terminal", x, 30.23, 11.71, 1.39, 1.39, 1.62, metal, 45)
        u.c("Gem", x, 30.23, 10.81, 0.84, 0.84, 0.49, jewel, 45)
    for x in (2.43, 5.28, 8, 10.72, 13.57):
        u.c("Hanger", x, 29.67, 11.62, 1.56, 2.53, 1.44, textile)
        u.c("Clasp", x, 29.61, 10.83, 1.13, 0.53, 0.27, metal)
    u.group("Split tails" if not day else "Pointed hem")
    strips = (0, 4, 9, 13, 17, 23, 27, 31, 36, 40)
    hem = (60, 64, 69, 74, 80, 74, 69, 64, 60) if day else (65, 80, 74, 68, 67, 68, 74, 80, 65)
    depths = [11.64, 11.19, 10.89, 11.29, 11.64, 11.23, 10.84, 11.14, 11.61]
    for i, (l, r) in enumerate(zip(strips, strips[1:])):
        x = 8 + (l + r - 40) / 6
        w = (r - l) / 3
        h = hem[i] / 3
        z = depths[i]
        # north UV runs from +X to -X
        panel = f"weave_{code}_{40 - r}_{40 - l}_{hem[i]}"
        u.c("Embroidered fold", x, 28.92 - h / 2, z, w, h, 0.58, textile, faces={"north": panel})
        u.c("Hem", x, 28.91 - h, z, w, 0.43, 0.72, metal)
        if i in ((0, 4, 8) if day else (1, 7)):
            u.c("Braid", x, 28.36 - h, z, 0.38, 1.08, 0.44, metal)
            u.c("Tassel", x, 27.75 - h, z, 0.94, 1.28, 0.8, metal)
    u.c("Border", 8, 28.91, 11.28, 13.23, 0.52, 1.34, metal)
    return u


def arms(day):
    code = "dawn" if day else "dusk"
    textile, metal, jewel = ("red", "brass", "ruby") if day else ("blue", "silver", "lapis")
    u = Unit(
        "arms_" + code,
        "Герб " + ("Зари" if day else "Ворона"),
        "Arms of " + ("Dawn" if day else "the Raven"),
        "wall",
        particle=metal,
    )
    u.group("Mount")
    u.c("Backing plate", 8, 8.52, 15.41, 7.88, 9.37, 1.18, "ebony")
    u.c("Riser", 8, 8.41, 14.29, 10.14, 9.42, 1.26, "jet")
    u.group("Supporters")
    for s in (-1, 1):
        for i in range(3):
            x = 8 + s * (6.13 - 0.18 * i)
            y = 11.36 - i * 2.35
            u.c("Feather", x, y, 13.42, 1.59, 3.54, 0.87, metal, -s * (45 if day else 22.5))
            u.c("Quill", x, y, 12.85, 0.51, 3.06, 0.54, "pale" if day else "ash", -s * (45 if day else 22.5))
    u.group("Shield")
    u.c("Rim", 8, 8.27, 13.24, 10.71, 9.93, 1.39, metal)
    u.c("Heater point", 8, 5.92, 13.13, 7.78, 7.78, 1.37, metal, 45)
    u.c("Recess", 8, 6.17, 12.45, 6.73, 6.73, 1.11, textile, 45)
    u.c("Field", 8, 8.36, 12.14, 9.39, 9.38, 1.13, textile, faces={"north": "blazon_" + code})
    for s in (-1, 1):
        for y in (4.86, 8.41, 11.93):
            u.c("Rivet", 8 + s * 5.07, y, 12.17, 0.62, 0.62, 0.94, "pale" if day else "brass", 45)
        u.c("Point", 8 + s * 2.41, 3.37, 12.41, 0.7, 6.81, 0.9, metal, -s * 45)
    u.gem(8, 2.04, 11.81, 1.59, 0.77, jewel, metal)
    u.group("Crest")
    if day:
        u.c("Circlet", 8, 13.29, 12.82, 11.45, 1.12, 2.35, "brass")
        for i in range(-2, 3):
            high = 1.86 if i % 2 == 0 else 0.97
            u.c("Merlon", 8 + i * 2.42, 13.83 + high / 2, 12.84, 1.54, high, 1.79, "brass")
        u.gem(8, 13.59, 11.43, 1.86, 0.8, "ruby")
    else:
        for s in (-1, 1):
            u.c("Wing", 8 + 2.7 * s, 13.76, 12.68, 6.39, 0.95, 1.86, "silver", s * 22.5)
            u.c("Horn", 8 + 5.68 * s, 14.74, 12.62, 1.67, 1.67, 2.08, "brass", 45)
        u.gem(8, 13.47, 11.94, 2.25, 0.84, "lapis", "silver")
    return u


def cresset(day):
    code = "sun" if day else "moon"
    metal, glass, jewel = ("brass", "sunfire", "ruby") if day else ("silver", "aurora", "lapis")
    u = Unit(
        code + "_cresset",
        "Фонарь «" + ("Жаровня зари" if day else "Лунное копьё") + "»",
        "Sun cresset" if day else "Moon lance",
        "wall",
        light=15 if day else 12,
        particle=metal,
    )
    u.group("Wall plate")
    u.c("Mount", 8, 7.99, 15.46, 4.46, 10.94, 1.08, "jet")
    for y in (2.86, 13.13):
        u.gem(8, y, 14.61, 3.54, 0.87, jewel, metal)
    u.c("Stem", 8, 7.63, 14.23, 1.56, 8.52, 1.72, metal)
    u.c("Arm", 8, 4.84, 10.04, 1.83, 1.57, 8.07, "jet")
    u.centered("Bracket", (8, 6.64, 11.67), (1.08, 7.64, 0.86), metal, rot=("x", 45))
    for z in (8, 13.15):
        u.c("Ligature", 8, 4.84, z, 2.25, 2.08, 0.88, metal)
    u.group("Terminal")
    u.c("Point", 8, 1.48, 6.11, 1.23, 2.49, 1.23, metal)
    u.c("Pommel", 8, 2.57, 6.11, 2.38, 2.38, 2.42, "jet", 45)
    u.c("Socket", 8, 3.97, 6.11, 3.51, 1.89, 3.36, metal)
    if day:
        u.group("Votive bowl")
        for y, w, h, mat in [
            (5.2, 5.75, 1.11, "jet"),
            (6.11, 7.35, 1.19, "basalt"),
            (6.88, 8.73, 0.65, "brass"),
            (7.43, 8.16, 0.54, "jet"),
        ]:
            u.c("Flared bowl", 8, y, 6.11, w, h, w * 0.79, mat)
        u.c("Coals", 8, 7.77, 6.11, 6.91, 0.54, 4.73, "ruby", lit=True)
        for s in (-1, 1):
            u.c("Horn", 8 + 3.46 * s, 8.62, 6.11, 1.03, 4.11, 1.37, "brass", -s * 22.5)
            u.c("Tongue", 8 + 1.81 * s, 9.79, 6.31, 1.76, 4.68, 2.34, "sunfire", -s * 22.5, lit=True)
        u.c("Fire", 8, 10.37, 6.24, 2.77, 6.18, 2.89, "sunfire", lit=True)
        u.c("Tip", 8.6, 13.68, 6.24, 1.66, 3.41, 1.63, "sunfire", -22.5, lit=True)
        u.c("Heart", 8, 9.8, 4.59, 2.18, 3.48, 1.12, "sunfire", 22.5, lit=True)
        u.gem(8, 6.24, 2.84, 2.21, 0.86, jewel)
    else:
        u.group("Suspended cut crystal")
        u.c("Ring", 8, 5.4, 6.13, 5.79, 1.17, 5.73, "jet")
        u.c("Facet", 8, 9.33, 6.13, 4.15, 7.17, 4.12, glass, lit=True)
        for s in (-1, 1):
            for t in (-1, 1):
                u.c("Grille", 8 + s * 2.18, 9.23, 6.13 + t * 2.18, 0.67, 7.17, 0.69, "jet")
                u.c("Tracery", 8 + s, 9.37 + 1.73 * t, 3.75, 0.39, 4.03, 0.54, metal, 22.5 * s * t)
        u.c("Canopy", 8, 12.95, 6.13, 5.77, 1.03, 5.77, "basalt")
        u.c("Crown", 8, 13.71, 6.13, 4.54, 0.65, 4.55, "silver")
        u.c("Spike", 8, 14.78, 6.13, 1.47, 2.25, 1.51, "silver")
        u.gem(8, 9.35, 3.47, 1.73, 0.5, jewel, metal)
    return u


def designs():
    return [fn(day) for fn in (cresset, banner, arms) for day in (True, False)]
