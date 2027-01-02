import os,json,math,sys
from pathlib import Path
import bpy
from mathutils import Vector,Matrix,Euler
W=Path(__file__).parent.resolve();OUT=W.parents[1]/'repo/art/experiments/npc-lab/batch-02/npc-004-apothecary'
d=json.load(open(W/'scene.json'));B=d['bones'];C=Matrix(((1,0,0),(0,0,1),(0,1,0)));bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
def at(v):return C@Vector(v)/16
coll=bpy.data.collections.new('01 · Marek | field apothecary');sc.collection.children.link(coll)
rigD=bpy.data.armatures.new('Humanoid v1 · planted soles');rig=bpy.data.objects.new('NPC 004 | Marek',rigD);coll.objects.link(rig);rigD.display_type='STICK';rig.show_in_front=False;rig['resource']='lastcitadel:npc/lab/apothecary';rig['unit']='16 units / block, -Z model front'
bpy.context.view_layer.objects.active=rig;rig.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
for name,v in B.items():
 b=rigD.edit_bones.new(name);b.head=at(v['origin']);b.tail=b.head+Vector((0,.055,0));
 if v['parent']:b.parent=rigD.edit_bones[v['parent']]
bpy.ops.object.mode_set(mode='OBJECT');bpy.context.view_layer.update()
atlas=bpy.data.images.load(str(OUT/'apothecary-atlas.png'));atlas.pack();atlas.filepath='//apothecary-atlas.png'
mat=bpy.data.materials.new('Field press | hand-painted voxel atlas');mat.use_nodes=True;nt=mat.node_tree;tex=nt.nodes.new('ShaderNodeTexImage');tex.image=atlas;tex.interpolation='Closest';nt.nodes.active=tex;nt.links.new(tex.outputs['Color'],nt.nodes.get('Principled BSDF').inputs['Base Color'])
F=dict(north=(-3,1,-2),south=(3,-1,-2),east=(1,3,-2),west=(-1,-3,-2),up=(2,1,-3),down=(-2,1,3))
def basis(code,dimensions):
 a=Vector((0,0,0));a[abs(code)-1]=(1 if code>0 else -1)*dimensions[abs(code)-1]/2;return a
for i,p in enumerate(d['parts']):
 verts=[];fs=[];uvlist=[];s=p['s'];ctr=Vector(p['c']);rot=Euler([math.radians(x) for x in p['r']],'XYZ').to_matrix()
 for face,codes in F.items():
  n,u,v=[basis(a,s) for a in codes];xy=[(-1,-1),(1,-1),(1,1),(-1,1)];x0,y0,x1,y1=p['uv'][face];quad=[]
  if (C@u).cross(C@v).dot(C@n)<0:xy.reverse()
  for a,h in xy:
   pt=at(ctr+rot@(n+a*u+h*v));quad.append(len(verts));verts.append(pt);uvlist.append(((x1 if a>0 else x0)/d['atlas'][0],1-(y1 if h>0 else y0)/d['atlas'][1]))
  fs.append(quad)
 mesh=bpy.data.meshes.new(p['n']);mesh.from_pydata(verts,[],fs);mesh.update();mesh.materials.append(mat);uv=mesh.uv_layers.new(name='ATLAS')
 for lp in mesh.loops:uv.data[lp.index].uv=uvlist[lp.vertex_index]
 ob=bpy.data.objects.new('%03d · %s'%(i,p['n']),mesh);coll.objects.link(ob);ob.parent=rig;ob.parent_type='BONE';ob.parent_bone=p['b'];b=rigD.bones[p['b']];ob.matrix_parent_inverse=Matrix.Translation((0,-b.length,0))@b.matrix_local.inverted()
