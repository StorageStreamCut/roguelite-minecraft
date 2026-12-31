"""Signature poses. Times are normalized within each gesture, never combat timing."""
from functools import lru_cache
from math import cos, sin
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation, Slerp

from locomotion import TAU, accent, cloth, legs, rise
from rig import Pose, rotation


@lru_cache(maxsize=64)
def curve(knots):
    a = np.array(knots)
    return PchipInterpolator(a[:, 0], a[:, 1:])


def path(t, *knots):
    return curve(knots)(t)


def sword(hero, rig, t, high):
    p = Pose(rig)
    # A two-beat overhead cut and a low descending sweep have different preparation,
    # contact and recovery. Blade heading, inclination from upright, and edge roll.
    rest = (74.45444, 31.09436, -82.65973)
    if high:
        yaw, tilt, roll = path(t, (0, *rest), (.20, 98, 36, -82), (.37, 117, 19, -96),
                               (.47, 166, 25, -124), (.535, 135, 9, -98), (.58, 24, 21, -25),
                               (.652, 6, 90, -11), (.70, -5, 100.15, -20), (.75, -7, 98, -25),
                               (.85, 32, 75, -53), (.95, 63, 34, -76), (1, *rest))
        knee, sway, slide, lean, spin, bank = path(t,
            (0, 0, 0, 0, 0, 0, 0), (.19, -.94, -.7, -.4, -5, 19, 3),
            (.42, -.14, -.68, -1.2, 13, 30, 3), (.51, -.18, -.4, -.7, 9, 18, 1),
            (.65, -1.67, .78, 2.45, -19, -24, -6), (.71, -2.37, 1.14, 2.76, -25, -28, -5),
            (.81, -1.49, .85, 1.9, -16, -24, -3), (1, 0, 0, 0, 0, 0, 0))
        arm = path(t, (0, 4, 0, -10, 31), (.18, 22, 12, -32, 57), (.4, 127, 6, -34, 39),
                   (.47, 137, 4, -26, 34), (.55, 119, -8, -23, 26),
                   (.648, 64, -28, -11, 14), (.705, 33, -26, -10, 10),
                   (.78, 30, -15, -12, 14), (.91, 10, 8, -21, 22), (1, 4, 0, -10, 31))
        brace = accent(t, .14, .44, .68)
        recoil = accent(t, .51, .696, 1)
        foot = rise(t, .34, .581) - rise(t, .79, .988)
        lift = accent(t, .34, .465, .581) + accent(t, .79, .897, .988)
        drag = accent(t, .47, .684, .95)
    else:
        yaw, tilt, roll = path(t, (0, *rest), (.14, 87, 42, -80), (.31, 129, 72, -90),
                               (.39, 133, 71, -84), (.478, 81, 77, -78), (.56, 1, 88, -79),
                               (.645, -70, 99, -72), (.712, -80, 103, -61),
                               (.82, -34, 83, -51), (.93, 46, 45, -72), (1, *rest))
        knee, sway, slide, lean, spin, bank = path(t,
            (0, 0, 0, 0, 0, 0, 0), (.18, -.95, -.81, -.48, -5, 24, 4),
            (.34, -1.81, -1.01, -.75, -9, 48, 7), (.418, -1.65, -.79, -.4, -10, 43, 6),
            (.545, -.62, .32, 1.98, -9, -14, -3), (.648, -1.64, 1.29, 2.33, -14, -54, -7),
            (.73, -1.66, 1.14, 1.92, -15, -55, -6), (.87, -.57, .15, .12, -5, -12, -2),
            (1, 0, 0, 0, 0, 0, 0))
        arm = path(t, (0, 4, 0, -10, 31), (.24, 12, 17, -45, 28),
                   (.379, 17, 26, -66, 36), (.465, 39, 17, -53, 23), (.56, 75, -17, -7, 12),
                   (.66, 71, -46, 3, 10), (.72, 60, -39, 3, 18), (.86, 35, -4, -19, 25),
                   (1, 4, 0, -10, 31))
        brace = accent(t, .08, .35, .59)
        recoil = accent(t, .44, .67, .96)
        foot = rise(t, .27, .49) - rise(t, .78, .974)
        lift = accent(t, .27, .38, .49) + accent(t, .78, .872, .974)
        drag = accent(t, .34, .585, .91)
    legs(p, knee, [(0, 0, 0), (3.3 * foot, 1.46 * lift, 6 * lift)], sway, slide)
    p.set("torso", [lean, spin, bank])
    p.add("head", [-.66 * lean + 6 * brace - 4 * recoil, -.74 * spin, -.44 * bank])
    p.set("upper_r", arm[:3])
    p.set("lower_r", [arm[3], 0, 0])
    p.orient("sword_shield", Rotation.from_euler("YXY", [yaw, -tilt, roll], degrees=True).as_matrix())
    p.add("upper_l", [13 * brace - 26 * recoil, 4 * brace - 10 * recoil, 11 * brace + 36 * recoil])
    p.add("lower_l", [22 * brace + 3 * recoil, 0, 0])
    p.add("shield", [-32 * brace + 27 * recoil, -22 * recoil, -11 * brace - 15 * recoil])
    cloth(hero, p, drag * 13 + 2.8 * brace, brace - recoil * 1.8)
    return p


