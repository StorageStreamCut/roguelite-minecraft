"""Bake M-R01 to seven sibling ModelParts. Python 3.10+, no DCC dependencies.

Run motion.py to regenerate, motion.py --check to audit a checkout without writing.
XYZ are offsets from B pivots, angles are radians: p' = pivot + d + Rz Ry Rx p.
Sample frames incl. both ends; a loop has N-1 intervals. Apply travel -Z externally
by phase * strideBlocks. For turns premultiply by Ry(sign*pi/2*smooth(phase)),
sign=-1 for turn_l (towards +X), +1 for turn_r. No external tilt on death.
"""
import argparse
import json
from itertools import product
from math import acos, asin, atan2, cos, dist, hypot, isfinite, pi, sin, tau
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUTPUT = HERE / 'export/motion/soldier.json'
MODEL = HERE / 'export/figures/soldier.json'
B = HERE.parents[1] / '.m-local/stand/src/main/resources/assets/lastcitadel/figures/soldier.json'
PIVOT = dict(body=(0, 0, 0), head=(0, 0, 0), right=(-6, 2, 0), left=(6, 2, 0),
             step_r=(-2, 12, 0), step_l=(2, 12, 0), cloak=(0, 1, 2.4))
FPS, HIT = 60, 39
GROUND = 24
SIDES = (-1, 1)
STANCE = 2.38
TIP = (0, 8, -16)
REST = (.105, .105, -.038)
GUARD = (-.259, .10, .157)
FIST = (-.335, -.09, -.155)
GAZE = (.071, -.035, -.025)
DRAPE = (.273, .09, -.027)
# Intervals, length of a double step, share of cycle bearing weight per boot.
GAIT = {'walk': (48, 1.375, 27/48), 'run': (30, 2.125, 12/30)}


def check(condition, reason):
    if not condition:
        raise ValueError(reason)


def smooth(t):
    t = max(0., min(1., t))
    return t*t*(3-2*t)


def ease(t, a, b):
    return smooth((t-a)/(b-a))


def beat(t, a, b, c, d):
    return ease(t, a, b) - ease(t, c, d)


def curve(t, *keys):
    """Monotone cubic; no artificial stops on a through-key such as HIT."""
    if t <= keys[0][0]:
        return keys[0][1]
    if t >= keys[-1][0]:
        return keys[-1][1]
    slopes = [(v-u)/(b-a) for (a, u), (b, v) in zip(keys, keys[1:])]
    tangents = [0.] + [2*a*b/(a+b) if a*b > 0 else 0.
                       for a, b in zip(slopes, slopes[1:])] + [0.]
    for i, ((a, u), (b, v)) in enumerate(zip(keys, keys[1:])):
        if a <= t <= b:
            s = (t-a)/(b-a)
            return (u+(v-u)*smooth(s) + (b-a)*s*(1-s) *
                    ((1-s)*tangents[i]-s*tangents[i+1]))


def add(a, b):
    return tuple(x+y for x, y in zip(a, b))


def sub(a, b):
    return tuple(x-y for x, y in zip(a, b))


def rotate(r, p):
    a, b, c = r
    x, y, z = p
    y, z = y*cos(a)-z*sin(a), y*sin(a)+z*cos(a)
    x, z = x*cos(b)+z*sin(b), -x*sin(b)+z*cos(b)
    return x*cos(c)-y*sin(c), x*sin(c)+y*cos(c), z


def world(joint, point):
    origin, r = joint
    return add(origin, rotate(r, point))


def assemble(hip, torso, gaze, weapon, fist, legs, cape):
    # The animator works around the belt; the runtime has no pelvis or parenting.
    body = sub(hip, rotate(torso, (0, 12, 0))), torso
    return dict(body=body, head=(body[0], gaze), right=(world(body, PIVOT['right']), weapon),
                left=(world(body, PIVOT['left']), fist), step_r=legs[0], step_l=legs[1],
                cloak=(world(body, PIVOT['cloak']), cape))