rig.animation_data_create();acts={}
for name,clip in d['clips'].items():
 act=bpy.data.actions.new(name);act.use_fake_user=True;act['source_clip_id']='lastcitadel:npc/lab/apothecary/'+name;act['target_fps']=25;acts[name]=act;rig.animation_data.action=act;curves={}
 rotkeys=set().union(*(s['r'] for s in clip['samples']));poskeys=set().union(*(s['p'] for s in clip['samples']))
 for smp in clip['samples']:
  f=smp['t']*25+1
  for k in rotkeys|poskeys:
   pb=rig.pose.bones[k];angles=smp['r'].get(k,[0,0,0]);loc=smp['p'].get(k,[0,0,0]);A=pb.bone.matrix_local.to_3x3();q=A.inverted()@C@Euler([math.radians(v) for v in angles],'XYZ').to_matrix()@C@A;ang=q.to_euler('XYZ',Euler(curves.get(k,(0,0,0))));curves[k]=tuple(ang);pb.rotation_mode='XYZ';pb.rotation_euler=ang;pb.location=A.inverted()@at(loc)
   if k in rotkeys:pb.keyframe_insert('rotation_euler',frame=f,group=k)
   if k in poskeys:pb.keyframe_insert('location',frame=f,group=k)
 for fc in act.fcurves:
  for kp in fc.keyframe_points:kp.interpolation='LINEAR'
for pb in rig.pose.bones:pb.location=(0,0,0);pb.rotation_mode='XYZ';pb.rotation_euler=(0,0,0)
rig.animation_data.action=acts['idle'];sc.frame_set(1)
stage=bpy.data.collections.new('02 · review cyclorama | not in game');sc.collection.children.link(stage)
def flat(name,c):
 m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);return m
def cube(name,loc,scale,mat):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.dimensions=scale;o.data.materials.append(mat)
 for cc in list(o.users_collection):cc.objects.unlink(o)
 stage.objects.link(o);return o
floor=flat('Basalt · studio slab',(.108,.129,.124));trim=flat('Patina · inlay',(.28,.29,.238));seam=flat('Stone seam',(.1,.118,.115))
cube('slate plinth',(0,0,-.077),(20,20,.14),floor)
for x in range(-4,5):cube('slate x '+str(x),(x*1.1,0,-.006),(.006,14,.003),seam)
for y in range(-7,6):cube('slate y '+str(y),(0,y*.55,-.005),(14,.006,.003),seam)
for y in [0,-.5,-1,-1.5,-2]:cube('bronze distance tick '+str(y),(-.83,y,-.002),(.13,.027,.002),trim)
camdata=bpy.data.cameras.new('Portrait');cam=bpy.data.objects.new('Portrait | 3Q',camdata);stage.objects.link(cam);sc.camera=cam;camdata.type='ORTHO';camdata.clip_start=.01;camdata.clip_end=80
camdata.ortho_scale=2.69;target=Vector((0,0,.96));cam.location=target+Vector((.32,-1,.1))*6;cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
sc.render.engine='BLENDER_WORKBENCH';ds=sc.display.shading;ds.light='STUDIO';ds.studio_light='paint.sl';ds.studiolight_rotate_z=0.36;ds.color_type='TEXTURE';ds.show_shadows=False;ds.show_cavity=True;ds.cavity_type='WORLD';ds.cavity_ridge_factor=.27;ds.cavity_valley_factor=.34;ds.show_specular_highlight=False;ds.show_object_outline=False;ds.background_type='WORLD'
world=bpy.data.worlds.new('Dusk studio');sc.world=world;world.color=(.076,.091,.092);sc.display.render_aa='FXAA';sc.view_settings.view_transform='Standard';sc.view_settings.look='None';sc.render.fps=25;sc.render.resolution_x=720;sc.render.resolution_y=720;sc.render.resolution_percentage=100;sc.render.image_settings.file_format='PNG';sc.frame_start=1;sc.frame_end=81
for area in bpy.context.screen.areas:
 if area.type=='VIEW_3D':
  s=area.spaces.active;s.region_3d.view_perspective='CAMERA';s.shading.type='SOLID';s.shading.color_type='TEXTURE';s.overlay.show_overlays=False
bpy.ops.object.select_all(action='DESELECT');rig.select_set(True);bpy.context.view_layer.objects.active=rig;bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'apothecary.blend'),compress=True);print('SAVED',len(d['parts']),len(B),list(acts))
