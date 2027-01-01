"""Ranger • quick left-hand thrust, arrow stowed, belt draw and return."""
import numpy as np
from scipy.spatial.transform import Rotation, Slerp

from archery import DROP
from contacts import arm, track
from locomotion import HOME, accent, body, cloth, plant, rise
from rig import Pose, rotation

REST = HOME["ranger"]
BOW = -4.64, -5.68, -5.75, -61, 43, 3
KNIFE = 2.96, -5.62, -6.57, -22, 56, 54


def bow(p, x, y, z, yaw, pitch, cant):
    # The upper limb trails behind the elbow. Both tips clear the archer's stride.
    arm(p, "r", p.frame("upper_r")[1] + [x, y, z], [-.42, -.89, 1.69], twist=41)
    p.move("bracer_r", [0, 1.37, 0])
    p.orient("grip_r", Rotation.from_euler("YXZ", [yaw, pitch, cant], degrees=True).as_matrix())
    p.set("short_bow", [0, -90, 0])
    p.move("short_bow", [0, DROP, 0])


def dagger(p, x, y, z, heading, tilt, roll):
    arm(p, "l", p.frame("upper_l")[1] + [x, y, z], [2.45, -.88, .54], twist=-22)
    # Slide the cuff back from the pommel without moving the wrist target.
    sleeve = p.frame("lower_l", "upper_l")[0]
    p.move("lower_l", 1.28 * sleeve[:, 1])
    p.move("grip_l", [0, -1.28, 0])
    grip = Rotation.from_euler("YXY", [heading, -tilt, roll], degrees=True).as_matrix()
    p.orient("grip_l", grip)
    p.set("dagger", [0, 0, 0])
    p.move("dagger", [.26, 1.02, -1.27])


def carry(p, m):
    breath, look, pace = m.breath, m.glance, m.pace
    swing, follow, lift = m.swing, m.follow, m.bounce
    dip, up, air = m.load + m.land, m.spring, m.flight
    bow(p, -4.64 - .34 * pace - .43 * swing - 1.24 * air,
        -5.68 + .57 * breath + 1.79 * pace - .74 * swing + 2.63 * dip + 2.17 * air + up,
        -5.75 - .52 * look + 1.48 * pace + 2.5 * swing - 1.2 * up + 1.91 * air,
        -61 + 5 * look + 6 * pace + 8 * follow + 7 * air,
        43 + 2.4 * breath + 8 * pace + 7 * follow + 3 * lift + 18 * air + 6 * dip,
        3 + 3 * look - 6 * pace - 3 * follow - 4 * air)
    dagger(p, 2.96 - .44 * look - .63 * swing + .42 * pace + .88 * air,
           -5.62 + .64 * breath + 1.25 * pace + 1.05 * swing + .5 * lift + 2.1 * up + 2.5 * air,
           -6.57 + .27 * breath + 1.68 * pace - 2.76 * swing + 3.14 * dip - 1.43 * up,
           -22 + 13 * look + 6.4 * follow - 14 * air, 56 - 4.1 * breath - 8 * follow + 32 * dip
           + 18 * air - 15 * up, 54 - 5 * lift + 4 * follow + 15 * air)
    p.orient("belt", p.frame("root")[0])
    holster(p)
    cloth("ranger", p, 2 * breath + 8.2 * pace + 6 * lift + 12 * air + 8 * dip + 6 * m.settle,
          m.drift + .81 * follow - .48 * lift + 1.5 * air)


def holster(p):
    p.orient("dagger", rotation([4, 8, -137]), "root")
    p.place("dagger", [6.49, 12.55, -3.85], "root")


def exchange(p, seconds):
    # The right hand releases before the left closes. Reverse on recovery.
    rack = rise(seconds, 0, .44) - rise(seconds, .48, .87)
    draw = rise(seconds, .24, .52) - rise(seconds, .56, .94)
    root, origin = p.frame("root")
    for side, item, weight, socket, angles, pole, twist in (
        ("r", "short_bow", rack, [-7.35, 16, 3.8], [5, -90, -8], [-.42, -.89, 1.69], 41),
        ("l", "dagger", draw, [6.49, 12.55, -3.85], [4, 8, -137], [2.45, -.88, .54], -22),
    ):
        grip = "grip_" + side
        target = origin + root @ socket
        facing = root @ rotation(angles)
        if weight:
            current, point = p.frame(grip)
            end = facing @ rotation(p.r[item]).T
            destination = target - end @ p.p[item]
            wrist = point + weight * (destination - point)
            wrist[0] += (-1 if side == "r" else 1) * 5 * weight * (1 - weight)
            arm(p, side, wrist, pole, twist)
            if side == "l":
                # Recompute the cuff offset in the new forearm frame, keeping the wrist fixed.
                p.move("lower_l", 1.28 * p.frame("lower_l", "upper_l")[0][:, 1])
            p.orient(grip, Slerp([0, 1], Rotation.from_matrix([current, end]))(weight).as_matrix())
        if (side == "r" and seconds >= .44) or (side == "l" and seconds <= .56):
            p.place(item, target)
            p.orient(item, facing)


