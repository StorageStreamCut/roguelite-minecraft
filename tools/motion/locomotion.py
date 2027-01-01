"""Foot plants, weight shifts, follow-through and reactions. Offline authoring only."""
from math import cos, pi, sin
from typing import NamedTuple
from functools import lru_cache
from scipy.interpolate import CubicHermiteSpline, PchipInterpolator
import numpy as np
from contacts import boot, stance, track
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
    "mage": Gait(.74, 22.2, .405, 2.65, .4, 15, 11, 26),
    "priest": Gait(.80, 21.6, .43, 2.36, .39, 10, 9, 21),
}
BREATH = {"warrior": 3.4, "ranger": 2.8, "mage": 3.8, "priest": 4.4}


def ease(x):
    x = max(0, min(1, x))
    return x * x * (3 - 2 * x)


def rise(t, start, end):
    return ease((t - start) / (end - start))


def accent(t, start, apex, end):
    return rise(t, start, apex) - rise(t, apex, end)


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
            fold = np.clip(.71 * leg + .185 * knee, -23, 36)
            gather = rise(-knee, 34, 109)
            # The skirt follows the legs below the waist, not the twist in the shoulders.
            p.orient("robe_" + side, rotation([fold, yaw * .06, roll * .11]), "root")
            length = min(1.015, max(.73, 1 + .092 * min(0, dy) - abs(fold) * .0034 - .043 * gather))
            p.scale("robe_" + side, [1 + .042 * gather, length, 1 + .18 * gather])
            if hero == "priest":
                p.add("cape_" + side, [-7.5 - drag - 1.7 * wave * (-1)**i, -yaw * .10, -roll * .14])
                p.add("stole_" + side, [max(.56 * fold, -.8) - .91 * pitch, -yaw * .21, wave])
                p.scale("stole_" + side, [1, min(1, 1 + dy * .041), 1])
        if hero == "mage":
            p.add("mantle", [-drag * 1.45 + 2 * wave, -yaw * .16, wave * 2.5])
            p.add("sash", [max(0, .52 * p.r["thigh_l"][0]) - .57 * pitch, -yaw * .32, 2 * wave])
            p.scale("sash", [1, 1 + .041 * min(0, dy), 1])
            p.add("beard", [max(0, -pitch * .29) + 3 * wave, 1.2 * wave, 2 * wave])
            p.add("hat", [1.4 * wave, 0, 1.9 * wave])
        else:
            p.add("back", [-drag * 1.18 + wave * 1.7, -yaw * .13, -roll * .25])
            p.add("pendant", [-pitch * .52 + 2.1 * wave, 0, 4 * wave])


# (ankle height, toe, heel, spacing in motion, toe out). The support pivots
# are measured on the undersides of the four C-R04 boots, in model units.
SOLES = {
    "warrior": (2.05, -5.25, 3.25, 3.55, 10),
    "ranger": (2.54, -4.58, 2.375, 2.96, 7),
    "mage": (1.82, -5.275, 2.895, 2.63, 6),
    "priest": (1.50, -4.635, 2.795, 2.55, 5),
}


class Ready(NamedTuple):
    right: tuple     # x, z, yaw
    left: tuple
    hips: tuple      # x, height, forward, yaw
    chest: tuple     # yaw, pitch, bank
    eyes: tuple      # pitch, yaw, bank


HOME = {
    "warrior": Ready((-3.85, .34, 16), (3.85, -.34, -7), (0, -.54, .12, 3),
                     (6, -3, 0), (.22, -3, 0)),
    "ranger": Ready((-3.72, 1.24, 19), (3.58, -1.35, -9), (-.18, -.95, .15, 10),
                    (16, -6, -1), (-2, -4, 3)),
    "mage": Ready((-2.94, -1.10, 7), (2.98, 1.14, -17), (0, -.58, .08, -6),
                  (-9, -3, 1), (2, 6, -3)),
    "priest": Ready((-2.74, -.72, 9), (2.77, .77, -13), (0, -.38, 0, -4),
                    (-4, -1, 0), (-1, 10, -1)),
}


