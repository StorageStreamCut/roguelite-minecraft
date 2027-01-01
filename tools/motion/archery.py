"""Ranger • a short bow shot from both low ready and immediate loose."""
from math import atan2, cos, degrees, exp, pi, sin

import numpy as np
from scipy.optimize import brentq
from scipy.spatial.transform import Rotation

from contacts import align, arm, boot, stance, track
from locomotion import accent, cloth, rise
from rig import Pose, rotation

# Measured from the approved short bow in local model units. X points to the
# archer, the rest sits on the drawing side of the riser, above the bow hand.
BRACE, HALF, HINGE = 4.14, 13.07, 2.72
REST, NOCK, DROP = .95, 1.41, 1.05
PULL = 7.05
DRAW, LOOSE = 1.57, 1.11
STROKE = .035


def string(p, nock):
    """Solve each bent limb to its own length of string, including lateral travel."""
    for side, sign in (("top", 1), ("bottom", -1)):
        origin = np.array([0, sign * HINGE, 0])
        knot = [BRACE, sign * (HALF - HINGE), 0]
        length = HALF - sign * NOCK

        def segment(angle):
            return origin + rotation([0, 0, -angle * sign]) @ knot - nock

        flex = brentq(lambda a: np.linalg.norm(segment(a)) - length, -1, 24)
        p.set("limb_" + side, [0, 0, -flex * sign])
        name = "string_" + side
        p.move(name, nock - [BRACE, 0, 0])
        direction = align([0, sign, 0], segment(flex))
        p.set(name, Rotation.from_matrix(direction).as_euler("xyz", degrees=True))
        p.scale(name, [1, length / HALF, 1])


def line(t):
    # Nock coordinates, azimuth, elevation, cant, extra draw. The arrow rides
    # the rest as the sight line rises, with a much smaller drift at the cheek.
    x, y, z, yaw, pitch, cant, pull = track(t,
        (0, 1.52, 18.06, -5.72, 15, -18, 19, .45),
        (.107, 1.63, 17.45, -5.71, 16, -21, 21, .37),
        (.248, 1.83, 19.03, -5.92, 12, -14, 14, .93),
        (.421, 2.25, 21.82, -5.91, 6, -3, 7, 2.39),
        (.575, 2.6, 23.65, -5.02, 2, 1.5, 4, 4.55),
        (.737, 2.84, 24.22, -3.72, .29, .41, 1, 6.37),
        (.862, 2.93, 24.32, -3.39, -.13, -.15, -.4, 6.97),
        (1, 2.96, 24.27, -3.34, 0, 0, 0, PULL))
    aim = Rotation.from_euler("YXZ", [yaw, pitch, cant], degrees=True).as_matrix() @ rotation([0, -90, 0])
    bow = aim @ rotation([0, degrees(atan2(REST, BRACE + pull)), 0])
    clear = 1.45 * rise(t, .068, .345) + .43 * accent(t, .13, .36, .57)
    reach = .26 * rise(t, .5, .82) - .47 * accent(t, .12, .333, .52)
    nock = np.array([x + clear, y, z + reach])
    front = nock - bow @ [BRACE + pull, NOCK + DROP, 0]
    return aim, bow, nock, front


def posture(p, t, recoil):
    x, y, forward, pelvis, yaw, lean, bank, look = track(t,
        (0, .26, -1.08, .08, -22, -35, -4, 0, -6),
        (.125, .52, -1.65, -.26, -20, -32, -5, -1, -3),
        (.31, .06, -1.44, .41, -26, -42, -4, .72, -1),
        (.5, -.43, -1.14, .96, -32, -54, -3, 2, -2),
        (.72, -.45, -1.06, .83, -34, -67, -2, 2.64, -3),
        (.865, -.28, -1.13, .57, -34, -71, -2, 2, -4),
        (1, -.28, -1.14, .56, -34, -71, -2, 2, -4))
    stance(p, (x, y, -forward), pelvis, boot(-3.85, 2.54, -3.39, -11), boot(3.83, 2.54, 2.88, -48))
    chest = rotation([lean + .74 * recoil, 0, bank]) @ rotation([0, yaw - 3.4 * recoil, 0])
    p.orient("torso", chest)
    lean_in = rise(t, .025, .27)
    p.move("head", chest.T @ [-1.25 * lean_in, .28 * lean_in, .54 * lean_in])
    p.move("upper_l", chest.T @ [1.04 * lean_in, .68 * lean_in, 0])
    p.orient("head", rotation([-3 - .5 * t, look + 5 * lean_in, 2 + 3 * t]))
    p.orient("belt", rotation([0, pelvis, 0]))
    cloth("ranger", p, 2.5 * accent(t, .1, .52, .9) + 3.42 * recoil, .64 * t + .8 * recoil)


