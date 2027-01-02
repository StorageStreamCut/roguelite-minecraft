"""D-R05 · The western lists. Three individual fits on humanoid_v1, one shared sheet."""

import json
from math import cos, radians, sin

from PIL import ImageDraw

import quay_paint
from figures import boot, fist, portrait
from paint import colors, rgb
from quay_parts import belt, skirts
from workshop import GEO, PAIR, Figure, paint, write

SHEET = "garrison.png"
PREFIX = "lastcitadel:npc/"
CAST = {
    "captain": ("Командир караула", "duty_book"),
    "recruit": ("Новобранец", "waster"),
    "instructor": ("Инструктор двора", "cane"),
}
FACES = {
    "captain": ("a3674d", "321f24", "5a8881", 15, 7, "low", "firm"),
    "recruit": ("de9970", "77381d", "356573", 16, 8, "one", "soft"),
    "instructor": ("b67b58", "e1ceb0", "7c613f", 15, 7, "wise", "firm"),
}


def register(catalog):
    """Keep the approved harbour proposals and tavern bindings separate from the new cast."""
    assert catalog["rig"] == PREFIX + "humanoid_v1"
    for role, (title, item) in CAST.items():
        key = "garrison_" + role
        figure = dict(id=PREFIX + key, title=title, geometry=f"lastcitadel:figures/npc/{key}.json",
                      suggestedMarkers=[], hideInNeutral=[item])
        binding = dict(npcId=PREFIX + "garrison/" + role, markerTag=None, figureId=figure["id"])
        for field, name, row in (("figures", "id", figure), ("proposedBindings", "npcId", binding)):
            matches = [entry for entry in catalog[field] if entry[name] == row[name]]
            if not matches:
                catalog[field].append(row)
            elif matches != [row]:
                raise ValueError(f"Conflicting catalog entry: {row[name]}")


