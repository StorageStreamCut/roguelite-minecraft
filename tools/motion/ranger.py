"""Ranger • seat the bow on the harness, draw from the belt, thrust and recover."""
import numpy as np
from scipy.spatial.transform import Rotation, Slerp

from contacts import arm, track, unit
from harness import harness
from locomotion import HOME, accent, body, cloth, plant, rise
from rig import BLADE_SEAT, Pose, rotation

REST = HOME["ranger"]
# Both exchange boundaries are true rest poses. B can stop, repeat just
# the thrust or return the blade without ever forcing an attack on equip.
CHANGE = 1.18
THRUST = .94
DURATION = round(CHANGE * 2 + THRUST, 2)
REST_FRAME = rotation([REST.chest[1], 0, REST.chest[2]]) @ rotation([0, REST.chest[0], 0])
BOW = -4.64, -5.68, -5.75, -61, 43, 3
KNIFE = 2.96, -5.62, -6.57, -22, 56, 54
HAND = np.array([.04, .5, -1.71])
GRIP = .28
OFF_HAND = np.array([4.21, 8.77, -7.94])
ELBOW = np.array([1.38, .82, .81])
OPEN = rotation([0, -39, -31])


def blend(a, b, weight):
    if weight <= 0:
        return a
    if weight >= 1:
        return b
    return Slerp([0, 1], Rotation.from_matrix([a, b]))(weight).as_matrix()


def glove(p, side, opened):
    """Uncurl the fingers around the handle before withdrawing the palm."""
    right = side == "r"
    sign = 1 if right else -1
    finger = "inner_r" if right else "outer_l"
    thumb = "outer_r" if right else "inner_l"
    swing = sign * (23 if right else 18) * opened
    pivot = np.array(p.rig[finger]["offset"])
    if right:
        # The wrapped riser has a square section. Close the knuckles to
        # its projected width as it rolls in the palm.
        handle = p.frame("short_bow", "grip_r")[0]
        gap = .015 + .65 * (abs(handle[0, 0]) + abs(handle[0, 2]))
        gap = gap + (.94 - gap) * opened
        width = 1 - gap / 1.52
        p.scale(finger, [width, 1, .83])
        p.scale(thumb, [width, 1, .86])
        tip_z = -gap - .03
    else:
        p.scale(finger, [.62, 1, 1.99])
        p.scale(thumb, [.55, 1, .21])
        tip_z = -2.31
    p.set(finger, [0, swing, 0])
    p.set(thumb, [0, -swing * .56, 0])
    tip = np.array([-sign * 1.24, 0, tip_z])
    for row in ("fingers_", "studs_"):
        bone = row + side
        p.move(bone, pivot + rotation([0, swing, 0]) @ (tip - pivot) - p.rig[bone]["offset"])
        p.set(bone, [0, sign * (102 if right else 62) * opened, 0])
    p.move("thumb_" + side, [sign * .37 * opened, 0 if right else -.86, .13 if right else .045])
    p.set("thumb_" + side, [0, -sign * 31 * opened, 0])


def hold(p, side, wrist, facing, pole, twist, free=0):
    arm(p, side, wrist, pole, twist)
    if side == "r":
        # Roll on the riser during the reach. Once the hand lets go,
        # align the palm with the forearm and let the thumb lead.
        shaft = unit((1 - free) * facing[:, 1] + free * p.frame("torso")[0][:, 1])
        previous = p.frame("lower_r")[0][:, 1]
        shaft = unit(shaft - free * (shaft @ previous) * previous)
        across = unit(np.cross(shaft, previous))
        facing = np.column_stack((across, shaft, np.cross(across, shaft)))
    p.orient("grip_" + side, facing)
    p.scale("wrist_" + side, [.47, 1.59 if side == "r" else 2.22, .43])
    if side == "r":
        p.move("bracer_r", [0, 1.37, 0])
    else:
        sleeve = p.frame("lower_l", "upper_l")[0]
        p.move("lower_l", 1.49 * sleeve[:, 1])
        p.move("grip_l", [0, -1.49, 0])


