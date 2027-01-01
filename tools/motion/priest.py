"""Priest • levitating codex, turning leaf, invocation and blessing."""
from math import cos, sin

from contacts import arm, track
from locomotion import HOME, TAU, accent, body, cloth, plant, rise
from rig import PAGE_STRIPS, Pose, rotation

REST = HOME["priest"]
OFFER = -5.43, -5.21, -6.79, 6, -34, -4
BOOK = -2.02, 7.79, -.81, 38, -13, 7
HAND = 2.92, -8.67, -4.48, 34, -14, 8


def offer(p, hand, book, close=0):
    # Keep both wrists outside the page edges. The book follows the chest independently.
    x, y, z, pitch, yaw, roll = hand
    palm = rotation([pitch, yaw, roll])
    point = p.frame("upper_r")[1] + [.63 * x, y, .83 * z]
    arm(p, "r", point, [-.78, -1.02, 1.31])
    p.orient("palm_r", palm)
    dx, dy, dz, pitch, yaw, roll = book
    chest = p.frame("torso")[1]
    p.place("book_float", chest + [.38 * (dx - BOOK[0]), 7.4 + .8 * (dy - BOOK[1]),
                                   -12 + .5 * (dz - BOOK[2])])
    p.orient("book_float", rotation([pitch, .45 * (yaw - BOOK[4]), .45 * (roll - BOOK[5])]))
    for side, sign in (("l", -1), ("r", 1)):
        p.add("cover_" + side, [0, sign * close, 0])
        p.add("leaf_" + side, [0, sign * close, 0])
    p.add("folio", [0, close, 0])


def gesture(p, shape):
    x, y, z, pitch, yaw, roll = shape
    arm(p, "l", p.frame("upper_l")[1] + [max(x, 1.1), y, .82 * z], [1.31, -.61, .93])
    p.orient("palm_l", rotation([pitch, yaw, roll]))
    base, wrist = p.frame("grip_l")
    p.place("palm_l", wrist + .55 * base[:, 1])


def carry(p, m):
    breath, look, pace = m.breath, m.glance, m.pace
    swing, follow, lift = m.swing, m.follow, m.bounce
    dip, up, air = m.load + m.land, m.spring, m.flight
    hand = (-5.43 - .41 * pace - .61 * air + .54 * look,
            -5.21 + .68 * breath + 1.07 * pace + .24 * lift + 1.35 * dip + 2.1 * up + 1.56 * air,
            -6.79 - .48 * look + .71 * pace + 1.76 * swing - .46 * up + .74 * dip,
            6 + 4 * lift - 6 * air, -34 + 5.3 * swing - 7 * look, -4 + 3 * breath + 6 * air)
    book = (-2.02 + 1.36 * look + .31 * follow,
            7.79 - .3 * breath - .82 * lift + 1.7 * air - .34 * dip,
            -.81 - .91 * look - .63 * pace + .53 * follow - 1.21 * dip,
            38 + 19 * look + 5 * follow - 9 * air + 7 * dip,
            -13 - 9 * look + 4.1 * swing, 7 + 4 * breath + 4 * follow - 8 * air)
    offer(p, hand, book, .63 * breath + 1.63 * pace + 2.16 * air)
    gesture(p, (2.92 + 1.26 * pace - .75 * swing + 2.46 * air,
                -8.67 + .46 * breath + 1.73 * pace + .88 * swing + 2.96 * air + 3.74 * up,
                -4.48 - .47 * breath - 3.53 * swing + .88 * pace - 2 * up + 3.56 * dip,
                34 + 6 * breath + 22 * follow - 12 * dip, -14 + 4 * breath, 8 + 4 * lift + 23 * air))
    cloth("priest", p, .64 * breath + 6 * pace + 4 * lift + 11 * air + 5 * dip + 7 * m.settle,
          .63 * m.drift + .71 * follow + lift + 1.63 * air)


