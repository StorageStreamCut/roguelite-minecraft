"""Foot plants, weight shifts, follow-through and reactions. Offline authoring only."""
from math import acos, atan2, cos, degrees, pi, radians, sin, sqrt
from typing import NamedTuple
from functools import lru_cache
from scipy.interpolate import CubicHermiteSpline, PchipInterpolator
import numpy as np
from rig import Pose, rotation

TAU = 2 * pi


class Gait(NamedTuple):
    seconds: float
    stride: float     # distance per full cycle in 1/16 block units
    stance: float     # proportion spent in contact
    lift: float       # ankle travel above the sole roll
    bank: float
    lean: float
    twist: float
    arm: float


# A double-support march, a quick bounding step, a staff-led stride and a measured procession.
WALK = {
    "warrior": Gait(1.16, 14.5, .61, 1.65, .61, 5, 6, 12),
    "ranger": Gait(.84, 16.8, .56, 2.15, .41, 10, 10, 21),
    "mage": Gait(1.10, 13.2, .62, 1.65, .51, 6, 7, 16),
    "priest": Gait(1.26, 12.6, .63, 1.4, .45, 2, 4, 12),
}
RUN = {
    "warrior": Gait(.76, 24.4, .41, 3.45, .55, 14, 11, 23),
    "ranger": Gait(.60, 28.5, .35, 4.35, .39, 23, 16, 37),
    "mage": Gait(.74, 22.2, .405, 3.45, .4, 15, 11, 26),
    "priest": Gait(.80, 21.6, .43, 3.25, .39, 10, 9, 21),
}
BREATH = {"warrior": 3.4, "ranger": 2.8, "mage": 3.8, "priest": 4.4}


def ease(x):
    x = max(0, min(1, x))
    return x * x * (3 - 2 * x)


def rise(t, start, end):
    return ease((t - start) / (end - start))


def accent(t, start, apex, end):
    return rise(t, start, apex) - rise(t, apex, end)


def legs(p, dy, placements, sway=0, slide=0, gait=False):
    """Solve two links from the ankle targets. Drop the pelvis to stay in reach."""
    for side, (forward, lift, pitch) in zip("rl", placements):
        l = -p.rig["shin_" + side]["offset"][1] - p.rig["foot_" + side]["offset"][1]
        limit = sqrt(max(1, l*l - (forward - slide)**2 - sway**2)) - l + lift
        if gait:
            # Leave a little bend at full reach, avoiding a knee snap at heel strike.
            limit -= .11
            dy = min(dy, limit) - .08 * max(0, 1 - abs(dy - limit) / .32)**2
        else:
            dy = min(dy, limit)
    p.move("root", [sway, dy, -slide])
    for side, (forward, lift, pitch) in zip("rl", placements):
        thigh, shin, foot = "thigh_" + side, "shin_" + side, "foot_" + side
        a, b = -p.rig[shin]["offset"][1], -p.rig[foot]["offset"][1]
        down = a + b + dy - lift
        lateral = atan2(-sway, down)
        vertical = np.hypot(down, sway)
        z = forward - slide
        bend = acos(np.clip((vertical**2 + z*z - a*a - b*b) / (2*a*b), -1, 1))
        hip = atan2(z, vertical) + atan2(b * sin(bend), a + b * cos(bend))
        yaw = p.rig[shin]["rotation"][1]
        p.set(thigh, (degrees(hip), 0, degrees(lateral)))
        flex = rotation([-degrees(bend), 0, 0]) @ rotation([0, yaw, 0])
        p.orient(shin, flex, thigh)
        p.orient(foot, rotation([pitch, yaw, 0]), "root")
        if "greave_" + side in p.rig:
            p.set("greave_" + side, .67 * p.r[foot])
            p.set("kneecap_" + side, -.39 * p.r[shin])
    return dy