def boot(side, travel=0., hip_z=0., lift=0., yaw=0., width=STANCE):
    """Closed-form rolling contact. Plant rear edge, roll flat, pivot on toe.

    travel = desired flat sole Z in the foot's heading, relative to the hip.
    Solve 12 sin(pitch) + edge cos(pitch) = travel + edge; each edge stays
    fixed for its entire bearing interval, including the change of fulcrum.
    """
    edge = 2 if travel < 0 else -3
    pitch = asin((travel+edge)/hypot(12, edge))-atan2(edge, 12)
    y = GROUND - (12*cos(pitch)-edge*sin(pitch)) - lift
    return (side*width, y, hip_z), (pitch, yaw, 0.)


def idle(u):
    # Two uneven breaths. Glance at the gate, hesitate, refocus before repeating.
    a = tau*u
    breath = (.5-.5*cos(2*a))*(.87+.13*sin(a))
    look = .237*beat(u, .14, .23, .34, .49)-.12*beat(u, .61, .71, .755, .918)
    listen = .059*beat(u, .19, .34, .42, .58)
    return assemble((.18*sin(a), 12-.135*breath, 0),
                    add(REST, (-.027*breath, listen, .014*sin(a))),
                    add(GAZE, (-.038*breath+.018*sin(a), look, .55*listen)),
                    add(GUARD, (.034*sin(2*a), .023*sin(a), .019*breath)),
                    add(FIST, (-.05*breath, .02*sin(a), -.009*sin(2*a))),
                    [boot(s) for s in SIDES],
                    add(DRAPE, (.027*sin(2*a)-.014*breath, .5*listen, .035*sin(a))))


def step_phase(u, side):
    # Put the loop splice away from footfalls / changes of fulcrum.
    return (u+.125+(.5 if side == 1 else 0)) % 1


def gait(name, u):
    _, stride, support = GAIT[name]
    run = name == 'run'
    legs = []
    for s in SIDES:
        p = step_phase(u, s)
        swing = max(0., (p-support)/(1-support))
        # Preserve relative ground speed on both ends of the arc.
        travel = 16*stride*(p-support/2-smooth(swing))
        lift = (2.07 if run else 1.24)*sin(pi*swing)**2*(1+.23*sin(tau*swing))
        legs.append(boot(s, travel, lift=lift))
    a = tau*(step_phase(u, -1)-support/2)
    weight = sin(a)
    swing = -sin(a-.20)
    spring = .5-.5*cos(2*a-.31)
    # In a run the rigid shins pass through a short aerial phase. Carry the
    # belt with the lower leg and gather both heels up in the flight window.
    y = max(p[1] for p, r in legs) + (.48 if run else .26)*cos(2*a-.36)
    hip = (-(.35 if run else .43)*cos(a), y, 0.)
    lean = .245 if run else .129
    twist = -(.248 if run else .155)*sin(a+.13)
    roll = -(.072 if run else .055)*cos(a-.14)
    torso = (lean+.039*spring, twist+.053, roll-.036)
    head = (.073+.026*cos(2*a-.65), .21*twist-.018, .34*roll-.022)
    right = ((-.39 if run else -.245)+(.546 if run else .302)*swing,
             .119+.087*weight, .216+.044*cos(a-.35))
    left = ((-.319 if run else -.215)-(.737 if run else .477)*swing,
            -.089+.105*twist, -.321+.057*cos(a+.2))
    cape = ((.866 if run else .485)+(.118 if run else .074)*sin(2*a-1.1),
            .05-(.141 if run else .108)*sin(a-.49), -.031-.102*cos(a-.66))
    return assemble(hip, torso, head, right, left, legs, cape)


def turn_beats(sign, s):
    return ((0., .22), (.5, .78)) if s == -sign else ((.22, .5), (.78, 1.))