class Motion(NamedTuple):
    """Signals for the class-specific arms. Zero is the common transition pose."""
    breath: float = 0
    drift: float = 0
    glance: float = 0
    pace: float = 0
    swing: float = 0
    follow: float = 0
    bounce: float = 0
    load: float = 0
    spring: float = 0
    flight: float = 0
    land: float = 0
    settle: float = 0


def plant(hero, side, dx=0, forward=0, yaw=0, pitch=0, lift=0):
    """Keep the contact point fixed when a planted foot rolls onto the toe or heel."""
    x, z, turn = HOME[hero].right if side == "r" else HOME[hero].left
    height, toe, heel, *_ = SOLES[hero]
    ankle, sole = boot(x + dx, height, z - forward, turn + yaw, pitch, toe if pitch < 0 else heel)
    return ankle + [0, lift, 0], sole


def body(p, hips, right, left, chest, eyes):
    x, y, forward, pelvis = hips
    yaw, lean, bank = chest
    stance(p, (x, y, -forward), pelvis, right, left)
    p.orient("torso", rotation([lean, 0, bank]) @ rotation([0, yaw, 0]))
    p.orient("head", rotation(eyes))


def idle(hero, rig, t, carry):
    p = Pose(rig)
    a = TAU * t
    # Short inhale, longer exhale. The eyes pick a point before the shoulders turn.
    breath = sin(a) + .16 * sin(2 * a)
    drift = .72 * sin(a) - .32 * sin(2 * a)
    scan = accent(t, .095, .264, .59) - .71 * accent(t, .58, .76, .985)
    lag = accent(t, .16, .37, .625) - .65 * accent(t, .64, .844, .995)
    turn = {"warrior": 7, "ranger": 18, "mage": 10, "priest": 17}[hero]
    rest = HOME[hero]
    hips = np.add(rest.hips, [.38 * drift, .13 * breath, .13 * lag, .9 * drift])
    chest = np.add(rest.chest, [.21 * turn * lag, .91 * breath, .88 * drift])
    nod = (-9 * scan if hero == "priest" else -2 * drift) + .85 * breath
    eyes = np.add(rest.eyes, [nod, turn * scan, -.76 * lag])
    body(p, hips, plant(hero, "r"), plant(hero, "l"), chest, eyes)
    p.move("torso", [0, .13 * breath, -.11 * breath])
    carry(p, Motion(breath, drift, lag))
    return p


@lru_cache(maxsize=8)
def swing_path(g, run):
    # Derivatives at both joins equal the negative world speed of the character.
    # This leaves neither a kick at toe-off nor a skid at the next heel strike.
    a = .5 * g.stance * g.stride
    v = -g.stride * (1 - g.stance)
    fore = CubicHermiteSpline(
        [0, .16, .49, .76, .91, 1], [-a, -a + .073*v, -.29*a, .78*a, a - .04*v, a],
        [v, 0, 4.65*a, 2.55*a, 0, v])
    u = [0, .16, .34, .5, .67, .82, .93, 1]
    pitch = PchipInterpolator(u, [-21, -37, -48, -32, -14, 3, 8, 5] if run
                              else [-13, -19, -23, -15, -4, 7, 10, 8])
    height = PchipInterpolator(u, np.array([0, .13, .52, .75, .7, .33, .075, 0]) * g.lift)
    return fore, pitch, height


def footprint(hero, g, phase, sign, run):
    h, toe, heel, half, angle = SOLES[hero]
    d = g.stance
    side = sign * (half - (.36 if run else 0))
    yaw = -sign * angle * (.52 if run else 1)
    if phase < d:
        q = phase / d
        pitch = (5 if run else 8) * (1 - rise(q, 0, .24)) - (21 if run else 13) * rise(q, .59, 1)
        return boot(side, h, g.stride * (phase - .5*d), yaw, pitch, toe if pitch < 0 else heel)
    u = (phase - d) / (1 - d)
    fore, pitch, height = swing_path(g, run)
    roll = float(pitch(u))
    # The long skirts limit knee lift between toe-off and the passing pose.
    if run and hero in ("mage", "priest"):
        roll += 12 * accent(u, .046, .344, .7)
    arc = sin(pi * u)**2
    # Carry the ankle through in a shallow outside arc. Blend the two virtual
    # pivots in flight so rotating through horizontal never kinks the foot path.
    pivot = toe + (heel - toe) * rise(u, .52, .89)
    ankle, sole = boot(side + sign * .47 * arc, h, -float(fore(u)),
                       yaw - sign * 4 * arc, roll, pivot)
    return ankle + [0, float(height(u)), 0], sole


