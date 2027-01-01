"""C-R05 authoring rig. Keep the approved C-R04 meshes and texture coordinates intact."""
from __future__ import annotations

from copy import deepcopy
import json
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "src/main/resources/assets/lastcitadel"
FIGURES = ASSETS / "figures/motion"
MOTIONS = ASSETS / "neoforge/animations/entity/classes"
IDS = ("warrior", "ranger", "mage", "priest")
ZERO = (0, 0, 0)
PAGE_STRIPS = 5
SCABBARD_MOUTH = (9.12, -2.0, -5.0)
BLADE_SEAT = 3.98
RACK = (0, 180, 83)
GLOVE_CUT = {"r": .785, "l": .235}


def rotation(xyz):
    return Rotation.from_euler("xyz", xyz, degrees=True).as_matrix()


def vector(v):
    return np.round(v, 5).tolist()


def section(box, x0, x1, y0, y1, z0, z1):
    """Cut an axis-aligned cuboid, keeping the exterior UVs in registration."""
    low, high = np.array([x0, y0, z0]), np.array([x1, y1, z1])
    size = np.array(box["size"])
    piece = deepcopy(box)
    piece["center"] = vector(box["center"] + ((low + high) / 2 - .5) * size)
    piece["size"] = vector(size * (high - low))
    for face, (u0, v0, u1, v1) in {
        "north": (x0, 1-y1, x1, 1-y0), "south": (1-x1, 1-y1, 1-x0, 1-y0),
        "west": (1-z1, 1-y1, 1-z0, 1-y0), "east": (z0, 1-y1, z1, 1-y0),
        "up": (x0, 1-z1, x1, 1-z0), "down": (x0, z0, x1, z1)
    }.items():
        u, v, right, bottom = box["uv"][face]
        piece["uv"][face] = [u + (right-u)*u0, v + (bottom-v)*v0,
                             u + (right-u)*u1, v + (bottom-v)*v1]
    return piece


