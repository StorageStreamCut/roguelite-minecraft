"""Blender 4.3. Rebuild the D-R03 editing scene from the dev client's 24 fps pose log."""
import csv
import gzip
import json
import sys
from collections import defaultdict
from math import radians
from pathlib import Path

import bpy
from mathutils import Euler, Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import rig

NPC = rig.RES / 'figures/npc'
OUT = rig.ROOT / 'art/npc/motion'
OUT.mkdir(exist_ok=True)
TAKE = OUT / 'last-round.jsonl.gz'
FPS = 24
MARKS = [
    (0, 'guard', 'sole_r'), (.45, 'guard', 'sole_l'), (.90, 'guard', 'stop'),
    (1.35, 'guard', 'sole_l'), (1.55, 'guard', 'turn'), (2.37, 'guard', 'sole_r'),
    (2.95, 'guard', 'wave'), (4.09, 'innkeeper', 'toast_peak'),
    (4.69, 'dockworker/carpenter', 'seat_on'), (5.06, 'innkeeper', 'talk'),
    (7.44, 'dockworker/carpenter', 'lip_on'), (8.11, 'dockworker/carpenter', 'sip'),
    (8.36, 'dockworker/carpenter', 'lip_off'), (9.51, 'guard', 'talk'),
    (11.9, 'dockworker/carpenter', 'seat_off'), (12.67, 'dockworker/carpenter', 'soles_down'),
    (13.04, 'dockworker/carpenter', 'idle')
]


def load(name):
    return json.loads((NPC / (name + '.json')).read_text(encoding='utf-8'))


def model(key):
    if '/' not in key:
        data = load(key)
        data['poses'] = dict(presentation={})
        return data
    lib = load('quay')
    variant = next(v for r in load('catalog')['figures'] for v in r.get('variants', [])
                   if v['figureId'] == 'lastcitadel:npc/' + key)
    nodes = lib['nodes'].copy()
    for part in variant['parts'].values():
        nodes.update(lib['modules'][part])
    return dict(id=variant['figureId'], nodes=nodes, scale=variant['scale'], atlas=lib['atlas'],
                texture=lib['texture'], poses=dict(presentation={}))


def material(texture):
    name = texture.split('/')[-1]
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    tex = nodes.new('ShaderNodeTexImage')
    tex.image = bpy.data.images.load(str(rig.RES / 'textures/entity/npc' / name))
    tex.image.pack()
    tex.image.filepath = '//../../../src/main/resources/assets/lastcitadel/textures/entity/npc/' + name
    tex.interpolation = 'Closest'
    tex.location = (-450, 300)
    mat.node_tree.links.new(tex.outputs['Color'], nodes['Principled BSDF'].inputs['Base Color'])
    return mat


def write_curves(action, group, path, values):
    for axis, keys in enumerate(zip(*values)):
        curve = action.fcurves.new(data_path=path, index=axis, action_group=group)
        if max(keys)-min(keys) < 1e-7:
            keys = keys[:1]
        curve.keyframe_points.add(len(keys))
        curve.keyframe_points.foreach_set('co', [v for i, key in enumerate(keys, 1) for v in (i, key)])
        for point in curve.keyframe_points:
            point.interpolation = 'LINEAR'
        curve.update()


def animate(key, rows):
    data = model_cache[key]
    rig.build(key, 0, material(data['texture']), data)
    obj = bpy.data.objects[key]
    obj.scale = (data.get('scale', 1),) * 3
    obj.animation_data_create()
    action = bpy.data.actions.new('D-R03 | ' + key)
    obj.animation_data.action = action
    assert [r['frame'] for r in rows] == list(range(1, 14*FPS + 1))
    write_curves(action, 'Blocking', 'location', [(r['x'], -r['depth'], 0) for r in rows])
    write_curves(action, 'Blocking', 'rotation_euler', [(0, 0, radians(r['yaw'])) for r in rows])
    for name in rows[0]['hidden']:
        prop = bpy.data.objects.get(key + '.' + name)
        if prop:
            prop.hide_set(True)
            prop.hide_render = True
    names = {name for row in rows for name in row['channels']}
    for bone in obj.pose.bones:
        axes = bone.bone.matrix_local.to_3x3()
        to_local = axes.inverted() @ rig.C
        offset = 'move' if bone.name == 'root' else 'shift_' + bone.name
        if offset in names:
            values = [to_local @ Vector(r['channels'].get(offset, (0, 0, 0))) * (r['ratio']/16) for r in rows]
            write_curves(action, bone.name, bone.path_from_id('location'), values)
        if bone.name not in names:
            continue
        bone.rotation_mode = 'QUATERNION'
        rotations = []
        for r in rows:
            euler = r['channels'].get(bone.name, (0, 0, 0))
            value = (to_local @ rig.rotation(euler) @ rig.C @ axes).to_quaternion()
            if rotations and value.dot(rotations[-1]) < 0:
                value.negate()
            rotations.append(value)
        write_curves(action, bone.name, bone.path_from_id('rotation_quaternion'), rotations)
    return obj