def tile(color, w, h, side, seed, motif):
    if motif not in ("quilt", "braid", "staves", "darn"):
        im = quay_paint.tile(color, w, h, side, seed, motif)
        d = ImageDraw.Draw(im)
        if motif == "face_recruit":
            for x in (3, 20):
                d.line((x, 20, x + 8, 20), rgb("c26950"))
                for dx, y in ((0, 19), (1, 21), (3, 20), (6, 21), (8, 19)):
                    d.point((x + dx, y), rgb("914834"))
        elif motif == "face_instructor":
            d.line((4, 6, 9, 14), rgb("874632"))
            d.line((5, 6, 10, 14), rgb("e7ad85"))
            d.line((13, 7, 21, 7), rgb(color, -18))
        return im
    im = quay_paint.tile(color, w, h, side, seed, None)
    d = ImageDraw.Draw(im)
    if motif == "quilt":
        for y in range(h):
            for x in range(w):
                seam = min((x + y) % 8, (x - y) % 8)
                if seam < 2:
                    d.point((x, y), rgb(color, (-27, 13)[seam]))
                if not (x + y) % 8 and not (x - y) % 8:
                    d.point((x, y), rgb(color, -42))
    elif motif == "braid":
        for x in (0, w - 1):
            d.line((x, 0, x, h), rgb("gold"))
        for y in range(0, h, 5):
            d.line([(1, y), (w // 2, y + 2), (w - 2, y)], rgb("red", 14))
    elif motif == "staves":
        for x in range(1, w, 3):
            d.line((x, 0, x, h), rgb(color, 14))
            d.line((x + 1, 0, x + 1, h), rgb(color, -22))
    else:
        for y in range(1, h, 3):
            d.line((0, y, 2, y + 1), rgb("flax"))
            d.line((w - 3, y + 1, w - 1, y), rgb("flax"))
    return im


def soldier(role, shoulder, width, nose, fabric, sleeve, cuff, boots, high):
    f = Figure("garrison_" + role, shoulder, 2.12, 23, 12.35, 16.25, 11.8)
    skin = "skin_" + role
    portrait(f, role, 26.78, 7.42, 7.4, 6.98, nose)
    q = f.at("torso")
    q("neck", 0, 22.85, 0, 4.64, 2.6, 4.58, skin)
    q = f.node("coat", "torso")
    q("jack", 0, 17.75, 0, width, 10.74, 5.58, fabric, around="quilt")
    for t, s in PAIR:
        x = t * shoulder
        q = f.node("sleeve_" + s, "upper_" + s)
        q("padded_sleeve", x, 19.13, 0, 3.48, 6.53, 4.29, sleeve, around="quilt")
        q("elbow", x, 16.89, 0, 3.66, 1.23, 4.47, cuff, t * 5, around="seam")
        q = f.node("cuff_" + s, "lower_" + s)
        q("vambrace", x, 14.73, -0.06, 3.26, 4.14, 3.86, cuff, around="seam")
        q("binding", x, 13.49, -0.09, 3.58, 0.79, 4.04, "hide", t * 4)
        fist(f, t, s, 2.88 if role == "recruit" else 3.12, skin if role != "captain" else "bark")
        q = f.at("thigh_" + s)
        q("hose", t * 2.12, 9.35, 0, 4.1, 6.68, 4.23, "ink" if role != "instructor" else "smoke")
        q = f.at("shin_" + s)
        q("calf", t * 2.34, 4.31, 0, 3.34, 4.57, 3.63, "ink")
        boot(f, t, s, 4.23, high, boots, "sable")
    return f


def arm(f, side, raise_by, elbow, spread, item=None, roll=0):
    f.show["upper_" + side] = (raise_by, 0, spread)
    f.show["lower_" + side] = (elbow, 0, 0)
    if item:
        f.show["grip_" + side] = (-raise_by - elbow, 0, 0)
        f.show[item] = (0, 0, roll - spread)


def captain():
    f = soldier("captain", 6.6, 9.55, (1.51, 1.81, 1.25), "marine", "mail", "blue", "bark", 5.85)
    q = f.node("hair", "head")
    q("cropped_beard", 0, 23.93, -3.28, 6.14, 1.65, 1.4, "coal")
    q("silver_lock", -1.72, 23.99, -4.01, 0.46, 1.45, 0.19, "grey", -8)
    for t, _ in PAIR:
        q("jaw", t * 3.42, 24.85, -1.53, 1.14, 2.94, 4.42, "coal")
        q("whisker", t * 1.43, 25.02, -3.8, 2.86, 0.78, 0.92, "beard", -t * 10)
    # Open sallet. Low, swept-back horsehair clears a two-block doorway.
    q = f.node("headwear", "head")
    q("skull", 0, 29.91, 0.16, 8.73, 2.93, 8.35, "iron", around="plate")
    q("band", 0, 28.95, 0.07, 9.14, 0.64, 8.63, "brass")
    q("brow", 0, 28.58, -4.01, 9.49, 0.56, 1.98, "blue", rx=-9)
    q("boss", 0, 29.64, -4.22, 1.56, 1.56, 0.53, "brass", 45)
    q("inlay", 0, 29.64, -4.56, 0.86, 0.86, 0.25, "garnet", 45)
    q("ridge", 0, 31.58, 0, 2.26, 0.74, 7.18, "brass")
    q("comb", 0, 32.29, 0.39, 1.8, 1.36, 7.83, "garnet", rx=3)
    q("horsehair", 0, 32.99, 0.74, 2.15, 0.58, 7.68, "red", rx=3)
    for j in range(3):
        q("sweep", 0, 32.22 - j * 1.34, 4.44 + j * 0.89, 1.92 - j * 0.32, 1.48, 2.73,
          ("red", "garnet", "blood")[j], rx=29 + 14 * j)
    q("nape", 0, 26.46, 3.72, 8.41, 4.78, 1.07, "mail")
    for j in range(2):
        q("tail_plate", 0, 27.83 - 1.68 * j, 4.29 + 0.45 * j, 8.83, 1.94, 0.68, "blue", rx=-14, south="plate")
    for t, _ in PAIR:
        q("cheek", t * 4.05, 26.46, 0.04, 1.13, 4.82, 6.17, "blue", -t * 5, around="plate")
        q("edging", t * 4.04, 26.27, -3.08, 1.22, 4.37, 0.39, "brass", -t * 5)
        q("hinge", t * 4.68, 27.63, -1.83, 0.46, 1.48, 1.48, "brass", rx=45)
    q = f.at("coat")
    q("breastplate", 0, 18.75, 0, 9.78, 7.96, 5.97, "iron", around="plate")
    q("gorget", 0, 22.27, 0, 9.96, 1.62, 6.9, "blue", around="plate")
    q("gorget_edge", 0, 21.55, 0, 10.07, 0.42, 7.07, "brass")
    q("scarf", 0, 23.03, 0, 8.94, 1.51, 6.96, "garnet", -3)
    q("baldric", 0, 18.59, -3.41, 2.41, 11.03, 0.58, "garnet", 42, north="braid")
    q("clasp", -2.21, 21.08, -3.88, 1.85, 1.85, 0.53, "brass", 45)
    q("enamel", -2.21, 21.08, -4.23, 1.1, 1.1, 0.32, "marine", 45)
    q("star", -2.21, 21.08, -4.43, 0.59, 0.59, 0.18, "gold")
    q = f.node("mantle", "back")
    q("colours", 0, 17.23, 3.39, 8.78, 11.39, 0.87, "garnet", south="tower")
    q("fringe", 0, 11.57, 3.39, 8.91, 0.59, 1, "sun")
    for t, s in PAIR:
        q = f.at("sleeve_" + s)
        for j in range(3):
            q("lame", t * (6.64 + j * 0.57), 21.67 - j * 1.35, 0, 4.93 - j * 0.79, 2.14, 6.93 - j * 0.41,
              ("blue", "steel", "iron")[j], -t * 10, around="plate")
        q("brass_lip", t * 6.64, 20.81, 0, 5.07, 0.42, 7.07, "brass", -t * 10)
        q("stud", t * 7.59, 21.44, -3.54, 0.71, 0.71, 0.29, "gold", 45)
        q = f.at("cuff_" + s)
        q("bracer", t * 6.6, 15.07, 0, 3.69, 2.55, 4.37, "steel", around="plate")
        q = f.at("shaft_" + s)
        q("greave", t * 2.34, 4.25, -2.16, 2.47, 3.71, 0.54, "blue", north="plate")
    belt(f, "sable", width=10.04)
    skirts(f, "marine", 4.7, "seam", split=True)
    # The journal is held by its spine. The brass corners and ribbon move with it.
    x, y, z = f.origins["grip_l"]
    q = f.node("duty_book", "grip_l")
    q("spine", x, y, z, 1.25, 6.42, 1.57, "hide")
    q("pages", x + 2.53, y, z, 4.43, 5.94, 1.11, "parchment")
    for t, _ in PAIR:
        q("cover", x + 2.39, y, z + t * 0.78, 5.12, 6.42, 0.37, "blood", north="tower")
        q("corner", x + 4.47, y + t * 2.78, z, 1.11, 0.93, 2.08, "brass")
    q("bookmark", x + 3.05, y - 3.51, z, 0.58, 1.56, 0.27, "red", 9)
    f.show["head"] = (1, -7, 0)
    arm(f, "l", 8, 58, 4, "duty_book", 9)
    arm(f, "r", -6, 17, -8)
    return f


def recruit():
    f = soldier("recruit", 5.84, 8.34, (1.07, 1.28, 1.01), "linen", "flax", "hide", "oak", 4.24)
    q = f.node("hair", "head")
    q("nape", 0, 27.76, 3.29, 7.9, 5.74, 1.27, "ginger")
    q("crown", 0, 30, 0, 8.01, 2.31, 7.65, "tawny")
    for t, _ in PAIR:
        q("temple", t * 3.71, 28.68, -0.09, 0.96, 3.55, 7.01, "ginger")
        for j in range(3):
            q("curl", t * 3.63, 29.96 - j * 0.48, 2.61 - 2.47 * j, 1.68, 2.15, 2.8, "tawny", t * (13 - j * 9))
    for j, (x, y, rz) in enumerate(((-2.9, 29.48, -23), (-1.06, 28.95, -31), (1.04, 29.62, -18), (2.85, 29.82, 23))):
        q("forelock", x, y, -3.65 - 0.1 * j, 2.03, 2.35, 1.17, "tawny" if j != 1 else "blonde", rz)
    q("cowlick", -0.57, 31.28, -1.51, 3.43, 1.42, 4.91, "tawny", -19)
    q("whorl", 1.9, 31.05, -1.33, 2.66, 1.28, 3.97, "ginger", 17)
    q = f.at("coat")
    q("tape", 0, 18.5, -2.88, 1.63, 7.73, 0.29, "bark", north="lace")
    q("neckcloth", 0, 22.42, 0, 8.55, 1.63, 6.41, "marine")
    q("fold", 0, 23.04, 0, 7.91, 1.2, 6.82, "lake", -5)
    q("knot", 2.47, 22.56, -3.47, 1.92, 1.58, 1.51, "garnet", 34)
    for t, s in PAIR:
        q("tie", 2.47 + t * 0.55, 21.19, -3.51, 0.87, 2.41 + t * 0.63, 0.58, "red", t * 19)
        a = f.at("sleeve_" + s)
        a("cap", t * 5.84, 21.08, 0, 3.83, 2.86, 4.76, "lake", -t * 7, around="quilt")
        a("piping", t * 5.84, 19.78, 0, 3.89, 0.48, 4.92, "marine", -t * 7)
        a = f.at("cuff_" + s)
        for j in range(3):
            a("wrap", t * 5.84, 14.1 + j * 0.81, 0, 3.49 + 0.04 * j, 0.89, 4.08 + j * 0.04,
              "linen" if j != 1 else "flax", t * (8 - j * 7))
        a = f.at("shin_" + s)
        a("gaiter", t * 2.34, 5.22, 0, 3.74, 2.61, 4.07, "lake")
        a("lace", t * 2.34, 5.52, 0, 3.91, 0.49, 4.29, "cord", t * 11)
    q = f.at("sleeve_l")
    q("patch", 7.83, 20.86, 0, 0.24, 1.83, 2.46, "garnet", -7, east="darn")
    q = belt(f, "hide", "pewter", 8.78)
    q("belt_end", -2.24, 12.45, -3.29, 0.88, 3.81, 0.41, "hide", -14, north="seam")
    skirts(f, "linen", 3.21, "quilt")
    for t, s in PAIR:
        f.at("skirt_" + s)("hem", t * 2.17, 10.43, 0, 4.19, 0.53, 5.45, "marine")
    x, y, z = f.origins["grip_r"]
    q = f.node("waster", "grip_r")
    q("grip", x, y, z, 0.96, 4.65, 0.97, "sable", around="seam")
    q("pommel", x, y - 2.61, z, 1.79, 1.52, 1.36, "oak", 45)
    q("crossguard", x, y + 2.27, z, 6.68, 1.06, 1.32, "oak")
    q("blade", x, y + 9.5, z, 1.89, 13.93, 0.82, "cord", around="staves")
    q("ridge", x, y + 9.59, z - 0.43, 0.58, 12.64, 0.21, "oak")
    for j in range(3):
        q("blunt_wrap", x, y + 15.56 + j * 0.6, z, 2.24 - 0.07 * j, 0.83, 1.22 - 0.05 * j,
          "red" if j == 0 else "flax", -8 + j * 5)
    f.show["head"] = (-3, 8, -4)
    arm(f, "r", 12, 43, -8, "waster", 14)
    arm(f, "l", -8, 20, 7)
    return f


def instructor():
    f = soldier("instructor", 6.52, 9.53, (1.87, 1.77, 1.61), "pine", "teal", "bark", "hide", 5.24)
    q = f.node("hair", "head")
    q("tonsure", 0, 27.17, 3.34, 7.91, 5.13, 1.54, "grey")
    for t, _ in PAIR:
        q("temple", t * 3.69, 28.01, 0.61, 1.22, 2.86, 5.28, "silver", t * 6)
        q("tuft", t * 4.08, 28.36, 1.83, 1.43, 1.69, 4.16, "grey", -t * 21)
        q("sideburn", t * 3.62, 26.66, -2.26, 1.07, 3.47, 2.01, "grey", t * 8)
        q("brow", t * 2.12, 27.98, -3.61, 2.52, 0.58, 0.52, "silver", t * 14)
        q("whisker", t * 1.72, 24.97, -4.07, 3.56, 1.23, 1.54, "silver", -t * 9)
        q("droop", t * 3.06, 24.13, -4.06, 1.25, 2.15, 1.36, "grey", t * 17)
    q("tuft", 0, 23.58, -3.64, 1.69, 1.2, 0.91, "grey")
    q = f.at("coat")
    q("placket", 1.35, 18.67, -2.91, 1.73, 7.86, 0.41, "marine", north="seam")
    for j in range(3):
        q("loop", 1.29, 20.03 - 1.81 * j, -3.31, 4.53, 0.44, 0.37, "cord", 5)
        q("toggle", 2.37, 20.16 - 1.81 * j, -3.67, 0.55, 1.23, 0.43, "brass", 21)
    q("lining", 0, 22.64, 0.43, 9.79, 2.31, 6.79, "bark")
    q("shearling", 0, 23.42, 2.03, 10.13, 1.98, 4.04, "linen")
    for t, s in PAIR:
        q("fleece", t * 3.18, 21.85, -2.96, 4.98, 1.76, 1.87, "flax", t * 27)
        q("lanyard", -2.99 + t * 0.69, 19.57, -3.33, 0.22, 3.83, 0.27, "cord", -t * 19)
        a = f.at("sleeve_" + s)
        a("shoulder", t * 6.54, 21.31, 0, 4.08, 2.91, 5.1, "hide" if t > 0 else "teal", -t * 7,
          around="seam" if t > 0 else "quilt")
        a = f.at("cuff_" + s)
        a("rolled_sleeve", t * 6.52, 15.59, 0, 3.86, 1.71, 4.55, "teal", t * 7, around="seam")
    q("whistle", -2.98, 17.56, -3.54, 0.86, 1.72, 0.75, "brass", -8)
    q("slot", -2.95, 17.78, -3.95, 0.49, 0.28, 0.13, "oil")
    q = f.at("sleeve_l")
    for j in range(3):
        q("service_band", 6.52, 19.66 - j * 0.66, 0, 3.87, 0.36, 4.77, "sun", -6)
    belt(f, "bark", "brass", 9.87)
    skirts(f, "pine", 6.1, "quilt", full=True)
    q = f.at("skirt_l")
    q("repair", 3.35, 8.92, -2.92, 2.62, 2.13, 0.21, "herb", -8, north="darn")
    f.show["head"] = (4, -9, 3)
    arm(f, "l", -10, 17, 6)
    # In presentation the hand counter-rotates to vertical. Size the ferrule to that grip, not bind height.
    x, y, z = f.origins["grip_r"]
    q = f.node("cane", "grip_r")
    arm(f, "r", 9, 30, -7, "cane")
    shoulder = f.origins["upper_r"][1]
    elbow = f.origins["lower_r"][1]
    pitch, _, spread = map(radians, f.show["upper_r"])
    bend = pitch + radians(f.show["lower_r"][0])
    reach = (shoulder - elbow) * cos(pitch) + (elbow - y) * cos(bend) + z * sin(bend)
    floor = y - (shoulder - reach * cos(spread))
    q("staff", x, (y + floor) / 2, z, 0.95, y - floor, 1, "oak", around="staves")
    q("ferrule", x, floor + 0.74, z, 1.21, 1.48, 1.26, "brass")
    q("collar", x, y - 1.6, z, 1.22, 0.84, 1.23, "brass")
    q("handle", x - 0.64, y + 1.71, z, 3.82, 1.23, 1.43, "oak", 4)
    q("beak", x - 2.37, y + 1.19, z, 0.91, 1.59, 1.29, "brass", -18)
    q("eye", x - 1.49, y + 1.61, z - 0.76, 0.57, 0.57, 0.23, "patina", 45)
    return f


def build():
    catalog = json.loads((GEO / "catalog.json").read_text(encoding="utf-8"))
    register(catalog)
    quay_paint.FACES.update(FACES)
    colors.update({"skin_" + name: data[0] for name, data in FACES.items()})
    cast = [captain(), recruit(), instructor()]
    atlas = paint(cast, SHEET, (512, 256), tile)
    for f, scale in zip(cast, (0.941, 0.906, 1.012), strict=True):
        item = CAST[f.name.removeprefix("garrison_")][1]
        f.fit(scale).export(atlas, SHEET, [item])
    write(GEO / "catalog.json", catalog, pretty=True)


if __name__ == "__main__":
    build()
