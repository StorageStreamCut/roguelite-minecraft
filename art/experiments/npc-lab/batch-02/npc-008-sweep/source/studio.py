import bpy,sys,math,json,os
from pathlib import Path
import os
from mathutils import Vector,Matrix,Euler
w=Path(os.environ['NPC008_WORK']).resolve();r=Path(os.environ['NPC008_OUT']).resolve();sys.path.insert(0,str(w/'ref/tools/npc'))
import rig as D
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.fps=24
mat=bpy.data.materials.new('008 | soot, herringbone, clay and ferrules');mat.use_nodes=True
tex=mat.node_tree.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(r/'sweep-atlas.png'));tex.image.pack();tex.image.filepath='//sweep-atlas.png';tex.interpolation='Closest';mat.node_tree.nodes.active=tex
mat.node_tree.links.new(tex.outputs['Color'],mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
g=json.loads((w/'geometry.json').read_text());m=json.loads((w/'motion.json').read_text());D.build('Ivo | roof sweep',0,mat,g)
for nodename,node in g['nodes'].items():
 obj=bpy.data.objects.get('Ivo | roof sweep.'+nodename)
 if not obj: continue
 uv=obj.data.uv_layers.active; pi=0
 for part in node['boxes']:
  for face,axes in D.FACES.items():
   def vec(code):
    v=Vector((0,0,0));v[abs(code)-1]=(1 if code>0 else -1)*part['size'][abs(code)-1]*.5;return D.C@v
   nn,uu,vv=map(vec,axes);cs=[(-1,-1),(1,-1),(1,1),(-1,1)]
   if uu.cross(vv).dot(nn)<0:cs.reverse()
   u0,v0,u1,v1=part['uv'][face]
   for li,(i,j) in zip(obj.data.polygons[pi].loop_indices,cs):uv.data[li].uv=((u1 if i>0 else u0)/g['atlas'][0],1-(v1 if j>0 else v0)/g['atlas'][1])
   pi+=1
rig=bpy.context.view_layer.objects.active;rig.name='NPC-008 | Ivo';rig.show_in_front=False;rig.data.display_type='STICK'; rig['model_space']='LastCitadel humanoid_v1; bind Y up in Minecraft, +Z up in Blender; 16 units/block. Feet at zero.';rig['authoring']='Original NPC laboratory source. Edit Pose Mode; switch Actions in the Action Editor.'
C=D.C; rig.animation_data_create()
acts={}
for label,c in m.items():
 action=bpy.data.actions.new('008 | '+label);action.use_fake_user=True;acts[label]=action
 rig.animation_data.action=action
 for n in range(len(c['samples'])):
  frame=n+1
  for k,(angles,pos) in c['samples'][n].items():
   bone=rig.pose.bones[k];axes=bone.bone.matrix_local.to_3x3();loc=Vector(pos)
   if k=='root' and label=='passage':loc.z-=c['travel'][n]
   bone.rotation_mode='XYZ'; rad=(axes.inverted() @ C @ D.rotation(angles) @ C @ axes).to_euler()
   bone.rotation_euler=rad;bone.location=axes.inverted()@C@loc/16
   # Dense linear keys on both rotation/position avoid stale zero channels.
   bone.keyframe_insert(data_path='rotation_euler',frame=frame,group=k)
   bone.keyframe_insert(data_path='location',frame=frame,group=k)
 for fc in action.fcurves:
  for kp in fc.keyframe_points:kp.interpolation='LINEAR'
rig.animation_data.action=acts['idle'];sc.frame_start=1;sc.frame_end=72;sc.frame_set(1)
bpy.context.view_layer.update()
for area in bpy.context.screen.areas:
 if area.type=='VIEW_3D':
  s=area.spaces.active;s.shading.type='SOLID';s.shading.color_type='TEXTURE';s.shading.light='STUDIO';s.overlay.show_overlays=False;s.region_3d.view_distance=3.45;s.region_3d.view_location=(0,0,.92);s.region_3d.view_rotation=(Vector((0,.0,1.0))-Vector((2.3,-4.8,2.1))).to_track_quat('-Z','Y')
col=bpy.data.collections.new('REVIEW STAGE | not an NPC component');sc.collection.children.link(col)
def incol(o):
 for c in list(o.users_collection):c.objects.unlink(o)
 col.objects.link(o)
def stage_m(name,colr):
 a=bpy.data.materials.new(name);a.diffuse_color=(*colr,1);a.use_nodes=True;a.node_tree.nodes.get('Principled BSDF').inputs.get('Base Color').default_value=(*colr,1);return a
def stage_box(name,x,y,z,sx,sy,sz,material):
 bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z));o=bpy.context.object;o.name=name;o.dimensions=(sx,sy,sz);o.data.materials.append(material);incol(o)
colors=[(.110,.146,.158),(.119,.151,.160),(.131,.159,.165),(.107,.135,.141)]
floor=stage_m('Slate joints',(.077,.095,.105));stone=[stage_m('Slate '+str(i),c) for i,c in enumerate(colors)]
stage_box('Workshop floor',0,0,-.116,28,40,.20,floor)
for i in range(-4,5):
 for j in range(-5,5):
  stage_box('Slate paver',i*1.47+(j%2)*.735,j*.82,-.045,1.454,.806,.085,stone[(7*i+j*13)%4])
world=bpy.data.worlds.new('Soft slate studio');sc.world=world;world.use_nodes=True
world.node_tree.nodes['Background'].inputs[0].default_value=(.51,.59,.63,1);world.node_tree.nodes['Background'].inputs[1].default_value=.68
def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
def lamp(name,loc,watts,size,color):
 data=bpy.data.lights.new(name,'AREA');data.energy=watts;data.shape='DISK';data.size=size;data.color=color;o=bpy.data.objects.new(name,data);col.objects.link(o);o.location=loc;aim(o,(0,0,1))
lamp('Large warm softbox',(-3,-4,5),390,4.0,(1,.89,.76));lamp('Window',(3,1,3.8),245,3,(.77,.86,1))
camd=bpy.data.cameras.new('Review lens');cam=bpy.data.objects.new('Review lens',camd);col.objects.link(cam);cam.location=(2.65,-5.7,2.55);aim(cam,(0,0,.90));camd.type='ORTHO';camd.ortho_scale=2.28;sc.camera=cam
sc.render.engine='BLENDER_WORKBENCH';sc.display.render_aa='FXAA';sc.display.shading.light='STUDIO';sc.display.shading.studiolight_rotate_z=0;sc.display.shading.color_type='TEXTURE';sc.display.shading.show_shadows=True;sc.display.shading.show_cavity=False;sc.display.shading.show_specular_highlight=False;sc.display.shading.show_object_outline=False;sc.display.shading.background_type='WORLD'
sc.render.threads_mode='FIXED';sc.render.threads=1
sc.view_settings.view_transform='Standard';sc.render.resolution_x=720;sc.render.resolution_y=720;sc.render.resolution_percentage=100;sc.render.image_settings.file_format='PNG'
bpy.ops.object.select_all(action='DESELECT');rig.select_set(True);bpy.context.view_layer.objects.active=rig
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(r/'sweep.blend'),compress=True)