def released(seconds):
    # A finite power stroke, then constant speed in the original shooting frame.
    # No inherited motion from the bow once the shaft clears the string.
    aim, bow, nock, _ = line(1)
    stroke = PULL / (aim[:, 0] @ bow[:, 0])
    speed = .5 * pi * stroke / STROKE
    dt = seconds - STROKE
    distance = stroke * (1 - cos(.5 * pi * seconds / STROKE)) if dt < 0 else stroke + speed * dt
    return nock - distance * aim[:, 0], aim, speed


def archery(hero, rig, t, release):
    p = Pose(rig)
    s = t * LOOSE if release else 0
    phase = 1 - rise(t, .178, .947) if release else t
    recoil = accent(s, 0, .137, .493)
    posture(p, phase, recoil)
    aim, bow, nock, front = line(phase)
    kick = accent(s, STROKE, .087, .228) - .21 * accent(s, .174, .267, .39)
    front += [0, .13 * kick, -.29 * kick]
    bow = rotation([3.8 * kick, -.58 * kick, -.7 * kick]) @ bow
    arm(p, "r", front, [-1, -.72 + .6 * phase, .34], twist=62)
    p.move("bracer_r", [0, 1.17, 0])
    p.orient("grip_r", bow @ rotation([0, 90, 0]))
    p.set("short_bow", [0, -90, 0])
    p.move("short_bow", [0, DROP, 0])

    # The curled fingers touch the serving. They open before the left hand
    # slides back past the cheek. The support arm stays extended independently.
    hand = nock + aim @ [.37, -.22, -1.96]
    follow = track(t, (0, 0, 0, 0), (.049, .53, .24, 1.48),
                   (.124, 1.1, .34, 3.01), (.215, 1.58, -.1, 3.37),
                   (.357, 2.08, -1.07, 2.3), (.565, 1.6, -.73, .24),
                   (.79, .29, -.17, -.08), (1, 0, 0, 0)) if release else np.zeros(3)
    opened = rise(s, .003, .04) - rise(t, .68, .94) if release else 0
    hand += follow - .45 * opened * aim[:, 2]
    pole = [1.52, -.65 + 3.25 * phase, .58 + 1.32 * phase + recoil]
    arm(p, "l", hand, pole)
    p.orient("grip_l", aim @ rotation([0, 180 + 16 * recoil, -9 * recoil]))
    p.set("fingers_l", [0, -35 * opened, 0])
    p.move("fingers_l", [.23 * opened, 0, .11 * opened])
    p.set("thumb_l", [0, 31 * opened, 0])

    origin = p.frame("short_bow")[1]
    visible = s <= .345
    if release:
        arrow, axis, speed = released(s)
        # Re-park the hidden shaft for a new cycle, without a visible trip back.
        if not visible:
            arrow += (nock - arrow) * rise(s, .36, .51)
            axis = aim
    else:
        arrow, axis = nock, aim
    if s <= STROKE:
        serving = bow.T @ (arrow - origin)
    else:
        dt = s - STROKE
        wave = exp(-29 * dt)
        serving = np.array([BRACE - speed / 177 * wave * sin(177 * dt), NOCK,
                            -REST * PULL / (BRACE + PULL) * wave * cos(126 * dt)])
    string(p, serving)
    p.orient("arrow", axis)
    p.place("arrow", arrow)
    p.scale("arrow", [1 if visible else .001] * 3)

    # Bake the belt attachment only after both arms have reached their final frames.
    p.orient("dagger", rotation([4, 8, -137]), "root")
    p.place("dagger", [6.49, 12.55, -3.85], "root")
    return p