def turn(sign, u):
    yaw = sign*pi/2*smooth(u)
    legs = []
    for s in SIDES:
        # Open, follow, close. A single 90-degree scissor would cross the heels.
        first, second = (ease(u, a, b) for a, b in turn_beats(sign, s))
        mid = 1/3 if s == -sign else 2/3
        rel = sign*pi/2*(mid*first+(1-mid)*second)-yaw
        up = sin(pi*(first+second))
        width = STANCE+.83*(first-second)+.3*abs(up)
        origin = rotate((0, rel, 0), (s*width, 12-1.02*abs(up), 0))
        legs.append((origin, (0, rel, 0)))
    shift = sign*sin(2*tau*u)*sin(pi*u)
    lead = sign*beat(u, 0, .315, .53, 1)
    eye = sign*beat(u, 0, .20, .34, .845)
    dip = sin(2*tau*u)**2
    return assemble((.37*shift, 12+.183*dip, .34*sin(pi*u)**2),
                    add(REST, (.047*dip, .192*lead, .084*shift)),
                    add(GAZE, (.034*dip, .464*eye, .042*shift)),
                    add(GUARD, (.105*shift, .135*lead, .075*dip+.037*abs(lead))),
                    add(FIST, (-.159*shift, .185*lead, -.068*dip-.164*beat(u,.08,.3,.74,.94))), legs,
                    add(DRAPE, (.176*dip, -.116*lead, -.204*lead+.067*shift)))


def hurt(f):
    recoil = beat(f, 0, 5, 5, 17)
    snap = beat(f, 0, 3, 3, 13)
    brace = beat(f, 5, 13, 13, 30)
    drag = beat(f, 3, 10, 11, 26)
    z = .86*recoil-.31*brace
    return assemble((.53*recoil, 12+.6*brace, z),
                    add(REST, (-.346*recoil+.154*brace, -.259*recoil, .104*recoil)),
                    add(GAZE, (-.39*snap+.213*brace, -.307*snap, .087*recoil)),
                    add(GUARD, (-.47*drag+.179*brace, .16*drag, .24*drag)),
                    add(FIST, (-.694*recoil, .145*recoil, -.138*drag-.205*recoil)),
                    [boot(s, -z, z) for s in SIDES],
                    add(DRAPE, (.319*drag, -.23*drag, .09*brace)))


def attack(f):
    # Draw the right shoulder back; lead the cut with the step and the belt.
    # The sword is rigid: aim the very end (0,8,-16) through X=0 on frame 39.
    load = beat(f, 0, 22, 27, 40)
    drive = beat(f, 27, 41, 47, 95)
    settle = beat(f, 50, 68, 71, 105)
    lunge = beat(f, 20, 37, 75, 106)
    z = 1.13*load-2.17*drive-.56*settle
    hip = (.537*load-.709*drive-.15*settle, 12+.488*load+.749*drive, z)
    legs = [boot(-1, -4.65*lunge-z, z, 1.66*sin(pi*lunge)**2, width=STANCE+.48*lunge),
            boot(1, -z, z)]
    torso = add(REST, (-.168*load+.244*drive+.044*settle,
                       .404*load-.624*drive-.21*settle, .103*load-.129*drive))
    gaze = add(GAZE, (-.079*load+.097*drive, .09*load-.089*drive, -.058*drive))
    # Open the off-hand away from the flaring hem as the torso turns through.
    fist = add(FIST, (-.721*load+.804*drive, .144*load+.093*drive, -.435*drive))
    pitch = curve(f, (0, GUARD[0]), (6, -.168), (21, -1.625), (29, -1.854),
                  (33, -1.769), (38, -.663), (39, -.331), (46, .294), (55, .217),
                  (72, .265), (98, -.411), (113, -.304), (129, GUARD[0]))
    roll = curve(f, (0, GUARD[2]), (13, .312), (23, .097), (29, .115), (39, .084),
                 (47, .215), (80, .283), (107, .125), (129, GUARD[2]))
    yaw = curve(f, (0, GUARD[1]), (15, .47), (30, .592), (34, .418),
                (39, -.35413291), (46, -.799), (62, -.608), (90, .225), (129, GUARD[1]))
    cape = add(DRAPE, (.169*load+.521*beat(f, 32, 48, 48, 77)+.091*settle,
                       .28*beat(f, 7, 29, 31, 46)-.41*beat(f, 38, 53, 54, 94),
                       .158*load-.274*beat(f, 35, 47, 49, 83)))
    return assemble(hip, torso, gaze, (pitch, yaw, roll), fist, legs, cape)


