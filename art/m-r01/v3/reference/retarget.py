"""CMU/Hahne ZYX BVH -> five dimensionless controls. Input stays outside Git."""
from pathlib import Path
import argparse
import hashlib
import json

import numpy as np


def read(path):
    header, data = Path(path).read_text('ascii').split('MOTION')
    n, time, samples = data.strip().split('\n', 2)
    fps = round(1/float(time.split(':')[1]))
    nodes, parents = [], []
    for line in header.splitlines():
        tokens = line.split()
        if not tokens:
            continue
        if tokens[0] in ('ROOT', 'JOINT', 'End'):
            joint = tokens[1] if tokens[0] != 'End' else None
        elif tokens[0] == '{':
            parents.append(joint)
        elif tokens[0] == '}':
            parents.pop()
        elif tokens[0] == 'OFFSET':
            offset = np.array(tokens[1:], dtype=float)
        elif tokens[0] == 'CHANNELS':
            assert tokens[-3:] == ['Zrotation','Yrotation','Xrotation']
            assert int(tokens[1]) == (3 if nodes else 6)
            nodes.append((joint, parents[-2] if nodes else None, offset))
    # This specific BVH conversion prepends a synthetic T pose to every take.
    keys = np.fromstring(samples, sep=' ').reshape(int(n.split(':')[1]), 3+3*len(nodes))[1:]
    positions, axes = {}, {}
    for i,(name,parent,offset) in enumerate(nodes):
        z, y, x = np.deg2rad(keys[:,3+i*3:6+i*3]).T
        sz, sy, sx = np.sin((z,y,x))
        cz, cy, cx = np.cos((z,y,x))
        basis = np.stack([cz*cy, cz*sy*sx-sz*cx, cz*sy*cx+sz*sx,
                          sz*cy, sz*sy*sx+cz*cx, sz*sy*cx-cz*sx,
                          -sy, cy*sx, cy*cx], axis=1).reshape(-1,3,3)
        if parent:
            positions[name] = positions[parent] + axes[parent] @ offset
            axes[name] = axes[parent] @ basis
        else:
            positions[name], axes[name] = keys[:,:3]+offset, basis
    return fps, positions


def flex(points, a, b, c):
    u, v = points[b]-points[a], points[c]-points[b]
    return np.arctan2(np.linalg.norm(np.cross(u,v),axis=1), (u*v).sum(axis=1))


def guide(p, first, last):
    section = slice(first, last+1)
    hip = p['Hips'][section]
    direction = hip[-1]-hip[0]
    direction[1] = 0
    direction /= np.linalg.norm(direction)
    left = np.cross([0,1,0], direction)
    shoulders = (p['LeftArm']-p['RightArm'])[section]
    assert np.mean(shoulders @ left) > 0
    def cycle(values):
        # Remove locomotion and endpoint drift before a low-pass periodic fit.
        residual = values-np.linspace(values[0],values[-1],len(values))
        coeff = np.fft.rfft(residual[:-1])[:5]
        coeff[0] = 0
        curve = np.fft.irfft(coeff, n=48)
        curve = np.round(curve/np.abs(curve).max(), 5).tolist()
        return curve + curve[:1]
    return dict(hipSide=cycle(hip@left), hipRise=cycle(hip[:,1]),
                chestYaw=cycle(np.arctan2(shoulders@direction,shoulders@left)),
                elbow=cycle(flex(p,'RightArm','RightForeArm','RightHand')[section]),
                knee=cycle(flex(p,'RightUpLeg','RightLeg','RightFoot')[section]))


if __name__ == '__main__':
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument('bvh', type=Path, help='local 17_08.bvh from the Hahne 2010 conversion')
    arg.add_argument('--check', action='store_true')
    args = arg.parse_args()
    assert hashlib.sha256(args.bvh.read_bytes()).hexdigest() == \
        '43c45159ee9b0812748ff6c00d37b3f6555d7794d6c4be8f28d689fdcee95005'
    hz, points = read(args.bvh)
    assert hz == 120 and len(points['Hips']) == 6179
    controls = guide(points, 165, 380)  # right, left at ~273, right; zero after calibration
    assert controls['hipSide'][12] < 0 < controls['hipSide'][36]
    assert np.argmax(controls['knee']) in range(34,45)
    for k, values in controls.items():
        assert len(values)==49 and values[0]==values[-1] and np.isfinite(values).all()
        print(k, values[::6])
    path = Path(__file__).with_name('gait.json')
    if args.check:
        assert json.loads(path.read_bytes()) == controls
    else:
        path.write_bytes((json.dumps(controls, separators=(',',':'))+'\n').encode())
