"""Blender 4.3. Editable local takes at the exact sample rate of harbour.json."""
import json
import sys
from math import radians
from pathlib import Path
import bpy
from mathutils import Euler, Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import rig

NPC = rig.RES/'figures/npc'
OUT = rig.ROOT/'art/npc/harbour'
ZERO = (0,0,0)


def read(name):
    return json.loads((NPC/(name+'.json')).read_text(encoding='utf-8'))


library = read('quay')
looks = {v['figureId']:v for rec in read('catalog')['figures'] for v in rec.get('variants',())}
motion = read('motion/harbour')
clips = {k.split('/')[-1]:v for k,v in motion['clips'].items()}


def model(key, shown):
    if key in looks:
        v = looks[key]
        nodes = library['nodes'].copy()
        for ref in v['parts'].values():
            nodes.update(library['modules'][ref])
        data = dict(id=key,nodes=nodes,scale=v['scale'],atlas=library['atlas'],texture=library['texture'])
    else:
        data = read(key.split('/')[-1])
    data['poses'] = dict(presentation={})
    data['nodes'] = {k:n for k,n in data['nodes'].items()
                     if not (n['parent'] or '').startswith('grip_') or k in shown}
    return data


def material(path):
    name = path.split('/')[-1]
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    tex = nodes.new('ShaderNodeTexImage')
    tex.image = bpy.data.images.load(str(rig.RES/'textures/entity/npc'/name))
    tex.image.pack()
    tex.image.filepath = '//../../../src/main/resources/assets/lastcitadel/textures/entity/npc/'+name
    tex.interpolation = 'Closest'
    mat.node_tree.links.new(tex.outputs['Color'],nodes['Principled BSDF'].inputs['Base Color'])
    return mat


def curves(obj, path, values, group):
    if not obj.animation_data:
        obj.animation_data_create()
        obj.animation_data.action = bpy.data.actions.new('D-R04 / '+obj.name)
    for axis, keys in enumerate(zip(*values)):
        f = obj.animation_data.action.fcurves.new(data_path=path,index=axis,action_group=group)
        if max(keys)-min(keys)<1e-7:
            keys = keys[:1]
        f.keyframe_points.add(len(keys))
        f.keyframe_points.foreach_set('co',[x for i,val in enumerate(keys,1) for x in (i,val)])
        for k in f.keyframe_points:
            k.interpolation = 'LINEAR'
        f.update()


def local(v):
    return rig.C @ Vector(v) / 16


def rows(names):
    travel = Vector()
    for j,key in enumerate(names):
        c = clips[key]
        for cue in c['contacts']:
            frame = 1+round((sum(clips[n]['duration'] for n in names[:j])+cue['time'])*motion['rate'])
            scene.timeline_markers.new(key+' / '+cue['point'],frame=frame)
        for i in range(int(j>0),round(c['duration']*motion['rate'])+1):
            row = {k:a[min(i,len(a)-1)] for k,a in c['tracks'].items()}
            row['travel'] = travel+Vector(row['travel'])
            yield row
        travel = row['travel']


def actor(label, names, x, angle=0):
    c = clips[names[0]]
    d = model(c['figureId'],c['show'])
    rig.build(label,0,material(d['texture']),d)
    obj = bpy.data.objects[label]
    obj['clips'] = ', '.join(names)
    obj.scale = (d.get('scale',1),)*3
    ratio = d['nodes']['torso']['offset'][1]/motion['referenceHip']
    take = list(rows(names))
    turn = rig.C @ rig.rotation((0,angle,0))
    curves(obj,'location',[Vector((x,0,0))+turn@r['travel']*obj.scale.x/16 for r in take],'Floor')
    curves(obj,'rotation_euler',[(0,0,-radians(angle+r['heading'][1])) for r in take],'Floor')
    for bone in obj.pose.bones:
        axes = bone.bone.matrix_local.to_3x3()
        inv = axes.inverted() @ rig.C
        offset = 'move' if bone.name=='root' else 'shift_'+bone.name
        if offset in take[0]:
            curves(obj,bone.path_from_id('location'),[inv@Vector(r[offset])*(ratio/16) for r in take],bone.name)
        if bone.name in take[0]:
            bone.rotation_mode = 'QUATERNION'
            qs = []
            for r in take:
                q = (inv@rig.rotation(r[bone.name])@rig.C@axes).to_quaternion()
                if qs and qs[-1].dot(q)<0:
                    q.negate()
                qs.append(q)
            curves(obj,bone.path_from_id('rotation_quaternion'),qs,bone.name)
    return obj,take


def guide(parent, name, data):
    obj = bpy.data.objects.new(name,data)
    parent.users_collection[0].objects.link(obj)
    obj.parent = parent
    return obj