def death(f, corners):
    # Stagger, fold, lose the heels. A delayed head and the cloth slap after
    # the shoulders. Rock onto the real rear silhouette, never a vanilla tilt.
    shock = beat(f, 0, 6, 6, 19)
    fold = beat(f, 5, 16, 16, 29)
    fall = curve(f, (0, 0), (13, .043), (24, .272), (35, .719), (41, 1),
                 (46, .942), (53, 1), (60, 1))
    sprawl = ease(f, 12, 42)
    leg = -1.423*fall-.12*shock
    z = 2-12*sin(leg)-2*cos(leg)
    legs = [boot(s, -z, z, width=STANCE+.365*sprawl) for s in SIDES]
    hip = (.29*fold, legs[0][0][1]+.54*fold, z)
    torso = (REST[0]*(1-fall)-.253*shock+.275*fold-1.539*fall,
             REST[1]*(1-fall)+.152*fold, REST[2]*(1-fall)-.125*fold)
    head = (GAZE[0]*(1-fall)-.437*shock+.341*fold-1.39*fall+.142*beat(f, 29, 40, 40, 44),
            -.035-.118*fall, -.025-.115*sprawl)
    right = add(GUARD, (-.493*shock+.155*fold-.081*sprawl, .177*fold+.068*sprawl,
                        .271*shock+1.314*sprawl))
    left = add(FIST, (-.727*shock+.298*fold-.662*sprawl, -.48*sprawl, -1.093*sprawl-.065*fold))
    # Sweep the long fly clear of the rear boot before it hits the cobbles.
    cape = (DRAPE[0]*(1-fall)+.39*fold-1.53*fall, .09*(1-fall)-.35*fall, -.027*(1-fall))
    pose = assemble(hip, torso, head, right, left, legs, cape)
    # Stop the shoulders at the actual floor. Solve the leg angle back from
    # the reduced hip height, keeping both heels braced as the helmet settles.
    lift = max(0., lowest(pose, corners)-GROUND)
    if not lift:
        return pose
    h = GROUND-legs[0][0][1]+lift
    leg = -atan2(2, 12)-acos(h/hypot(12, 2))
    z = 2-12*sin(leg)-2*cos(leg)
    legs = [boot(s, -z, z, width=STANCE+.365*sprawl) for s in SIDES]
    return assemble((hip[0], hip[1]-lift, z), torso, head, right, left, legs, cape)


def geometry(figure):
    # Evaluate all extremal corners, not just the bottoms in the rest pose.
    mesh = json.loads(figure.read_bytes())
    check(set(mesh) == set(PIVOT), f'{figure}: unexpected joints')
    points = {}
    for name, pivot in PIVOT.items():
        check(tuple(mesh[name]['pivot']) == pivot, f'{figure}: changed pivot {name}')
        pts = set()
        for b in mesh[name]['boxes']:
            pts.update(product(*[(b[i], b[i]+b[i+3]) for i in range(3)]))
        if name.startswith('step_'):
            pts.update(product((-2, 2), (12,), (-3, 2)))
        points[name] = pts
    return points


def lowest(pose, corners):
    return max(world(pose[k], p)[1] for k, pts in corners.items() for p in pts)