def cloth(hero, p, drag=0, wave=0):
    """Secondary motion in local coordinates. Compensate the long robes at the waist."""
    pitch, yaw, roll = p.r["torso"]
    dy = p.p.get("root", [0, 0, 0])[1]
    if hero == "warrior":
        p.add("mantle", [-drag * 1.32 + min(0, pitch) * .28, -yaw * .21, wave * 2.7])
        p.add("tabard", [max(0, -pitch * .55) + 2.4 * wave, -yaw * .26, wave * 2.7])
        for s in "rl":
            p.add("tasset_" + s, [p.r["thigh_" + s][0] * .64 - pitch * .32, -yaw * .28, 0])
    elif hero == "ranger":
        p.add("mantle", [-drag * .93 + wave * 3, -yaw * .18, wave * 2])
        p.add("quiver", [-drag * .38, -yaw * .11, wave * 2.2])
    else:
        for i, side in enumerate("rl"):
            leg = p.r["thigh_" + side][0]
            knee = p.r["shin_" + side][0]
            fold = np.clip(.74 * leg + .36 * knee, -27, 33)
            # The skirt follows the legs below the waist, not the twist in the shoulders.
            p.orient("robe_" + side, rotation([fold, yaw * .21, roll * .17]), "root")
            length = min(1.015, max(.73, 1 + .084 * min(0, dy) - abs(fold) * .0032))
            p.scale("robe_" + side, [1, length, 1])
            if hero == "priest":
                p.add("cape_" + side, [-drag - 1.7 * wave * (-1)**i, -yaw * .10, -roll * .14])
                p.add("stole_" + side, [max(.5 * fold, -.8) - .55 * pitch, -yaw * .21, wave])
                p.scale("stole_" + side, [1, min(1, 1 + dy * .041), 1])
        if hero == "mage":
            p.add("mantle", [-drag * 1.45 + 2 * wave, -yaw * .16, wave * 2.5])
            p.add("sash", [max(0, .52 * p.r["thigh_l"][0]) - .57 * pitch, -yaw * .32, 2 * wave])
            p.add("beard", [max(0, -pitch * .29) + 3 * wave, 1.2 * wave, 2 * wave])
            p.add("hat", [1.4 * wave, 0, 1.9 * wave])
        else:
            p.add("back", [-drag * 1.18 + wave * 1.7, -yaw * .13, -roll * .25])
            p.add("pendant", [-pitch * .52 + 2.1 * wave, 0, 4 * wave])


def idle(hero, rig, t):
    p = Pose(rig)
    a = TAU * t
    inhale, shift, lag = sin(a), sin(a - .8), sin(a - 1.25)
    if hero == "warrior":
        p.move("torso", [.22 * shift, .24 * inhale, -.09 * inhale])
        p.add("torso", [1.7 * inhale, 2.9 * shift, .82 * shift])
        p.add("head", [-1.4 * shift, 6 * sin(a + .32), -.7 * lag])
        p.add("upper_r", [-2.4 * shift, 0, 1.3 * inhale])
        p.add("lower_r", [3.8 * lag, 0, 0])
        p.add("sword_shield", [-2.8 * lag, 1.6 * shift, 2 * lag])
        p.add("upper_l", [1.6 * shift, 0, -1.6 * lag])
        p.add("shield", [-1.8 * shift, 2 * inhale, 1.3 * lag])
    elif hero == "ranger":
        glance = accent(t, .12, .29, .55) - .64 * accent(t, .57, .81, .98)
        legs(p, -.63 + .16 * inhale, [(0, 0, 0)] * 2, .57 * shift)
        p.add("torso", [-4 + 1.3 * inhale, 4 * glance, 1.85 * shift])
        p.add("head", [1.6 + 2.2 * shift, 13.5 * glance, -1.6 * lag])
        p.add("upper_r", [6 + 3.5 * shift, 1.7 * lag, -3 * inhale])
        p.add("lower_r", [3 * inhale, 0, 2.2 * lag])
        p.add("short_bow", [-3 * shift, 7 + 2 * inhale, 1.45 * shift])
        p.add("upper_l", [-3 * shift, 2.2 * lag, 3 * lag])
        p.add("dagger", [6 * shift, 5 * lag, -3 * inhale])
    elif hero == "mage":
        p.move("torso", [.24 * shift, .23 * inhale, -.18 * shift])
        p.add("torso", [1.6 * inhale, 2.8 * shift, lag])
        p.add("head", [3 * lag, 6 * inhale, -1.6 * inhale])
        p.add("upper_r", [1.7 * lag, 0, -1.1 * inhale])
        p.add("lower_r", [3 * shift, 0, 0])
        p.add("staff", [-2 * shift, 2.6 * lag, 1.1 * lag])
        p.add("lower_l", [8 * lag, 0, -2 * inhale])
        p.add("palm_l", [8 * inhale, 3 * lag, 0])
        for i in range(4):
            p.add(f"finger_{i}", [9 + 8 * sin(a - i * .51), 0, 0])
    else:
        p.move("torso", [.14 * shift, .21 * inhale, 0])
        p.add("torso", [1.1 * inhale, 2.4 * shift, .5 * shift])
        p.add("head", [-3 + 3.7 * lag, 8 + 8.6 * shift, .8 * shift])
        p.add("upper_r", [3 * inhale, 0, 1.6 * shift])
        p.add("lower_r", [2 * lag, 0, 0])
        p.add("palm_r", [-2 * inhale, 4 * lag, -2 * shift])
        p.add("lower_l", [2.4 * shift, 0, 1.3 * lag])
    cloth(hero, p, .65, lag * .68)
    return p


