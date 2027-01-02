"""Blender 5.2 -b --factory-startup --python-exit-code 1 -P studio.py [-- verify]."""
import json
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector, Euler
from bpy_extras import anim_utils

base = Path(__file__).resolve().parent
args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
here = base / 'v2' if 'v2' in args else base
model = json.loads((here / 'export/figures/soldier.json').read_bytes())
motion = json.loads((base / 'export/motion/soldier.json').read_bytes())
png = here / 'export/textures/entity/soldier.png'
output = here / 'soldier.blend'
axes = Matrix(((1, 0, 0), (0, 0, 1), (0, -1, 0)))


def point(v):
    return axes @ (Vector(v) - Vector((0, 24, 0))) / 16


def pose(row):
    loc = axes @ Vector(row[:3]) / 16
    rot = axes @ Euler(row[3:6], 'XYZ').to_matrix() @ axes.transposed()
    return loc, rot


def mesh_for(name, material, rig):
    # The six ModelPart.Cube quads in 1.21.1 order, including the flipped bottom UV.
    verts, faces, uv = [], [], []
    joint = model[name]
    for x, y, z, w, h, d, u, v in joint['boxes']:
        n = len(verts)
        for dx, dy, dz in [(0,0,0),(w,0,0),(w,h,0),(0,h,0),(0,0,d),(w,0,d),(w,h,d),(0,h,d)]:
            verts.append(point(Vector(joint['pivot']) + Vector((x+dx, y+dy, z+dz))))
        for corners, a, b, c, e in [
            ((5,4,0,1), d,0,d+w,d), ((2,3,7,6), d+w,d,d+2*w,0),
            ((0,4,7,3), 0,d,d,d+h), ((1,0,3,2), d,d,d+w,d+h),
            ((5,1,2,6), d+w,d,2*d+w,d+h), ((4,5,6,7), 2*d+w,d,2*(d+w),d+h),
        ]:
            faces.append([n+i for i in corners])
            uv.extend([((u+i)/128, 1-(v+j)/128) for i, j in [(c,b),(a,b),(a,e),(c,e)]])
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    layer = mesh.uv_layers.new(name='ModelPart')
    for elem, coords in zip(layer.data, uv, strict=True):
        elem.uv = coords
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    mesh.materials.append(material)
    obj.parent = rig
    obj.vertex_groups.new(name=name).add(list(range(len(verts))), 1, 'REPLACE')
    obj.modifiers.new('Rigid · '+name, 'ARMATURE').object = rig


def animate(rig, name, clip):
    action = bpy.data.actions.new(name)
    action.use_fake_user = True
    action['loop'] = clip['loop']
    action['strideBlocks'] = clip['strideBlocks']
    slot = action.slots.new(id_type='OBJECT', name=rig.name)
    bag = anim_utils.action_ensure_channelbag_for_slot(action, slot)
    for j, key in enumerate(motion['joints']):
        bone = rig.pose.bones[key]
        bone.rotation_mode = 'QUATERNION'
        values, prev = [], None
        for row in clip['frames']:
            loc, rot = pose(row[6*j:6*j+6])
            q = rot.to_quaternion()
            if prev is not None and prev.dot(q) < 0:
                q.negate()
            values.append((*loc, *q))
            prev = q
        for i, channel in enumerate(zip(*values)):
            path = bone.path_from_id('location' if i < 3 else 'rotation_quaternion')
            curve = bag.fcurves.new(path, index=i if i < 3 else i-3, group_name=key)
            points = curve.keyframe_points
            points.add(len(channel))
            points.foreach_set('co', [a for pair in enumerate(channel, 1) for a in pair])
            for p in points:
                p.interpolation = 'LINEAR'
            curve.update()
    if name == 'attack':
        action.pose_markers.new('CONTACT · 13t').frame = 40


def select(rig, name):
    ad = rig.animation_data_create()
    ad.action = bpy.data.actions[name]
    ad.action_slot = ad.action.slots[0]
    bpy.context.scene.frame_end = len(motion['clips'][name]['frames'])
    bpy.context.scene.frame_set(1)


def verify():
    bpy.ops.wm.open_mainfile(filepath=str(output))
    rig = bpy.data.objects['Soldier']
    assert set(rig.pose.bones.keys()) == set(model) == set(motion['joints'])
    assert bytes(bpy.data.images['soldier.png'].packed_file.data) == png.read_bytes()
    assert bpy.context.scene.render.fps == motion['fps']
    largest = 0
    count = 0
    for key in model:
        obj = bpy.data.objects[key]
        assert len(obj.data.vertices) == 8 * len(model[key]['boxes'])
        assert all(len(v.groups) == 1 and v.groups[0].weight == 1 for v in obj.data.vertices)
        assert obj.modifiers[0].object == rig and obj.vertex_groups[0].name == key
    for name, clip in motion['clips'].items():
        select(rig, name)
        for frame, row in enumerate(clip['frames'], 1):
            bpy.context.scene.frame_set(frame)
            for j, key in enumerate(motion['joints']):
                delta, rot = pose(row[6*j:6*j+6])
                want = rot.to_4x4()
                want.translation = point(model[key]['pivot']) + delta
                actual = rig.pose.bones[key].matrix
                largest = max(largest, max(abs(a-b) for x,y in zip(actual,want) for a,b in zip(x,y)))
                count += 1
    assert largest < .00001, largest
    print('MR01 reopened:', count, 'bone matrices; maximum component delta', largest)


def create():
    assert bpy.app.background and not bpy.data.filepath
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.fps = motion['fps']
    scene.view_settings.view_transform = 'Standard'
    arm = bpy.data.armatures.new('ModelPart · flat')
    rig = bpy.data.objects.new('Soldier', arm)
    bpy.context.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    arm.display_type = 'STICK'
    bpy.ops.object.mode_set(mode='EDIT')
    for key, joint in model.items():
        bone = arm.edit_bones.new(key)
        bone.head = point(joint['pivot'])
        bone.tail = bone.head + Vector((0, .24 if key != 'head' else .12, 0))
    bpy.ops.object.mode_set(mode='OBJECT')
    image = bpy.data.images.load(str(png))
    image.pack()
    image.filepath = '//export/textures/entity/soldier.png'
    mat = bpy.data.materials.new('Dyers · iron, cloth and ash')
    if mat.node_tree is None:
        mat.use_nodes = True
    graph = mat.node_tree
    shader = next(n for n in graph.nodes if n.type == 'BSDF_PRINCIPLED')
    shader.inputs['Roughness'].default_value = .87
    tex = graph.nodes.new('ShaderNodeTexImage')
    tex.image, tex.interpolation, tex.location = image, 'Closest', (-450, 260)
    graph.links.new(tex.outputs['Color'], shader.inputs['Base Color'])
    for key in model:
        mesh_for(key, mat, rig)
    for name, clip in motion['clips'].items():
        animate(rig, name, clip)
    select(rig, 'idle')
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == 'VIEW_3D':
                space = area.spaces.active
                space.shading.color_type = 'TEXTURE'
                space.overlay.show_overlays = False
                space.region_3d.view_distance = 4
                space.region_3d.view_location = (0, 0, 1)
                space.region_3d.view_rotation = Vector((-.6,1,-.15)).to_track_quat('-Z','Y')
    bpy.context.preferences.filepaths.save_version = 0
    assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(output), compress=True, relative_remap=False)


if sys.argv[-1] != 'verify':
    create()
verify()
