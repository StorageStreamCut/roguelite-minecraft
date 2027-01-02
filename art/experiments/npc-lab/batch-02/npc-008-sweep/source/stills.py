import os,bpy
from pathlib import Path
import os
from mathutils import Vector
w=Path(os.environ['NPC008_WORK']).resolve()
r=Path(os.environ['NPC008_OUT']).resolve()
s=bpy.context.scene;rig=bpy.data.objects['NPC-008 | Ivo'];cam=s.camera
s.render.threads_mode='FIXED';s.render.threads=1
s.render.engine='BLENDER_WORKBENCH';s.display.render_aa='8'
s.render.resolution_x=720;s.render.resolution_y=720;s.render.resolution_percentage=100
s.display.shading.studio_light='paint.sl';s.display.shading.show_shadows=True
def take(name,action,frame,pos,target=(0,0,.98),size=2.36):
 rig.animation_data.action=bpy.data.actions['008 | '+action];s.frame_set(frame)
 cam.location=pos;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
 cam.data.ortho_scale=size;s.render.filepath=str(w/(name+'.png'));bpy.ops.render.render(write_still=True)
take('front','idle',1,(0,-5.7,1.66))
take('side','idle',1,(5.7,0,1.66))
take('rear','idle',1,(0,5.7,1.66))
take('sight','sight_flue',41,(2.5,-5.7,1.92))
take('brush','test_brush',42,(-2.5,-5.7,1.92))