@lru_cache(maxsize=8)
def swing_path(g, run):
    # Match the speed of the supporting foot at both ends of a free step.
    d, stride = g.stance, g.stride
    a = .5 * d * stride
    v = -stride * (1 - d)
    fore = CubicHermiteSpline(
        [0, .17, .46, .74, .91, 1], [-a, -a + .077 * v, -.23*a, .68*a, a - .04*v, a],
        [v, 0, 3.8*a, 2.65*a, 0, v])
    toe = 16 if run else 10
    u = [0, .17, .32, .48, .63, .74, .88, 1]
    pitch = PchipInterpolator(u, [-toe,-39,-51,-39,-20,-3,9,7] if run else [-toe,-20,-26,-19,-10,-1,7,7])
    h = g.lift
    height = PchipInterpolator(u, [
        4.72 * sin(radians(toe)), h * .91, h * 1.09, h, h * .81,
        h * .68, h * .45, 3.05 * sin(radians(7))])
    return fore, pitch, height


def footprint(g, phase, run):
    d = g.stance
    if phase < d:
        angle = 7 * (1 - rise(phase / d, 0, .23)) - (16 if run else 10) * rise(phase / d, .66, 1)
        lift = max(3.05 * sin(radians(angle)), -4.72 * sin(radians(angle)))
        return g.stride * (.5 * d - phase), lift, angle
    u = (phase - d) / (1 - d)
    fore, pitch, height = swing_path(g, run)
    angle = float(pitch(u))
    lift = max(float(height(u)), -4.72 * sin(radians(angle)) + .15 * sin(pi * u))
    return float(fore(u)), lift, angle


def stride(hero, rig, t, run):
    g = (RUN if run else WALK)[hero]
    p = Pose(rig)
    a = TAU * (t - g.stance * .5)
    swing, wave, rock = -sin(a), sin(a - .64), cos(2 * a)
    dy = (-.56 - 1.02 * rock) if run else (-.72 + .52 * rock)
    legs(p, dy, [footprint(g, (t + o) % 1, run) for o in (0, .5)], -g.bank * cos(a), gait=True)
    lift = (2.3 if run else 1.25) * sin(2 * a - .7)
    p.add("torso", [-g.lean + lift, -g.twist * swing, 2.4 * cos(a)])
    p.add("head", [g.lean * .84 - lift * .55, g.twist * swing * .79, -1.65 * cos(a)])
    arm = g.arm * swing
    if hero == "warrior":
        p.add("upper_r", [-arm * .49, -3 * wave, -6 if run else -3])
        p.add("lower_r", [(14 if run else 5) + arm * .16, 0, 0])
        p.add("sword_shield", [arm * .31 + (3 if run else -1), 3 * wave, -6 + 3 * wave])
        p.add("upper_l", [arm * .59, -4 * wave, 4 - 2 * wave])
        p.add("lower_l", [23 if run else 6, 0, 0])
        p.add("shield", [-arm * .57 - (3 if run else 1), -5, -5 + 2 * swing])
    elif hero == "ranger":
        p.add("upper_r", [-.71 * arm, -6 * wave, 7 + 4 * wave])
        p.add("lower_r", [(25 if run else 10) + 4 * wave, 0, 7])
        p.add("short_bow", [arm * .38 + (13 if run else 10), 22 if run else 17, (21 if run else 12) + 6 * wave])
        p.add("upper_l", [arm * 1.14, 0, -4 + 5 * swing])
        p.add("lower_l", [(44 if run else 15) - arm * .17, 0, 0])
        p.add("dagger", [-arm * .3 - (36 if run else 9), -12 * wave, -6])
    elif hero == "mage":
        p.add("upper_r", [-arm * .68, 0, 6])
        p.add("lower_r", [(-4 if run else -9) + 5 * wave, 0, 0])
        p.add("staff", [g.lean * .86 + 8 + arm * .51, 0, (10 if run else 1) + 4 * wave])
        p.add("upper_l", [arm, -4 * swing, -7])
        p.add("lower_l", [(31 if run else 3) - .26 * arm, 0, 0])
        p.add("palm_l", [9 - arm * .37, 0, 0])
        for i in range(4):
            p.add(f"finger_{i}", [16 + i * 4 + 2 * wave, 0, 0])
    else:
        p.add("upper_r", [-arm * .26, 3, 5])
        p.add("lower_r", [g.lean + .17 * arm, 0, 0])
        p.add("palm_r", [wave * 6, swing * 6, 0])
        p.add("upper_l", [.98 * arm, 0, 6 + 3 * wave])
        p.add("lower_l", [(34 if run else 9) - arm * .19, 0, 0])
        p.move("book_float", [wave * .45, .34 * rock, 1.03 * wave])
        p.add("book_float", [g.lean * .7, g.twist * .69 * swing, 4 * wave])
    cloth(hero, p, (7.5 if run else 2.7) + .81 * rock, wave)
    return p


