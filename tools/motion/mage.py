"""Mage • a measured press of the crystal and a spell traced with the free hand."""
from contacts import align, arm, track
from locomotion import HOME, accent, body, cloth, plant, rise
from rig import Pose, rotation

REST = HOME["mage"]
ELBOW = -3.72, -3.83, .14
ROD = -6, 12, 9, 3
HAND = 3.91, -8.07, -5.24, 37, -19, 9


def crystal(p, elbow, angles):
    # Drive elbow and wrist instead of aiming the staff independently. Long axis
    # through the middle of the fist, butt below the cuff even at full extension.
    chest = p.frame("torso")[0]
    p.orient("upper_r", align(-chest[:, 1], elbow) @ chest)
    pitch, lean, twist, bend = angles
    hand = rotation([pitch, 0, lean]) @ rotation([0, twist, 0])
    p.orient("lower_r", hand @ rotation([90 + bend, 0, 0]))
    p.orient("grip_r", hand)
    p.move("cuff_r", [0, .87 + .024 * bend, 0])
    p.set("staff", [0, 0, 0])
    p.move("staff", [0, 0, -1.02])


def palm(p, shape, curl, spread=0, ripple=0, twist=0):
    x, y, z, pitch, yaw, roll = shape
    arm(p, "l", p.frame("upper_l")[1] + [x, y, z], [1.32, -.85, .91], twist=twist)
    p.orient("palm_l", rotation([pitch, yaw, roll]))
    wrist, point = p.frame("grip_l")
    p.place("palm_l", point - (.44 + .49 * spread) * wrist[:, 1])
    p.move("cuff_l", [0, .67 + .24 * spread, 0])
    for i in range(4):
        p.set(f"finger_{i}", [(1 + .13 * i) * curl + (i - 1.5) * 5 * ripple, 0,
                              (i - 1.5) * (2 + 9 * spread)])


def carry(p, m):
    breath, look, pace = m.breath, m.glance, m.pace
    swing, follow, lift = m.swing, m.follow, m.bounce
    dip, up, air = m.load + m.land, m.spring, m.flight
    elbow = (-3.72 - .9 * pace - .73 * air, -3.83 + .48 * breath + .45 * pace + 1.53 * air,
             .14 + 2.53 * swing + 1.12 * dip - 2.1 * up - 1.56 * air)
    angles = (-6 - 1.73 * breath - 5 * pace - 8 * follow + 8 * up - 9 * dip,
              12 + 2 * look + pace + 2.5 * lift + 6 * air - 5 * dip,
              9 - 2 * look + 4.7 * pace + 2 * follow + 9 * air,
              3 + 2.6 * breath + 4 * pace + 6 * lift + 10 * dip + 4 * air)
    # Keep the existing gait and breathing amplitude. The two actions below
    # use their own authored angles in degrees, without a shared gain.
    crystal(p, elbow, [base + .57 * (angle - base) for angle, base in zip(angles, ROD)])
    hand = (3.91 + .78 * pace - .48 * swing + 2.53 * air,
            -8.07 + 1.12 * breath + 2 * pace + .94 * swing + .41 * lift + 4 * air + 2.3 * up,
            -5.24 - .38 * look + 1.54 * pace - 3.88 * swing + 2.19 * dip + 3.38 * air,
            37 + 6 * breath + 17 * follow + 15 * air + 9 * up, -19 + 6 * look - 6 * air,
            9 + 2 * breath + 4 * pace + 21 * air)
    palm(p, hand, 14 + 3 * breath + 7 * pace + 7 * dip - 9 * air, .78 * air, look)
    cloth("mage", p, breath + 6.4 * pace + 3.3 * lift + 10 * air + 9 * dip + 6 * m.settle,
          .5 * m.drift + .74 * follow - .5 * lift - .81 * air + .63 * m.settle)


