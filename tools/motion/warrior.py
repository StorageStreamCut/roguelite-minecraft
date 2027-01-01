"""Warrior • load the shield arm, cut from high guard, catch a blow behind the rim."""
from scipy.spatial.transform import Rotation

from contacts import align, arm, track
from locomotion import HOME, accent, body, plant, rise
from rig import Pose, rotation

REST = HOME["warrior"]
ELBOW = -2.54, -4.31, -1.32
STEEL = 52, 38, 71, 18, 2
BUCKLER = 2, -8.13, -4.22, -15, 0, 0


def sword(p, pull, angles, reach=0, high=0):
    chest = p.frame("torso")[0]
    p.move("upper_r", chest.T @ [-1.42 * high, .58 * high, -1.26 * reach])
    p.orient("upper_r", align(-chest[:, 1], pull) @ chest)
    p.move("pauldron_r", [.92 * (1 - high), 1.48 * reach, .14 * high])
    heading, tilt, roll, bend, twist = angles
    blade = Rotation.from_euler("YXY", [heading, -tilt, roll], degrees=True).as_matrix()
    # Match the accepted sweep grip without changing its original study.
    glove = blade @ rotation([0, -90, 0])
    forearm = glove @ rotation([90 + bend, twist, 0])
    p.orient("lower_r", forearm @ rotation([0, -42, 0]))
    p.move("bracer_r", [0, 1.97 + .18 * reach, 0])
    p.orient("grip_r", glove @ rotation([0, 9, 0]))
    p.set("sword_shield", [0, 81, 0])
    p.move("sword_shield", [0, .72, 0])


def shield(p, x, y, z, yaw, pitch, roll):
    arm(p, "l", p.frame("upper_l")[1] + [x, y, z], [1, -.62, 1.18])
    p.orient("shield", rotation([pitch, yaw, roll]))


def armor(p, drag, twist=0, step=0):
    chest = p.frame("torso")[0]
    yaw, bank, lean = Rotation.from_matrix(chest).as_euler("yzx", degrees=True)
    yaw -= p.r["root"][1]
    p.set("mantle", [-drag, twist, -.36 * twist])
    p.set("tabard", [-lean * .64 + 4 * step, -.53 * yaw, -bank])
    for side in "rl":
        p.set("tasset_" + side, [.65 * p.r["thigh_" + side][0] - lean * .35,
                                  -.63 * yaw, -bank * .63])


def carry(p, m):
    # The sword leads the elbow a little on take-off. The heavier shield stays low.
    breath, turn, pace = m.breath, m.glance, m.pace
    swing, follow, lift = m.swing, m.follow, m.bounce
    dip, up, air = m.load + m.land, m.spring, m.flight
    pull = (-2.54 - 1.08 * pace - .96 * air - .81 * dip,
            -4.31 + .92 * air + .5 * up + .29 * lift,
            -1.32 + 1.75 * swing - .46 * breath - 1.63 * up + .9 * dip)
    angles = (52 - 6 * pace + 5.2 * follow + 3 * turn + 11 * air,
              38 + 2.5 * breath + 8.3 * pace + 9 * follow - 8 * up + 11 * dip - 7 * air,
              71 - 4.7 * follow - 8 * air - 3 * turn, 18 - 2 * lift, 2 + 5 * swing)
    sword(p, pull, angles, .51 * up + .12 * pace, .52 * up + .15 * pace)
    p.move("head", [1.24 * up + .15 * pace, .68 * up + .17 * pace, 0])
    shield(p, 2 + .98 * pace - .58 * swing + 1.12 * air,
           -8.13 + .35 * breath + 1.45 * pace + .39 * lift + 2.8 * dip + 2.6 * air + 1.6 * up,
           -4.22 - .17 * breath - 1.74 * swing - .43 * pace - 2.05 * dip - 1.7 * air,
           -15 - 9 * pace + 6.42 * follow - 12 * air, 3 * follow - 4 * dip,
           4 * pace + 4 * lift + .92 * breath)
    armor(p, 3 + .8 * breath + 6 * pace + 3 * lift + 9 * air + 11 * dip + 6 * m.settle,
          -5 * follow + 3 * air, .69 * pace + dip)