def guard(hero, rig, t):
    p = Pose(rig)
    brace = rise(t, 0, .245) - rise(t, .7, 1)
    catch = accent(t, .354, .406, .63)
    settle = accent(t, .43, .535, .7)
    foot = rise(t, .01, .22) - rise(t, .76, .985)
    lift = accent(t, .01, .122, .22) + accent(t, .76, .87, .985)
    legs(p, -1.43 * brace - .72 * catch, [(0, 0, 0), (2.47 * foot, lift, 0)],
         .43 * brace - .6 * catch, 1.08 * brace - .83 * catch)
    p.set("torso", [-8 * brace + 9 * catch - 2 * settle, 17 * brace + 4 * catch, -3 * brace])
    p.add("head", [5 * brace + 3 * catch, -15 * brace, 2 * brace])
    p.add("upper_l", [43 * brace - 17 * catch, 25 * brace, -7 * brace])
    p.add("lower_l", [31 * brace + 16 * catch + 3 * settle, 0, 0])
    p.orient("shield", rotation([-1 - 4 * brace + 6 * catch, -5 - 2 * brace, 1 - 5 * brace + 3 * catch]))
    p.add("upper_r", [-12 * brace, 0, -21 * brace])
    p.add("lower_r", [9 * brace, 0, 0])
    p.add("sword_shield", [23 * brace + 5 * catch, 8 * brace, -9 * brace])
    cloth(hero, p, 3 * brace + 6 * catch, .35 * brace + catch)
    return p


