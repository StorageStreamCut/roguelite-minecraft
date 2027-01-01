"""Existing ranger harness, in model units. All constraints are baked offline."""
import numpy as np
from locomotion import rise
from rig import SCABBARD_MOUTH, rotation


def strap(p, name, start, end):
    """Keep both ends of a band seated as the hip and scabbard pivot."""
    length = np.linalg.norm(end - start)
    across = (end - start) / length
    depth = np.cross(across, [0, 1, 0])
    depth /= np.linalg.norm(depth)
    p.place(name, (start + end) / 2, "belt")
    p.orient(name, np.column_stack((across, np.cross(depth, across), depth)), "belt")
    size = p.rig[name]["boxes"][0]["size"]
    p.scale(name, np.array([length + .08, .51, .34]) / size)


def harness(p, stride=0, flex=0, lunge=0):
    # The riser slides under the folded end of the binding from below.
    # Its outside lip yields a little as the thicker limb passes through.
    p.set("loop_top", [-90, 0, 0])
    p.scale("loop_top", [1.73, 2.13 + .47 * flex, .97])
    p.set("loop_end", [90, 0, 0])
    p.scale("loop_end", [1, 2.46, .71])

    # Blade +Y runs down and back, with its flat against the hip.
    # As the leading knee bends it carries the empty sleeve up and back.
    shift = np.array([.31, .06, .48]) * stride + np.array([.14, .82, .15]) * lunge
    hanger = rotation([0, 0, 8 + 5.2 * stride]) @ rotation([-16 - 21 * stride - 5 * lunge, 0, 0])
    p.move("scabbard", shift)
    p.orient("scabbard", hanger @ rotation([0, 90, 180]), "belt")
    # Route the leather over the thigh before dropping to the rim. The
    # raised knee lifts the belt pouch slightly on the running stride.
    belt, origin = p.frame("belt")
    knee = belt.T @ (p.frame("shin_l")[1] - origin)
    lift = rise(knee[1], -3.55, -2.46)
    pouch = np.array([.04, .69, -.13]) * lift
    p.move("pouch", pouch)
    start = np.array([3.54, 1.26, -4.04]) + pouch
    corner = np.array([7.51, -.71 + 1.45 * lift, -5.55]) + shift * [1, 0, .71]
    corner[1] += .65 * stride + .31 * lunge
    end = SCABBARD_MOUTH + shift + hanger @ [-1.1, -.41, -.1]
    strap(p, "sheath_strap", start, corner)
    strap(p, "sheath_link", corner, end)