def bow(p, x, y, z, yaw, pitch, cant):
    wrist = p.frame("upper_r")[1] + [x, y, z]
    facing = Rotation.from_euler("YXZ", [yaw, pitch, cant], degrees=True).as_matrix()
    hold(p, "r", wrist, facing, [-.42, -.89, 1.69], 41)
    p.orient("short_bow", facing @ rotation([0, -90, 0]))
    p.move("short_bow", [0, GRIP, 0])


def blade(heading, tilt, roll):
    return Rotation.from_euler("YXY", [heading, -tilt, roll], degrees=True).as_matrix()


def in_hand(p, wrist, facing):
    p.place("dagger", wrist + facing @ HAND)
    p.orient("dagger", facing @ rotation([0, 180, 0]))


def thrust(p, x, y, z, heading, tilt, roll):
    return blade(heading, tilt, roll), p.frame("upper_l")[1] + [x, y, z]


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
    frame, origin = p.frame("torso")
    ready = OFF_HAND + [-.26 * swing - 1.51 * pace,
                        .37 * breath + .84 * pace + .47 * lift + 1.1 * air,
                        -.43 * swing + .72 * air - .38 * pace]
    hold(p, "l", origin + frame @ ready, frame @ OPEN, frame @ ELBOW, -22)
    glove(p, "r", 0)
    glove(p, "l", .37)
    gear(p, m)


def gear(p, m):
    dip = m.load + m.land
    p.orient("belt", p.frame("root")[0])
    harness(p, min(1.38, .57 * m.pace + .86 * m.flight + dip * 1.42))
    cloth("ranger", p, 2 * m.breath + 8.2 * m.pace + 6 * m.bounce + 12 * m.flight + 8 * dip + 6 * m.settle,
          m.drift + .81 * m.follow - .48 * m.bounce + 1.5 * m.flight)


def carry_dagger(p, m):
    """Same foot plants as the bow set, blade clear of the leading knee."""
    # The free hand balances the leading leg. The empty scabbard travels
    # with the belt, the bow with the quiver, the knife with the left palm.
    gear(p, m)
    dip = m.load + m.land
    # Carry the elbow poles in chest space. This keeps the wrist on one
    # Euler branch when the walk and run tracks are cross-faded.
    chest = p.frame("torso")[0]
    basis = chest @ REST_FRAME.T
    free = np.add(BOW[:3], [-.21 * m.pace - .52 * m.flight,
                  .41 * m.breath + .92 * m.pace - .46 * m.swing + 1.47 * dip + 1.12 * m.flight,
                  .41 * m.pace + .88 * m.swing + 1.57 * m.flight])
    hand = p.frame("upper_r")[1] + basis @ free
    hold(p, "r", hand, chest, basis @ [-.42, -.89, 1.69], 41, free=1)
    mount, hook = p.frame("bow_hook")
    p.place("short_bow", hook)
    p.orient("short_bow", mount)
    glove(p, "r", .32)

    wrist_delta = [.18 * m.pace + .82 * m.flight + .17 * m.follow,
                   .3 * m.breath + 1.21 * m.pace + .29 * m.swing + 1.9 * dip + 2.26 * m.flight,
                   -.14 * m.glance + .19 * m.pace - .31 * m.swing + .39 * m.flight]
    wrist = p.frame("upper_l")[1] + basis @ np.add(KNIFE[:3], wrist_delta)
    facing = basis @ blade(KNIFE[3] - 2 * m.glance + 1.1 * m.follow - 6 * m.flight,
                          KNIFE[4] + 1.56 * m.breath + 4 * m.pace + 1.5 * m.follow - 5 * dip + 8 * m.flight,
                          KNIFE[5] - 1.7 * m.glance + 1.3 * m.swing + 2 * m.flight)
    hold(p, "l", wrist, facing, basis @ [2.45, -.88, .54], -22)
    glove(p, "l", 0)
    in_hand(p, wrist, facing)