def staff(hero, rig, t):
    p = Pose(rig)
    step = rise(t, .14, .405) - rise(t, .681, .936)
    lift = 1.26 * accent(t, .14, .271, .405) + 1.02 * accent(t, .681, .807, .936)
    toe = 9 * accent(t, .207, .358, .444) - 7 * accent(t, .682, .788, .917)
    push = accent(t, .306, .515, .747)
    hips = track(t, (0, *REST.hips), (.152, .93, -1.43, -.57, 8),
                 (.25, 1.24, -.86, -.72, 10), (.37, .1, -.54, .87, -4),
                 (.501, -1.39, -1.4, 3.09, -18), (.585, -1.67, -2.04, 3.32, -19),
                 (.73, -.33, -1.25, 1.23, -10), (.876, .27, -.91, .21, -4), (1, *REST.hips))
    chest = track(t, (0, *REST.chest), (.174, 7, -3, -2), (.269, 13, 4, -4),
                  (.354, 4, 2, -4), (.441, -17, -6, -1), (.532, -33, -12, 4),
                  (.594, -34, -13, 4), (.73, -23, -8, 2), (.861, -11, -4, .4), (1, *REST.chest))
    eyes = track(t, (0, *REST.eyes), (.215, 8, 8, -5), (.354, 7, 2, -4),
                 (.528, -1, -8, 3), (.635, -6, -5, 5), (.84, 2, 4, -1), (1, *REST.eyes))
    heel = accent(t, .306, .515, .824)
    body(p, hips, plant(hero, "r", -.58 * step, 4.31 * step, -4 * step, toe, lift),
         plant(hero, "l", pitch=-15 * heel), chest, eyes)
    # Keep the ferrule in front of the robe as the tip comes back up.
    advance = accent(t, .476, .626, .735)
    p.move("upper_r", [-.35 * push, .35 * push, -1.12 * push] -
           p.frame("torso")[0].T @ [0, 0, 1.14 * advance])
    # A short chamber by the shoulder. The elbow starts the press before the
    # front foot lands. Dwell on the line of aim and lower the elbow first.
    elbow = track(t, (0, *ELBOW), (.156, -4.08, -3.02, .89), (.266, -4.61, -1.32, .82),
                  (.355, -4.74, -.72, -1.12), (.448, -3.97, -.18, -3.28),
                  (.53, -3.27, -.16, -4.12), (.598, -3.39, -.54, -4.03),
                  (.724, -4.22, -1.75, -2.07), (.863, -4.01, -3.46, -.05), (1, *ELBOW))
    angles = track(t, (0, *ROD), (.15, 0, 15, 7, 6), (.255, 4, 16, 3, 8),
                   (.345, .5, 14, -1, 8), (.426, -12, 10, -5, 7),
                   (.49, -25, 5, -9, 9), (.54, -30, 3, -10, 10),
                   (.596, -29, 3, -9, 10), (.714, -21, 8, -2, 7),
                   (.852, -9, 12, 7, 4), (1, *ROD))
    crystal(p, elbow, angles)
    hand = track(t, (0, *HAND), (.186, 1.63, -5.16, -7.65, 66, 22, 17),
                 (.322, .31, -3.13, -8.34, 91, 29, 21), (.433, 4.1, -4.52, -6.69, 61, 8, 16),
                 (.552, 6.61, -6.64, .79, 10, -24, 27), (.64, 6.43, -7.11, 1.73, 3, -33, 24),
                 (.804, 5.19, -8.03, -3.42, 37, -21, 14), (1, *HAND))
    gather = accent(t, .042, .291, .479)
    palm(p, hand, 14 + 31 * gather - 17 * push, push, gather - push)
    drag, wave = track(t, (0, 0, 0), (.224, 6, 1.1), (.367, 4, .4), (.532, 21, -1.53),
                       (.663, 13, .85), (.781, 2, .5), (.896, 3, -.39), (1, 0, 0))
    cloth(hero, p, drag, wave)
    return p