def prop(actor, name, offset=ZERO, size=None):
    obj, take = actor
    if size:
        bpy.ops.mesh.primitive_cube_add(size=1)
        mesh = bpy.context.object.data
        bpy.data.objects.remove(bpy.context.object,do_unlink=True)
        for v in mesh.vertices:
            v.co = rig.C @ Vector([a*b/16 for a,b in zip(v.co,size)])
    else:
        stein = library['modules']['grip_l/stein']['stein']
        boxes = [b for b in stein['boxes'] if b['center'][1] <= 2]
        wood = boxes[-1]
        for side in (-1, 1):
            boxes.append(dict(wood, center=[3.89 + side*1.98, 2.735, -.45], size=[.35, .31, 4.25]))
            boxes.append(dict(wood, center=[3.89, 2.735, -.45 + side*1.955], size=[3.61, .31, .34]))
        mesh = rig.mesh('stein', dict(stein, boxes=boxes), library['atlas'])
        mesh.materials.append(material(library['texture']))
    marker = guide(obj,name,mesh)
    curves(marker,'location',[local(r[name])+local(offset) for r in take],name)
    if size:
        marker.display_type = 'WIRE'
    else:
        curves(marker,'rotation_euler',[(0,0,-radians(r['@cup_yaw'][1])) for r in take],name)
        # Match the spread and level in HarbourGoods, in cup space.
        surface = dict(wood, center=[0,0,0], size=[3.62,.02,3.58])
        sheet = rig.mesh('Infusion', {'boxes':[surface]}, library['atlas'])
        mat = bpy.data.materials.new('Amber')
        mat.diffuse_color = (.76,.21,.03,1)
        sheet.materials.append(mat)
        tea = guide(marker, 'Infusion', sheet)
        levels = [r['@flow'][2] for r in take]
        curves(tea,'location',[local([3.89,2.614 + .18*f,-.45]) for f in levels],name)
        spread = [min(1,(15*f)**.5) for f in levels]
        curves(tea,'scale',[(w,w,1) for w in spread],name)


def line(actor, name, paths, radius):
    obj,_ = actor
    data = bpy.data.curves.new(name,'CURVE')
    data.dimensions = '3D'
    data.bevel_depth = radius/16
    data.bevel_resolution = 0
    spline = data.splines.new('POLY')
    spline.points.add(len(paths[0])-1)
    for i,point in enumerate(spline.points):
        curves(data,point.path_from_id('co'),[(*local(v[i]),1) for v in paths],name)
    guide(obj,name,data)


def strand(a,b,sag):
    return [Vector(a).lerp(Vector(b),i/6)-Vector((0,4*(i/6)*(1-i/6)*sag,0)) for i in range(6)]


def rope(r):
    slack = 1-r['@tension'][0]
    return (strand(r['@post'],r['@line_r'],.26+1.6*slack)
            +strand(r['@line_r'],r['@line_l'],.58+1.25*slack)
            +strand(r['@line_l'],r['@deck'],1.2)+[r['@deck'],r['@tail']])


bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = motion['rate']
scene.frame_end = 297
scene.view_settings.view_transform = 'Standard'
klim = actor('01 Klim',['cargo_lift','cargo_carry','cargo_lower'],-6.8,-60)
prop(klim,'@cask',(0,-1.42,0),(9.52,12.46,7.60))
vald = actor('02 Vald',['moor_tend'],-3.22,-30)
line(vald,'Mooring',[rope(r) for r in vald[1]],.52)
actor('03 Kaya',['patrol_about'],5.9,-90)
actor('04 Nora',['weigh_salt'],3.12-11/16,-14)
tim = actor('04 Tim',['tender_coin'],3.12+11/16,16)
prop(tim,'@copper',size=(2.65,.62,2.65))
sava = actor('05 Sava',['pour_tea'],-10.8/16,-11)
actor('05 Kaya',['take_tea'],10.8/16,18)
prop(sava,'@cup')
line(sava,'Tea',[[Vector(r['@spout']).lerp(Vector(r['@tea']),w) for w in r['@flow'][:2]]
                 for r in sava[1]],.195)
scene.frame_set(70)
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        space = area.spaces.active
        space.shading.type = 'SOLID'
        space.shading.color_type = 'TEXTURE'
        space.shading.light = 'FLAT'
        space.overlay.show_overlays = False
        view = space.region_3d
        view.view_perspective = 'ORTHO'
        view.view_location = (-.5,0,.98)
        view.view_rotation = Euler((radians(80),0,0)).to_quaternion()
        view.view_distance = 9.6
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'harbour.blend'),compress=True)
