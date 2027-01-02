"""Generate the M-R01 v3 control-rig bake without touching v2.1.

The authoring rig in :data:`RIG` has separate pelvis/chest, elbow/hand/
cleaver, knee/foot, cloak and suspension controls.  The destination remains
the seven flat ModelParts used by the v2 figure contract.  Geometry and
texture are copied byte-for-byte from v2.1; only motion and the v3 metadata
are new.

Run ``python -B art/m-r01/v3/generate.py`` to write the v3 package.  Use
``python -B art/m-r01/v3/generate.py --check`` for the independent validator.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from math import acos, asin, atan2, cos, isfinite, pi, sin, tau
from pathlib import Path
from typing import Iterable


HERE = Path(__file__).resolve().parent
SOURCE_MODEL = HERE.parent / "v2" / "export" / "figures" / "soldier.json"
SOURCE_TEXTURE = HERE.parent / "v2" / "export" / "textures" / "entity" / "soldier.png"
MODEL = HERE / "export" / "figures" / "soldier.json"
TEXTURE = HERE / "export" / "textures" / "entity" / "soldier.png"
MOTION = HERE / "export" / "motion" / "soldier.json"
RIG_JSON = HERE / "rig.json"

SOURCE_MODEL_SHA = "693c7e3f5537da566999ae77733fa75c369e1fa70a3f94aa25fe598593453587"
SOURCE_TEXTURE_SHA = "d83c409749d9f5b90afb11c87bb15af823344af10c96436b30c6c32978d59978"

JOINTS = ["body", "head", "right", "left", "step_r", "step_l", "cloak"]
PIVOT = {
    "body": (0.0, 0.0, 0.0),
    "head": (0.0, 0.0, 0.0),
    "right": (-6.0, 2.0, 0.0),
    "left": (6.0, 2.0, 0.0),
    "step_r": (-2.0, 12.0, 0.0),
    "step_l": (2.0, 12.0, 0.0),
    "cloak": (0.0, 1.0, 2.4),
}
FPS = 60
GROUND = 24.0
STANCE = 2.38
TIP = (0.0, 8.0, -16.0)
HIT = 39
START_DISTANCE = 0.34375

REST = (0.105, 0.105, -0.038)
GAZE = (0.071, -0.035, -0.025)
GUARD = (-0.259, 0.100, 0.157)
FIST = (-0.335, -0.090, -0.155)
DRAPE = (0.273, 0.090, -0.027)
GAIT = {"walk": (48, 1.375, 27 / 48), "run": (30, 2.125, 12 / 30)}

RIG = {
    "version": 3,
    "source": {
        "figure": "../v2/export/figures/soldier.json",
        "texture": "../v2/export/textures/entity/soldier.png",
        "figureSha256": SOURCE_MODEL_SHA,
        "textureSha256": SOURCE_TEXTURE_SHA,
        "visibleDetailCount": 82,
    },
    "exportJoints": JOINTS,
    "controls": [
        {"name": "root", "parent": None, "role": "external_path"},
        {"name": "pelvis", "parent": "root", "role": "weight_transfer", "export": "body", "pivot": [0, 12, 0]},
        {"name": "chest", "parent": "pelvis", "role": "counter_rotation", "export": "body", "pivot": [0, 0, 0]},
        {"name": "neck", "parent": "chest", "role": "head_lead", "export": "head", "pivot": [0, -1, 0]},
        {"name": "head", "parent": "neck", "role": "attention", "export": "head", "pivot": [0, -4, -1]},
        {"name": "shoulder_r", "parent": "chest", "role": "right_arm_arc", "export": "right", "pivot": [-6, 2, 0]},
        {"name": "elbow_r", "parent": "shoulder_r", "role": "right_elbow", "export": "right", "pivot": [-6, 8, 0]},
        {"name": "hand_r", "parent": "elbow_r", "role": "right_wrist", "export": "right", "pivot": [-6, 10, 0]},
        {"name": "cleaver_r", "parent": "hand_r", "role": "cleaver_inertia", "export": "right", "pivot": [-6, 12, -5]},
        {"name": "shoulder_l", "parent": "chest", "role": "left_arm_arc", "export": "left", "pivot": [6, 2, 0]},
        {"name": "elbow_l", "parent": "shoulder_l", "role": "left_elbow", "export": "left", "pivot": [6, 8, 0]},
        {"name": "hand_l", "parent": "elbow_l", "role": "left_wrist", "export": "left", "pivot": [6, 10, 0]},
        {"name": "hip_r", "parent": "pelvis", "role": "right_leg_arc", "export": "step_r", "pivot": [-2, 12, 0]},
        {"name": "knee_r", "parent": "hip_r", "role": "right_knee", "export": "step_r", "pivot": [-2, 5, 0]},
        {"name": "ankle_r", "parent": "knee_r", "role": "right_ankle", "export": "step_r", "pivot": [-2, 12, 0]},
        {"name": "foot_r", "parent": "ankle_r", "role": "right_foot_contact", "export": "step_r", "pivot": [-2, 12, 2]},
        {"name": "hip_l", "parent": "pelvis", "role": "left_leg_arc", "export": "step_l", "pivot": [2, 12, 0]},
        {"name": "knee_l", "parent": "hip_l", "role": "left_knee", "export": "step_l", "pivot": [2, 5, 0]},
        {"name": "ankle_l", "parent": "knee_l", "role": "left_ankle", "export": "step_l", "pivot": [2, 12, 0]},
        {"name": "foot_l", "parent": "ankle_l", "role": "left_foot_contact", "export": "step_l", "pivot": [2, 12, 2]},
        {"name": "cloak_mount", "parent": "chest", "role": "cloak_root", "export": "cloak", "pivot": [0, 1, 2.4]},
        {"name": "suspension", "parent": "cloak_mount", "role": "hanging_baldric", "export": "cloak", "pivot": [0, 8, 2.4]},
        {"name": "cloak_hem", "parent": "suspension", "role": "delayed_hem", "export": "cloak", "pivot": [0, 14, 2.4]},
    ],
    "collapse": {
        "body": ["pelvis", "chest"],
        "head": ["neck", "head"],
        "right": ["shoulder_r", "elbow_r", "hand_r", "cleaver_r"],
        "left": ["shoulder_l", "elbow_l", "hand_l"],
        "step_r": ["hip_r", "knee_r", "ankle_r", "foot_r"],
        "step_l": ["hip_l", "knee_l", "ankle_l", "foot_l"],
        "cloak": ["cloak_mount", "suspension", "cloak_hem"],
    },
    "gaitInput": {
        "path": "reference/gait.json",
        "fields": ["hipSide", "hipRise", "chestYaw", "elbow", "knee"],
        "samples": 49,
        "phase0": "right foot (-X) forward contact",
        "signs": {
            "hipSide": "+X is model right / step_l",
            "hipRise": "+Y is up",
            "chestYaw": "+X shoulder moves forward (-Z)",
            "elbow": "+ means right elbow bends",
            "knee": "+ means right knee bends",
        },
    },
}

Vec = tuple[float, float, float]
Pose = dict[str, tuple[Vec, Vec]]


def add(a: Vec, b: Vec) -> Vec:
    return tuple(x + y for x, y in zip(a, b))  # type: ignore[return-value]


def sub(a: Vec, b: Vec) -> Vec:
    return tuple(x - y for x, y in zip(a, b))  # type: ignore[return-value]


def scale(a: Vec, factor: float) -> Vec:
    return tuple(x * factor for x in a)  # type: ignore[return-value]


def blend(a: Vec, b: Vec, amount: float) -> Vec:
    return add(a, scale(sub(b, a), amount))


def rotate(r: Vec, p: Vec) -> Vec:
    """Apply Rx, then Ry, then Rz, i.e. the RzRyRx export convention."""
    x, y, z = p
    a, b, c = r
    y, z = y * cos(a) - z * sin(a), y * sin(a) + z * cos(a)
    x, z = x * cos(b) + z * sin(b), -x * sin(b) + z * cos(b)
    return (x * cos(c) - y * sin(c), x * sin(c) + y * cos(c), z)


def world(joint: tuple[Vec, Vec], point: Vec) -> Vec:
    return add(joint[0], rotate(joint[1], point))


def smooth(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def ease(t: float, a: float, b: float) -> float:
    return smooth((t - a) / (b - a))


def beat(t: float, a: float, b: float, c: float, d: float) -> float:
    return ease(t, a, b) - ease(t, c, d)


def curve(t: float, *keys: tuple[float, float]) -> float:
    """Clamped monotone cubic through authoring keys."""
    if t <= keys[0][0]:
        return keys[0][1]
    if t >= keys[-1][0]:
        return keys[-1][1]
    slopes = [(v - u) / (b - a) for (a, u), (b, v) in zip(keys, keys[1:])]
    tangents = [0.0] + [2 * a * b / (a + b) if a * b > 0 else 0.0 for a, b in zip(slopes, slopes[1:])] + [0.0]
    for i, ((a, u), (b, v)) in enumerate(zip(keys, keys[1:])):
        if a <= t <= b:
            s = (t - a) / (b - a)
            return (u + (v - u) * smooth(s) + (b - a) * s * (1 - s) *
                    ((1 - s) * tangents[i] - s * tangents[i + 1]))
    return keys[-1][1]


def _hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_sources() -> None:
    if _hash(SOURCE_MODEL) != SOURCE_MODEL_SHA:
        raise ValueError(f"v2.1 figure source changed: {SOURCE_MODEL}")
    if _hash(SOURCE_TEXTURE) != SOURCE_TEXTURE_SHA:
        raise ValueError(f"v2.1 texture source changed: {SOURCE_TEXTURE}")


def _valid_gait(values: object, field: str) -> list[float]:
    if not isinstance(values, list) or len(values) != 49:
        raise ValueError(f"gait.{field}: expected 49 floats")
    result = []
    for index, value in enumerate(values):
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not isfinite(float(value)):
            raise ValueError(f"gait.{field}[{index}]: expected finite float")
        if not -1.000001 <= float(value) <= 1.000001:
            raise ValueError(f"gait.{field}[{index}]: expected -1..1")
        result.append(float(value))
    return result


def load_gait(path: Path | None = None) -> tuple[dict[str, list[float]], str]:
    path = path or (HERE / "reference" / "gait.json")
    if not path.exists():
        return ({field: [sin(tau * i / 48.0 + phase) for i in range(49)]
                 for field, phase in {"hipSide": 0.0, "hipRise": pi / 2, "chestYaw": pi, "elbow": -.4, "knee": .7}.items()},
                "debug-sine (reference/gait.json absent)")
    raw = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ValueError("gait.json: expected an object")
    required = ("hipSide", "hipRise", "chestYaw", "elbow", "knee")
    missing = [field for field in required if field not in raw]
    if missing:
        raise ValueError(f"gait.json: missing {', '.join(missing)}")
    return ({field: _valid_gait(raw[field], field) for field in required}, str(path))


class Gait:
    def __init__(self, values: dict[str, list[float]]):
        self.values = values

    def sample(self, field: str, phase: float) -> float:
        """Interpolate the 49-sample cycle, using sample 48 as its endpoint."""
        phase = phase % 1.0
        values = self.values[field]
        position = phase * 48.0
        index = min(47, int(position))
        amount = position - index
        return values[index] * (1.0 - amount) + values[index + 1] * amount


def boot(side: int, travel: float = 0.0, hip_z: float = 0.0, lift: float = 0.0,
         yaw: float = 0.0, width: float = STANCE, knee: float = 0.0,
         foot: float = 0.0) -> tuple[Vec, Vec]:
    """Solve a rigid boot contact while exposing separate knee/foot controls."""
    edge = 2.0 if travel < 0.0 else -3.0
    pitch = asin((travel + edge) / (12.0 * 12.0 + edge * edge) ** .5) - atan2(edge, 12.0)
    pitch += 0.075 * knee
    origin_z = hip_z + travel + edge - (12.0 * sin(pitch) + edge * cos(pitch))
    origin_y = GROUND - (12.0 * cos(pitch) - edge * sin(pitch)) - lift
    return (side * width, origin_y, origin_z), (pitch, yaw + 0.028 * foot, 0.0)


def assemble(pelvis: Vec, chest: Vec, head: Vec, right: Vec, left: Vec,
             legs: list[tuple[Vec, Vec]], cloak: Vec) -> Pose:
    body = (sub(pelvis, rotate(chest, (0.0, 12.0, 0.0))), chest)
    return {
        "body": body,
        "head": (body[0], head),
        "right": (world(body, PIVOT["right"]), right),
        "left": (world(body, PIVOT["left"]), left),
        "step_r": legs[0],
        "step_l": legs[1],
        "cloak": (world(body, PIVOT["cloak"]), cloak),
    }


def idle(u: float) -> Pose:
    a = tau * u
    breath = (0.5 - 0.5 * cos(2 * a)) * (0.87 + 0.13 * sin(a))
    look = 0.237 * beat(u, 0.14, 0.23, 0.34, 0.49) - 0.12 * beat(u, 0.61, 0.71, 0.755, 0.918)
    listen = 0.059 * beat(u, 0.19, 0.34, 0.42, 0.58)
    return assemble(
        (0.18 * sin(a), 12.0 - 0.135 * breath, 0.0),
        add(REST, (-0.027 * breath, listen, 0.014 * sin(a))),
        add(GAZE, (-0.038 * breath + 0.018 * sin(a), look, 0.55 * listen)),
        add(GUARD, (0.034 * sin(2 * a), 0.023 * sin(a), 0.019 * breath)),
        add(FIST, (-0.05 * breath, 0.02 * sin(a), -0.009 * sin(2 * a))),
        [boot(s) for s in (-1, 1)],
        add(DRAPE, (0.027 * sin(2 * a) - 0.014 * breath, 0.5 * listen, 0.035 * sin(a))),
    )


def gait_pose(name: str, u: float, gait: Gait) -> Pose:
    _, stride, support = GAIT[name]
    running = name == "run"
    legs: list[tuple[Vec, Vec]] = []
    for side in (-1, 1):
        phase = (u + (0.0 if side == -1 else 0.5)) % 1.0
        swing = max(0.0, (phase - support) / (1.0 - support))
        travel = 16.0 * stride * (phase - support / 2.0 - smooth(swing))
        knee_ref = gait.sample("knee", phase if side == -1 else phase + 0.5)
        knee = (0.09 + 0.13 * max(0.0, knee_ref)) * sin(pi * swing) ** 2
        lift = (2.07 if running else 1.24) * sin(pi * swing) ** 2 * (1.0 + 0.23 * sin(tau * swing))
        lift += 0.24 * max(0.0, knee_ref) * sin(pi * swing) ** 2
        foot = 0.35 * sin(pi * swing) + 0.10 * knee_ref
        legs.append(boot(side, travel, lift=lift, knee=knee, foot=foot))

    hip_side = 0.34 * gait.sample("hipSide", u)
    hip_rise = 0.16 * gait.sample("hipRise", u)
    phase = tau * (u - support / 2.0)
    weight = sin(phase)
    arm_swing = -sin(phase - 0.20)
    spring = 0.5 - 0.5 * cos(2 * phase - 0.31)
    y = max(p[1] for p, _ in legs) + (0.48 if running else 0.26) * cos(2 * phase - 0.36) + hip_rise
    pelvis = (hip_side - (0.35 if running else 0.43) * cos(phase), y, 0.0)
    lean = 0.245 if running else 0.129
    chest_yaw = -((0.248 if running else 0.155) * sin(phase + 0.13)) + 0.115 * gait.sample("chestYaw", u)
    chest_roll = -(0.072 if running else 0.055) * cos(phase - 0.14)
    chest = (lean + 0.039 * spring, chest_yaw + 0.053, chest_roll - 0.036)

    # The head looks a fraction before the chest turns; right/left arm timing
    # is deliberately unequal so the cleaver never reads as a pendulum.
    head = (0.073 + 0.026 * cos(2 * phase - 0.65), 0.21 * chest_yaw - 0.018 + 0.045 * sin(phase - 0.55),
            0.34 * chest_roll - 0.022)
    elbow_r = 0.16 * max(0.0, gait.sample("elbow", u)) + 0.04 * sin(phase + 0.77)
    delayed_elbow = gait.sample("elbow", u - 0.08)
    right = ((-0.39 if running else -0.245) + (0.546 if running else 0.302) * arm_swing + 0.11 * elbow_r,
             0.119 + 0.087 * weight + 0.035 * gait.sample("chestYaw", u - 0.04),
             0.216 + 0.044 * cos(phase - 0.35) + 0.09 * delayed_elbow)
    elbow_l = 0.12 * max(0.0, gait.sample("elbow", u + 0.5))
    left = ((-0.319 if running else -0.215) - (0.737 if running else 0.477) * arm_swing - 0.07 * elbow_l,
            -0.089 + 0.105 * chest_yaw - 0.022 * gait.sample("hipSide", u + 0.12),
            -0.321 + 0.057 * cos(phase + 0.20) - 0.035 * elbow_l)

    # Cloak and hanging suspension trail pelvis/chest by a measured delay.
    delayed = u - (0.075 if running else 0.11)
    drape_phase = tau * (delayed - support / 2.0)
    suspension = 0.045 * gait.sample("hipSide", delayed) + 0.03 * sin(drape_phase - 0.4)
    cloak = (0.866 if running else 0.485) + (0.118 if running else 0.074) * sin(2 * drape_phase - 1.1)
    cloak += suspension
    cloak = (cloak, 0.05 - (0.141 if running else 0.108) * sin(drape_phase - 0.49),
             -0.031 - 0.102 * cos(drape_phase - 0.66) + 0.04 * suspension)
    return assemble(pelvis, chest, head, right, left, legs, cloak)


def turn(sign: int, u: float) -> Pose:
    yaw = sign * pi / 2.0 * smooth(u)
    legs: list[tuple[Vec, Vec]] = []
    for side in (-1, 1):
        first_window = ((0.0, 0.22), (0.5, 0.78)) if side == -sign else ((0.22, 0.5), (0.78, 1.0))
        first = sum(ease(u, a, b) for a, b in first_window[:1])
        second = sum(ease(u, a, b) for a, b in first_window[1:])
        mid = 1 / 3 if side == -sign else 2 / 3
        relative = sign * pi / 2 * (mid * first + (1 - mid) * second) - yaw
        up = sin(pi * (first + second))
        width = STANCE + 0.83 * (first - second) + 0.3 * abs(up)
        origin = rotate((0.0, relative, 0.0), (side * width, 12.0 - 1.02 * abs(up), 0.0))
        legs.append((origin, (0.0, relative, 0.0)))
    shift = sign * sin(2 * tau * u) * sin(pi * u)
    lead = sign * beat(u, 0.0, 0.315, 0.53, 1.0)
    eye = sign * beat(u, 0.0, 0.20, 0.34, 0.845)
    dip = sin(2 * tau * u) ** 2
    return assemble(
        (0.37 * shift, 12.0 + 0.183 * dip, 0.34 * sin(pi * u) ** 2),
        add(REST, (0.047 * dip, 0.192 * lead, 0.084 * shift)),
        add(GAZE, (0.034 * dip, 0.464 * eye, 0.042 * shift)),
        add(GUARD, (0.105 * shift, 0.135 * lead, 0.075 * dip + 0.037 * abs(lead))),
        add(FIST, (-0.159 * shift, 0.185 * lead, -0.068 * dip - 0.164 * beat(u, 0.08, 0.3, 0.74, 0.94))),
        legs,
        add(DRAPE, (0.176 * dip, -0.116 * lead, -0.204 * lead + 0.067 * shift)),
    )


def hurt(f: float) -> Pose:
    recoil = beat(f, 0, 5, 5, 17)
    snap = beat(f, 0, 3, 3, 13)
    brace = beat(f, 5, 13, 13, 30)
    drag = beat(f, 3, 10, 11, 26)
    z = 0.86 * recoil - 0.31 * brace
    return assemble(
        (0.53 * recoil, 12.0 + 0.6 * brace, z),
        add(REST, (-0.346 * recoil + 0.154 * brace, -0.259 * recoil, 0.104 * recoil)),
        add(GAZE, (-0.39 * snap + 0.213 * brace, -0.307 * snap, 0.087 * recoil)),
        add(GUARD, (-0.47 * drag + 0.179 * brace, 0.16 * drag, 0.24 * drag)),
        add(FIST, (-0.694 * recoil, 0.145 * recoil, -0.138 * drag - 0.205 * recoil)),
        [boot(s, -z, z) for s in (-1, 1)],
        add(DRAPE, (0.319 * drag, -0.23 * drag, 0.09 * brace)),
    )


def attack(f: float) -> Pose:
    load = beat(f, 0, 22, 27, 40)
    drive = beat(f, 27, 41, 47, 95)
    settle = beat(f, 50, 68, 71, 105)
    lunge = beat(f, 20, 37, 75, 106)
    elbow = beat(f, 20, 31, 54, 86)
    delayed_load = beat(f - 7, 0, 22, 27, 40)
    z = 1.13 * load - 2.17 * drive - 0.56 * settle
    pelvis = (0.537 * load - 0.709 * drive - 0.15 * settle, 12.0 + 0.488 * load + 0.749 * drive, z)
    legs = [
        boot(-1, -4.65 * lunge - z, z, 1.66 * sin(pi * lunge) ** 2, width=STANCE + 0.48 * lunge),
        boot(1, -z, z),
    ]
    chest = add(REST, (-0.168 * load + 0.244 * drive + 0.044 * settle,
                       0.404 * load - 0.624 * drive - 0.21 * settle,
                       0.103 * load - 0.129 * drive))
    head = add(GAZE, (-0.079 * load + 0.097 * drive, 0.09 * load - 0.089 * drive, -0.058 * drive))
    right_pitch = curve(f, (0, GUARD[0]), (6, -0.168), (21, -1.625), (29, -1.854),
                        (33, -1.769), (38, -0.663), (39, -0.331), (46, 0.294),
                        (55, 0.217), (72, 0.265), (98, -0.411), (113, -0.304), (129, GUARD[0]))
    right_roll = curve(f, (0, GUARD[2]), (13, 0.312), (23, 0.097), (29, 0.115),
                       (39, 0.084), (47, 0.215), (80, 0.283), (107, 0.125), (129, GUARD[2]))
    right_yaw = curve(f, (0, GUARD[1]), (15, 0.47), (30, 0.592), (34, 0.418),
                      (39, -0.35413291), (46, -0.799), (62, -0.608), (90, 0.225), (129, GUARD[1]))
    # Elbow leads the wrist, while the cleaver's inertia settles later.
    right = (right_pitch + 0.065 * elbow, right_yaw + 0.018 * delayed_load,
             right_roll + 0.035 * beat(f - 5, 20, 31, 59, 94))
    left = add(FIST, (-0.721 * load + 0.804 * drive, 0.144 * load + 0.093 * drive, -0.435 * drive))
    cape = add(DRAPE, (0.169 * delayed_load + 0.521 * beat(f - 9, 32, 48, 48, 77) + 0.091 * settle,
                       0.28 * beat(f - 5, 7, 29, 31, 46) - 0.41 * beat(f - 7, 38, 53, 54, 94),
                       0.158 * delayed_load - 0.274 * beat(f - 8, 35, 47, 49, 83)))
    return assemble(pelvis, chest, head, right, left, legs, cape)


def interpolate_pose(a: Pose, b: Pose, amount: float) -> Pose:
    return {joint: (blend(a[joint][0], b[joint][0], amount), blend(a[joint][1], b[joint][1], amount))
            for joint in JOINTS}


def frame_pose(name: str, index: int, gait: Gait) -> Pose:
    if name == "idle":
        return idle(index / 240.0)
    if name == "start":
        u = index / 48.0
        return interpolate_pose(idle(0.0), gait_pose("walk", u, gait), smooth(u))
    if name == "walk" or name == "run":
        n = GAIT[name][0]
        return gait_pose(name, index / n, gait)
    if name == "stop":
        u = index / 48.0
        return interpolate_pose(gait_pose("walk", 1.0 - u, gait), idle(0.0), smooth(u))
    if name == "turn_l":
        return turn(-1, index / 48.0)
    if name == "turn_r":
        return turn(1, index / 48.0)
    if name == "hurt":
        return hurt(index)
    if name == "attack":
        return attack(index)
    raise KeyError(name)


def pack(pose: Pose) -> list[float]:
    values: list[float] = []
    for joint in JOINTS:
        origin, rotation = pose[joint]
        values.extend(round(float(value), 7) or 0.0 for value in sub(origin, PIVOT[joint]) + rotation)
    return values


def unpack(frame: Iterable[float]) -> Pose:
    row = list(frame)
    result: Pose = {}
    for offset, joint in zip(range(0, 42, 6), JOINTS):
        result[joint] = (add(PIVOT[joint], tuple(row[offset:offset + 3])), tuple(row[offset + 3:offset + 6]))  # type: ignore[arg-type]
    return result


def clip_path(name: str, index: int, intervals: int) -> list[float]:
    u = index / intervals
    if name == "walk":
        return [round(GAIT["walk"][1] * u, 7), 0.0]
    if name == "run":
        return [round(GAIT["run"][1] * u, 7), 0.0]
    if name in ("start", "stop"):
        return [round(START_DISTANCE * smooth(u), 7), 0.0]
    if name == "turn_l":
        return [0.0, round(-pi / 2.0 * smooth(u), 7)]
    if name == "turn_r":
        return [0.0, round(pi / 2.0 * smooth(u), 7)]
    return [0.0, 0.0]


def build_bake(gait_path: Path | None = None) -> dict:
    gait_values, _ = load_gait(gait_path)
    gait = Gait(gait_values)
    clips: dict[str, dict] = {}

    specs = {
        "idle": (240, True, 0.0),
        "start": (48, False, 0.0),
        "walk": (48, True, GAIT["walk"][1]),
        "stop": (48, False, 0.0),
        "run": (30, True, GAIT["run"][1]),
        "turn_l": (48, False, 0.0),
        "turn_r": (48, False, 0.0),
        "hurt": (30, False, 0.0),
        "attack": (129, False, 0.0),
    }
    for name, (intervals, loop, stride) in specs.items():
        clips[name] = {
            "loop": loop,
            "strideBlocks": stride,
            "frames": [pack(frame_pose(name, i, gait)) for i in range(intervals + 1)],
            "path": [clip_path(name, i, intervals) for i in range(intervals + 1)],
        }
    return {"fps": FPS, "joints": JOINTS, "clips": clips}


def write_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, separators=(",", ":"), ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


def write_outputs() -> None:
    verify_sources()
    MODEL.parent.mkdir(parents=True, exist_ok=True)
    TEXTURE.parent.mkdir(parents=True, exist_ok=True)
    MOTION.parent.mkdir(parents=True, exist_ok=True)
    MODEL.write_bytes(SOURCE_MODEL.read_bytes())
    TEXTURE.write_bytes(SOURCE_TEXTURE.read_bytes())
    write_json(RIG_JSON, RIG)
    write_json(MOTION, build_bake())
    print(f"Wrote v3 figure: {MODEL}")
    print(f"Wrote v3 texture: {TEXTURE}")
    print(f"Wrote v3 rig: {RIG_JSON}")
    print(f"Wrote v3 motion: {MOTION}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="validate existing v3 outputs without writing")
    args = parser.parse_args()
    if args.check:
        from validate import validate_outputs
        validate_outputs()
    else:
        write_outputs()


if __name__ == "__main__":
    main()
