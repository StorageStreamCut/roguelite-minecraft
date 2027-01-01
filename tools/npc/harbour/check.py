"""Reconstruct grips and boot contacts from the actual JSON, including between keys."""
from collections import defaultdict
from math import ceil
import numpy as np
from rigging import HZ, PREFIX, Pose, bindings, catalog, ease, house, mix, models, norm, read, sample, yaw
from load import line_length
from patrol import STEPS, plants
from trade import STALL, TEA

data = read('motion/harbour')
clips = {k.removeprefix(PREFIX):v for k,v in data['clips'].items()}
maxima = defaultdict(float)


def check(name, delta, limit):
    error = float(norm(delta))
    assert error <= limit, (name, error, limit)
    maxima[name] = max(maxima[name], error)


def decode(name, t):
    clip = clips[name]
    role = clip['role'].split('/')[-1]
    p = Pose(role, t, 0)
    x = max(0, min(t, clip['duration'])) * HZ
    for k, values in clip['tracks'].items():
        i = min(int(x), len(values)-1)
        v = mix(values[i], values[min(i+1, len(values)-1)], x-i if i+1<len(values) else 0)
        if k.startswith('@'):
            p.props[k] = v
        else:
            p.c[k] = v*p.h if k == 'move' or k.startswith('shift_') else v
    return p


def samples(name):
    duration = clips[name]['duration']
    return np.linspace(0, duration, ceil(duration*96)+1)


def paired(p, location, layout):
    x, angle = layout[p.role]
    return np.array([x,0,0])+p.scale*yaw(angle)@location


def check_exchange(giver, receiver, prop, layout, frames, lead, lag):
    """Check the staggered takes in HarbourShift, including the first frame after release."""
    contact = clips[giver]['contacts']
    on, off = [event['time'] for event in contact[-2:]]
    assert [event['time'] for event in clips[receiver]['contacts']
            if on <= event['time'] <= off] == [on, off]
    previous = None
    for frame in range(frames):
        t = frame / 96
        u = t + lead * (1 - ease(t, 0, on)) - lag * ease(t, off, off + .82)
        a, b = decode(giver, t), decode(receiver, u)
        anchor = a.props[prop] if t <= off else decode(giver, u).props[prop]
        if prop == '@cup':
            rotation = yaw(a.props['@cup_yaw'][1])
            if t <= off:
                check('host in take', a.joint('grip_l')[0] - anchor + rotation @ [.29, 0, 0], .02)
            center = paired(a, anchor + rotation @ [3.89, 0, -.45], layout)
            if u >= on:
                palm = paired(b, b.joint('grip_r')[0], layout)
                check('guest in take', palm - center - [.58, -4.27, 1.90], .02)
        else:
            center = paired(a, anchor, layout)
            if t <= off:
                check('buyer in take', paired(a, a.joint('grip_r')[0], layout) - center - [2.15, -1.11, 2.05], .015)
            if u >= on:
                check('seller in take', paired(b, b.joint('grip_l')[0], layout) - center - [-2.15, -1.11, 2.05], .015)
        if previous is not None:
            check(prop + ' per frame', center - previous, .2)
        previous = center