def cleave(hero, rig, t):
    p = Pose(rig)
    # Weight settles on the left foot before the right boot leaves the ground.
    step = rise(t, .318, .558) - rise(t, .784, .974)
    lift = 1.76 * accent(t, .318, .438, .558) + 1.24 * accent(t, .784, .882, .974)
    pitch = 11 * accent(t, .398, .513, .592) - 7 * accent(t, .784, .858, .946)
    heel = accent(t, .512, .666, .818)
    hips = track(t,
        (0, *REST.hips), (.15, .81, -1.51, -.51, 10), (.255, 1.63, -1.96, -.94, 15),
        (.379, 2.06, -.46, -.58, 12), (.48, 1.21, -.19, .45, 1),
        (.55, -.34, -.89, 2.39, -12), (.638, -1.91, -1.75, 4.21, -19),
        (.709, -2.21, -2.79, 4.35, -19), (.789, -.8, -2.03, 2.1, -8),
        (.873, .66, -1.19, .56, 1), (.948, .2, -.84, .19, 4), (1, *REST.hips))
    chest = track(t,
        (0, *REST.chest), (.166, 24, -9, 3), (.262, 31, -8, 3), (.384, 27, 4, -1),
        (.474, 18, 10, -5), (.551, 1, 4, -5), (.631, -24, -12, -1),
        (.698, -31, -23, 3), (.755, -29, -21, 4), (.836, -9, -11, 3),
        (.943, 5, -4, .4), (1, *REST.chest))
    eyes = track(t, (0, *REST.eyes), (.191, -4, 4, 1), (.388, 6, 5, -4),
                 (.49, 5, 0, -4), (.628, -6, -6, 1), (.712, -13, -7, 4),
                 (.826, -5, -5, 1), (1, *REST.eyes))
    body(p, hips, plant(hero, "r", -.84 * step, 6.52 * step, -12 * step, pitch, lift),
         plant(hero, "l", pitch=-17 * heel), chest, eyes)
    p.move("kneecap_l", p.frame("shin_l")[0].T @ [0, .6 * heel, 0])
    # The tip lags behind the hand until the elbow is already coming down.
    pull = track(t,
        (0, *ELBOW), (.153, -3.72, -3.84, .6), (.256, -4.38, -2.35, -.81),
        (.369, -4.31, .76, -3.36), (.468, -2.91, 3.03, -3.67),
        (.533, -2.15, 3.41, -3.58), (.585, -1.11, 2.32, -4.64),
        (.642, .21, 1.14, -5), (.704, -.82, -1.02, -4.98),
        (.78, -2.71, -1.92, -4.19), (.88, -4.19, -3.37, -2.35), (1, *ELBOW))
    angles = track(t,
        (0, *STEEL), (.133, 69, 49, 61, 14, 4), (.252, 86, 38, 57, 14, 7),
        (.353, 47, 6, 64, 16, 11), (.451, 9, -45, 84, 16, 12),
        (.521, 5, -61, 86, 15, 9), (.572, 1, -39, 90, 15, 4),
        (.621, -6, 25, 91, 14, 11), (.656, -15, 84, 85, 15, 37),
        (.687, -16, 95.6, 86, 16, 36), (.718, -13, 98.05, 83, 15, 26),
        (.758, -6, 95, 78, 15, 22),
        (.845, 19, 79, 73, 15, 17), (.927, 43, 52, 70, 16, 12), (1, *STEEL))
    high = rise(t, .202, .403) - rise(t, .615, .77)
    reach = rise(t, .4, .61) - rise(t, .72, .892)
    clear = rise(t, .174, .329) - rise(t, .769, .89)
    p.move("head", [1.29 * clear, .55 * clear, 0])
    sword(p, pull, angles, reach + .63 * high, high)
    # Let the sliding plate clear first the guard, then the pommel.
    ride = accent(t, .61, .664, .73)
    dip = .18 * accent(t, .378, .45, .498)
    p.p["pauldron_r"] += p.frame("upper_r")[0].T @ [0, .7 * ride - dip, .8 * ride]
    shield(p, *track(t,
        (0, *BUCKLER), (.257, 2.4, -5.14, -6.68, -21, 7, 3),
        (.433, 3.28, -5.44, -6.93, -23, -6, 4), (.544, 4.22, -5.84, -5.61, -39, -1, 3),
        (.653, 5.49, -6.53, -.41, -79, 8, 6), (.723, 5.87, -5.97, .68, -93, 10, 4),
        (.831, 4.3, -6.21, -2.42, -51, 4, 2), (.932, 2.43, -8.02, -3.88, -21, 0, 1),
        (1, *BUCKLER)))
    drag, twist = track(t, (0, 3, 0), (.28, 12, -9), (.469, 11, -7), (.558, 5, 3),
                         (.68, 29, 16), (.745, 26, 4), (.87, 6, -8), (1, 3, 0))
    armor(p, drag, twist, step)
    return p


