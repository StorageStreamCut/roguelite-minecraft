"""Warrior • right-handed descending cross cut, offline authoring."""
from scipy.spatial.transform import Rotation

from contacts import align, arm, boot, stance, track
from locomotion import accent, rise
from rig import Pose, rotation


def body(p, t):
    # Load the rear leg, open the lead foot, turn the hips before the shoulders.
    step = rise(t, .215, .446) - rise(t, .788, .979)
    lift = 1.48 * accent(t, .215, .332, .446) + 1.06 * accent(t, .788, .881, .979)
    heel = accent(t, .414, .623, .818)
    x, y, forward, pelvis = track(t,
        (0, 0, -.54, .12, 3), (.12, -.62, -.93, -.28, 8),
        (.265, -1.83, -1.81, -.93, 18), (.336, -1.92, -2.03, -.63, 18),
        (.443, -.73, -1.61, 1.54, 2), (.532, .92, -1.18, 3.32, -14),
        (.61, 1.92, -2.21, 3.78, -21), (.687, 2.12, -2.47, 3.55, -18),
        (.792, .59, -1.58, 1.34, -6), (.9, -.28, -.9, .06, 3), (1, 0, -.54, .12, 3))
    rear = boot(-3.85, 2.05, .34, 16, -16 * heel, -5.25)
    pitch = 10 * accent(t, .27, .395, .464) - 7 * accent(t, .795, .846, .963)
    lead, sole = boot(3.85 + 1.72 * step, 2.05, -.34 - 5.26 * step, -7 - 5 * step,
                      pitch, 3.25 if pitch >= 0 else -5.25)
    stance(p, (x, y, -forward), pelvis, rear, (lead + [0, lift, 0], sole))

    # Let the articulated knee plate ride up as the rear shin folds.
    shin = p.frame("shin_r")[0]
    p.move("kneecap_r", shin.T @ [0, .54 * heel, 0])

    yaw, lean, bank, gaze = track(t,
        (0, 6, -3, 0, -3), (.142, 19, -4.5, 2, 0),
        (.315, 47, -6, 3, 6), (.381, 48, -7, 2, 4),
        (.454, 32, -9, 0, 0), (.51, 2, -11, -3, -6),
        (.56, -32, -12, -5, -10), (.633, -58, -16, -6, -14),
        (.701, -55, -17, -4, -11), (.803, -25, -13, -2, -4),
        (.92, 3, -6, 0, -2), (1, 6, -3, 0, -3))
    p.orient("torso", rotation([lean, 0, bank]) @ rotation([0, yaw, 0]))
    clear = rise(t, .359, .51) - rise(t, .818, .963)
    p.move("head", [1.37 * clear, .58 * clear, 0])
    p.orient("head", rotation([1 + .26 * lean, gaze, .45 * bank - 3 * clear]))
    # The waist plates ride the belt. The heavier hem catches up after the cut.
    drag, twist = track(t, (0, 3, 0), (.23, 8, -11), (.39, 5, -8), (.49, 13, 9),
                         (.61, 24, 24), (.7, 18, 11), (.81, 8, -6), (.92, 5, -4), (1, 3, 0))
    p.set("mantle", [-drag, twist, -twist * .36])
    p.set("tabard", [-lean * .64 + 4 * step, .53 * (pelvis - yaw), -bank])
    for side in "rl":
        p.set("tasset_" + side, [.65 * p.r["thigh_" + side][0] - lean * .35,
                                   .63 * (pelvis - yaw), -bank * .63])


