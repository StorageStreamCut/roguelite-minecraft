import bpy,json,math,sys,os
from pathlib import Path
from mathutils import Vector,Matrix,Euler,Quaternion
W=Path(__file__).resolve().parent;OUT=(W/'../../repo/art/experiments/npc-lab/batch-02/npc-003-cobbler').resolve();S0=json.loads((W/'scene-data.json').read_text());N=S0['nodes'];B=S0['boxes'];clips=S0['clips']
C=Matrix(((1,0,0),(0,0,1),(0,1,0)));M=lambda xyz:Euler(tuple(math.radians(v) for v in xyz),'XYZ').to_matrix();bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.preferences.filepaths.save_version=0;S=bpy.context.scene
coll=bpy.data.collections.new('01 · RUTA / NPC-LAB-003');S.collection.children.link(coll);stage=bpy.data.collections.new('02 · review stand, not game geometry');S.collection.children.link(stage)
arm=bpy.data.armatures.new('humanoid_v1 · pivots');rig=bpy.data.objects.new('Ruta · Tidewatch cordwainer',arm);coll.objects.link(rig);arm.display_type='STICK';rig['model_id']='lastcitadel:npc_lab/cobbler_003';rig['rig']='lastcitadel:npc/humanoid_v1';bpy.context.view_layer.objects.active=rig;rig.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
for k,j in N.items():
 b=arm.edit_bones.new(k); b.head=C@Vector(j['p'])/16; b.tail=b.head+Vector((0,0,.105 if k not in ('root','torso') else .19))
 if j['parent']:b.parent=arm.edit_bones[j['parent']]
bpy.ops.object.mode_set(mode='OBJECT');img=bpy.data.images.load(str(OUT/'cobbler-atlas.png'));img.pack();img.filepath='//cobbler-atlas.png';mat=bpy.data.materials.new('Ruta • painted pixel atlas | nearest');mat.use_nodes=True;nt=mat.node_tree;tex=nt.nodes.new('ShaderNodeTexImage');tex.image=img;tex.interpolation='Closest';nt.nodes.active=tex;nt.links.new(tex.outputs['Color'],nt.nodes['Principled BSDF'].inputs['Base Color']);nt.nodes['Principled BSDF'].inputs['Roughness'].default_value=.84
F={'north':(-3,1,-2),'south':(3,-1,-2),'east':(1,3,-2),'west':(-1,-3,-2),'up':(2,1,-3),'down':(-2,1,3)}
for i,r in enumerate(B):
 c=Vector(r['c']);dims=Vector(r['s']);rot=M(r['r']);vs=[]; fs=[];uvs=[]; vi={}
 def ax(k):
  v=Vector();v[abs(k)-1]=(-1 if k<0 else 1)*dims[abs(k)-1]/2;return v
 for f,axes in F.items():
  n,u,v=map(ax,axes);xs,ys,xe,ye=r['uv'][f];corners=[(-1,-1),(1,-1),(1,1),(-1,1)]
  if (C@u).cross(C@v).dot(C@n)<0:corners=corners[::-1]
  ii=[]
  for h,j in corners:
   xyz=n+h*u+j*v; key=tuple(1 if t>0 else 0 for t in xyz)
   if key not in vi:vi[key]=len(vs); vs.append(C@(c+rot@xyz)/16)
   ii.append(vi[key]);uvs.append(((xe if h>0 else xs)/512,1-(ye if j>0 else ys)/512))
  fs.append(ii)
 me=bpy.data.meshes.new(r['n']);me.from_pydata(vs,[],fs);me.materials.append(mat); uv=me.uv_layers.new(name='Cobbler painted faces')
 for li,co in enumerate(uvs):uv.data[li].uv=co
 ob=bpy.data.objects.new(r['n'],me);coll.objects.link(ob);ob.parent=rig;vg=ob.vertex_groups.new(name=r['b']);vg.add(list(range(8)),1.0,'REPLACE');mod=ob.modifiers.new('Rigid · '+r['b'],'ARMATURE');mod.object=rig;ob['bbmodel_cube']=i
rig.animation_data_create();Q0=Quaternion((1,0,0,0));basis={k:rig.data.bones[k].matrix_local.to_3x3() for k in N};fps=24
def keypose(t,r,p,prev,loc_move=0):
 for k,ang in r.items():
  bone=rig.pose.bones[k];a=basis[k];q=(a.inverted()@C@M(ang)@C@a).to_quaternion(); q.make_compatible(prev.get(k,Q0));prev[k]=q.copy();bone.rotation_mode='QUATERNION';bone.rotation_quaternion=q;bone.keyframe_insert('rotation_quaternion',frame=t,group=k)
 bone=rig.pose.bones['pelvis'];bone.location=basis['pelvis'].inverted()@(C@Vector(p))/16;bone.keyframe_insert('location',frame=t,group='pelvis')
 bone=rig.pose.bones['root'];bone.location=basis['root'].inverted()@Vector((0,-loc_move/16,0));bone.keyframe_insert('location',frame=t,group='root')
def action(n):
 a=bpy.data.actions.new(n);a.use_fake_user=True;rig.animation_data.action=a;return a