def make_rig(hero):
    src = json.loads((ASSETS / "figures/classes" / f"{hero}.json").read_bytes())
    bones = src["nodes"]
    for k, bone in bones.items():
        bone["rotation"] = src["poses"]["presentation"][k]

    def bone(name, parent, pivot, indices=(), angle=ZERO, source=None):
        # Indices refer to the approved mesh. Strip after assigning every new pivot.
        original = bones[source or parent]["boxes"]
        pieces = []
        for i in indices:
            box = deepcopy(original[i])
            box["center"] = vector(np.subtract(box["center"], pivot))
            pieces.append(box)
        bones[name] = dict(parent=parent, offset=list(pivot), rotation=list(angle), boxes=pieces)
        return pieces

    def omit(name, indices):
        bones[name]["boxes"] = [b for i, b in enumerate(bones[name]["boxes"]) if i not in indices]

    def hinge(name, parent, index, length):
        """Split off a lower section of an upright box, preserving its UV edges."""
        part = bones[parent]["boxes"][index]
        distal = deepcopy(part)
        original = part["size"][1]
        pivot = part["center"].copy()
        pivot[1] += length - .5 * original
        part["size"][1] -= length
        part["center"][1] += length * .5
        distal["size"][1], distal["center"] = length, [0, -.5 * length, 0]
        for face in ("north", "south", "east", "west"):
            uv = part["uv"][face]
            distal["uv"][face][1] = uv[3] = uv[3] - (uv[3] - uv[1]) * length / original
        bone(name, parent, vector(pivot)).append(distal)

    def wrist(side, indices):
        # Give the glove the existing grip pivot. Its bind pose is identical, so
        # clips that do not animate the wrist still move it with the forearm.
        lower = "lower_" + side
        grip = bones["grip_" + side]
        for i in indices:
            box = bones[lower]["boxes"][i]
            box["center"] = vector(np.subtract(box["center"], grip["offset"]))
            grip["boxes"].append(box)
        omit(lower, indices)

    # Roll each boot separately. All pivots below are in the parent's unrotated space.
    for side in "rl":
        shin = "shin_" + side
        ankle, indices = {
            "warrior": (2.05, range(3, 8)), "ranger": (1.88, range(14, 22)),
            "mage": (1.82, (1, 2)), "priest": (1.5, (1,)),
        }[hero]
        bone("foot_" + side, shin, (0, ankle - abs(bones[shin]["offset"][1]), 0), indices)
        omit(shin, indices)
        if hero == "warrior":
            # The greave slides under the knee cop on a deep lunge.
            plates = (0, 1, 2, 6)
            bone("greave_" + side, shin, bones["foot_" + side]["offset"], plates)
            omit(shin, plates)
            bone("kneecap_" + side, shin, ZERO, range(len(bones[shin]["boxes"])))
            bones[shin]["boxes"].clear()
        elif hero == "priest":
            # Let the heel of the boot roll with the sole, keeping the old UV seam.
            upper = bones[shin]["boxes"][0]
            heel = deepcopy(upper)
            for key in ("north", "south", "east", "west"):
                face = upper["uv"][key]
                heel["uv"][key][1] = face[3] = face[1] + (face[3] - face[1]) * .5
            upper["size"][1] = heel["size"][1] = 3
            upper["center"][1] = -1.5
            heel["center"][1] = 0
            bones["foot_" + side]["boxes"].append(heel)

    if hero == "warrior":
        wrist("r", range(2, 7))
        bone("bracer_r", "lower_r", ZERO, [0])
        omit("lower_r", [0])
        bone("pauldron_r", "upper_r", ZERO, range(1, 19))
        omit("upper_r", range(1, 19))
        bone("mantle", "back", (0, 1, 0.5), range(5, 11))
        omit("back", range(5, 11))
        bone("tabard", "torso", (0, 1, -3.95), range(58, 61))
        for side, sign, first in [("r", -1, 30), ("l", 1, 48)]:
            bone("tasset_" + side, "torso", (sign * 4.1, 1, 0), range(first, first + 6))
        omit("torso", {*range(30, 36), *range(48, 54), *range(58, 61)})

    if hero == "ranger":
        wrist("r", range(5, 13))
        wrist("l", range(5, 13))
        bone("bracer_r", "lower_r", ZERO, range(11))
        omit("lower_r", range(11))
        # Fold the end of each existing bracer into a short flexible wrist.
        # The unscaled parts reproduce the original bracer in the bow shot.
        hinge("wrist_l", "lower_l", 0, .96)
        hinge("wrist_r", "bracer_r", 0, .96)
        # Fold the end of the leather quiver binding over the lower limb.
        hinge("loop_top", "quiver", 47, 2.19)
        hinge("loop_end", "loop_top", 0, 1.22)
        bone("fingers_l", "grip_l", (1.24, 0, -1.42), range(1, 4))
        bone("thumb_l", "grip_l", (-1.29, .8, -1.31), [4])
        omit("grip_l", range(1, 5))
        bone("fingers_r", "grip_r", (-1.24, 0, -1.42), range(1, 4))
        bone("thumb_r", "grip_r", (1.29, .8, -1.31), [4])
        omit("grip_r", range(1, 5))
        # Two folds of the glove surround the handle. Straightening
        # them opens a way out for the riser. With no fold keys the
        # pieces tile the original fist exactly, including in the shot.
        for side, cut in GLOVE_CUT.items():
            grip = "grip_" + side
            studs = bones["fingers_" + side]["offset"]
            bone("studs_" + side, grip, studs, range(1, 4))
            glove = bones[grip]["boxes"][0]
            bones[grip]["boxes"] = [section(glove, 0, 1, 0, 1, cut, 1)]
            for fold, lo, hi in (("inner_", 0, .5), ("outer_", .5, 1)):
                wall = section(glove, lo, hi, 0, 1, 0, cut)
                pin = [1.52 if lo else -1.52, 0, round(3.31*(cut-.5), 5)]
                wall["center"] = vector(np.subtract(wall["center"], pin))
                bone(fold + side, grip, pin).append(wall)
        # Fold the existing pocket into a hollow sleeve, with a continuous
        # channel wide enough for the curved point. +Y follows the blade.
        bone("bow_hook", "quiver", (-5.23, -6.59, 3.14), angle=RACK)
        bone("scabbard", "belt", SCABBARD_MOUTH)
        pocket = bones["belt"]["boxes"]
        for index, name, centre, size, base in (
                (10, "sleeve", 4.52, [1.84, 8.22, 3.64], .037),
                (11, "rim", .34, [2.02, .68, 3.89], 0)):
            part = bone("sheath_" + name, "scabbard", (0, centre, 0), angle=(0, 90, 180))
            leather = dict(pocket[index], center=list(ZERO), rotation=list(ZERO), size=size)
            part.extend((section(leather, 0, .11, base, 1, 0, 1),
                         section(leather, .89, 1, base, 1, 0, 1),
                         section(leather, .11, .89, base, 1, 0, .044),
                         section(leather, .11, .89, base, 1, .9, 1)))
            if base:
                part.append(section(leather, 0, 1, 0, base, 0, 1))
        for name, lo, hi in (("strap", 0, .55), ("link", .55, 1)):
            tab = section(pocket[9], lo, hi, 0, 1, 0, 1)
            tab.update(center=list(ZERO), rotation=list(ZERO))
            bone("sheath_" + name, "belt", ZERO).append(tab)
        pouch = bone("pouch", "belt", pocket[16]["center"], range(16, 20))
        # Fold the belt tab forward over the end of the band.
        pouch[2]["center"][2] -= .26
        omit("belt", {*range(9, 12), *range(16, 20)})
        # The blade rides with the belt even on an additive hit reaction.
        knife = bones.pop("dagger")
        knife.update(parent="scabbard", offset=[0, -BLADE_SEAT, 0], rotation=list(ZERO))
        bones["dagger"] = knife
        bone("mantle", "torso", (0, 10.1, 3.2), range(33, 66))
        omit("torso", range(33, 66))
        bow = bones["short_bow"]["boxes"]
        line = bow[-1]
        assert line["size"][1] == 26.14
        for sign, side, first in [(-1, "bottom", 8), (1, "top", 28)]:
            bone("limb_" + side, "short_bow", (0, sign * 2.72, 0), range(first, first + 20))
            box = deepcopy(line)
            box["size"][1] = 13.07
            box["center"] = [0, sign * 6.535, 0]
            bone("string_" + side, "short_bow", (4.14, 0, 0)).append(box)
        omit("short_bow", range(8, 49))
        # One visual arrow. Its offset is the nock and local -X is the shot direction.
        arrow = bone("arrow", "short_bow", (4.14, 0, -0.81))
        shaft, feather = bones["quiver"]["boxes"][20], bones["quiver"]["boxes"][17]
        steel = bones["dagger"]["boxes"][10]

        def billet(source, xyz, size, angle=ZERO):
            arrow.append(dict(center=xyz, size=size, rotation=angle, uv=source["uv"]))

        billet(shaft, [-9.65, 0, 0], [19.52, .33, .33])
        for sign in (-1, 1):
            billet(feather, [-1.9, sign * .29, 0], [2.28, .42, .24], (0, 0, -sign * 8))
            billet(steel, [-19.4, sign * .28, 0], [2.08, .51, .42], (0, 0, sign * 17))
        billet(steel, [-20.32, 0, 0], [.68, .59, .42], (0, 0, 45))

    if hero in ("mage", "priest"):
        # Split the skirt at centre. Only the internal cut gets a new (invisible) face.
        # The two halves of each existing UV island still meet on its old centreline.
        mage = hero == "mage"
        middle = range(3, 7) if mage else range(1, 5)
        hems = []
        for side, s in (("r", -1), ("l", 1)):
            start = (7 if s < 0 else 22) if mage else (5 if s < 0 else 45)
            cloth = range(start, start + (15 if mage else 6))
            hems.extend(cloth)
            skirt = bone("robe_" + side, "torso", (0, 0, 0), cloth)
            for i in middle:
                box = deepcopy(bones["torso"]["boxes"][i])
                box["size"][0] *= .5
                box["center"][0] = box["size"][0] * s * .5
                for face, direction in (("north", 1), ("south", -1), ("up", 1), ("down", -1)):
                    uv = box["uv"][face]
                    uv[0 if s * direction > 0 else 2] = (uv[0] + uv[2]) * .5
                skirt.append(box)
            if not mage:
                start = 11 if s < 0 else 51
                bone("cape_" + side, "torso", (s * 4, 10, 1), range(start, start + 2))
                bone("stole_" + side, "torso", (s * 2.93, 9.5, -3.7), range(start + 2, start + 34))
                hems.extend(range(start, start + 34))
        if mage:
            # Separate the existing fist from the bell sleeve. The right wrist
            # carries the crystal's full weight, the cuff slides over the elbow.
            wrist("r", range(20, 25))
            bone("mantle", "back", (0, 1, .95), range(22))
            omit("back", range(22))
            bone("sash", "torso", (2.2, 1.3, -4.7), range(52, 63))
            hems.extend(range(52, 63))
            beard = [*range(16, 23), 28, 29, 30, 35, 36, 37, 38]
            bone("beard", "head", (0, 1.35, -4), beard)
            omit("head", beard)
            bone("palm_l", "lower_l", (0, -6.3, -.75), range(20, 26))
            omit("lower_l", range(20, 26))
            for i in range(4):
                part = bones["palm_l"]["boxes"][i + 2]
                xyz = np.add(part["center"], [0, .76, 0])
                bone(f"finger_{i}", "palm_l", vector(xyz), [i + 2])
            omit("palm_l", range(2, 6))
            for side in "rl":
                bone("cuff_" + side, "lower_" + side, ZERO, range(19))
                omit("lower_" + side, range(19))
        else:
            bone("pendant", "belt", (0, -1.42, -.42), range(10, 15))
            omit("belt", range(10, 15))
            bone("palm_l", "lower_l", (0, -5.08, 0), range(4, 8))
            omit("lower_l", range(4, 8))
            # Hinge the existing thumb, knuckles and fingertips independently.
            for i in range(4):
                first = 1 + 2*i
                base, tip = bones["palm_r"]["boxes"][first:first+2]
                z = base["center"][2]
                knuckle = (-1.91, 0, z)
                finger = f"digit_{i}"
                bone(finger, "palm_r", knuckle, [first, first+1])
                bone(f"tip_{i}", finger, (1.91 + tip["center"][0], .37, 0), [1])
                omit(finger, [1])
            bone("thumb_r", "palm_r", (-.41, .34, -1.52), [9, 10])
            omit("palm_r", range(1, 11))

            # The other glove is a closed voxel. Unfold it like the robe:
            # partition the original box into adjoining UV regions. At bind
            # their union is the unmodified glove. No replacement hand mesh.
            glove = bones["palm_l"]["boxes"][0]

            def panel(name, x0, x1, y0, y1, z0, z1):
                piece = section(glove, x0, x1, y0, y1, z0, z1)
                pivot = piece["center"]
                pivot[1] = round(glove["center"][1] + (y1 - .5)*glove["size"][1], 5)
                piece["center"] = [0, -.5 * piece["size"][1], 0]
                bone(name, "palm_l", pivot).append(piece)

            panel("hand_l", 0, 1, 0, 1, 0, .54)
            panel("thumb_l", 0, 1, 0, 1, .77, 1)
            for i in range(4):
                finger = f"knuckle_{i}"
                panel(finger, .75-i*.25, 1-i*.25, 0, 1, .54, .77)
                hinge(f"pad_{i}", finger, 0, 1.05)
            for ridge in bones["palm_l"]["boxes"][1:]:
                ridge["center"] = vector(np.subtract(ridge["center"], bones["hand_l"]["offset"]))
                bones["hand_l"]["boxes"].append(ridge)
            bones["palm_l"]["boxes"].clear()
            # Hinges along one additional leaf. Its recto and verso reuse the
            # two illustrated pages. At rest it lies under the right-hand sheet.
            front = bones["leaf_r"]["boxes"][0]
            rear = bones["leaf_l"]["boxes"][0]
            width = front["size"][0] / PAGE_STRIPS
            margin = front["center"][0] - front["size"][0] * .5
            bone("folio", "book_spine", (0, 0, -.646), angle=(0, 25, 0))
            parent = "folio"
            for i in range(PAGE_STRIPS):
                piece = deepcopy(front)
                piece["size"][0] = width
                piece["center"][0] = width * .5
                piece["uv"]["south"] = rear["uv"]["north"].copy()
                for face in ("north", "south", "up", "down"):
                    uv = piece["uv"][face]
                    start = i if face != "south" else PAGE_STRIPS - i - 1
                    step = (uv[2] - uv[0]) / PAGE_STRIPS
                    uv[0], uv[2] = uv[0] + start * step, uv[0] + (start + 1) * step
                name = f"paper_{i}"
                bone(name, parent, (margin if i == 0 else width, 0, 0)).append(piece)
                parent = name
        omit("torso", {*middle, *hems})

    return {**{k: src[k] for k in ("id", "units", "atlas", "texture")}, "nodes": bones}


class Pose:
    """One authored sample, with absolute local angles and relative displacements."""
    def __init__(self, rig):
        self.rig = rig
        self.r = {n: np.array(b["rotation"], float) for n, b in rig.items()}
        self.p = {}
        self.s = {}

    def add(self, name, xyz):
        self.r[name] += xyz

    def set(self, name, xyz):
        self.r[name] = np.array(xyz, float)

    def move(self, name, xyz):
        self.p[name] = np.array(xyz, float)

    def scale(self, name, xyz):
        self.s[name] = np.array(xyz, float)

    def frame(self, name, relative=None):
        if name == relative:
            return np.eye(3), np.zeros(3)
        b = self.rig[name]
        r, p = self.frame(b["parent"], relative)
        return r @ rotation(self.r[name]), p + r @ np.add(b["offset"], self.p.get(name, ZERO))

    def orient(self, name, matrix, relative=None):
        r, _ = self.frame(self.rig[name]["parent"], relative)
        self.r[name] = Rotation.from_matrix(r.T @ matrix).as_euler("xyz", degrees=True)

    def place(self, name, pos, relative=None):
        b = self.rig[name]
        r, p = self.frame(b["parent"], relative)
        self.p[name] = r.T @ (np.array(pos) - p) - b["offset"]
