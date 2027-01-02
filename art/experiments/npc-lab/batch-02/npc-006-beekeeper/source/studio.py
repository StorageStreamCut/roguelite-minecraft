"""Rebuild editable Blender 4.3.2 rig, individual actions, curated camera route."""
import os,json,bpy,math,sys,random
from pathlib import Path
from mathutils import Vector,Matrix,Euler
W=Path(__file__).resolve().parent;O=W.parent;D=json.loads((W/'figure.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.name='Wax Stair | lampblack workshop';sc.view_settings.view_transform='Standard';sc.render.fps=24;sc.render.engine='BLENDER_WORKBENCH';sc.display.render_aa='FXAA';sh=sc.display.shading;sh.light='STUDIO';sh.studio_light='paint.sl';sh.color_type='TEXTURE';sh.show_shadows=True;sh.shadow_intensity=.28;sh.show_cavity=True;sh.cavity_type='WORLD';sh.cavity_ridge_factor=.53;sh.cavity_valley_factor=.45;sh.background_type='WORLD'
world=bpy.data.worlds.new('Slate backdrop');world.color=(.055,.065,.065);sc.world=world
sc.render.resolution_x=960;sc.render.resolution_y=720;sc.render.resolution_percentage=100
def collection(n):c=bpy.data.collections.new(n);sc.collection.children.link(c);return c
co=collection('01 • Ada, keeper of the wax stair');stage=collection('02 • review stand (not game content)');cc=collection('03 • review cameras')
arm=bpy.data.armatures.new('lastcitadel:npc/humanoid_v1');rig=bpy.data.objects.new('ADA | Articulated figure',arm);co.objects.link(rig)
C=Matrix(((1,0,0),(0,0,1),(0,1,0)))
def vr(a):return C@Vector(a)/16
def rot(a):return Euler([math.radians(x) for x in a],'XYZ').to_matrix()
bpy.context.view_layer.objects.active=rig;rig.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
for n,d in D['nodes'].items():
 b=arm.edit_bones.new(n);b.head=vr(d['origin']);b.tail=b.head+Vector((0,0,.12 if n in ('root','torso','head') else .068))
 if d['parent']:b.parent=arm.edit_bones[d['parent']]
bpy.ops.object.mode_set(mode='OBJECT')
tex=bpy.data.images.load(str(O/D['texture']));tex.name='Wax-Stair · authored pixel atlas';tex.pack();mat=bpy.data.materials.new('Ada | wax, straw, quilt, bronze');mat.use_nodes=True;nt=mat.node_tree;tx=nt.nodes.new('ShaderNodeTexImage');tx.image=tex;tx.interpolation='Closest';nt.nodes.active=tx;bs=nt.nodes.get('Principled BSDF');nt.links.new(tx.outputs['Color'],bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.79
axes={'north':(-3,1,-2),'south':(3,-1,-2),'east':(1,3,-2),'west':(-1,-3,-2),'up':(2,1,-3),'down':(-2,1,3)}
for j,b in enumerate(D['boxes']):
 n=b['n'];origin=Vector(D['nodes'][n]['origin']);c=Vector(b['c']);dim=b['size'];br=rot(b['r']);vs=[];faces=[];uvcs=[];vi={}
 def ax(k):v=Vector((0,0,0));v[abs(k)-1]=dim[abs(k)-1]/2*(1 if k>0 else -1);return v
 for side,ind in axes.items():
  normal,u,v=map(ax,ind);l,t,r,bt=b['uv'][side];cs=[(-1,-1),(1,-1),(1,1),(-1,1)]
  if (C@u).cross(C@v).dot(C@normal)<0:cs.reverse()
  face=[]
  for a,h in cs:
   corner=normal+u*a+v*h;key=tuple(v>0 for v in corner)
   if key not in vi:vi[key]=len(vs);vs.append(vr(c+br@corner-origin))
   face.append(vi[key]);uvcs.append(((r if a>0 else l)/512,1-(bt if h>0 else t)/512))
  faces.append(face)
 me=bpy.data.meshes.new(b['label']);me.from_pydata(vs,[],faces);me.update();me.materials.append(mat);uv=me.uv_layers.new(name='Wax-Stair')
 for lo in me.loops:uv.data[lo.index].uv=uvcs[lo.index]
 ob=bpy.data.objects.new(b['label'],me);co.objects.link(ob);ob.parent=rig;ob.parent_type='BONE';ob.parent_bone=n;bb=arm.bones[n];ob.matrix_parent_inverse=Matrix.Translation((0,-bb.length,0))@bb.matrix_local.inverted()@Matrix.Translation(bb.head_local)
rig['asset_id']=D['id'];rig['units_per_block']=16;rig['walk_speed_blocks_per_second']=.70
def new_action(n,cd):
 act=bpy.data.actions.new(n);act.use_fake_user=True;rig.animation_data_create();rig.animation_data.action=act
 for k,vals in cd['rot'].items():
  b=rig.pose.bones[k];a=b.bone.matrix_local.to_3x3();b.rotation_mode='XYZ';prev=None
  for i,val in enumerate(vals):
   if 0<i<len(vals)-1 and vals[i-1]==val==vals[i+1]:continue
   temp=a.inverted()@C@rot(val)@C@a;e=temp.to_euler('XYZ',prev) if prev is not None else temp.to_euler('XYZ');b.rotation_euler=e;prev=e;b.keyframe_insert(data_path='rotation_euler',frame=i+1,group=k)
 b=rig.pose.bones['root'];a=b.bone.matrix_local.to_3x3();vals=cd['move']
 for i,val in enumerate(vals):
  if 0<i<len(vals)-1 and vals[i-1]==val==vals[i+1]:continue
  b.location=a.inverted()@vr(val);b.keyframe_insert(data_path='location',frame=i+1,group='root')
 for fc in act.fcurves:
  for k in fc.keyframe_points:k.interpolation='LINEAR'
 act['clip_id']='npc_lab_006/'+n;act['duration_s']=cd['frames']/24;return act
acts={n:new_action(n,d) for n,d in D['clips'].items()};rig.animation_data.action=None
for b in rig.pose.bones:b.rotation_euler=(0,0,0);b.location=(0,0,0)
tr=rig.animation_data.nla_tracks.new();tr.name='Demo • set route';s=1
for n,dur in [('idle',72),('start_walk',30),('walk',90),('stop_walk',30),('inspect_comb',102),('work_bellows',86),('idle',48)]:
 st=tr.strips.new(n,s,acts[n]);st.extrapolation='NOTHING'
 if n=='walk':st.repeat=3
 st.frame_end=s+dur;st.use_auto_blend=False;st.blend_type='REPLACE';s+=dur
sc.frame_start=1;sc.frame_end=s-1;arm.display_type='STICK'
def solid(n,r):
 m=bpy.data.materials.new(n);m.diffuse_color=(*r,1);m.use_nodes=True;m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(*r,1);return m
def cub(n,p,d,ma):
 bpy.ops.mesh.primitive_cube_add(size=1,location=p);o=bpy.context.object;o.name=n;o.dimensions=d;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 for cl in list(o.users_collection):cl.objects.unlink(o)
 stage.objects.link(o);o.data.materials.append(ma)
black=solid('Mount • charcoal',(.087,.091,.077));flags=[solid('Flag '+str(i),r) for i,r in enumerate([(.182,.196,.181),(.22,.225,.203),(.17,.18,.16)])];gold=solid('Brass',(.46,.305,.10));cub('Review plinth',(0,-1.62,-.13),(3.25,8,.22),black);rng=random.Random(606)
for j in range(12):
 for i in range(4):cub('Setts %02d.%d'%(j,i),(-1.05+i*.70,1.94-j*.66,-.021),(.687,.642,.041),rng.choice(flags))
for j in range(7):
 for x in [-1.52,1.52]:cub('Mark %02d'%j,(x,1.65-j,.004),(.095,.175,.023),gold)
def cam(n,d,scale,focus):
 data=bpy.data.cameras.new(n);data.type='ORTHO';data.ortho_scale=scale;o=bpy.data.objects.new(n,data);cc.objects.link(o);P=Vector(d);o.location=P+Vector((0,0,focus));o.rotation_euler=(-P).to_track_quat('-Z','Y').to_euler();con=o.constraints.new('COPY_LOCATION');con.target=rig;con.use_offset=True;return o
F=cam('01 • front',(.02,-5.7,.63),3.22,.98);A=cam('02 • three-quarter',(-3.2,-6.8,1.75),3.35,.97);S=cam('03 • profile',(5.8,-1.2,1.03),3.24,.98);R=cam('04 • rear',(1.2,5.8,1.12),3.30,.98);I=cam('05 • inspect comb',(2.7,-6.2,1.05),2.88,1.12);B=cam('06 • smoker',(-3.7,-6,1.45),2.9,1.07)
for n,fr,ca in [('Front',1,F),('Quarter',38,A),('Walk / ground',105,S),('Walk / rear',163,R),('Stop / quarter',198,A),('Inspect comb',223,I),('Pump bellows',325,B),('Back',411,R)]:sc.timeline_markers.new(n,frame=fr).camera=ca
sc.camera=F
for f in range(1,sc.frame_end+1):
 if f<73:dist=0
 elif f<103:dist=.5*.70*1.25*((f-73)/30)**2
 elif f<193:dist=.5*.70*1.25+.70*(f-103)/24
 elif f<223:q=(f-193)/30;dist=.5*.70*1.25+3*.70*1.25+.70*1.25*(q-.5*q*q)
 else:dist=4*.70*1.25
 rig.location=(0,-dist,0);rig.keyframe_insert(data_path='location',frame=f,group='Demo travel only')
if rig.animation_data.action:
 a=rig.animation_data.action;a.name='REVIEW ONLY • root travel';a.use_fake_user=True
 for fc in a.fcurves:
  for k in fc.keyframe_points:k.interpolation='LINEAR'
def area(n,p,e,size,col):
 da=bpy.data.lights.new(n,'AREA');da.energy=e;da.shape='DISK';da.size=size;da.color=col;o=bpy.data.objects.new(n,da);stage.objects.link(o);o.location=p;o.rotation_euler=(Vector((0,-1,1))-o.location).to_track_quat('-Z','Y').to_euler()
area('North window',(-3,-6,6),520,5,(.93,.98,1));area('Wax bounce',(3,-1,4),380,4,(1,.80,.52))
sc.frame_set(9);bpy.ops.object.select_all(action='DESELECT');rig.select_set(True);bpy.context.view_layer.objects.active=rig
for a in bpy.context.screen.areas:
 if a.type=='VIEW_3D':a.spaces.active.region_3d.view_perspective='CAMERA';a.spaces.active.overlay.show_overlays=False;a.spaces.active.shading.color_type='TEXTURE'
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(O/'wax-stair-beekeeper.blend'),compress=True);print('SAVED',len(D['boxes']),len(D['nodes']),len(acts))