def validate():
    assert data['schema']==1 and data['rate']==HZ and data['unitsPerBlock']==16
    assert data['rig']==catalog['rig']==house['rig'] and data['sockets']==catalog['sockets']
    assert data['referenceHip']==house['referenceHip']
    assert len(clips)==9 and len(house['clips'])==13
    assert sum(len(f['variants']) if 'variants' in f else 1 for f in catalog['figures'])==28
    assert {c['figureId'] for c in clips.values()}==set(bindings.values())
    for name,c in clips.items():
        role = c['role'].split('/')[-1]
        assert c['figureId']==bindings[role]
        assert all(models[role][0][k]['parent'].startswith('grip_') for k in c['show'])
        times = [point['time'] for point in c['contacts']]
        assert 0<=min(times)<=max(times)<=c['duration'] and times==sorted(times)
        for k,v in c['tracks'].items():
            assert np.shape(v) in ((1,3),(round(HZ*c['duration'])+1,3)) and np.isfinite(v).all(), (name,k)
            if c['loop']:
                assert v[0]==v[-1], (name,k)

    # Clip boundaries in local space. The caller integrates travel exactly once.
    for a,b in [('cargo_lift','cargo_carry'),('cargo_carry','cargo_lower')]:
        for k,v in clips[a]['tracks'].items():
            if k!='travel':
                check('cargo seam',np.subtract(v[-1],clips[b]['tracks'][k][0]),1e-5)
    for name,start,end in [('cargo_lift',.93,2.2),('cargo_carry',0,2.8),('cargo_lower',0,1.4)]:
        for t in samples(name):
            p = decode(name,t)
            c = p.props['@cask']
            assert c[1] >= 7.65-1e-5
            if (name=='cargo_lift' and t<1.15) or (name=='cargo_lower' and t>1.25):
                check('deck',c-[0,7.65,-13],1e-5)
            if start<=t<=end:
                for s,sign in [('r',-1),('l',1)]:
                    check('handle',p.joint('grip_'+s)[0]-c-[sign*7.66,1.42,2.18],.05)

    for t in samples('moor_tend'):
        p = decode('moor_tend',t)
        d = p.props
        slack = 1-d['@tension'][0]
        r,l = d['@line_r'], d['@line_l']
        for s in 'rl':
            check('line',p.joint('grip_'+s)[0]-d['@line_'+s],.01)
        length = (line_length(r,d['@post'],.26+1.6*slack) + line_length(r,l,.58+1.25*slack)
                  + line_length(l,d['@deck'],1.2) + norm(d['@tail']-d['@deck']))
        check('line length',length-58.5,.01)

    # Include the actual camera instants in addition to the uniform test grid.
    turn_frames = (i / 96 - .9 for i in range(360) if .9 <= i / 96 < 2.7)
    for t in [*samples('patrol_about'), *turn_frames]:
        p = decode('patrol_about', t)
        turn = yaw(p.c['heading'][1])
        for side, (pos, angle) in plants(p, t).items():
            if any(s == side and start < t < end for s, start, end, *_ in STEPS):
                continue
            ankle, r = p.joint('shoe_' + side)
            sole = p.nodes['shoe_' + side]['boxes'][0]
            for x in (-.5, .5):
                for z in (-.5, .5):
                    corner = sole['center'] + np.array(sole['size']) * [x, -.5, z]
                    delta = p.c['travel'] + turn @ (ankle + r @ corner) - pos - yaw(angle) @ corner
                    check('planted boot (blocks)', delta / 16, .001)
    for t in (0,1.8):
        p = decode('patrol_about',t)
        assert p.c['heading'][1]==100*t
        for k,v in sample('walk',0).items():
            if k not in ('move','travel') and not k.startswith('shift_'):
                check('walk seam (degrees)',p.c[k]-v,.1)

    for t in samples('tender_coin'):
        buyer = decode('tender_coin',t)
        coin = paired(buyer,buyer.props['@copper'],STALL)
        if t<=3.36:
            hand = paired(buyer,buyer.joint('grip_r')[0],STALL)
            check('buyer pinch',hand-coin-[2.15,-1.11,2.05],.015)
        if t>=2.92:
            seller = decode('weigh_salt',t)
            hand = paired(seller,seller.joint('grip_l')[0],STALL)
            check('seller pinch',hand-coin-[-2.15,-1.11,2.05],.015)

    last_fill = 0.
    for t in samples('pour_tea'):
        host = decode('pour_tea',t)
        d = host.props
        handle,r = host.joint('grip_r')
        check('spout during flow' if d['@flow'][0]>d['@flow'][1] else 'spout dry',
              handle+r@[-5.65,-2.99,0]-d['@spout'],.005 if d['@flow'][0]>d['@flow'][1] else .04)
        turn = yaw(d['@cup_yaw'][1])
        center = d['@cup']+turn@[3.89,0,-.45]
        fill = d['@flow'][2]
        assert last_fill <= fill <= 1
        if t < 1.45 or t >= 2.775:
            assert fill == (1 if t >= 2.775 else 0)
        last_fill = fill
        check('tea surface', center + [0, 2.624 + .18*fill, 0] - d['@tea'], .01)
        if d['@flow'][0]>d['@flow'][1]:
            assert d['@spout'][1]>d['@tea'][1]
        if t<=4.51:
            check('cup handle',host.joint('grip_l')[0]-d['@cup']+turn@[.29,0,0],.02)
        if t>=4.17:
            guest = decode('take_tea',t)
            hand = paired(guest,guest.joint('grip_r')[0],TEA)
            check('cup support',hand-paired(host,center,TEA)-[.58,-4.27,1.90],.02)
    check_exchange('tender_coin', 'weigh_salt', '@copper', STALL, 504, .19, .13)
    check_exchange('pour_tea', 'take_tea', '@cup', TEA, 552, .12, .10)
    print('D-R04: max deviations in local units unless stated')
    for k,v in maxima.items():
        print(f'{k:24} {v:.7f}')


if __name__=='__main__':
    validate()
