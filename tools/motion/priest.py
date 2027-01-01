"""Priest • a reading stance, a directed invocation and a two-handed blessing."""
from math import cos, sin

import numpy as np

from contacts import arm, track, unit
from locomotion import HOME, TAU, accent, body, cloth, plant, rise
from rig import PAGE_STRIPS, Pose, rotation

REST = HOME["priest"]
# All targets are in the ribcage frame. Units are sixteenths of a block.
BOOK = 0, 6.54, -14.4, 39, 0, 0
RIGHT = -8.98, 3.18, -6.73, 24, 6, 5
LEFT = 9.44, 3.98, -7.11, 33, 4, 8


def read(p, book, close=0, look=1, scan=0):
    x, y, z, pitch, yaw, roll = book
    p.place("book_float", [x, y, z], "torso")
    # Local -Z is the printed face. Turn the whole binding, keeping
    # the tops of the pages higher and farther from the reader.
    p.orient("book_float", rotation([0, 180 + yaw, 0]) @ rotation([pitch, 0, roll]), "torso")
    for side, sign in (("l", -1), ("r", 1)):
        p.add("cover_" + side, [0, sign * close, 0])
        p.add("leaf_" + side, [0, sign * close, 0])
    p.add("folio", [0, close, 0])
    # Ease the chin down and sweep the gaze from one column to the next.
    p.r["head"] *= 1 - look
    p.add("head", np.array([-23 + (y - BOOK[1]) * 2.4, scan - 3*x, -.7*scan]) * look)


def guide(p, side, shape):
    x, y, z, cup, lift, curl = shape
    right = side == "r"
    sign = -1 if right else 1
    frame, origin = p.frame("torso")
    target = origin + frame @ [x, y, z]
    elevation = rise(y, 3.9, 8.3)
    p.move("upper_" + side, [sign * (.32 + 1.23 * elevation), .25 * elevation, -.48 * elevation])
    arm(p, side, target, frame @ [sign * (.93 + .25 * elevation), -1, .48])
    # Build an orthogonal wrist basis along the solved forearm.
    # The glove bends at the cuff by just a few degrees.
    forearm = p.frame("lower_" + side, "torso")[0]
    axis = -forearm[:, 1]
    normal = rotation([0, 0, sign * cup])[:, 1]
    across = unit(np.cross(axis, normal))
    up = np.cross(across, axis)
    forward = axis * cos(np.radians(lift)) + up * sin(np.radians(lift))
    facing = np.cross(across, forward)
    if right:
        # Long axis of the open palm is -X, palm normal is +Y.
        p.orient("palm_r", np.column_stack((-forward, facing, -across)), "torso")
        # Supine right hand: index and thumb on the radial (outer) edge.
        for i in range(4):
            digit = f"digit_{i}"
            p.move(digit, [0, 0, -2 * p.rig[digit]["offset"][2]])
            p.set(digit, [0, (1.5-i)*3.2, -curl * (.73 + .18*i)])
            p.set(f"tip_{i}", [0, 0, 8 - curl * (.45 + .12*i)])
        p.move("thumb_r", [0, 0, 3.04])
        p.orient("thumb_r", rotation([0, 0, -23]) @ rotation([0, 46 - .55 * curl, 0]) @
                 rotation([0, 0, 23]), "palm_r")
    else:
        # Rotate the clenched glove into a half-open hand. The knuckles
        # lead the pads as the fingers gather, then fan out on release.
        p.orient("palm_l", np.column_stack((across, -forward, -facing)), "torso")
        p.place("hand_l", [0, .63, 0], "palm_l")
        p.scale("hand_l", [1, .94, .72])
        p.place("thumb_l", [1.12, .21, -.23], "palm_l")
        p.scale("thumb_l", [.3, .81, 1.12])
        p.set("thumb_l", [27 + curl * .28, 0, 24 - curl * .35])
        for i, length in enumerate((.92, 1, .95, .76)):
            finger = f"knuckle_{i}"
            p.place(finger, [1.17 - .78*i, -1.84, 0], "palm_l")
            p.scale(finger, [.91, length, .94])
            p.set(finger, [12 + curl*(.65 + .2*i), 0, (1.5-i)*3.1])
            p.set(f"pad_{i}", [21 + curl*(.56 + .09*i), 0, 0])


