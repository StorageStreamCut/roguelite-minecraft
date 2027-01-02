"""Blender background, with drowned_jailer.blend already open. Verify resampled world geometry."""

import base64
import json
import sys
from pathlib import Path

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[1] / 'tools/npc'), str(HERE)]
import rig as base
import probe

key = 'drowned_jailer'
scene = bpy.context.scene
arm = bpy.data.objects[key]
meshes = {o.parent_bone: o for o in scene.objects if o.type == 'MESH'}
model = json.loads((HERE / 'export/figures' / (key + '.json')).read_text())
nodes = model['nodes']
bb = json.loads((HERE / (key + '.bbmodel')).read_text())
png = (HERE / 'export/textures/entity' / (key + '.png')).read_bytes()
assert bpy.data.images[key + '.png'].packed_file.data == png == base64.b64decode(bb['textures'][0]['source'].split(',')[1])
assert set(arm.pose.bones.keys()) == set(nodes)
assert arm.animation_data.action is None
assert set(bpy.data.actions.keys()) == set(probe.clips())
islands = set()
count = 0
for name, entry in nodes.items():
    if not entry['boxes']:
        continue
    mesh = meshes[name].data
    assert len(mesh.vertices) == 8 * len(entry['boxes']) and len(mesh.polygons) == 6 * len(entry['boxes'])
    for box in entry['boxes']:
        count += 1
        for face in base.FACES:
            a, b, c, d = box['uv'][face]
            assert 0 < a < c < model['atlas'][0] and 0 < b < d < model['atlas'][1]
            for y in range(b-1, d+1):
                for x in range(a-1, c+1):
                    assert (x, y) not in islands
                    islands.add((x, y))
assert count == len(bb['elements'])
print('D-M01 UV+gutter OK;', count, 'cuboids;', len(nodes), 'bones')

for action, frames in probe.clips().items():
    arm.animation_data.action = bpy.data.actions[action]
    last = {}
    drift = error = 0
    floor = 10
    clearance = 10
    for i, frame in enumerate(frames):
        scene.frame_set(i + 1)
        basis, pivots = {}, {}
        for name, node in nodes.items():
            parent = node['parent']
            rot = base.rotation(frame['pose'].get(name, [0, 0, 0]))
            if parent:
                pivots[name] = pivots[parent] + basis[parent] @ Vector(node['offset'])
                basis[name] = basis[parent] @ rot
            else:
                pivots[name], basis[name] = Vector(frame['move']), rot
            if name in meshes:
                expected = (base.C @ basis[name] @ base.C).to_4x4()
                expected.translation = base.C @ pivots[name] / 16
                delta = meshes[name].matrix_world - expected
                error = max(error, max(abs(x) for row in delta for x in row))
        for side in ('r', 'l'):
            o = meshes['shoe_' + side]
            pts = [o.matrix_world @ v.co for v in o.data.vertices]
            low = min(v.z for v in pts)
            floor = min(floor, low)
            planted = action.startswith('01') or i % probe.STEP == 0 or (i // probe.STEP % 2 == 0) != (side == 'r')
            if planted:
                assert abs(low) < 2e-6, (i, side, low)
                if side in last:
                    drift = max(drift, max((u-v).length for u, v in zip(pts, last[side])))
                last[side] = pts
            else:
                last.pop(side, None)
        for bone in ('broken_cuff', 'gaol', 'crypt', 'floodgate', 'tails'):
            obj = meshes[bone]
            clearance = min(clearance, min((obj.matrix_world @ v.co).z for v in obj.data.vertices))
    print('D-M01', action, 'samples', len(frames), 'matrix', error, 'foot drift', drift, 'floor', floor, 'props above', clearance)
    assert error < 2e-6 and drift < 2e-6 and floor > -2e-6 and clearance > 0
