"""Bake editable movement studies to NeoForge 21.1 entity animation resources."""
import json
from pathlib import Path
import sys
import numpy as np

from actions import ACTIONS, CARRY
from locomotion import BREATH, HITS, JUMPS, WALK, RUN, hurt, idle, jump, stride
from rig import FIGURES, IDS, MOTIONS, ROOT, ZERO, make_rig

LOOP = {"idle", "walk", "run", "hover"}
OVERLAY = {"hurt", "turn", "hover"}
SAMPLES = 120
# Preserve the grip and string contacts through linear interpolation at 1/4 speed.
# In particular, the end of the power stroke (35 ms) must be an actual sample.
DETAIL = {("warrior", "sweep"): 200, ("ranger", "draw"): 200, ("ranger", "loose"): 400}


def takes(hero):
    carry = CARRY[hero]
    return {
        "idle": (BREATH[hero], idle, carry),
        "walk": (WALK[hero].seconds, stride, False, carry),
        "run": (RUN[hero].seconds, stride, True, carry),
        "jump": (JUMPS[hero], jump, carry),
        "hurt": (HITS[hero], hurt),
        **ACTIONS[hero],
    }


def continuous(angles, reference):
    """Choose the equivalent XYZ branch closest to the preceding authoring sample."""
    out = []
    prev = np.array(reference, float)
    for x, y, z in angles:
        choices = np.array([[x, y, z], [x + 180, 180 - y, z + 180]])
        candidates = prev + (choices - prev + 180) % 360 - 180
        prev = candidates[np.argmin(np.sum((candidates - prev)**2, axis=1))]
        out.append(prev)
    return np.array(out)


def thin(points, tolerance):
    # Drop only points reproducible by the linear interpolator within the tolerance.
    selected = {0, len(points) - 1}
    intervals = [(0, len(points) - 1)]
    while intervals:
        lo, hi = intervals.pop()
        if hi <= lo + 1:
            continue
        approx = np.linspace(points[lo], points[hi], hi - lo + 1)
        error = np.max(np.abs(points[lo:hi + 1] - approx), axis=1)
        peak = int(error.argmax())
        if error[peak] > tolerance:
            mid = lo + peak
            selected.add(mid)
            intervals.extend(((lo, mid), (mid, hi)))
    return sorted(selected)


def rounded(x):
    return [round(float(c), 5) or 0 for c in x]


def bake(hero, rig, name, take, anchor=None):
    duration, func, *params = take
    rate = DETAIL.get((hero, name), SAMPLES)
    count = round(duration * rate)
    if name in ("walk", "run"):
        count = (count + 3) // 4 * 4
    frames = [func(hero, rig, i / count, *params) for i in range(count + 1)]
    channels, last = [], {}
    for bone, node in rig.items():
        bind = np.array(node["rotation"])
        rot = continuous([f.r[bone] for f in frames], (anchor or {}).get(bone, bind))
        last[bone] = rot[-1]
        pos = np.array([f.p.get(bone, ZERO) for f in frames]) * [1, -1, 1]
        default = [.001] * 3 if bone == "arrow" and name not in OVERLAY else [1] * 3
        scale = np.array([f.s.get(bone, default) for f in frames])
        for kind, values, tol in [("rotation", rot - bind, .082), ("position", pos, .009),
                                  ("scale", scale, .0015)]:
            if np.allclose(values, 1 if kind == "scale" else 0, atol=.00005):
                continue
            if name in LOOP and not np.allclose(values[0], values[-1], atol=.0001):
                raise ValueError(f"{hero}/{name}: loop mismatch {bone}.{kind} {values[[0,-1]]}")
            keyframes = [
                dict(timestamp=round(i * duration / count, 6), target=rounded(values[i]),
                     interpolation="minecraft:linear")
                for i in thin(values, tol / (5 if rate > SAMPLES else 3))
            ]
            channels.append(dict(bone=bone, target="minecraft:" + kind, keyframes=keyframes))
            if kind == "rotation":
                step = np.max(np.abs(np.diff(values, axis=0)))
                drift = np.max(np.abs(values[-1]))
                if step > 58 or (drift > 170 and name != "draw"):
                    print(f"check {hero}/{name} {bone} step={step:.2f} last={rounded(values[-1])}")
    return dict(length=duration, loop=name in LOOP, animations=channels), last


def write_json(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
                    + "\n", encoding="utf-8", newline="\n")


def export(hero):
    model = make_rig(hero)
    rig = model["nodes"]
    write_json(FIGURES / f"{hero}.json", model)
    last = None
    catalog = {}
    for name, take in takes(hero).items():
        clip, last = bake(hero, rig, name, take, last if name == "loose" else None)
        write_json(MOTIONS / hero / f"{name}.json", clip)
        info = dict(seconds=clip["length"], loop=clip["loop"], additive=name in OVERLAY)
        if name in ("walk", "run"):
            gait = (WALK if name == "walk" else RUN)[hero]
            info.update(strideBlocks=gait.stride / 16, stance=gait.stance)
        catalog[name] = info
    print(hero, len(rig), "bones,", len(catalog), "clips")
    return catalog


if __name__ == "__main__":
    ids = sys.argv[1:] or IDS
    if not set(ids).issubset(IDS):
        raise SystemExit("Pass one or more of " + ", ".join(IDS))
    results = {hero: export(hero) for hero in ids}
    if set(ids) == set(IDS):
        write_json(ROOT / "art/motion/clips.json", results)