def pack(pose):
    return [round(float(v), 7) or 0. for k, pivot in PIVOT.items()
            for v in sub(pose[k][0], pivot)+pose[k][1]]


def unpack(frame):
    return {k: (add(p, frame[i:i+3]), frame[i+3:i+6])
            for i, (k, p) in zip(range(0, 42, 6), PIVOT.items())}


def bake(corners):
    clips = {}

    def sample(name, n, fn, loop=False, stride=0):
        frames = [pack(fn(i)) for i in range(n+1)]
        clips[name] = dict(loop=loop, strideBlocks=stride, frames=frames)

    sample('idle', 240, lambda i: idle(i/240), True)
    for name, (n, stride, _) in GAIT.items():
        sample(name, n, lambda i: gait(name, i/n), True, stride)
    sample('turn_l', 48, lambda i: turn(-1, i/48))
    sample('turn_r', 48, lambda i: turn(1, i/48))
    sample('hurt', 30, hurt)
    sample('attack', 129, attack)
    sample('death', 60, lambda i: death(i, corners))
    return dict(fps=FPS, joints=list(PIVOT), clips=clips)


def check_seam(name, frames):
    check(frames[0] == frames[-1], f'{name}: open loop')
    for j, col in enumerate(zip(*frames)):
        # Adjacent finite differences straddle the splice. Their difference
        # must fit the channel's interior acceleration envelope, plus rounding.
        accel = [abs(a-2*b+c) for a, b, c in zip(col, col[1:], col[2:])]
        seam = abs(col[-2]-2*col[0]+col[1])
        check(seam < 1.16*max(accel)+1e-6, f'{name}: velocity jump on {j}: {seam}')


def check_support(name, clip):
    # Measure total slide, not per-frame velocity. Use both corners of each
    # bearing edge after root travel; a stationary centre alone can hide spin.
    frames = clip['frames']
    n = len(frames)-1
    planted = {}
    drift = 0.
    for i, row in enumerate(frames):
        pose = unpack(row)
        u = i/n
        yaw = 0.
        for s, k in zip(SIDES, ('step_r', 'step_l')):
            if name in GAIT:
                p = step_phase(u, s)
                support = GAIT[name][2]
                if p > support+1e-8:
                    continue
                edges = [2] if p < support/2 else [-3]
                cycle = round(u-p, 4)
            elif name.startswith('turn'):
                sign = 1 if name == 'turn_r' else -1
                yaw = sign*pi/2*smooth(u)
                beats = turn_beats(sign, s)
                if any(a < u < b for a, b in beats):
                    continue
                cycle, edges = sum(u >= b for a, b in beats), [-3, 2]
            elif name == 'attack' and s < 0 and (20 < i < 37 or 75 < i < 106):
                continue
            else:
                cycle = int(name == 'attack' and s < 0 and 37 <= i <= 75)
                pitch = pose[k][1][0]
                edges = [2] if pitch < 0 else [-3] if pitch > 0 else [-3, 2]
            for x, edge in product((-2, 2), edges):
                p = rotate((0, yaw, 0), world(pose[k], (x, 12, edge)))
                p = sub(p, (0, 0, 16*clip['strideBlocks']*u))
                key = (s, cycle, x, edge)
                drift = max(drift, dist(p, planted.setdefault(key, p)), abs(p[1]-GROUND))
    check(drift < .00001, f'{name}: planted foot drift {drift}')
    return drift


def check_blade(pose):
    # Signed distance to conservative armour and helmet boxes, in joint space.
    out = 100.
    for k, center, size in (('body', (0, 6, 0), (4.5, 6, 3)),
                            ('head', (0, -4.5, 0), (4, 4.5, 4))):
        origin, r = pose[k]
        axes = [rotate(r, e) for e in ((1, 0, 0), (0, 1, 0), (0, 0, 1))]
        for z in range(-4, -17, -1):
            v = sub(world(pose['right'], (0, 8, z)), origin)
            local = [sum(a*b for a, b in zip(v, ax)) for ax in axes]
            out = min(out, max(abs(x-c)-h for x, c, h in zip(local, center, size)))
    return out


