"""Blender 4.3.2 headless. Supply private intermediate folder after --."""
import sys,json,math as m
from pathlib import Path
import bpy
from mathutils import Vector,Matrix,Euler
w=Path(sys.argv[sys.argv.index('--')+1]);o=Path(__file__).resolve().parent.parent
d=json.load(open(w/'rig.json'));bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
C=Matrix(((1,0,0),(0,0,1),(0,1,0)))
v=lambda a:C@Vector(a)/16
rot=lambda a:Euler(tuple(map(m.radians,a)),'XYZ').to_matrix()
arm=bpy.data.armatures.new('humanoid_v1 • Mara regional fit');rig=bpy.data.objects.new('007 • Mara',arm);sc.collection.objects.link(rig);arm.display_type='STICK';bpy.context.view_layer.objects.active=rig;rig.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
for name,(parent,p) in d['bones'].items():
 b=arm.edit_bones.new(name);b.head=v(p);b.tail=b.head+Vector((0,0,.065));b.use_connect=False
 if parent:b.parent=arm.edit_bones[parent]
bpy.ops.object.mode_set(mode='OBJECT')
img=bpy.data.images.load(str(o/'Mara-atlas.png'));img.pack();mat=bpy.data.materials.new('Pewter, reed and cypress • nearest pixel atlas');mat.use_nodes=True;n=mat.node_tree.nodes.new('ShaderNodeTexImage');n.image=img;n.interpolation='Closest';mat.node_tree.nodes.active=n;shader=mat.node_tree.nodes.get('Principled BSDF');shader.inputs['Roughness'].default_value=.92;mat.node_tree.links.new(n.outputs['Color'],shader.inputs['Base Color'])
axes=dict(north=(-3,1,-2),south=(3,-1,-2),east=(1,3,-2),west=(-1,-3,-2),up=(2,1,-3),down=(-2,1,3))
for j,(bone,name,center,size,kind,ang,front,top) in enumerate(d['geom']):
 mesh=bpy.data.meshes.new(name);verts=[];polys=[];uvlist=[];vn={};r=rot(ang)
 def ax(i): vec=Vector();vec[abs(i)-1]=m.copysign(size[abs(i)-1]/2,i);return vec
 for side,ax3 in axes.items():
  normal,u,vv=map(ax,ax3);corners=[(-1,-1),(1,-1),(1,1),(-1,1)];face=[]
  if (C@u).cross(C@vv).dot(C@normal)<0:corners.reverse()
  texkind=front if side=='north' and front else (top if side=='up' and top else kind);x,y,z,h=d['UV'][texkind]
  for a,b in corners:
   loc=normal+a*u+b*vv;key=tuple(loc)
   if key not in vn:vn[key]=len(verts);verts.append(C@(Vector(center)+r@loc)/16)
   face.append(vn[key]);uvlist.append((((z-.25 if a>0 else x+.25))/256,1-((h-.25 if b>0 else y+.25))/256))
  polys.append(face)
 mesh.from_pydata(verts,[],polys);mesh.update();layer=mesh.uv_layers.new(name='Atlas')
 for loop,co in zip(layer.data,uvlist):loop.uv=co
 obj=bpy.data.objects.new(name,mesh);sc.collection.objects.link(obj);mesh.materials.append(mat);obj.parent=rig;obj.parent_type='BONE';obj.parent_bone=bone;bb=arm.bones[bone];obj.matrix_parent_inverse=Matrix.Translation((0,-bb.length,0))@bb.matrix_local.inverted()
rig.animation_data_create()
for name,fs in d['actions'].items():
 act=bpy.data.actions.new(name);act.use_fake_user=True;rig.animation_data.action=act;prev={}
 for f in fs:
  frame=f['t']*24+1
  for k,ang in f['r'].items():
   pb=rig.pose.bones[k];axes0=pb.bone.matrix_local.to_3x3();q=(axes0.inverted()@C@rot(ang)@C@axes0).to_quaternion()
   if k in prev:q.make_compatible(prev[k])
   prev[k]=q.copy();pb.rotation_mode='QUATERNION';pb.rotation_quaternion=q;pb.keyframe_insert('rotation_quaternion',frame=frame,group=k)
  for k,offset in f['p'].items():
   pb=rig.pose.bones[k];pb.location=pb.bone.matrix_local.to_3x3().inverted()@v(offset);pb.keyframe_insert('location',frame=frame,group=k)
 for fc in act.fcurves:
  for kp in fc.keyframe_points:kp.interpolation='LINEAR'
rig.animation_data.action=bpy.data.actions['idle'];rig['motion_notes']='Six editable in-place actions. Forward direction -Y in Blender; travel in blocks. Walk 13.1/(16*1.3) blocks/s. Preview transitions in the reel.';rig['provenance']='Original NPC-LAB-007; original pixel atlas, independent geometry and motion; lab only.'
sc.render.engine='BLENDER_WORKBENCH';sc.display.render_aa='FXAA';sh=sc.display.shading;sh.light='STUDIO';sh.studio_light='paint.sl';sh.color_type='TEXTURE';sh.show_shadows=False;sh.show_cavity=True;sh.cavity_type='WORLD';sh.cavity_ridge_factor=.6;sh.cavity_valley_factor=.45;sh.background_type='WORLD';sh.show_specular_highlight=False
sc.world=bpy.data.worlds.new('Cypress grey');sc.world.color=(.145,.175,.174);sc.view_settings.view_transform='Standard'
camd=bpy.data.cameras.new('Studio • orthographic');cam=bpy.data.objects.new('Studio • camera',camd);sc.collection.objects.link(cam);sc.camera=cam;camd.type='ORTHO';camd.ortho_scale=2.40
def camera(deg=21):
 az=m.radians(deg);target=Vector((0,0,.96));cam.location=(3.9*m.sin(az),-3.9*m.cos(az),1.82);cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
camera();sc.render.resolution_x=560;sc.render.resolution_y=640;sc.render.resolution_percentage=100;sc.render.fps=24;sc.frame_end=78;sc.frame_set(1);sc.render.image_settings.file_format='PNG';sc.render.film_transparent=False;bpy.context.preferences.filepaths.save_version=0
def addlight(name,loc,energy,color):
 ld=bpy.data.lights.new(name,'AREA');ld.energy=energy;ld.color=color;ld.shape='DISK';ld.size=3
 ob=bpy.data.objects.new(name,ld);sc.collection.objects.link(ob);ob.location=loc;ob.rotation_euler=(Vector((0,0,1))-ob.location).to_track_quat('-Z','Y').to_euler()
addlight('Softbox • warm',(-2,-3,4),310,(1,.88,.70));addlight('Fill • blue slate',(3,1,3),270,(.69,.84,1))
bpy.ops.wm.save_as_mainfile(filepath=str(o/'Mara.blend'))
