"""Two short, non-runtime rig checks, in the same local axes as the neutral figure."""

import json
import sys
from math import acos, atan2, cos, degrees, pi, sin, sqrt
from pathlib import Path

FPS, IDLE, STEP, STEPS, STRIDE = 60, 144, 40, 5, 6.6


def ease(x):
    return x * x * (3 - 2 * x)


def sample(index):
    step = max(0, index - IDLE) / STEP
    i = min(STEPS - 1, int(step))
    t = step - i
    drive = ease(min(1, step, STEPS - step))
    breathe = 2 * pi * index / IDLE
    wave = pi * step
    sway = drive * cos(wave)
    # Half-stride out and in. Ease into constant travel, then settle onto both feet.
    progress = .5 * step ** 2 if i == 0 else step - .5
    if i == STEPS - 1:
        progress -= .5 * t ** 2
    advance = progress * STRIDE
    drop = .09 + .075 * (1 - cos(breathe)) + drive * (.39 + .17 * cos(2 * wave))
    pose = {}

    def rotate(key, x=0, y=0, z=0):
        pose[key] = [round(a, 6) for a in (x, y, z)]

    for side, sign in [('r', 1), ('l', -1)]:
        swing = (i % 2 == 0) == (side == 'r')
        start, end = max(0, i - 1), min(i + 1, STEPS - 1)
        foot = (start + (end - start) * ease(t)) if swing else i
        lift = sin(t * pi) ** 2 if swing else 0
        pitch = -13 * lift * sin(2 * pi * t)
        dz = foot * STRIDE - advance
        dy = 13.45 - drop - 1.66 * lift
        length = sqrt(dz * dz + dy * dy)
        assert abs(6.95 - 6.5) < length <= 13.45, (index, side, length)
        knee = -degrees(acos((length ** 2 - 6.95 ** 2 - 6.5 ** 2) / (2 * 6.95 * 6.5)))
        thigh = degrees(atan2(dz, dy) + acos((length ** 2 + 6.95 ** 2 - 6.5 ** 2) / (2 * length * 6.95)))
        rotate('thigh_' + side, thigh)
        rotate('shin_' + side, knee)
        rotate('shoe_' + side, pitch - thigh - knee)
        rotate('shaft_' + side)
        rotate('upper_' + side, sign * 9 * sway + .8 * sin(breathe - .3), 0, -sign * (.58 + .63 * drive))
        rotate('lower_' + side, .84 * sin(breathe - .79) + drive * (1.6 + sign * 1.6 * sin(wave)))
    rotate('torso', -.94 * sin(breathe) - drive, -2.4 * sway, .9 * drive * sin(wave))
    rotate('chest', -.76 * sin(breathe - .42), -1.8 * sway, -.52 * sin(breathe - .9))
    rotate('head', 1.28 * sin(breathe - .72) + drive * cos(2 * wave - .52), 2 * sin(breathe) + 3.4 * sway,
           -.74 * cos(breathe))
    rotate('back', .72 * sin(breathe - .4) - 1.74 * drive)
    rotate('tails', 1.2 * sin(breathe - 1) - 10 * drive, 2.2 * drive * sin(wave - .4))
    rotate('keyring', -7.3 * sway - 2.9 * drive * sin(wave) - 1.4 * sin(breathe - 1), 5 * sin(breathe),
           1.5 * sin(breathe - 1.1) + 2.9 * drive * sin(wave))
    for n, k in enumerate(('gaol', 'floodgate', 'crypt')):
        rotate(k, drive * 4 * sin(wave - .44 * n), sin(breathe + n) * 4, 1.4 * sin(breathe - .39 * n))
    for j in range(6):
        rotate('link_' + str(j), (6 * sway if j == 0 else 0) + drive * 1.21 * sin(wave - .29 * j),
               .73 * sin(breathe - .26 * j), (.74 if j == 0 else .26) * sin(breathe - .16 * j))
    return dict(move=[0, round(-drop, 6), round(-advance, 6)], pose=pose)


def clips():
    return {'01 idle | rig probe': [sample(i) for i in range(IDLE + 1)],
            '02 walk | rig probe': [sample(i) for i in range(IDLE, IDLE + STEPS * STEP + 1)]}


if __name__ == '__main__':
    frames = [sample(i) for i in range(IDLE + STEPS * STEP)]
    Path(sys.argv[1]).write_text(json.dumps(frames, separators=(',', ':')) + '\n')
    print(len(frames), 'frames at', FPS, 'Hz')