def audit(data, corners):
    clips = data['clips']
    basic = clips['idle']['frames'][0]
    for name, clip in clips.items():
        frames = clip['frames']
        if clip['loop']:
            check_seam(name, frames)
        else:
            check(frames[0] == basic, f'{name}: guard entry')
            if name != 'death':
                check(frames[-1] == basic, f'{name}: guard exit')
        drift = f'{check_support(name, clip):.7f}' if name != 'death' else 'sprawl'
        gap, clear, penetration, air = 0., 100., 0., 0
        for i, row in enumerate(frames):
            check(len(row) == 42 and all(map(isfinite, row)), f'{name}/{i}: channels')
            pose = unpack(row)
            for k in ('head', 'right', 'left', 'cloak'):
                check(dist(world(pose['body'], PIVOT[k]), pose[k][0]) < 2e-6,
                      f'{name}/{i}: detached {k}')
            for k in ('step_r', 'step_l'):
                gap = max(gap, dist(world(pose['body'], PIVOT[k]), pose[k][0]))
                if name == 'death':
                    # Heels spread laterally as balance is lost, but stay on the floor.
                    heel = world(pose[k], (0, 12, 2))
                    check(dist(heel[1:], (24, 2)) < .00001, f'death/{i}: heel')
            inside_l = min(world(pose['step_l'], p)[0] for p in corners['step_l'])
            inside_r = max(world(pose['step_r'], p)[0] for p in corners['step_r'])
            check(inside_l > inside_r, f'{name}/{i}: crossed boots')
            clear = min(clear, check_blade(pose))
            ground = lowest(pose, corners)
            penetration = max(penetration, ground-GROUND)
            air += ground < GROUND-.00001
        print(f'{name:7} {len(frames)-1:3} intervals  slide={drift}  '
              f'hip={gap:.3f}  blade={clear:.3f}  floor={penetration:.6f}  air={air}')
        check(gap < 2.8, f'{name}: hip socket separation')
        check(clear > 1., f'{name}: blade centre too close to armour')
        check(penetration < .00001, f'{name}: floor penetration')
        check(0 < air < 10 if name == 'run' else air == 0, f'{name}: airborne frames')
    check(len(clips['death']['frames']) == 61, 'death length')
    frames = clips['attack']['frames']
    check(len(frames) == 130 and HIT == 13*3, 'attack timing')
    tips = [world(unpack(row)['right'], TIP) for row in frames]
    x, y, z = tips[HIT]
    check(min(range(len(tips)), key=lambda i: tips[i][2]) == HIT, 'wrong peak reach')
    check(abs(x) < .001 and 3 < y < 11 and z < -23, 'missed strike')
    check(tips[38][0] < -1 and tips[40][0] > 1 and tips[30][1] < -12, 'cut arc')
    print(f'contact 39/129: tip=({x:.5f}, {y:.3f}, {z:.3f})')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='verify existing export')
    parser.add_argument('--figure', type=Path, help='override auto-detected M or stand B')
    args = parser.parse_args()
    figure = args.figure or (MODEL if MODEL.exists() else B)
    print('Figure:', figure)
    corners = geometry(figure)
    encoded = (json.dumps(bake(corners), allow_nan=False, separators=(',', ':'))+'\n').encode()
    audit(json.loads(encoded), corners)
    if args.check:
        check(OUTPUT.read_bytes().replace(b'\r\n', b'\n') == encoded, f'stale bake: {OUTPUT}')
    else:
        OUTPUT.parent.mkdir(parents=True, exist_ok=True)
        OUTPUT.write_bytes(encoded)
    print('OK:', OUTPUT)


if __name__ == '__main__':
    main()