def wizard(hero, rig, t, chant):
    p = Pose(rig)
    if chant:
        # Gather in the cupped left hand, trace a circle, open the fingers, then discharge.
        wind = accent(t, 0, .29, .62)
        reach = accent(t, .32, .627, .98)
        pulse = accent(t, .555, .659, .855)
        fade = accent(t, .663, .77, 1)
        fingers = rise(t, .358, .62) - rise(t, .73, .94)
        circle = TAU * rise(t, .145, .607)
        breath = wind * sin(circle)
        legs(p, -.81 * wind - .69 * pulse, [(0, 0, 0)] * 2, -.47 * wind + .62 * pulse, .72 * reach)
        p.set("torso", [5 * wind - 12 * pulse - 5 * fade, -18 * wind + 26 * reach, 4 * wind - 3 * pulse])
        p.add("head", [-13 * wind + 13 * reach - 3 * fade, 4 * wind - 23 * reach, -7 * wind])
        p.add("upper_r", [20 * wind - 24 * pulse, 6 * wind, -25 * reach - 9 * wind])
        p.add("lower_r", [24 * wind - 7 * reach, 0, 0])
        p.orient("staff", rotation([-4 + 8 * wind + 12 * reach, 8 - 13 * wind, 11 - 6 * wind + 20 * reach]))
        p.add("upper_l", [25 * wind + 16 * breath + 78 * reach, 37 * wind + 19 * breath - 24 * reach, -21 * wind + 18 * wind * cos(circle) - 13 * reach])
        p.add("lower_l", [57 * wind - 27 * reach + 15 * fade, 0, 0])
        p.add("palm_l", [-14 * wind + 11 * breath + 51 * reach, -33 * wind + 16 * breath, 12 * wind * cos(circle)])
        for i in range(4):
            p.add(f"finger_{i}", [(36 + 5 * i) * wind - 12 * fingers, 0, (i - 1.5) * 11 * fingers])
    else:
        wind = accent(t, 0, .29, .555)
        pulse = accent(t, .33, .534, .75)
        reach = accent(t, .27, .53, .95)
        fade = accent(t, .55, .696, 1)
        step = rise(t, .14, .403) - rise(t, .685, .934)
        toe = accent(t, .14, .25, .403) + accent(t, .685, .82, .934)
        legs(p, -.45 * wind - 1.21 * pulse, [(2.66 * step, toe, 0), (0, 0, 0)],
             .4 * wind - .72 * pulse, -.64 * wind + 1.92 * reach)
        p.add("torso", [7 * wind - 16 * pulse, 26 * wind - 39 * reach, -5 * wind + 4 * pulse])
        p.add("head", [6 * wind + 9 * reach, -22 * wind + 24 * reach, 3 * wind])
        p.add("upper_r", [37 * wind + 63 * reach, 12 * wind - 15 * reach, -11 * wind + 26 * reach])
        p.add("lower_r", [35 * wind - 40 * reach + 13 * fade, 0, 0])
        p.orient("staff", rotation([-4 + 28 * wind - 67 * reach - 4 * pulse, 8 + 14 * wind - 17 * reach, 11 + 12 * wind - 4 * reach]))
        p.add("upper_l", [18 * wind - 27 * reach, 22 * wind, -9 * wind + 22 * reach])
        p.add("lower_l", [24 * wind - 6 * pulse, 0, 0])
        p.add("palm_l", [11 * wind - 26 * reach, 0, 0])
        for i in range(4):
            p.add(f"finger_{i}", [23 * wind - 10 * reach, 0, (i - 1) * 6 * reach])
    cloth(hero, p, 5 * wind + 11 * reach, 1.6 * wind - 1.4 * pulse + .66 * fade)
    return p


def hover(hero, rig, t):
    """Additive. A slow figure of eight over the open palm."""
    p = Pose(rig)
    a = TAU * t
    p.move("book_float", [.67 * sin(a), .92 * sin(2 * a - .56), .68 * cos(a)])
    p.add("book_float", [4.1 * cos(2 * a - .84), 6.7 * sin(a - .61), 3.8 * cos(a)])
    p.add("cover_r", [0, 1.75 * sin(2 * a - .5), 0])
    p.add("cover_l", [0, -2.13 * sin(2 * a - .79), 0])
    p.add("palm_r", [3.7 * cos(2 * a - .6), -1.6 * cos(a), 2.4 * cos(a)])
    return p


def turn(hero, rig, t):
    """Additive. Turn on the sewn edge. The reset occurs inside the binding."""
    p = Pose(rig)
    fan = accent(t, 0, .35, .9)
    settle = accent(t, .55, .74, .92)
    p.add("book_float", [3 * fan, -6.5 * fan, -5 * fan + 3 * settle])
    p.add("leaf_r", [0, -3 * fan, 0])
    p.add("leaf_l", [0, -9 * accent(t, .26, .5, .76) + 2 * settle, 0])
    p.add("cover_l", [0, -2 * fan, 0])
    p.add("cover_r", [0, -1.8 * fan, 0])
    angle, width, flex = path(t, (0, 22, 1, 0), (.11, 34, 1, 1), (.265, 55, .98, 3.7),
                               (.39, 82, .96, 5), (.52, 124, .99, 2), (.67, 151, 1, -.8),
                               (.77, 159.5, 1, 0), (.82, 161, .001, 0), (.889, 22, .001, 0),
                               (.975, 22, 1, 0), (1, 22, 1, 0))
    p.set("folio", [flex, angle, 0])
    p.scale("folio", [width, 1, 1])
    return p