def cast(hero, rig, t):
    p = Pose(rig)
    # Both feet retain their marks. Weight follows the circle from right to left.
    hips = track(t, (0, *REST.hips), (.152, -.71, -1.23, .36, -9),
                 (.308, -1.13, -.64, -.21, -6), (.431, -.23, -.42, -.52, -2),
                 (.533, -.46, -1.72, -.85, -7), (.612, .93, -.77, .81, 6),
                 (.674, 1.27, -1.19, 1.62, 11), (.75, .82, -1.36, 1.14, 8),
                 (.91, -.03, -.71, .17, -4), (1, *REST.hips))
    chest = track(t, (0, *REST.chest), (.171, -16, -7, 3), (.299, -12, 1, 4),
                  (.406, -1, 3, 5), (.532, -18, 2, -3), (.608, 9, -6, -4),
                  (.658, 31, -13, -2), (.725, 24, -10, -1), (.833, 9, -6, 3),
                  (.944, -6, -2, 1), (1, *REST.chest))
    eyes = track(t, (0, *REST.eyes), (.144, -13, -13, -5), (.274, -6, -22, -4),
                 (.363, 3, -27, -2), (.461, -6, -21, 2), (.543, -9, -4, 4),
                 (.62, 4, 3, -4), (.683, 2, 4, -2), (.777, -3, 2, 2), (1, *REST.eyes))
    # A small heel lift on the wind-up. Keep the toe planted as the spell leaves the palm.
    heel = 1.4 * accent(t, .042, .169, .291) + 8 * accent(t, .548, .664, .872)
    body(p, hips, plant(hero, "r"), plant(hero, "l", pitch=-heel), chest, eyes)
    # Anchor the staff beside the right boot as the other palm traces the spell.
    # A single small counter-tilt balances the left arm at release.
    elbow = track(t, (0, *ELBOW), (.168, -3.58, -3.42, -1.02),
                  (.316, -3.87, -2.94, -1.37), (.47, -4.25, -2.78, -.71),
                  (.56, -4.21, -2.95, -.21), (.67, -4.24, -2.67, .93),
                  (.793, -4.12, -3.24, .59), (1, *ELBOW))
    angles = track(t, (0, *ROD), (.206, -5, 11, 8, 4), (.358, -4, 10, 6, 5),
                   (.534, -3, 12, 7, 5), (.677, 1, 17, 12, 6),
                   (.794, -2, 15, 11, 5), (1, *ROD))
    crystal(p, elbow, angles)

    # Cup the palm near the face, trace a clockwise loop and snap the wrist forward.
    # The fingers tighten in sequence. The little finger is last to open at release.
    reach = rise(t, .537, .65) - rise(t, .698, .895)
    out = accent(t, .074, .251, .424)
    p.move("upper_l", p.frame("torso")[0].T @
           [.38 * reach + 1.24 * out, .26 * reach, -1.32 * reach - .82 * out])
    hand = track(t,
        (0, *HAND), (.133, 2.43, -4.97, -7.36, 68, 11, 12),
        (.247, -.34, -.62, -10.73, 87, 21, 34), (.312, .35, 2.21, -10.41, 96, 29, 43),
        (.38, 4.12, 2.19, -9.83, 106, 19, 63), (.456, 5.79, -1.93, -8.13, 83, -7, 73),
        (.529, 2.48, -4.12, -8.69, 63, -13, 91), (.573, -.42, -2.77, -9.05, 61, 2, 98),
        (.616, -1.96, -.31, -10.67, 33, 6, 135), (.65, -2.56, .46, -11.53, 6, 5, 166),
        (.685, -2.04, .18, -11.37, 17, 7, 158), (.765, .34, -1.67, -10.02, 30, -1, 135),
        (.862, 3.17, -5.36, -7.18, 57, -13, 72), (.953, 4.03, -8.04, -5.26, 34, -21, 12),
        (1, *HAND))
    gather = rise(t, .102, .292) - rise(t, .541, .645)
    open_hand = rise(t, .549, .654) - rise(t, .747, .916)
    ripple = accent(t, .14, .232, .344) + 1.6 * accent(t, .562, .613, .668)
    twist = 34 * (rise(t, .319, .538) - rise(t, .821, .948))
    palm(p, hand, 14 + 31 * gather - 29 * open_hand, open_hand, ripple, twist)
    drag, wave = track(t, (0, 0, 0), (.198, 4, .75), (.348, 3, .26), (.512, 6, -1.17),
                       (.62, 10, .45), (.694, 21, 1.79), (.816, 5, -1.1), (.925, 3, .13),
                       (1, 0, 0))
    cloth(hero, p, drag, wave)
    return p