def carry(p, m):
    breath, look, pace = m.breath, m.glance, m.pace
    swing, follow, lift = m.swing, m.follow, m.bounce
    dip, up, air = m.load + m.land, m.spring, m.flight
    bob = .24 * breath - .32 * lift + .82 * air - .37 * dip
    book = (.32 * look + .17 * follow, 6.54 + bob, -14.4 - .05 * pace - .32 * dip,
            39 + 2.1 * look + 1.8 * lift - 3.7 * air, 2 * look - 2 * swing,
            1.6 * breath - 1.3 * follow)
    read(p, book, .45 * breath + 1.26 * pace + 1.53 * air,
         1 - .5 * pace - .62 * air, -3.4 * look + 1.4 * breath)
    guide(p, "r", (-8.98 - .27 * swing - 1.1 * air, 3.18 + .52 * bob + .32 * follow,
                   -6.73 + .43 * swing + .41 * air, 24 + 4 * look - 3 * swing,
                   6 + 3 * breath + 4 * air, 5 + 2 * look + 2 * follow))
    guide(p, "l", (9.44 + .38 * swing + .68 * air, 3.98 + .56 * bob - .37 * follow,
                   -7.11 - .49 * swing + .6 * air, 33 + 6 * look + 3 * follow,
                   4 + 3 * breath - 2 * swing, 8 + 4 * look + 3 * swing))
    cloth("priest", p, .64 * breath + 6 * pace + 4 * lift + 11 * air + 5 * dip + 7 * m.settle,
          .63 * m.drift + .71 * follow + lift + 1.63 * air)


def hover(hero, rig, t):
    """Additive. Palm, spine and boards reach the crests a few frames apart."""
    p = Pose(rig)
    a = TAU * t
    # A quiet cue from the index, then the opposite hand receives the
    # cadence. Neither wrist drives the book or follows the sheet around.
    seconds = t * 3.62
    lead = accent(seconds, .75, 1.21, 1.82)
    settle = accent(seconds, 1.52, 2.03, 2.65)
    p.add("palm_r", [0, 0, -3.4 * lead])
    p.add("palm_l", [3.1 * settle, 0, 0])
    for i in range(4):
        p.add(f"digit_{i}", [0, 0, -3.2 * sin(2 * a - .16*i) + (9 - 4*i) * lead])
        p.add(f"knuckle_{i}", [(6 - 1.5*i) * settle, 0, 0])
    p.move("book_float", [.29 * sin(a), .47 * sin(2 * a - .56), .28 * cos(a)])
    p.add("book_float", [2.3 * cos(2 * a - .84), 2.5 * sin(a - .61), 1.8 * cos(a)])
    for side, sign in (("l", -1), ("r", 1)):
        wave = 2 * a - 1.13 + .16 * sign
        p.add("cover_" + side, [0, 1.46 * sign * sin(wave), 0])
        p.add("leaf_" + side, [0, 1.46 * sign * sin(wave - .17), 0])
    p.add("folio", [0, 1.46 * sin(2 * a - 1.14), 0])
    # One independent page turn per hover cycle. The hidden return stays inside the binding.
    leaf = turn(hero, rig, min(1, max(0, (seconds - 1.15) / 1.24)))
    for name in ("folio", "leaf_r", "leaf_l", "cover_l", "cover_r", "book_float",
                 *(f"paper_{i}" for i in range(PAGE_STRIPS))):
        p.add(name, leaf.r[name] - rig[name]["rotation"])
    p.p.update(leaf.p)
    p.s.update(leaf.s)
    return p


