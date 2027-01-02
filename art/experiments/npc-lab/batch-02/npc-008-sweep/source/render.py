"""Actual Blender Workbench frame renderer. External time maps exactly one source frame per 1/24 s."""
import bpy,math,os
from pathlib import Path
from mathutils import Vector
w=Path(os.environ['NPC008_WORK']).resolve()
rd=w/'review_frames';rd.mkdir(exist_ok=True)
s=bpy.context.scene;rig=bpy.data.objects['NPC-008 | Ivo'];cam=s.camera
s.render.threads_mode='FIXED';s.render.threads=1
s.render.engine='BLENDER_WORKBENCH';s.display.render_aa='FXAA'
s.render.resolution_x=768;s.render.resolution_y=576;s.render.resolution_percentage=100
s.display.shading.studio_light='paint.sl';s.display.shading.show_shadows=True
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.compression=8
def view(pos,target,size):
 cam.location=pos;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
 cam.data.ortho_scale=size
n=0
def segment(name, action, frames, setup):
 global n
 rig.animation_data.action=bpy.data.actions['008 | '+action]
 for j in range(frames):
  n+=1
  dst=rd/f'{n:04d}.png'
  if dst.exists() and dst.stat().st_size>10000:continue
  rig.location=(0,0,0)
  setup(j)
  bpy.context.view_layer.update()
  s.render.filepath=str(dst);bpy.ops.render.render(write_still=True)
  if n%12==0:print('NPC008 PROGRESS',n,406,flush=True)
def idle(j):
 s.frame_set(j+1)
 view((2.3,-5.7,1.96),(0,0,.98),3.00)
def walk(j):
 s.frame_set(j%26+1)
 # D walk is local in-place. Apply external world path exactly once for this review.
 dy=-12.8*(j/26)/16;rig.location.y=dy
 view((5.0,dy-1.42,1.5),(0,dy,.98),3.03)
def passage(j):
 s.frame_set(j+1)
 # Fixed camera and ground joints make planted foot travel and start/stop readable.
 view((5.4,-1.27,1.68),(0,-1.27,.98),4.47)
def sight(j):
 s.frame_set(j+1)
 view((2.50,-5.7,1.92),(0,0,.98),3.00)
def brush(j):
 s.frame_set(j+1)
 view((-2.5,-5.7,1.92),(0,0,.98),3.00)
segment('Idle','idle',72,idle)
segment('Walk','walk',52,walk)
segment('Start and stop','passage',120,passage)
segment('Sight flue','sight_flue',80,sight)
segment('Check brush','test_brush',82,brush)
print('COMPLETE',n,flush=True)