def holy(hero, rig, t, blessing):
    p = Pose(rig)
    if blessing:
        # Draw the folio close to read, lift it overhead, open both arms.
        read = accent(t, 0, .263, .50)
        lift = rise(t, .253, .57) - rise(t, .69, .977)
        pulse = accent(t, .444, .66, .91)
        settle = accent(t, .68, .824, 1)
        legs(p, -1.49 * read - .46 * settle, [(0, 0, 0)] * 2, -.37 * read)
        p.set("torso", [-6.4 * read + 6 * lift, 16 * read - 6 * pulse, -1.6 * read])
        p.add("head", [-10 * read + 16 * lift - 3 * settle, 19 * read + 4 * lift - 11 * pulse, -4 * read])
        p.add("upper_r", [-2 * read + 42 * lift, -6 * read, 9 * read - 29 * lift])
        p.add("lower_r", [14 * read - 9 * lift, 0, 12 * lift])
        p.add("upper_l", [24 * read + 49 * lift, 38 * read - 8 * pulse, -14 * read + 42 * lift])
        p.add("lower_l", [59 * read + 22 * lift, 0, 0])
        p.add("palm_l", [34 * read + 19 * lift, -12 * lift, -4 * read + 22 * pulse])
        p.move("book_float", [4.9 * read + 2 * lift, -.37 * read + 12.31 * lift - .52 * settle,
                              -3.1 * read - 1.7 * lift])
        p.add("book_float", [14.5 * read - 24 * lift, -13 * read + 17 * lift, -11 * read + 6 * pulse])
        p.orient("palm_r", rotation([23 + 15 * read + 11 * lift, -22 + 15 * read, 3 + 18 * lift]))
    else:
        read = accent(t, 0, .298, .566)
        lift = accent(t, .08, .416, .868)
        pulse = accent(t, .366, .593, .908)
        settle = accent(t, .59, .77, 1)
        step = rise(t, .19, .45) - rise(t, .73, .97)
        toe = accent(t, .19, .31, .45) + accent(t, .73, .82, .97)
        legs(p, -.51 * read - 1.24 * pulse, [(0, 0, 0), (2.31 * step, toe, 0)],
             -.49 * read + .66 * pulse, 1.42 * pulse)
        p.set("torso", [3 * read - 11 * pulse, -12 * read + 29 * pulse, 4 * read - 4 * pulse])
        p.add("head", [-6 * read + 11 * pulse, 29 * read - 34 * pulse, -4 * read])
        p.add("upper_r", [15 * read + 11 * lift, 6 * lift, 11 * read - 16 * pulse])
        p.add("lower_r", [11 * lift - 7 * pulse, 0, 0])
        p.add("upper_l", [26 * read + 85 * pulse, 48 * read - 20 * pulse, -11 * read + 8 * pulse])
        p.add("lower_l", [72 * read - 12 * pulse + 10 * settle, 0, 0])
        p.add("palm_l", [14 * read + 30 * pulse, 0, 18 * read - 14 * pulse])
        p.move("book_float", [5.1 * read - 1.3 * pulse, 2.6 * lift + 1.7 * pulse, -4.1 * read - 2.2 * pulse])
        p.add("book_float", [19 * read - 8 * pulse, -12 * read - 14 * pulse, -4 * read - 11 * pulse])
        p.orient("palm_r", rotation([23 - 13 * read, -22 + 15 * lift, 3 - 10 * pulse]))
    cloth(hero, p, 2.9 * read + 8.7 * pulse, 1.2 * read - pulse + .81 * settle)
    return p