def turn(hero, rig, t):
    """Additive. Lift the free edge, send a bend across the sheet, settle in the stack."""
    p = Pose(rig)
    fan = accent(t, 0, .35, .9)
    settle = accent(t, .55, .74, .94)
    p.add("book_float", [2.4 * fan, -5.5 * fan, -4 * fan + 3 * settle])
    p.add("leaf_r", [0, -2.5 * fan, 0])
    p.add("leaf_l", [0, -4.6 * accent(t, .26, .5, .76) + 1.5 * settle, 0])
    p.add("cover_l", [0, -2 * fan, 0])
    p.add("cover_r", [0, -1.8 * fan, 0])

    # The moving leaf carries a fixed margin. Join strips along their long
    # edges so the print cannot slide as the curvature changes sign.
    theta, bend, arch = track(min(t, .805), (0, 25, 0, 0), (.073, 27, 21, -2),
        (.166, 42, 33, -5), (.31, 78, 20, -7), (.408, 107, -4, -5),
        (.54, 141, -35, 1), (.657, 154, -18, 5), (.739, 157, 2, 1), (.805, 166, 0, 0))
    p.set("folio", [0, theta - 141 * rise(t, .853, .926), 0])
    p.move("folio", [0, 0, -.216 * (rise(t, .022, .15) - rise(t, .696, .787))])
    prev = 0
    for i in range(PAGE_STRIPS):
        u = i / (PAGE_STRIPS - 1)
        slope = u * bend + 4 * u * (1 - u) * arch
        p.set(f"paper_{i}", [0, slope - prev, 0])
        prev = slope
    # Reset under the illustrated pages, enclosed in the binding.
    width = 1 - .999 * (rise(t, .805, .853) - rise(t, .926, .992))
    p.scale("folio", [width, 1, 1])
    return p


def invoke(hero, rig, t):
    p = Pose(rig)
    # Read, advance the left foot, present the seal. The gaze finds the
    # target before the hand leaves the sternum.
    step = rise(t, .186, .462) - rise(t, .726, .961)
    lift = 1.21 * accent(t, .186, .33, .462) + .89 * accent(t, .726, .846, .961)
    pitch = 8 * accent(t, .229, .38, .487) - 6 * accent(t, .733, .808, .9)
    push = accent(t, .398, .605, .815)
    hips = track(t, (0, *REST.hips), (.179, -.63, -.93, -.28, -7),
                 (.298, -1.29, -1.13, -.51, -5), (.437, -.14, -.74, .83, 6),
                 (.572, 1.07, -1.16, 2.47, 14), (.654, 1.28, -1.66, 2.62, 16),
                 (.775, .35, -.99, 1.23, 8), (.89, -.34, -.72, .11, -1), (1, *REST.hips))
    chest = track(t, (0, *REST.chest), (.174, -2, -3, 1), (.31, 5, -6, 4),
                  (.409, 6, 1, 1), (.512, 16, -3, -3), (.587, 33, -11, -5),
                  (.68, 34, -9, -4), (.782, 17, -4, 0), (.902, -1, -2, 1), (1, *REST.chest))
    eyes = track(t, (0, *REST.eyes), (.163, -13, 31, 3), (.296, -19, 38, 6),
                 (.39, -5, 17, 1), (.506, 4, 0, -3), (.602, 1, -4, -4),
                 (.729, -3, 1, -2), (.846, -2, 4, 1), (1, *REST.eyes))
    body(p, hips, plant(hero, "r", pitch=-10 * push),
         plant(hero, "l", .65 * step, 4.49 * step, 3 * step, pitch, lift), chest, eyes)
    draw = accent(t, .04, .308, .5)
    read(p, track(t, (0, *BOOK), (.305, -.42, 6.08, -14.45, 42, -4, 3),
                  (.437, -.62, 6.94, -14.88, 40, -2, 1),
                  (.612, -.73, 7.59, -15.44, 34, 3, -3),
                  (.78, -.33, 6.52, -14.38, 39, -2, 2), (1, *BOOK)),
         3 * draw - 2 * push, 1 - rise(t, .27, .474) + rise(t, .79, 1), -3 * draw)
    # Right palm lifts the book. The left hand gathers, opens and
    # extends past its outside corner, with a brief hold at release.
    guide(p, "r", track(t, (0, *RIGHT), (.29, -9.17, 2.58, -6.71, 16, 2, 16),
                        (.45, -9.82, 3.94, -7.19, 26, 11, 7), (.63, -9.84, 4.52, -7.58, 35, 7, -3),
                        (.81, -9.03, 3.02, -6.77, 19, 3, 10), (1, *RIGHT)))
    guide(p, "l", track(t, (0, *LEFT), (.155, 9.93, 4.95, -7.04, 45, 10, 4),
                        (.319, 10.56, 7.27, -6.77, 66, 14, 30),
                        (.435, 10.67, 8.28, -7.3, 75, 12, 23),
                        (.585, 10.96, 8.67, -9.52, 58, 7, -9),
                        (.645, 10.91, 8.52, -9.37, 53, 5, -8),
                        (.762, 10.21, 6.16, -8.35, 37, 4, 18),
                        (.884, 9.44, 3.64, -6.72, 29, 2, 3), (1, *LEFT)))
    drag, wave = track(t, (0, 0, 0), (.253, 4, .54), (.467, 7, -.42), (.603, 15, -1.3),
                       (.747, 11, .79), (.892, 3, -.26), (1, 0, 0))
    cloth(hero, p, drag, wave)
    return p


