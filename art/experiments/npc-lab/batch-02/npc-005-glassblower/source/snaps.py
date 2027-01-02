import bpy,math
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parent
sc=bpy.context.scene
O=Path(bpy.data.filepath).parent
cam=sc.camera
sc.render.resolution_x=544;sc.render.resolution_y=640;sc.render.resolution_percentage=100
sc.frame_set(190);sc.render.filepath=str(D/'glass-check.png');bpy.ops.render.render(write_still=True)
sc.frame_set(5);cam.animation_data_clear();cam.data.animation_data_clear()
target=Vector((0,0,.90))
for label,off in [('front',(0,-6,.16)),('left',(-5.9,-.04,.13)),('back',(0,6,.16))]:
 off=Vector(off);cam.location=target+off;cam.rotation_euler=(-off).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=2.23;sc.render.filepath=str(D/(label+'.png'));bpy.ops.render.render(write_still=True)