def guard(hero, rig, t):
    p = Pose(rig)
    # A short step into cover. The rim recoils first, then the elbow and hips yield.
    step = rise(t, .018, .208) - rise(t, .746, .964)
    lift = 1.16 * accent(t, .018, .122, .208) + .89 * accent(t, .746, .841, .964)
    toe = 7 * accent(t, .07, .165, .235) - 6 * accent(t, .746, .828, .899)
    close = rise(t, .021, .245) - rise(t, .698, .99)
    hit = accent(t, .401, .451, .547)
    sink = accent(t, .423, .51, .661)
    bounce = accent(t, .452, .566, .707)
    hips = track(t,
        (0, *REST.hips), (.093, -.72, -1.02, -.37, 5), (.211, .46, -1.45, 1.32, 12),
        (.284, .89, -1.57, 1.74, 14), (.392, .97, -1.51, 1.89, 15),
        (.426, .77, -1.71, 1.73, 15), (.506, -.32, -2.52, .48, 10),
        (.618, .68, -1.77, 1.56, 13), (.716, .76, -1.5, 1.47, 13),
        (.819, -.25, -1, .32, 7), (.946, -.14, -.74, .08, 3), (1, *REST.hips))
    chest = track(t, (0, *REST.chest), (.097, 11, -6, -2), (.209, 27, -10, -5),
                  (.283, 31, -8, -4), (.394, 32, -9, -4), (.427, 29, -7, -3),
                  (.475, 23, 1, 1), (.578, 31, -11, -6), (.681, 29, -9, -4),
                  (.809, 18, -6, -3), (.921, 8, -4, 1), (1, *REST.chest))
    eyes = (.22 - 1.42 * close + 6 * hit - 3 * bounce, -3 + 6 * close + 4 * hit,
            -3 * close + 2 * sink)
    body(p, hips, plant(hero, "r"), plant(hero, "l", 1.34 * step, 3.64 * step,
         -2 * step, toe, lift), chest, eyes)
    p.move("head", [-.88 * close, .72 * close, .23 * hit])
    shield(p, *track(t,
        (0, *BUCKLER), (.074, 1.57, -7.43, -5.37, -13, -2, 4),
        (.147, -1.73, -5.67, -7.25, -5, -4, 9), (.239, -5.69, -4.19, -6.59, 2, -3, 5),
        (.283, -5.87, -4.53, -6.12, 3, -1, 3), (.363, -5.74, -4.42, -6.41, 2, -2, 2),
        (.406, -5.95, -4.34, -6.64, 1, -3, 1), (.442, -5.21, -3.12, -5.04, 9, 6, 8),
        (.497, -5.23, -3.67, -5.34, 6, 3, 6), (.574, -5.91, -4.38, -6.5, 0, -4, 0),
        (.677, -5.79, -4.34, -6.26, 2, -2, 2), (.754, -4.76, -4.58, -6.52, 1, -4, 5),
        (.881, .51, -6.99, -5.68, -10, 2, 6), (.95, 1.81, -8.13, -4.14, -15, 2, 1),
        (1, *BUCKLER)))
    pull = (-2.54 - 1.74 * close - .29 * sink,
            -4.31 + .94 * close - .43 * hit,
            -1.32 + 3.08 * close + .93 * sink - .17 * bounce)
    angles = track(t, (0, *STEEL), (.13, 69, 34, 65, 16, 3), (.264, 94, 37, 43, 16, 6),
                   (.398, 92, 33, 41, 17, 7), (.493, 107, 46, 37, 14, 6),
                   (.589, 94, 31, 44, 16, 8), (.718, 89, 35, 44, 16, 6),
                   (.85, 67, 45, 59, 15, 4), (1, *STEEL))
    sword(p, pull, angles, 0, .35 * close)
    armor(p, 3 + 4 * close + 9 * sink - 3 * bounce, -6 * close + 9 * hit, step)
    return p