def stab(hero, rig, t):
    # Preserve the original 940 ms thrust between the two changes of grip.
    seconds = min(t, 1 - t) * 2.82
    t = min(1, max(0, (t * 2.82 - .94) / .94))
    p = Pose(rig)
    # Compress, push off the ball of the rear foot and brake on a flexed front knee.
    step = rise(t, .199, .415) - rise(t, .666, .945)
    lift = 1.31 * accent(t, .199, .316, .415) + 1.21 * accent(t, .666, .79, .945)
    # Keep the trailing heel up until the front knee starts the return.
    heel = accent(t, .243, .47, .789)
    pitch = 9 * accent(t, .236, .379, .447) - 13 * accent(t, .665, .758, .899)
    hips = track(t,
        (0, *REST.hips), (.11, -.94, -1.65, -.59, 2), (.217, -1.79, -2.13, -.81, 3),
        (.314, -.5, -1.44, 1.06, 16), (.414, 1.55, -1.28, 3.96, 26),
        (.485, 2.08, -2.27, 4.69, 28), (.57, 1.71, -2.45, 4.47, 26),
        (.706, -.27, -1.4, 1.89, 15), (.84, -.83, -1.3, .11, 6), (1, *REST.hips))
    chest = track(t, (0, *REST.chest), (.18, -14, -12, -6), (.257, -16, -11, -7),
                  (.356, 18, -13, -3), (.458, 52, -18, 5), (.526, 55, -19, 6),
                  (.62, 41, -15, 3), (.756, 14, -8, -2), (.88, 9, -8, -3), (1, *REST.chest))
    eyes = track(t, (0, *REST.eyes), (.187, -4, -2, -2), (.357, 1, 2, 0),
                 (.486, 1, 6, 4), (.654, -4, 5, 2), (.816, -4, -1, 1), (1, *REST.eyes))
    body(p, hips, plant(hero, "r", pitch=-21 * heel),
         plant(hero, "l", .47 * step, 6.75 * step, 7 * step, pitch, lift), chest, eyes)
    p.orient("belt", p.frame("root")[0])

    # The left shoulder passes the chin. Extend the point along the last part
    # of the path, hold it for a beat, then pull the wrist out before stepping back.
    reach = rise(t, .28, .455) - rise(t, .562, .732)
    chest_r = p.frame("torso")[0]
    p.move("upper_l", chest_r.T @ [.22 * reach, .36 * reach, -1.62 * reach])
    dagger(p, *track(t,
        (0, *KNIFE), (.107, 3.43, -5.37, -5.43, -9, 65, 62),
        (.23, 3.16, -4.36, -4.19, -6, 74, 74), (.301, 2.21, -3.42, -4.88, -3, 80, 78),
        (.393, -.13, -1.82, -8.6, 0, 86, 85), (.46, -3.14, -.45, -9.67, -2, 91, 96),
        (.52, -3.25, -.53, -9.19, -2, 91, 98), (.603, -1.11, -1.74, -7.46, 3, 84, 89),
        (.728, 2.81, -3.63, -5.36, -5, 68, 61), (.878, 3.83, -5.85, -6.19, -25, 61, 53),
        (1, *KNIFE)))
    bow(p, *track(t,
        (0, *BOW), (.165, -4.71, -4.11, -6.43, -62, 42, -4),
        (.259, -5.11, -4.36, -6.34, -58, 42, -6), (.361, -6.33, -5.3, -1.82, -43, 48, -12),
        (.467, -7.23, -4.79, 3.81, -18, 68, -9), (.548, -6.66, -4.05, 5.18, -12, 72, -11),
        (.694, -5.83, -5.79, 1.17, -42, 59, -11), (.858, -4.89, -5.58, -5.41, -58, 48, -2),
        (1, *BOW)))
    drag, wave = track(t, (0, 0, 0), (.19, 5, -1), (.335, 11, -.54), (.495, 24, 1.3),
                       (.609, 12, 1.53), (.79, -1, -1.6), (.93, 2, .28), (1, 0, 0))
    cloth(hero, p, drag, wave)
    exchange(p, seconds)
    return p
