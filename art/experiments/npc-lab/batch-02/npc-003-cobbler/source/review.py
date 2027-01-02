import bpy,json,math,sys
from pathlib import Path
from mathutils import Vector
W=Path(__file__).resolve().parent;OUT=(W/'../../repo/art/experiments/npc-lab/batch-02/npc-003-cobbler').resolve();S=bpy.context.scene
F=W/'frames';F.mkdir(exist_ok=True);S.render.image_settings.file_format='JPEG';S.render.image_settings.quality=93;S.render.threads_mode='FIXED';S.render.threads=1
# Exact straight orthographic views of the neutral work-ready posture. Same lens for all.
orig=S.camera;ca=orig.copy();ca.data=orig.data.copy();ca.animation_data_clear();S.collection.objects.link(ca);S.camera=ca
S.frame_set(1);ss=S.render;ss.resolution_x=480;ss.resolution_y=640;ca.data.ortho_scale=2.24
for angle,name in [(0,'front'),(90,'side'),(180,'rear')]:
 a=math.radians(angle);v=Vector((0,0,.91));ca.location=v+Vector((4*math.sin(a),-4*math.cos(a),.12));ca.rotation_euler=(v-ca.location).to_track_quat('-Z','Y').to_euler();ss.filepath=str(W/(name+'.jpg'));bpy.ops.render.render(write_still=True)
bpy.data.objects.remove(ca,do_unlink=True);S.camera=orig;ss.resolution_x=960;ss.resolution_y=720;ss.filepath=str(F/'cob-');ss.image_settings.quality=90
bpy.ops.render.render(animation=True);print('Rendered',S.frame_end)
