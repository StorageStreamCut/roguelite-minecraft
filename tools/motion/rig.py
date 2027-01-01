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


def rotation(xyz):
    return Rotation.from_euler("xyz", xyz, degrees=True).as_matrix()


def vector(v):
    return np.round(v, 5).tolist()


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
        bone("fingers_l", "grip_l", (1.24, 0, -1.42), range(1, 4))
        bone("thumb_l", "grip_l", (-1.29, .8, -1.31), [4])
        omit("grip_l", range(1, 5))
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
