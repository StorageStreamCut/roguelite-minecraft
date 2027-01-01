"""Offline constraints for the two C-R05 studies. Units are 1/16 block, facing -Z."""
from functools import lru_cache
from math import hypot, sqrt

import numpy as np
from scipy.interpolate import CubicSpline
from scipy.spatial.transform import Rotation

from rig import rotation


@lru_cache(maxsize=32)
def _spline(keys):
    a = np.array(keys)
    return CubicSpline(a[:, 0], a[:, 1:], bc_type="clamped")


def track(t, *keys):
    """C2 motion between authored breakdowns, zero speed at the ends."""
    return _spline(keys)(t)


def unit(v):
    return v / np.linalg.norm(v)


def align(a, b):
    """Shortest swing, without a roll about the length of the bone."""
    a, b = unit(a), unit(b)
    return Rotation.from_quat([*np.cross(a, b), 1 + np.dot(a, b)]).as_matrix()


def joint(origin, target, pole, a, b):
    delta = target - origin
    d = np.linalg.norm(delta)
    axis = delta / d
    if not abs(a - b) < d < a + b:
        raise ValueError(f"Unreachable target {target}: {d:.3f} for {a:.3f} + {b:.3f}")
    along = (a*a - b*b + d*d) / (2*d)
    bend = unit(pole - axis * np.dot(axis, pole))
    return origin + axis * along + bend * sqrt(a*a - along*along)


def arm(p, side, hand, pole, twist=0):
    """Place the centre of the palm. Never stretch a forearm to meet a prop."""
    upper, lower, grip = "upper_" + side, "lower_" + side, "grip_" + side
    a, b = -p.rig[lower]["offset"][1], -p.rig[grip]["offset"][1]
    shoulder = p.frame(upper)[1]
    elbow = joint(shoulder, hand, pole, a, b)
    chest = p.frame("torso")[0]
    sleeve = align(-chest[:, 1], elbow - shoulder) @ chest
    p.orient(upper, sleeve)
    p.orient(lower, align(elbow - shoulder, hand - elbow) @ sleeve @ rotation([0, twist, 0]))


def boot(x, y, z, yaw, roll=0, toe=0):
    """Contact at toe (negative pitch) or heel, with no sliding around the ankle."""
    flat = rotation([0, yaw, 0])
    sole = flat @ rotation([roll, 0, 0])
    pivot = np.array([0, -y, toe])
    return np.array([x, y, z]) + (flat - sole) @ pivot, sole


def stance(p, hips, yaw, right, left):
    """World-space soles, independent pelvis and ribcage. Includes the ranger's bowed shins."""
    pelvis = rotation([0, yaw, 0])
    p.set("root", [0, yaw, 0])
    p.move("root", hips)
    legs = []
    for side, (target, sole) in zip("rl", (right, left)):
        thigh, shin, foot = "thigh_" + side, "shin_" + side, "foot_" + side
        a, b = (np.array(p.rig[bone]["offset"]) for bone in (shin, foot))
        # Keep a small reserve of knee flexion at the extent of the stride.
        hip = p.frame(thigh)[1]
        delta = target - hip
        reach = np.linalg.norm(a) + np.linalg.norm(b) - .08
        spare = delta[1] + sqrt(reach*reach - delta[0]**2 - delta[2]**2)
        p.p["root"][1] += .5 * (spare - hypot(spare, .12))
        legs.append((side, thigh, shin, foot, a, b, target, sole))
    for side, thigh, shin, foot, a, b, target, sole in legs:
        hip = p.frame(thigh)[1]
        pole = -.6 * sole[:, 2] - .4 * pelvis[:, 2] + (-.32 if side == "r" else .32) * sole[:, 0]
        knee = joint(hip, target, pole, np.linalg.norm(a), np.linalg.norm(b))
        facing = align([0, 0, -1], [pole[0], 0, pole[2]])
        p.orient(thigh, align(facing @ a, knee - hip) @ facing)
        p.orient(shin, align(facing @ b, target - knee) @ facing)
        p.orient(foot, sole)
        if "greave_" + side in p.rig:
            p.set("greave_" + side, .67 * p.r[foot])
            p.set("kneecap_" + side, -.39 * p.r[shin])