def blessing(hero, rig, t):
    p = Pose(rig)
    # A quiet bow, then extension through the spine and both elbows. The
    # book continues rising after the palm stops. No jump in this gesture.
    hips = track(t, (0, *REST.hips), (.142, -.24, -.95, .09, 1),
                 (.268, -.61, -2.17, .24, 5), (.35, -.54, -1.99, .17, 4),
                 (.521, .19, -.19, -.32, -2), (.628, .31, -.09, -.38, -4),
                 (.731, .07, -.27, -.16, -3), (.832, -.14, -1.1, .24, 0), (1, *REST.hips))
    chest = track(t, (0, *REST.chest), (.145, 4, -5, 1), (.287, 11, -13, 4),
                  (.359, 10, -11, 3), (.509, -3, 4, -2), (.606, -8, 9, -2),
                  (.711, -7, 7, -1), (.834, -1, -4, 1), (1, *REST.chest))
    eyes = track(t, (0, *REST.eyes), (.127, -15, 25, 1), (.251, -26, 34, 3),
                 (.337, -25, 29, 4), (.47, 9, 12, 0), (.588, 19, 4, -3),
                 (.702, 14, 1, -4), (.815, -5, 5, 0), (.924, -2, 9, 0), (1, *REST.eyes))
    body(p, hips, plant(hero, "r"), plant(hero, "l"), chest, eyes)
    gather = accent(t, .04, .298, .468)
    open_arms = rise(t, .382, .596) - rise(t, .69, .881)
    read(p, track(t, (0, *BOOK), (.30, .06, 5.57, -14.71, 45, -3, 2),
                  (.412, -.25, 6.02, -15.19, 43, -4, 1), (.532, .44, 8.81, -15.29, 33, 2, -3),
                  (.647, .23, 10.08, -14.8, 26, 3, -2), (.745, 0, 8.9, -14.67, 31, 1, 1),
                  (.873, -.04, 6.02, -14.42, 41, -2, 1), (1, *BOOK)),
         3.2 * gather - 4.5 * open_arms, 1 - .81 * open_arms, -3.6 * gather)
    # Start with the fingertips low, then lift outwards in an arc. Stagger
    # the two releases by 60 ms so the fingers finish after the elbows.
    for side, sign, rest, delay in (("r", -1, RIGHT, 0), ("l", 1, LEFT, .024)):
        guide(p, side, track(t, (0, *rest),
              (.291 + delay, sign * 9.07, 2.57, -6.28, 18, 5, 6),
              (.392 + delay, sign * 9.26, 3.52, -6.88, 29, 10, 11),
              (.516 + delay, sign * 11.41, 8.61, -8.25, 46, 9, 5),
              (.599 + delay, sign * 12.06, 11.55, -7.6, 28, 8, -9),
              (.677 + delay, sign * 12.79, 11.03, -6.73, 25, 7, -6),
              (.752 + delay, sign * 12.11, 8.17, -6.61, 33, 5, 3),
              (.888 + delay, sign * 8.79, 2.93, -6.57, 22, 3, 10), (1, *rest)))
    drag, wave = track(t, (0, 0, 0), (.249, 7, 1.23), (.374, 11, .63), (.491, 4, -.16),
                       (.64, 13, -1.71), (.757, 16, -1.08), (.865, 6, .96), (1, 0, 0))
    cloth(hero, p, drag, wave)
    return p