# Phase .20 is toe-off and .72 is ground contact. Actual world height belongs to the entity.
JUMPS = {"warrior": 1.29, "ranger": 1.04, "mage": 1.21, "priest": 1.34}
HITS = {"warrior": .67, "ranger": .54, "mage": .77, "priest": .72}


def jump(hero, rig, t):
    p = Pose(rig)
    prep = accent(t, 0, .125, .215)
    lift = accent(t, .12, .23, .42)
    tuck = accent(t, .195, .41, .70)
    flight = accent(t, .18, .43, .73)
    land = accent(t, .665, .795, 1)
    drag = accent(t, .20, .58, .86)
    settle = accent(t, .8, .89, 1)
    w = {"warrior": 1.09, "ranger": 1.19, "mage": .88, "priest": .76}[hero]
    crouch = (1.72 * prep + 2.4 * land) * w
    reach = 2.58 * w
    placements = [(reach * tuck, 3.3 * w * tuck, -9 * flight),
                  (-1.84 * w * tuck, 2.89 * w * tuck, -24 * flight)]
    if hero in ("mage", "ranger"):
        placements.reverse()
    legs(p, -crouch, placements, .22 * tuck)
    p.add("torso", [-7.3 * crouch + 5.2 * lift - 6 * tuck + 1.8 * settle, 8 * tuck, 2 * tuck])
    p.add("head", [4 * crouch + 6 * lift - 6 * drag, -6.5 * tuck, -2 * tuck])
    extension = lift + flight * .66
    if hero == "warrior":
        p.add("upper_r", [-12 * prep + 22 * extension - 9 * land, 0, -14 * tuck])
        p.add("lower_r", [8 * prep + 3 * tuck + 7 * land, 0, 0])
        p.add("sword_shield", [10 * prep - 22 * extension - 10 * land, 15 * tuck, -12 * lift])
        p.add("upper_l", [15 * land + 19 * extension, -6 * tuck, 14 * tuck])
        p.add("lower_l", [27 * land + 16 * prep, 0, 0])
        p.add("shield", [-16 * extension - 18 * land, -12 * tuck, -8 * tuck])
    elif hero == "ranger":
        p.add("upper_r", [29 * extension - 12 * prep, 22 * tuck, -26 * flight])
        p.add("lower_r", [23 * prep - 23 * flight + 32 * land, 0, 0])
        p.add("short_bow", [-12 * extension + 17 * tuck, 25 * flight + 21 * land + 16 * prep, -16 * tuck + 13 * land + 8 * prep])
        p.add("upper_l", [-36 * tuck - 17 * prep + 23 * land, -15 * tuck, 40 * flight])
        p.add("lower_l", [-16 * flight + 15 * land, 0, 0])
        p.add("dagger", [10 * land - 34 * flight, 18 * tuck, -37 * flight])
    elif hero == "mage":
        p.add("upper_r", [31 * extension - 16 * prep, 9 * tuck, -22 * flight])
        p.add("lower_r", [-13 * lift + 9 * land, 0, 0])
        p.add("staff", [15 * prep - 11 * extension - 5 * land, 7 * tuck, 10 * flight])
        p.add("upper_l", [-21 * prep + 21 * extension, -4 * tuck, 49 * flight + 22 * land])
        p.add("lower_l", [12 * prep - 22 * flight, 0, 0])
        p.add("palm_l", [-17 * flight + 13 * drag, 0, 0])
    else:
        p.add("upper_r", [17 * extension + 18 * land, -6 * lift, -11 * flight])
        p.add("lower_r", [-13 * flight, 0, 0])
        p.add("upper_l", [7 * extension - 24 * tuck, 10 * drag, 48 * flight + 11 * land])
        p.add("palm_l", [17 * flight, 5 * tuck, 0])
        p.move("book_float", [-1.4 * flight, 1.9 * prep - 2.2 * lift + 2.1 * drag + 2.8 * land, -1.1 * tuck])
        p.add("book_float", [7 * land - 6 * tuck, -7 * tuck, 8 * lift - 11 * drag])
    cloth(hero, p, 10 * lift + 8 * drag + 2 * land, 1.3 * (drag - land + .76 * settle))
    return p