def stride(hero, rig, t, run, carry):
    p = Pose(rig)
    g = (RUN if run else WALK)[hero]
    a = TAU * (t - g.stance * .5)
    swing = -sin(a)
    follow = -sin(a - .58)
    roll = cos(a)
    # While the right leg advances (-X), the left shoulder comes through.
    twist = .94 * g.twist * follow
    pelvis = -.64 * g.twist * swing
    bounce = -cos(2 * TAU * (t - (.141 if run else .048)))
    dy = (-1.08 + 1.01 * bounce) if run else (-.94 + .47 * bounce)
    hips = (-g.bank * roll, dy, 0, pelvis)
    right = footprint(hero, g, t % 1, -1, run)
    left = footprint(hero, g, (t + .5) % 1, 1, run)
    lean = -g.lean + (2.42 if run else 1.32) * sin(2 * a - .4)
    chest = (.36 * HOME[hero].chest[0] + twist, lean, 2.46 * roll)
    gaze = (.19 * lean + 1.7 * bounce, -.16 * twist, -.9 * roll)
    body(p, hips, right, left, chest, gaze)
    strength = g.arm / 20
    carry(p, Motion(pace=1.6 if run else 1, swing=strength * swing, follow=strength * follow,
                    bounce=bounce * (1 if run else .52)))
    return p


# Phase .20 is toe-off and .72 is ground contact. Actual world height belongs to the entity.
JUMPS = {"warrior": 1.29, "ranger": 1.04, "mage": 1.21, "priest": 1.34}
HITS = {"warrior": .67, "ranger": .54, "mage": .77, "priest": .72}


def jump(hero, rig, t, carry):
    p = Pose(rig)
    rest = HOME[hero]
    weight = {"warrior": 1.06, "ranger": 1.19, "mage": .91, "priest": .76}[hero]
    prep = accent(t, 0, .116, .215)
    lift = accent(t, .122, .222, .413)
    tuck = accent(t, .21, .444, .703)
    flight = accent(t, .185, .468, .732)
    land = accent(t, .702, .8, .966)
    settle = accent(t, .821, .915, 1)
    depart = accent(t, .135, .202, .32)
    descend = accent(t, .568, .707, .779)
    dip = weight * (1.47 * prep + 1.99 * land)
    height = -dip + .93 * depart + .41 * settle + .57 * descend
    lead = "l" if hero in ("warrior", "priest") else "r"
    direction = 1 if lead == "l" else -1
    soles = []
    for side in "rl":
        front = side == lead
        follow = tuck if front else accent(t, .241, .505, .719)
        pitch = -10 * depart - (8 if front else 22) * follow - (6 if front else 12) * descend
        # Absorb the deep crouch on the ball of the foot before letting the heel
        # settle. The high boot on the rear leg needs more room at the ankle.
        if hero == "mage":
            pitch -= (1.4 if front else 3.4) * prep + (2.5 if front else 5.8) * land
        elif hero == "ranger":
            pitch -= 2.4 * prep + (4 if front else 2.8) * land
        forward = (2.62 if front else -2.54) * follow * weight
        up = (3.33 if front else 1.86) * follow * weight
        soles.append(plant(hero, side, forward=forward, pitch=pitch, lift=up))
    hips = np.add(rest.hips, [.3 * direction * flight, height, .62 * land - .52 * prep,
                              direction * 7 * flight])
    chest = np.add(rest.chest, [-direction * 11 * tuck, -6 * dip + 6 * lift - 5 * flight + 2 * settle,
                                direction * 3 * flight])
    eyes = np.add(rest.eyes, [6 * lift - 7 * tuck - 3 * land, direction * 4 * tuck, -2 * flight])
    body(p, hips, *soles, chest, eyes)
    carry(p, Motion(load=prep, spring=lift, flight=flight, land=land, settle=settle))
    return p


