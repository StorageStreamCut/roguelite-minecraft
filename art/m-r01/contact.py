"""Check animated box contacts (offline NumPy only). Run after motion.py --check."""
from itertools import combinations
from pathlib import Path
import json

import numpy as np

import motion


def boxes(mesh, clip, j):
    box = np.array(mesh['boxes'])
    frames = np.array(clip['frames'])[:, 6*j:6*j+6]
    axes = np.array([[motion.rotate(row[3:], axis) for axis in np.eye(3)] for row in frames])
    half = box[:, 3:6]/2
    centers = (box[:, :3]+half) @ axes + (frames[:, :3]+mesh['pivot'])[:, None, :]
    return centers, axes, half


def separation(first, second):
    # Signed SAT separation on both local bases plus all nine cross products.
    a, x, u = first
    b, y, v = second
    cross = np.cross(x[:, :, None, :], y[:, None, :, :]).reshape(-1, 9, 3)
    axes = np.concatenate((x, y, cross), axis=1)
    norm = np.linalg.norm(axes, axis=2)
    axes /= np.maximum(norm[:, :, None], 1e-10)
    def radius(basis, half):
        return np.einsum('fij,aj->fai', np.abs(axes @ basis.transpose(0,2,1)), half)
    delta = a[:, :, None, :] - b[:, None, :, :]
    gaps = np.abs(np.einsum('fabi,fki->fabk', delta, axes))
    gaps -= radius(x, u)[:, :, None, :] + radius(y, v)[:, None, :, :]
    return np.max(np.where(norm[:, None, None, :] < 1e-7, -np.inf, gaps), axis=-1)


def audit(folder=Path(__file__).resolve().parent):
    bb = json.loads((folder/'soldier.bbmodel').read_bytes())
    names = {c['uuid']: c['name'] for c in bb['elements']}
    parts = {g['name']: [names[k] for k in g['children']] for g in bb['outliner']}
    free = {'blade','belly','point','chipped_point','quillon','hook','pommel',
            'knuckles','glove','wrist','bracer'}
    mesh = json.loads((folder/'export/figures/soldier.json').read_bytes())
    data = json.loads(motion.OUTPUT.read_bytes())
    for name, clip in data['clips'].items():
        obs = {k: boxes(mesh[k], clip, j) for j, k in enumerate(data['joints'])}
        for a, b in combinations(obs, 2):
            gap = separation(obs[a], obs[b])
            # Plates, collar and mantle overlap intentionally at their sockets.
            nearest = gap.min(axis=(1, 2))
            if 'body' in (a, b):
                assert nearest.max() <= .001, (name, a, b, 'gap', nearest.argmax(), nearest.max())
            if a.startswith('step') and b == 'cloak':
                assert nearest.min() >= -.001, (name, a, b, nearest.argmin(), nearest.min())
            for k, distance in ((a, gap), (b, gap.transpose(0, 2, 1))):
                for i, part in enumerate(parts[k]):
                    if part in free:
                        d = distance[:, i, :].min(axis=1)
                        assert d.min() >= -.001, (name, a, b, part, d.argmin(), d.min())
        print(name, len(clip['frames']), 'OK')


if __name__ == '__main__':
    audit()