def stow(p, sec):
    """Sweep outside the right elbow, slide up under the loop, then let go."""
    basis, origin = p.frame("torso")
    ready = p.frame("short_bow", "torso")[0] @ rotation([0, 90, 0])
    start = p.frame("grip_r", "torso")[1]
    mount, hook = p.frame("bow_hook", "torso")
    end = mount @ rotation([0, 90, 0])
    seat = hook - GRIP * mount[:, 1]
    dock = .445
    release = .50
    opening = rise(sec, .442, .532) - .68 * rise(sec, .616, .81)
    if sec <= dock:
        phase = sec / dock
        point = track(phase, (0, *start), (.23, -12.02, 5.37, -5.91),
                      (.46, -14.8, 6.26, .53), (.68, -12.38, 6.89, 7.32),
                      (.855, -8.57, 6.91, 9.63), (1, *seat))
        middle = rotation([0, 180, 8]) @ rotation([0, 90, 0])
        facing = blend(blend(ready, end, rise(phase, 0, 1)), middle, accent(phase, .04, .46, .92))
    else:
        phase = min(1, max(0, (sec - release) / (.94 - release)))
        point = track(phase, (0, *seat), (.25, -8.78, 4.16, 4.73),
                      (.52, -13.1, 5.66, 1.72), (.795, -11.08, 4.54, -3.64), (1, *start))
        facing = blend(end, ready, phase)
    reach = rise(sec, .125, .396) - rise(sec, .561, .854)
    p.move("upper_r", [-1.17 * reach, .02 * reach, 1.37 * reach])
    p.add("mantle", [0, -11 * reach, 5 * reach])
    p.move("mantle", [.87 * (rise(sec, .17, .389) - rise(sec, .85, .95)), 0, 0])
    bend = rise(sec, 0, .38) - rise(sec, .62, .94)
    pole = (1 - bend) * np.array([-.42, -.89, 1.69]) + bend * (basis @ [-1.57, -.94, -.43])
    pole[1] -= 1.24 * accent(sec, .515, .65, .924) + 1.42 * accent(sec, 0, .198, .36)
    pole -= basis[:, 2] * (.47 * accent(sec, .53, .673, .78))
    hold(p, "r", origin + basis @ point, basis @ facing, pole, 41 - 26 * bend,
         rise(sec, .591, .729))
    if sec <= dock:
        p.orient("short_bow", basis @ facing @ rotation([0, -90, 0]))
        p.move("short_bow", [0, GRIP, 0])
    else:
        # Relax the empty hand on return. Do not turn the bow with the wrist.
        relax = rise(sec, .604, .719) - rise(sec, .815, .94)
        p.orient("grip_r", p.frame("grip_r")[0] @ rotation([9 * relax, 0, 0]))
        p.place("short_bow", origin + basis @ hook)
        p.orient("short_bow", basis @ mount)
    glove(p, "r", opening)