def stab(hero, rig, t):
    p = Pose(rig)
    cock = accent(t, 0, .257, .46)
    hit = accent(t, .264, .463, .69)
    withdraw = accent(t, .448, .643, 1)
    step = rise(t, .16, .40) - rise(t, .662, .943)
    toe = 1.53 * accent(t, .16, .278, .40) + 1.03 * accent(t, .662, .80, .943)
    legs(p, -1.25 * cock - 2.21 * hit - 1.41 * withdraw, [(0, 0, 0), (5.64 * step, toe, 0)],
         -.35 * cock + .84 * hit, -.44 * cock + 3.68 * hit + 2.26 * withdraw)
    p.set("torso", [-11 * cock - 28 * hit - 14 * withdraw, -32 * cock + 44 * hit + 30 * withdraw,
                    6 * cock - 7 * hit - 3 * withdraw])
    p.add("head", [8 * cock + 23 * hit + 9 * withdraw, 29 * cock - 30 * hit - 15 * withdraw, -4 * cock])
    p.add("upper_r", [13 * cock - 32 * hit - 19 * withdraw, -3 * hit, -14 * hit])
    p.add("lower_r", [26 * cock + 6 * hit, 0, 0])
    p.add("short_bow", [7 * cock + 28 * hit, 34 * cock - 6 * hit, 41 * hit + 12 * withdraw + 19 * cock])
    arm = path(t, (0, 9, 0, 21, 25), (.224, -21, 37, 46, 83), (.30, 8, 24, 40, 87),
               (.46, 99, -34, 9, 9), (.54, 91, -17, 7, 16), (.68, 34, 44, -7, 54),
               (.83, 12, 18, 19, 51), (1, 9, 0, 21, 25))
    p.set("upper_l", arm[:3])
    p.set("lower_l", [arm[3], 0, 0])
    blade = path(t, (0, -9, -8, -39), (.23, -58, -11, -25), (.36, -79, -16, -24),
                 (.46, -93, 5, 2), (.55, -98, 20, 13), (.68, -61, 31, 14), (1, -9, -8, -39))
    p.orient("dagger", rotation(blade))
    cloth(hero, p, cock * 5 + hit * 17 + 6 * withdraw, 1.75 * hit - 1.2 * withdraw)
    return p


def reach_hand(p, side, target, pole, weight):
    """Two-bone solve at authoring time. The elbow pole fixes the plane of the draw."""
    upper, lower, grip = "upper_" + side, "lower_" + side, "grip_" + side
    a, b = -p.rig[lower]["offset"][1], -p.rig[grip]["offset"][1]
    shoulder = p.frame(upper)[1]
    delta = np.asarray(target) - shoulder
    d = np.linalg.norm(delta)
    axis = delta / d
    d = min(d, a + b - .018)
    pole = np.asarray(pole) - np.dot(axis, pole) * axis
    joint = (a*a - b*b + d*d) / (2*d)
    elbow = axis * joint + pole / np.linalg.norm(pole) * np.sqrt(max(.0001, a*a - joint*joint))
    x = np.cross(elbow, axis)
    x /= np.linalg.norm(x)
    y = -elbow / a
    frame = np.array([x, y, np.cross(x, y)]).T
    e = np.degrees(np.arccos(np.clip((d*d - a*a - b*b) / (2*a*b), -1, 1)))
    start = p.r[upper].copy()
    p.orient(upper, frame)
    local = Rotation.from_euler("xyz", [start, p.r[upper]], degrees=True)
    p.set(upper, Slerp([0, 1], local)(weight).as_euler("xyz", degrees=True))
    p.set(lower, np.array([e, 0, 0]) * weight + p.r[lower] * (1 - weight))