def shield(p, t):
    # The left elbow leads the shield out of the cut and stays there during the low return.
    x, y, z, turn, slope = track(t,
        (0, 2, -8.13, -4.22, -15, 0), (.21, 2.67, -6.31, -6.16, -21, 3),
        (.36, 3.8, -5.58, -6.34, -29, 6), (.445, 5.88, -5.98, -4.28, -45, 4),
        (.52, 7.18, -6.08, .83, -85, -4), (.608, 6.8, -6.51, 2.94, -111, -9),
        (.697, 6.34, -6.73, 2.78, -116, -10), (.807, 5.68, -7.23, .95, -82, -6),
        (.918, 3.24, -8.25, -2.81, -36, 3), (1, 2, -8.13, -4.22, -15, 0))
    arm(p, "l", p.frame("upper_l")[1] + [x, y, z], [1, -.62, 1.18])
    p.orient("shield", rotation([slope, turn, -.36 * slope]))


def sweep(hero, rig, t):
    p = Pose(rig)
    body(p, t)
    shield(p, t)
    # The elbow starts to drive while the tip is still winding back. Shoulder,
    # elbow and wrist remain a rigid chain of the two approved link lengths.
    reach = rise(t, .388, .555) - rise(t, .77, .978)
    chest = p.frame("torso")[0]
    drive = 1.68 * accent(t, .444, .566, .714)
    p.move("upper_r", chest.T @ [-1.28 * reach, -.21 * reach, -2.1 * reach - drive])
    pull = track(t,
        (0, -2.54, -4.31, -1.32), (.147, -3.32, -4.02, -.4),
        (.294, -3.78, -3.1, 1.94), (.369, -3.44, -3.01, 2.45),
        (.442, -4.45, -2.63, 1.3), (.5, -4.03, -1.78, -2.95),
        (.56, 2.05, -1.14, -4.65), (.622, 3.46, .32, -4),
        (.68, 3.14, -.12, -4.13), (.747, -.12, -1.48, -5.03),
        (.818, -2.27, -2.75, -3.85), (.919, -3.28, -4.21, -1.67),
        (1, -2.54, -4.31, -1.32))
    open_arm = rise(t, .453, .583) - rise(t, .595, .735)
    roll = 17 * open_arm - 20 * accent(t, .556, .64, .75) + 5 * accent(t, .715, .78, .842)
    p.orient("upper_r", align(-chest[:, 1], pull) @ chest @ rotation([0, roll, 0]))
    slide = rise(t, .49, .583) - rise(t, .667, .764)
    tuck = 1 - rise(t, .05, .23) + rise(t, .873, .988)
    p.move("pauldron_r", [.92 * tuck - .82 * open_arm, 1.34 * reach, -1.24 * slide])

    # Blade +Y runs through the palm. +X runs along the guard, into the cut.
    # Roll onto that edge before crossing the body. Roll off it for the return.
    heading, tilt, roll = track(t,
        (0, 52, 38, 71), (.132, 66, 42, 61), (.298, 125, 62, 21),
        (.387, 145, 68, 3), (.445, 132, 73, 1), (.495, 86, 79, 6),
        (.56, -3, 90, 8), (.606, -54, 97, 14), (.659, -76, 100, 26),
        (.716, -73, 100, 38), (.802, -39, 98, 58), (.88, 16, 86, 75),
        (.947, 47, 52, 75), (1, 52, 38, 71))
    blade = Rotation.from_euler("YXY", [heading, -tilt, roll], degrees=True).as_matrix()
    bend, = track(t, (0, 18), (.18, 17), (.37, 14), (.46, 16), (.518, 16),
                  (.56, 13), (.62, 14), (.714, 14), (.784, 7), (.82, 11), (.92, 17), (1, 18))
    glove = blade @ rotation([0, -90, 0])
    twist, = track(t, (0, 2), (.34, 0), (.46, 3), (.505, 7), (.552, 32), (.62, 84),
                   (.683, 70), (.774, 43), (.84, 16), (.92, 7), (1, 2))
    forearm = glove @ rotation([90 + bend, twist, 0])
    p.orient("lower_r", forearm @ rotation([0, -42, 0]))
    p.move("bracer_r", [0, 1.97 + .18 * reach, 0])
    p.orient("grip_r", glove @ rotation([0, 9, 0]))
    p.set("sword_shield", [0, 81, 0])
    p.move("sword_shield", [0, .72, 0])
    return p