def unsheathe(p, sec, attack):
    """Keep the blade coaxial with the sleeve until its point clears the rim."""
    facing, wrist = attack
    if sec < .56:
        frame, origin = p.frame("torso")
        wrist, facing = origin + frame @ OFF_HAND, frame @ OPEN
    scabbard, mouth = p.frame("scabbard")
    scabbard = scabbard @ rotation([0, 180, 0])
    seated = mouth - scabbard @ (HAND + [0, BLADE_SEAT, 0])
    draw = rise(sec, .56, .808)
    follow = rise(sec, .808, 1.158)
    if sec < .56:
        close = min(1, max(0, (sec - .115) / .385))
        wrist = track(close, (0, *wrist), (.38, 6.59, 20.16, -11.12),
                      (.73, 11.88, 16.46, -8.66), (1, *seated))
        facing = blend(facing, scabbard, rise(sec, .115, .50))
    else:
        wrist = (1 - follow) * (seated - draw * 8.56 * scabbard[:, 1]) + follow * wrist
        wrist += p.frame("root")[0] @ [3.31 * accent(sec, .808, .961, 1.158), 0, 0]
        facing = blend(scabbard, facing, follow)
    # Lead with the knuckles until the point clears the sheath, then
    # roll the pommel under the forearm rather than through the cuff.
    facing = facing @ rotation([34 * accent(sec, .845, 1.01, 1.154),
                                50 * accent(sec, .81, .942, 1.087), 0])
    opened = .37 + .63 * rise(sec, .265, .453) - rise(sec, .49, .56)
    weight = rise(sec, .44, .7) - rise(sec, .89, 1.13)
    pole = [2.45 - .64 * weight, -.88 - .42 * weight, .54 + 3.2 * (rise(sec, .591, .77) - rise(sec, .89, 1.13))]
    shift = rise(sec, .17, .495)
    pole = (1 - shift) * (p.frame("torso")[0] @ ELBOW) + shift * np.array(pole)
    roll = -22 + 23 * accent(sec, .93, 1.054, 1.17)
    hold(p, "l", wrist, facing, pole, roll)
    glove(p, "l", opened)
    if sec > .56:
        in_hand(p, wrist, facing)


def stab(hero, rig, t):
    # Preserve the original 940 ms thrust between the two changes of grip.
    returning = t > .5
    seconds = min(t, 1 - t) * DURATION
    if returning:
        # Ease the point into the mouth, then bring the bow round in one pull.
        seconds += .026 * accent(seconds, .01, .329, .57) - .015 * accent(seconds, .59, .73, .94)
    t = min(1, max(0, (t * DURATION - CHANGE) / THRUST))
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
    # Shift onto the rear foot as the right shoulder opens. The gaze
    # returns to the target before the first thrust key.
    rack = accent(seconds, 0, .375, .726)
    hips += np.array([-.57, -.31, .12, 4.5]) * rack
    chest += np.array([5.4, 1.34, -1.56]) * rack
    eyes += np.array([-6.5, -7, 1.2]) * accent(seconds, .16, .511, .89)
    if returning:
        eyes += np.array([3, -6.5, 1]) * accent(seconds, .505, .824, 1.14)
    wind = rise(seconds, .47, .78) - rise(seconds, .861, 1.122)
    chest[0] -= 10.0 * wind
    body(p, hips, plant(hero, "r", pitch=-21 * heel),
         plant(hero, "l", .47 * step, 6.75 * step, 7 * step, pitch, lift), chest, eyes)
    p.orient("belt", p.frame("root")[0])

    # The left shoulder passes the chin. Extend the point along the last part
    # of the path, hold it for a beat, then pull the wrist out before stepping back.
    reach = rise(t, .28, .455) - rise(t, .562, .732)
    chest_r = p.frame("torso")[0]
    advance = reach + .36 * accent(t, .21, .316, .408)
    p.move("upper_l", chest_r.T @ [.22 * reach, .36 * reach, -1.62 * advance])
    attack = thrust(p, *track(t,
        (0, *KNIFE), (.107, 3.43, -5.37, -5.43, -9, 65, 62),
        (.23, 3.16, -4.36, -4.19, -6, 74, 74), (.301, 2.42, -3.42, -5.67, -3, 80, 78),
        (.393, -.13, -1.82, -8.6, 0, 86, 85), (.46, -3.14, -.45, -9.67, -2, 91, 96),
        (.52, -3.25, -.53, -9.19, -2, 91, 98), (.603, -1.11, -1.74, -7.46, 3, 84, 89),
        (.728, 2.81, -3.36, -6.21, -5, 68, 61), (.878, 3.83, -5.37, -6.42, -25, 61, 53),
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
    press = min(t, 1 - t) * THRUST
    harness(p, rise(press, 0, .27) * .68, accent(seconds, .296, .385, .45),
            rise(press, .075, .387))
    stow(p, seconds)
    unsheathe(p, seconds, attack)
    return p