def nock(p, pull):
    # The upper and lower halves meet at the SAME nock. Keep both pieces at their
    # original rest length as the limbs bend inwards under the pull.
    from scipy.optimize import brentq

    def segment(angle):
        tip = rotation([0, 0, -angle]) @ (4.14, 13.07 - 2.72, 0)
        return tip + [-4.14 - pull, 2.72, 0]

    flex = brentq(lambda a: np.linalg.norm(segment(a)) - 13.07, 0, 31) if pull > .001 else 0
    line = segment(flex)
    angle = np.degrees(np.arctan2(-line[0], line[1]))
    for side, sign in (("top", 1), ("bottom", -1)):
        p.set("limb_" + side, (0, 0, -sign * flex))
        p.set("string_" + side, (0, 0, sign * angle))
        p.move("string_" + side, [pull, 0, 0])


def archery(hero, rig, t, release):
    p = Pose(rig)
    if release:
        ready = 1 - rise(t, .26, .786)
        holster = 1 - rise(t, .697, 1)
        draw = 1 - rise(t, .08, .765)
        recoil = accent(t, 0, .109, .397)
        pull = 5.73 * (1 - rise(t, .011, .092)) + .31 * accent(t, .126, .168, .23)
        arrow = 1 - rise(t, .179, .193)
        flight = 90 * rise(t, .011, .269)
    else:
        ready = rise(t, .195, .525)
        holster = rise(t, 0, .216)
        draw = rise(t, .531, .94)
        recoil = flight = 0
        pull = 5.73 * draw
        arrow = rise(t, .396, .514)
    weight = rise(t, 0, .38) if not release else 1 - rise(t, .651, 1)
    legs(p, -.76 * weight - .34 * draw, [(0, 0, 0)] * 2, -.36 * draw, .08 * draw)
    p.set("torso", [-2.7 * ready + 2.5 * draw + 3.8 * recoil, -16 * ready - 39 * draw - 3 * recoil, -1.5 * draw])
    p.add("head", [-2 * ready + 1.5 * draw, 24 * ready + 39 * draw + 2 * recoil, -5 * draw])
    # The free hand seats the knife before rising to the string.
    reach_hand(p, "l", (5.6, 12.9, -4.1), (1, -.4, .45), holster * (1 - ready))

    bow = np.array([-2.3 + .71 * draw - .63 * recoil, 20.25 + 2.21 * draw + .49 * recoil, -8.54 - 5.92 * draw])
    aim = rotation([0, -90 + 2 * recoil, -5 * draw + 3 * recoil])
    if ready:
        reach_hand(p, "r", bow, (-1, -.75, .6), ready)
    p.orient("short_bow", rotation([0, 25 * (1-ready) - 90 * ready + 2 * recoil,
                                     1 - ready - 5 * draw + 3 * recoil]))
    # Aim in world space so the supporting arm and arrow stay on the same line.
    finger = bow + aim @ [4.14 + 5.73 * draw, 0, -1.12]
    finger += [1.71 * recoil, .57 * recoil, 2.35 * recoil]
    if ready:
        reach_hand(p, "l", finger, (1, -.88 + 1.07 * draw, 1), ready)
    nock(p, pull)
    p.scale("arrow", [max(.001, arrow)] * 3)
    p.move("arrow", [pull - flight, .18, 0])
    # Keep one and only one dagger. As the hand leaves the hilt, transfer the
    # same geometry to a waist-space transform baked relative to its grip.
    p.orient("dagger", rotation([-9 + 12 * holster, -8 + 5 * holster, -39 - 116 * holster]), "torso")
    hand = p.frame("grip_l", "torso")[1]
    knife = np.array([5.51, 1.08, -3.69])
    p.place("dagger", hand * (1 - holster) + knife * holster, "torso")
    cloth(hero, p, 2.3 * ready + 5 * recoil, .51 * draw + recoil)
    return p


ACTIONS = {
    "warrior": {"sweep": (1.54, sword, False), "cleave": (1.85, sword, True), "guard": (1.68, guard)},
    "ranger": {"draw": (1.57, archery, False), "loose": (1.11, archery, True), "stab": (.94, stab)},
    "mage": {"staff": (1.47, wizard, False), "cast": (2.43, wizard, True)},
    "priest": {"hover": (3.62, hover), "turn": (1.24, turn), "invoke": (1.48, holy, False),
               "blessing": (2.53, holy, True)},
}