def hover(hero, rig, t):
    """Additive. Palm, spine and boards reach the crests a few frames apart."""
    p = Pose(rig)
    a = TAU * t
    p.add("palm_r", [3.15 * cos(2 * a), -2.47 * cos(a), 3.7 * sin(2 * a)])
    p.move("book_float", [.67 * sin(a), .86 * sin(2 * a - .56), .58 * cos(a)])
    p.add("book_float", [4.1 * cos(2 * a - .84), 6.7 * sin(a - .61), 3.8 * cos(a)])
    for side, sign in (("l", -1), ("r", 1)):
        wave = 2 * a - 1.13 + .16 * sign
        p.add("cover_" + side, [0, 1.46 * sign * sin(wave), 0])
        p.add("leaf_" + side, [0, 1.46 * sign * sin(wave - .17), 0])
    p.add("folio", [0, 1.46 * sin(2 * a - 1.14), 0])
    # One independent page turn per hover cycle. The hidden return stays inside the binding.
    leaf = turn(hero, rig, min(1, max(0, (t * 3.62 - 1.15) / 1.24)))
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
    hand = track(t, (0, *OFFER), (.184, -3.58, -5.46, -8.17, 4, -46, -5),
                 (.294, -2.37, -5.29, -8.81, 3, -53, -8), (.416, -3.96, -2.78, -8.03, 1, -49, -6),
                 (.57, -6.73, -2.89, -4.01, 11, -22, 3), (.663, -7.18, -3.91, -3.72, 9, -23, 4),
                 (.828, -6.24, -4.61, -5.14, 7, -29, -2), (1, *OFFER))
    book = track(t, (0, *BOOK), (.171, -.92, 7.72, -1.08, 53, -25, 4),
                 (.313, -.58, 7.43, -1.04, 71, -32, 1), (.448, -.48, 7.92, -1.68, 51, -19, -4),
                 (.597, -2.51, 9.69, -1.63, 24, 2, -6), (.705, -2.94, 8.67, -1.32, 28, -8, 2),
                 (.856, -1.91, 8.24, -.61, 43, -12, 8), (1, *BOOK))
    offer(p, hand, book, 5 * accent(t, .06, .282, .478) - 4.1 * push)
    reach = rise(t, .458, .587) - rise(t, .67, .865)
    p.move("upper_l", p.frame("torso")[0].T @ [.32 * reach, .27 * reach, -1.46 * reach])
    gesture(p, track(t, (0, *HAND), (.157, .71, -6.19, -7.33, 65, 24, 9),
                     (.311, -3.74, -3.21, -8.68, 96, 43, 6),
                     (.405, -4.28, -2.33, -8.22, 109, 49, 18),
                     (.488, -1.26, -1.18, -8.61, 104, 22, 26),
                     (.585, -2.01, .61, -10.59, 88, 6, 16), (.644, -1.82, .17, -10.44, 94, 3, 8),
                     (.74, .47, -1.74, -9.19, 85, 2, 14), (.883, 3.43, -7.16, -5.68, 49, -14, 23),
                     (1, *HAND)))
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
    hand = track(t, (0, *OFFER), (.154, -3.64, -6.39, -7.14, 7, -44, -7),
                 (.287, -1.98, -6.29, -7.69, 4, -53, -9), (.373, -2.42, -4.58, -8.39, 3, -57, -6),
                 (.474, -5.67, .72, -7.14, 9, -41, 5), (.577, -8.23, 3.72, -4.87, 11, -24, 7),
                 (.66, -8.93, 3.37, -4.32, 9, -20, 6), (.743, -8.52, 1.52, -4.28, 8, -23, 4),
                 (.87, -6.37, -5.29, -5.66, 4, -29, -4), (1, *OFFER))
    book = track(t, (0, *BOOK), (.17, -1.22, 7.21, -1.62, 55, -29, 4),
                 (.298, .14, 6.32, -3.32, 77, -35, 1), (.405, .42, 6.6, -2.68, 61, -24, -3),
                 (.516, -.73, 8.26, -1.43, 32, -9, -5), (.635, -.89, 11.19, -1.21, 12, 4, 2),
                 (.737, -1.31, 10.22, -1.24, 16, -2, 7), (.859, -2.12, 7.22, -.9, 41, -14, 10),
                 (.94, -2.17, 8.18, -.56, 37, -14, 5), (1, *BOOK))
    open_arms = rise(t, .382, .596) - rise(t, .69, .881)
    offer(p, hand, book, 7 * accent(t, .038, .298, .468) - 5.5 * open_arms)
    gesture(p, track(t, (0, *HAND), (.192, -.63, -5.66, -7.26, 74, 34, 8),
                     (.305, -4.76, -3.36, -7.34, 112, 62, 5), (.401, -4.49, -1.26, -7.55, 121, 51, 11),
                     (.503, 3.24, 2.33, -8.42, 116, -6, 21), (.594, 8.8, 2.84, -5.1, 97, -39, 32),
                     (.676, 9.37, 2.42, -4.14, 102, -45, 37), (.746, 8.67, .7, -4.88, 87, -42, 39),
                     (.876, 5.12, -6.45, -5.77, 45, -23, 31), (1, *HAND)))
    drag, wave = track(t, (0, 0, 0), (.249, 7, 1.23), (.374, 11, .63), (.491, 4, -.16),
                       (.64, 13, -1.71), (.757, 16, -1.08), (.865, 6, .96), (1, 0, 0))
    cloth(hero, p, drag, wave)
    return p