def contacts(scene, cast):
    # Minecraft world XYZ. The Blender stage is local: right, away from camera, up.
    sockets = load('catalog')['sockets']
    mounts = load('motion/household')['mounts']
    with (OUT / 'contacts.csv').open('w', encoding='utf-8', newline='') as stream:
        writer = csv.writer(stream, lineterminator='\n')
        writer.writerow(['cue_s', 'sample_s', 'blender_frame', 'figureId', 'cue', 'point', 'world_x', 'world_y', 'world_z'])
        for time, key, label in MARKS:
            frame = 1 + round(time*FPS)
            scene.frame_set(frame)
            scene.timeline_markers.new(label + ' / ' + key, frame=frame)
            obj = cast[key]
            def point(name, offset=(0, 0, 0)):
                bone = obj.pose.bones[name]
                to_local = bone.bone.matrix_local.to_3x3().inverted() @ rig.C
                return obj.matrix_world @ bone.matrix @ (to_local @ Vector(offset) / 16)
            points = {k: point(k) for k in sockets}
            points['hip'] = point('torso')
            for side in ['r', 'l']:
                shoe = 'shoe_' + side
                box = model_cache[key]['nodes'][shoe]['boxes'][0]
                points['sole_' + side] = point(shoe, Vector(box['center']) - Vector((0,box['size'][1]/2,0)))
            for mug, fit in mounts.items():
                if mug in obj.pose.bones:
                    points['rim'] = point(fit['parent'], fit['rim'])
            if label.startswith('seat_'):
                points['seat_center'] = Vector((-1.5, .3, 11.58/16 - .01))
            for name, (x, y, z) in points.items():
                xyz = (-3.2-y, 81.01+z, 30-x)
                writer.writerow([time, round((frame-1)/FPS,5), frame, obj['resource'], label, name,
                                 *(round(v,5) for v in xyz)])


def studio():
    if '--' in sys.argv:
        source = Path(sys.argv[sys.argv.index('--') + 1])
        TAKE.write_bytes(gzip.compress(source.read_bytes(), compresslevel=9, mtime=0))
    poses = defaultdict(list)
    with gzip.open(TAKE, 'rt', encoding='utf-8') as stream:
        for line in stream:
            row = json.loads(line)
            poses[row['key']].append(row)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.fps = FPS
    scene.frame_start, scene.frame_end = 1, 14 * FPS
    scene.view_settings.view_transform = 'Standard'
    model_cache.update({key: model(key) for key in poses})
    cast = {key: animate(key, rows) for key, rows in poses.items()}
    contacts(scene, cast)
    # This guide is an editor locator, not a second exported stool.
    seat = bpy.data.objects.new('bar_stool | seat 11.58 / 16', None)
    scene.collection.objects.link(seat)
    seat.empty_display_type = 'CIRCLE'
    seat.empty_display_size = .32
    seat.location = (-1.5, .3, 11.58/16-.01)
    seat.hide_render = True
    scene.frame_set(76)
    for area in bpy.context.screen.areas:
        if area.type == 'VIEW_3D':
            space = area.spaces.active
            space.shading.type = 'SOLID'
            space.shading.color_type = 'TEXTURE'
            space.shading.light = 'FLAT'
            space.overlay.show_overlays = False
            view = space.region_3d
            view.view_perspective = 'ORTHO'
            view.view_location = (.42, 0, .96)
            view.view_rotation = Euler((radians(83), 0, 0)).to_quaternion()
            view.view_distance = 5.2
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT / 'last-round.blend'), compress=True)
    print('D-R03 |',len(cast),'rigs,',len(scene.timeline_markers),'cues,',scene.frame_end,'frames')


model_cache = {}
studio()