def linear(a):
 for fc in a.fcurves:
  for kp in fc.keyframe_points:kp.interpolation='LINEAR'
  fc.update()
for nm,cl in clips.items():
 ac=action('NPC003 / '+nm);pr={}
 for t,r,p in cl['frames']:keypose(1+t*fps,r,p,pr)
 linear(ac);ac['rig']='humanoid_v1';ac['duration_seconds']=cl['duration'];ac['distance_model_units']=cl['travel']
sections=[('idle',1.25),('start_to_walk',.75),('walk',1.125),('walk',1.125),('walk_to_rest',.78),('inspect_welt',3.7),('buff_heel',3.6),('idle',.75)]
def progress(n,t):
 d=clips[n]['duration'];D=13.7;ST=.56
 if n=='walk':return D*t/d
 if n=='start_to_walk':m=D*(.5-ST/2);return m*(t/d)**(d*D/(1.125*m))
 if n=='walk_to_rest':m=D*ST/2;return m*(1-(1-t/d)**(d*D/(1.125*m)))
 return 0
ac=action('00 · Studio study / approach, inspect, polish');pr={};tt=off=0
for name,dd in sections:
 cl=clips[name]
 for t,r,p in cl['frames']:
  if t<dd-1e-5:keypose(1+(tt+t)*fps,r,p,pr,off+progress(name,t))
 if name in ('start_to_walk','walk','walk_to_rest'):off+=cl['travel']
 tt+=dd
linear(ac);S.frame_start=1;S.frame_end=round(tt*fps);S.render.fps=24
def solid(n,col):
 m=bpy.data.materials.new(n);m.diffuse_color=(*col,1);m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*col,1);return m
def cube(n,loc,dimensions,ma):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=n;o.dimensions=dimensions;o.data.materials.append(ma);stage.objects.link(o)
 for col in list(o.users_collection):
  if col!=stage:col.objects.unlink(o)
slate=solid('ink-grey limestone',(.075,.104,.116));rim=solid('weathered brass',(.31,.22,.11));grout=solid('recessed course lines',(.04,.053,.054));cube('Stage • long flat stone',(0,-1.2,-.12),(14,13,.24),slate)
for i in range(-5,5):cube('floor • half-block datum '+str(i),(0,i*.5,-.001),(3.8,.009,.005),grout)
for i in range(-3,4):cube('half-stud trim '+str(i),(i*.5,-1.1,-.002),(.007,5,.004),grout)
for x in [-1.62,1.62]:cube('brass ground edge',(x,-1.05,.001),(.016,5.25,.004),rim)
cam=bpy.data.cameras.new('Orthographic review');co=bpy.data.objects.new('Review camera',cam);stage.objects.link(co);S.camera=co;cam.type='ORTHO';cam.ortho_scale=3.12
for i in range(1,S.frame_end+1):
 tm=(i-1)/fps;base=dy=0
 for nm,dd in sections:
  if tm<base+dd:dy+=progress(nm,tm-base)/16;break
  dy+=(clips[nm]['travel'] if nm in ('start_to_walk','walk','walk_to_rest') else 0)/16;base+=dd
 ma=min(1,max(0,(tm-5)/.9));ma=ma*ma*(3-2*ma);ang=math.radians(26+3*ma);target=Vector((0,-dy,.96+ma*.04));co.location=target+Vector((math.sin(ang)*4,-math.cos(ang)*4,.65));co.rotation_euler=(target-co.location).to_track_quat('-Z','Y').to_euler();co.keyframe_insert('location',frame=i);co.keyframe_insert('rotation_euler',frame=i)
S.render.engine='BLENDER_WORKBENCH';S.display.shading.light='STUDIO';S.display.shading.color_type='TEXTURE';S.display.shading.studio_light='paint.sl';S.display.shading.show_shadows=False;S.display.shading.show_cavity=False;S.display.shading.background_type='VIEWPORT';S.display.shading.background_color=(.07,.091,.108);S.display.shading.show_specular_highlight=False;S.display.render_aa='OFF';S.render.resolution_x=960;S.render.resolution_y=720;S.render.resolution_percentage=100;S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.view_settings.view_transform='Standard';S.view_settings.exposure=.65;S.frame_set(1)
for ar in bpy.context.screen.areas:
 if ar.type=='VIEW_3D':
  sp=ar.spaces.active;sp.shading.color_type='TEXTURE';sp.shading.light='STUDIO';sp.overlay.show_overlays=False;sp.region_3d.view_perspective='CAMERA'
rig.select_set(True);bpy.context.view_layer.objects.active=rig
for nm,fr in [('idle',1),('start',31),('walk',49),('plant and stop',103),('inspect the welt',122),('buff the heel',211)]:S.timeline_markers.new(nm,frame=fr)
S['review_type']='Blender source preview. No Minecraft runtime integration.';note=bpy.data.texts.new('READ ME · NPC 003');note.write('Ruta, Tidewatch cordwainer. Six named Actions for the humanoid_v1 rig; 00 is a non-game review action, with root travel. The cameras, floor courses and review stand are not part of the NPC.');bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'ruta-cobbler.blend'),compress=True);print('READY',S.frame_end)
