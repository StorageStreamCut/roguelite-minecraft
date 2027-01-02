import bpy,math,sys
from mathutils import Vector
from pathlib import Path
W=Path(__file__).parent.resolve();sc=bpy.context.scene;rig=next(o for o in sc.objects if o.type=='ARMATURE');cam=sc.camera
def choose(n,frame):
 for pb in rig.pose.bones:pb.location=(0,0,0);pb.rotation_mode='XYZ';pb.rotation_euler=(0,0,0)
 rig.animation_data.action=bpy.data.actions[n];sc.frame_set(frame)
def place(yaw,pitch,centre,ortho):
 y=math.radians(yaw);p=math.radians(pitch);c=Vector(centre);cam.location=c+Vector((math.sin(y)*math.cos(p),-math.cos(y)*math.cos(p),math.sin(p)))*6;cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=ortho
def rstill(dst):sc.render.filepath=str(dst);bpy.ops.render.render(write_still=True)
sc.render.resolution_x=640;sc.render.resolution_y=640;sc.render.resolution_percentage=100;sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=93;sc.display.render_aa='FXAA'
mode=sys.argv[sys.argv.index('--')+1]
if mode=='stills':
 for nm,y in [('front',0),('side',86),('back',175),('hero',-19),('action',24)]:
  choose('assess_specimen' if nm=='action' else 'idle',39 if nm=='action' else 1);place(y,5,(0,0,.95),2.22);rstill(W/(nm+'.jpg'))
else:
 sc.display.render_aa='OFF';sc.render.resolution_x=768;sc.render.resolution_y=640;sc.render.image_settings.quality=92
 frames=W/'anim';frames.mkdir(exist_ok=True);i=0
 # Native Blender poses. World translation for in-place walk is reconstructed from documented speed.
 for name,count,angle in [('idle',34,16),('walk',64,63),('assess_specimen',85,23),('arrival',98,-48)]:
  for j in range(count):
   frame=(j%32)+1 if name=='walk' else j+1;choose(name,frame);rig.location=(0,-(j/25)*.74707 if name=='walk' else 0,0)
   if name=='arrival': rootY=(rig.matrix_world@rig.pose.bones['root'].head).y
   else:rootY=rig.location.y
   place(angle,5.4,(0,rootY,.96),2.52);rstill(frames/('%04d.jpg'%i));i+=1
print('RENDERED',mode)
