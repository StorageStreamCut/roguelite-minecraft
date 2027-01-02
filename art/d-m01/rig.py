"""Open the static asset, or bake the two inspection actions. Blender --background --python ..."""

import json
import sys
from math import radians
from pathlib import Path

import bpy
from mathutils import Euler, Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'tools/npc'))
import rig as base

KEY = 'drowned_jailer'
data = json.loads((HERE / 'export/figures' / (KEY + '.json')).read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = 60
scene.view_settings.view_transform = 'Standard'
mat = bpy.data.materials.new('Brine | nearest')
mat.use_nodes = True
tex = mat.node_tree.nodes.new('ShaderNodeTexImage')
tex.image = bpy.data.images.load(str(HERE / 'export/textures/entity' / (KEY + '.png')))
tex.image.pack()
tex.image.filepath = '//export/textures/entity/' + KEY + '.png'
tex.interpolation = 'Closest'
tex.location = (-400, 290)
mat.node_tree.links.new(tex.outputs['Color'], mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
base.build(KEY, 0, mat, data)
arm = bpy.data.objects[KEY]
meshes = [o for o in scene.objects if o.type == 'MESH']
for area in bpy.context.screen.areas:
    if area.type == 'VIEW_3D':
        space = area.spaces.active
        space.shading.type = 'SOLID'
        space.shading.color_type = 'TEXTURE'
        space.shading.light = 'STUDIO'
        space.overlay.show_overlays = False
        view = space.region_3d
        view.view_perspective = 'ORTHO'
        view.view_location = (0, 0, 1.17)
        view.view_rotation = Euler((radians(86), 0, radians(-19))).to_quaternion()
        view.view_distance = 3.66


def bounds():
    points = [o.matrix_world @ v.co for o in meshes for v in o.data.vertices]
    lo, hi = [[round(fn(p[i] for p in points), 6) for i in range(3)] for fn in (min, max)]
    print('D-M01 X,Z,Y min/max', lo, hi, 'size', [round(b-a, 6) for a, b in zip(lo, hi)])
    assert abs(lo[2]) < 1e-6
    for o in meshes:
        if o.parent_bone.startswith('shoe_'):
            assert abs(min((o.matrix_world @ v.co).z for v in o.data.vertices)) < 1e-6
        assert not o.data.validate()


def bake(name, frames):
    track = arm.animation_data_create()
    action = bpy.data.actions.new(name)
    action.use_fake_user = True
    track.action = action
    for i, frame in enumerate(frames, 1):
        for key, angles in frame['pose'].items():
            bone = arm.pose.bones[key]
            basis = bone.bone.matrix_local.to_3x3()
            bone.rotation_euler = (basis.inverted() @ base.C @ base.rotation(angles) @ base.C @ basis).to_euler()
            bone.keyframe_insert(data_path='rotation_euler', frame=i, group=key)
        root = arm.pose.bones['root']
        root.location = root.bone.matrix_local.to_3x3().inverted() @ base.C @ Vector(frame['move']) / 16
        root.keyframe_insert(data_path='location', frame=i, group='root')
    track.action = None
    for bone in arm.pose.bones:
        bone.rotation_euler = (0, 0, 0)
        bone.location = (0, 0, 0)
    scene.frame_end = max(scene.frame_end, len(frames))
    print('D-M01', name, len(frames))


scene.frame_end = 1
if '--probe' in sys.argv:
    sys.path.insert(0, str(HERE))
    import probe
    for name, frames in probe.clips().items():
        bake(name, frames)
scene.frame_set(1)
bpy.context.view_layer.update()
bounds()
print('D-M01', len(arm.pose.bones), 'bones,', len(meshes), 'meshes,', sum(len(o.data.polygons) for o in meshes), 'quads')
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(HERE / (KEY + '.blend')), compress=True)