def hurt(hero, rig, t, locked=False):
    """Additive recoil. Keep the primary animation's grips and foot plants intact."""
    p = Pose(rig)
    side = -1 if hero in ("warrior", "priest") else 1
    force = {"warrior": .78, "ranger": 1.15, "mage": .98, "priest": .88}[hero]
    shock = accent(t, 0, .118, .389)
    brace = accent(t, .025, .276, .797)
    drag = accent(t, .091, .355, .81)
    rebound = accent(t, .344, .587, .91)
    settle = accent(t, .62, .781, 1)
    p.move("torso", [.5 * side * brace, -.62 * brace + .1 * rebound, .8 * shock + .32 * drag])
    p.add("torso", [force * (8 * shock + 8.5 * brace - 5 * rebound + settle),
                    side * (13 * brace - 4.5 * rebound), side * (4 * shock + 3 * drag - 2 * rebound)])
    p.add("head", [force * (14 * shock - 9 * drag + 3.5 * settle),
                   side * (10 * shock - 7 * drag), -side * (2 * shock + 3 * brace)])
    if hero == "warrior":
        p.add("upper_l", [13 * brace - 7 * rebound, 5 * shock, 4 * drag])
        p.add("lower_l", [8 * shock - 3 * rebound, 0, 0])
        p.add("shield", [-19 * brace + 4 * rebound, 3 * drag, -4 * brace])
        p.add("upper_r", [-9 * brace + 4 * rebound, -5 * shock, -7 * drag])
        p.add("mantle", [-13 * drag + 6 * rebound, -8 * drag, -3 * settle])
    elif hero == "ranger":
        p.add("mantle", [-12 * drag + 3 * settle, 0, -4 * drag])
        # Moving just one side of a baked contact would pull the stowed
        # bow off the quiver or the blade out of the hand during a hit.
        if not locked:
            p.add("upper_r", [3 * brace, -4 * shock, -13 * drag])
            p.add("upper_l", [-14 * brace + 8 * rebound, 7 * shock, 14 * drag])
            p.add("lower_l", [12 * drag, 0, 0])
            p.add("quiver", [-7 * drag + 6 * rebound, 3 * drag, 3 * brace])
    elif hero == "mage":
        p.add("upper_r", [5 * brace - 3 * settle, 0, -7 * drag])
        p.add("lower_r", [7 * drag, 0, 0])
        p.add("upper_l", [7 * shock, -8 * drag, 12 * brace])
        p.add("lower_l", [25 * brace - 5 * settle, 0, 0])
        p.add("hat", [-8 * shock + 10 * drag - 6 * rebound, 4 * brace, 4 * shock])
        p.add("beard", [7 * shock + 9 * drag - 6 * settle, 0, 6 * drag])
        for i in range(4):
            p.add(f"finger_{i}", [27 * brace - 10 * rebound, 0, 0])
    else:
        # Open the reading hand on impact. Leave room for the near corner
        # at every phase of the book's independent hover.
        p.add("upper_r", [3 * brace, 2 * drag, -13 * drag])
        p.add("upper_l", [8 * brace, 4 * drag, 18 * brace])
        p.add("lower_l", [9 * drag, 0, 0])
        p.move("book_float", [-.54 * brace, 1.14 * drag - .7 * settle, -1.26 * shock - .46 * drag])
        p.add("book_float", [-10 * shock + 6 * drag, -6 * drag, -5 * brace + 4 * rebound])
        p.add("pendant", [-16 * drag, 3 * settle, 10 * rebound])
    if hero in ("mage", "priest"):
        for k in ("robe_r", "robe_l"):
            p.add(k, -p.r["torso"] * .89)
            p.move(k, -p.p["torso"] * .94)
    return p