def hurt(hero, rig, t):
    # Pure additive reaction. A planted foot, held item or spell retains its base action.
    p = Pose(rig)
    shock = accent(t, 0, .115, .49)
    recoil = accent(t, .035, .29, .89)
    echo = accent(t, .39, .595, 1)
    drag = accent(t, .15, .41, .85)
    side = -1 if hero in ("warrior", "priest") else 1
    force = {"warrior": .76, "ranger": 1.24, "mage": 1.05, "priest": .90}[hero]
    p.move("torso", (.43 * side * recoil, -.68 * recoil, .64 * shock))
    p.add("torso", [force * (9 * shock + 7 * recoil - 6 * echo), side * (13 * recoil - 5 * echo),
                    side * (5.5 * shock + 4 * drag - 2 * echo)])
    p.add("head", [(13 * shock - 9 * drag + 2 * echo) * force, side * (11 * shock - 6 * drag),
                   side * (4 * shock - 2 * echo)])
    p.add("upper_r", [-14 * recoil + 8 * echo, 4 * shock, -12 * drag])
    p.add("upper_l", [-9 * shock + 13 * echo, -8 * shock, 8 * recoil])
    if hero == "warrior":
        p.add("lower_l", [22 * recoil, 10 * recoil, 0])
        p.add("shield", [-21 * recoil + 7 * echo, -5 * recoil, -10 * shock])
        p.add("sword_shield", [13 * drag - 6 * echo, -7 * drag, 9 * recoil])
    elif hero == "ranger":
        p.add("short_bow", [-15 * drag, 10 * shock, 11 * recoil])
        p.add("dagger", [13 * drag, 0, 8 * recoil])
        p.add("mantle", [-14 * recoil + 3 * echo, 0, -4 * drag])
    elif hero == "mage":
        p.add("staff", [18 * drag - 13 * echo, 6 * recoil, 8 * drag])
        p.add("hat", [-10 * shock + 9 * drag - 3 * echo, 4 * recoil, 6 * shock])
        p.add("beard", [18 * drag - 4 * echo, 0, 7 * drag])
        p.add("lower_l", [22 * recoil, 5 * drag, -7 * drag])
    else:
        p.move("book_float", [-1.7 * recoil, 1.9 * drag - .7 * echo, -1.4 * recoil])
        p.add("book_float", [-13 * shock + 6 * drag, -11 * drag, -13 * recoil + 4 * echo])
        p.add("palm_r", [-14 * drag, -7 * drag, 9 * recoil])
        p.add("lower_l", [20 * recoil, -15 * recoil, 0])
    if hero in ("mage", "priest"):
        for k in ("robe_r", "robe_l"):
            p.add(k, -p.r["torso"] * .89)
            p.move(k, -p.p["torso"] * .94)
    return p
