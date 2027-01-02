"""Portable, private Blender review fixture, never added to Minecraft. Run with source .blend and -- WORK still|movie|probe."""
from pathlib import Path
import bpy,sys,math as m,json
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:];w=Path(args[0]);mode=args[1];d=json.load(open(w/'rig.json'))
sc=bpy.context.scene;rig=next(o for o in sc.objects if o.type=='ARMATURE');cam=sc.camera
S=w/'preview';S.mkdir(exist_ok=True)
# Quiet tiled yard catches the grounded sole and gives the walking speed a fixed visual reference.
def color(n,col):
 mat=bpy.data.materials.new(n);mat.diffuse_color=(*col,1);mat.use_nodes=True
 im=bpy.data.images.new(n,2,2);im.generated_color=(*col,1);im.pixels=[*col,1]*4
 node=mat.node_tree.nodes.new('ShaderNodeTexImage');node.image=im;mat.node_tree.nodes.active=node;return mat
cs=[color('Yard • stone '+str(i),c) for i,c in enumerate([(.42,.45,.43),(.46,.48,.45),(.40,.44,.42),(.47,.48,.46),(.39,.42,.41),(.45,.47,.44)])]
def pave():
 verts=[];faces=[];inds=[]
 for j in range(-10,6):
  for i in range(-7,8):
   xx=i*.80+(j%2)*.40; yy=j*.52;ix=len(verts);v=.004
   verts.extend([(xx+v,yy+v,-.011),(xx+.80-v,yy+v,-.011),(xx+.80-v,yy+.52-v,-.011),(xx+v,yy+.52-v,-.011)])
   faces.append((ix,ix+1,ix+2,ix+3));inds.append((i*3+j*5+i*j)%len(cs))
 mesh=bpy.data.meshes.new('Studio stones');mesh.from_pydata(verts,[],faces);ob=bpy.data.objects.new('Review only • fixed paving',mesh);sc.collection.objects.link(ob)
 for c in cs:mesh.materials.append(c)
 for f,n in zip(mesh.polygons,inds):f.material_index=n
pave()
sh=sc.display.shading;sh.show_shadows=True;sh.shadow_intensity=.32;sh.show_cavity=False;sh.background_type='WORLD';sc.world.color=(.145,.175,.174);sc.display.render_aa='FXAA';sc.render.resolution_percentage=100;sc.render.image_settings.file_format='PNG';sc.render.film_transparent=False
def camera(deg,y0=0,scale=2.28):
 a=m.radians(deg);t=Vector((0,y0,.92));cam.location=(3.9*m.sin(a),y0-3.9*m.cos(a),1.68);cam.rotation_euler=(t-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale
if mode=='still':
 sc.render.resolution_x=380;sc.render.resolution_y=480
 for tag,deg,clip,t in [('front',0,'idle',.4),('back',180,'idle',.4),('side',-90,'idle',.4),('reeds',-26,'inspect_reeds',1.9),('salute',19,'silent_salute',2.2),('step',-35,'walk',.36)]:
  camera(deg);rig.animation_data.action=bpy.data.actions[clip];f=t*24+1;sc.frame_set(int(f),subframe=f-int(f));sc.render.filepath=str(S/(tag+'.png'));bpy.ops.render.render(write_still=True)
else:
 # In-place actions plus one separate review root trajectory. No contact correction in the renderer.
 clips=[('idle',2.0),('start_walk',2.6),('walk',1.3),('walk',1.3),('stop_walk',2.6),('inspect_reeds',3.8),('silent_salute',4.3),('idle',1.0)]
 if mode=='probe':clips=[('walk',.35)]
 camera(-30,0,3.8);sc.render.resolution_x=728;sc.render.resolution_y=460
 hz=96;sc.render.fps=hz;sc.render.fps_base=1;an=rig.animation_data;an.action=None
 tr=an.nla_tracks.new();tr.name='Review sequence';offset=1;walktravel=0.;segments=[]
 for name,dur in clips:
  n=round(dur*hz);act=bpy.data.actions[name];strip=tr.strips.new(name,offset,act);strip.action_frame_start=1;strip.action_frame_end=1+dur*24;strip.scale=n/(dur*24);strip.frame_end=offset+n;strip.blend_type='REPLACE';strip.extrapolation='NOTHING'
  segments.append([name,(offset-1)/hz,(offset+n-1)/hz]);offset+=n
 if mode=='map':
  for strip in tr.strips:print('STRIP',strip.name,strip.frame_start,strip.frame_end,strip.action.name,strip.action_frame_start,strip.action_frame_end,strip.scale,strip.repeat)
  # Compare original pose to NLA placement from the same *.blend, without rendering.
  checks=[];keys=['head','upper_r','thigh_l','shin_r','grip_l']
  for idx,strip in enumerate(tr.strips):
   phase=.39;frame=strip.frame_start+(strip.frame_end-strip.frame_start)*phase;sc.frame_set(int(frame),subframe=frame-int(frame));p={k:rig.pose.bones[k].matrix_basis.copy() for k in keys}
   tr.mute=True;an.action=strip.action;local=strip.action_frame_start+(strip.action_frame_end-strip.action_frame_start)*phase;sc.frame_set(int(local),subframe=local-int(local));err=max(abs(p[k][i][j]-rig.pose.bones[k].matrix_basis[i][j]) for k in keys for i in range(4) for j in range(4));an.action=None;tr.mute=False;checks.append((strip.name,round(err,7)))
  print('NLA equivalence:',checks);sys.exit(0)
 # Driver callback changes only root display offset and camera, leaving Pose and NLA untouched.
 def framepre(sc):
  sec=(sc.frame_current-1)/hz;travel=0;heading=-30
  for i,(name,start,end) in enumerate(segments):
   q=min(1,max(0,(sec-start)/(end-start)))
   if name in ['start_walk','walk','stop_walk']:travel+=13.1/16*({'walk':q,'start_walk':q*q,'stop_walk':2*q-q*q}[name])
  # artist's walk is towards -Y; the space is fixed while a side-three-quarter camera tracks.
  if sec>=9.8:heading=-30+min(1,(sec-9.8)/2)*41
  rig.location.y=-travel;camera(heading,-travel+.018,3.75)
 bpy.app.handlers.frame_change_pre.append(framepre);sc.frame_start=1;sc.frame_end=offset-1
 sc.render.image_settings.file_format='FFMPEG';sc.render.ffmpeg.format='MPEG4';sc.render.ffmpeg.codec='H264';sc.render.ffmpeg.constant_rate_factor='HIGH';sc.render.ffmpeg.ffmpeg_preset='GOOD';sc.render.ffmpeg.gopsize=24;sc.render.ffmpeg.audio_codec='NONE';sc.render.filepath=str(S/(mode+'.mp4'));bpy.ops.render.render(animation=True);(S/('timing-'+mode+'.json')).write_text(json.dumps(segments))
