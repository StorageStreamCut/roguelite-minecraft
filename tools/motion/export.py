"""Bake editable movement studies to NeoForge 21.1 entity animation resources."""
import json
from pathlib import Path
import sys
import numpy as np

from actions import ACTIONS, CARRY
from ranger import CHANGE, THRUST, carry_dagger
from locomotion import BREATH, HITS, JUMPS, WALK, RUN, hurt, idle, jump, stride
from rig import FIGURES, IDS, MOTIONS, ROOT, ZERO, make_rig

LOOP = {"idle", "walk", "run", "hover", "dagger_idle", "dagger_walk", "dagger_run"}
OVERLAY = {"hurt", "turn", "hover", "dagger_hurt"}
SAMPLES = 120
# Preserve the grip and string contacts through linear interpolation at 1/4 speed.
# In particular, the end of the power stroke (35 ms) must be an actual sample.
DETAIL = {("warrior", "sweep"): 200, ("ranger", "draw"): 200, ("ranger", "stab"): 500, ("ranger", "loose"): 400}


def takes(hero):
    carry = CARRY[hero]
    clips = {
        "idle": (BREATH[hero], idle, carry),
        "walk": (WALK[hero].seconds, stride, False, carry),
        "run": (RUN[hero].seconds, stride, True, carry),
        "jump": (JUMPS[hero], jump, carry),
        "hurt": (HITS[hero], hurt),
        **ACTIONS[hero],
    }
    if hero == "ranger":
        for name in ("idle", "walk", "run", "jump"):
            clips["dagger_" + name] = (*clips[name][:-1], carry_dagger)
        clips["dagger_hurt"] = (*clips["hurt"], True)
    return clips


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


def thin(points, tolerance, pins=()):
    # Drop only points reproducible by the linear interpolator within the tolerance.
    selected = {0, len(points) - 1, *pins}
    edges = sorted(selected)
    intervals = list(zip(edges, edges[1:]))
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
    if name.removeprefix("dagger_") in ("walk", "run"):
        count = (count + 3) // 4 * 4
    frames = [func(hero, rig, i / count, *params) for i in range(count + 1)]
    # These two samples must survive thinning on every channel, even
    # constant ones. They match dagger_idle(0) down to the exported keys.
    pins = (round(CHANGE * rate), round((CHANGE + THRUST) * rate)) if name == "stab" else ()
    channels, continuation = [], {}
    for bone, node in rig.items():
        bind = np.array(node["rotation"])
        rot = continuous([f.r[bone] for f in frames], (anchor or {}).get(bone, bind))
        # KeyframeAnimations mixes Euler components, not quaternions. Use
        # the very same winding and XYZ branch on either side of a blend.
        continuation[bone] = rot[pins[0] if pins else -1]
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
                for i in thin(values, tol / (5 if rate > SAMPLES else 3), pins)
            ]
            channels.append(dict(bone=bone, target="minecraft:" + kind, keyframes=keyframes))
            if kind == "rotation":
                step = np.max(np.abs(np.diff(values, axis=0)))
                drift = np.max(np.abs(rot[-1] - (anchor or {}).get(bone, bind)))
                if step > 58 or (drift > 170 and name not in ("draw", "loose")):
                    print(f"check {hero}/{name} {bone} step={step:.2f} last={rounded(values[-1])}")
    return dict(length=duration, loop=name in LOOP, animations=channels), continuation


def write_json(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
                    + "\n", encoding="utf-8", newline="\n")


def export(hero):
    model = make_rig(hero)
    rig = model["nodes"]
    write_json(FIGURES / f"{hero}.json", model)
    draw_end = dagger_ready = None
    catalog = {}
    for name, take in takes(hero).items():
        anchor = draw_end if name == "loose" else None
        if name.startswith("dagger_") and name not in OVERLAY:
            anchor = dagger_ready
        clip, continuation = bake(hero, rig, name, take, anchor)
        if name == "draw":
            draw_end = continuation
        if name == "stab":
            dagger_ready = continuation
        write_json(MOTIONS / hero / f"{name}.json", clip)
        info = dict(seconds=clip["length"], loop=clip["loop"], additive=name in OVERLAY)
        if name == "stab":
            info.update(readyMs=round(1000 * CHANGE), recoverMs=round(1000 * (CHANGE + THRUST)),
                        contactMs=round(1000 * (CHANGE + .46 * THRUST)))
        gait_name = name.removeprefix("dagger_")
        if gait_name in ("walk", "run"):
            gait = (WALK if gait_name == "walk" else RUN)[hero]
            info.update(strideBlocks=gait.stride / 16, stance=gait.stance)
        catalog[name] = info
    print(hero, len(rig), "bones,", len(catalog), "clips")
    return catalog


if __name__ == "__main__":
    ids = sys.argv[1:] or IDS
    if not set(ids).issubset(IDS):
        raise SystemExit("Pass one or more of " + ", ".join(IDS))
    results = {hero: export(hero) for hero in ids}
    index = ROOT / "art/motion/clips.json"
    catalog = {} if set(ids) == set(IDS) else json.loads(index.read_bytes())
    catalog.update(results)
    write_json(index, {key: catalog[key] for key in IDS})
