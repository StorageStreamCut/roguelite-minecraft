# Execute in saved Blender scene. No interaction with live game or installed profile.
import bpy,sys,os
from pathlib import Path
out=Path(os.environ['NPC005_REVIEW_DIR']).resolve();out.mkdir(parents=True,exist_ok=True)
sc=bpy.context.scene
sc.render.resolution_x=720;sc.render.resolution_y=720;sc.render.resolution_percentage=100
sc.render.image_settings.file_format='JPEG';sc.render.image_settings.color_mode='RGB';sc.render.image_settings.quality=93;sc.render.threads_mode='FIXED';sc.render.threads=1
sc.render.filepath=str(out/'p-');sc.render.use_overwrite=False;sc.render.use_placeholder=False
sc.frame_start=int(os.environ.get('NPC005_START','1'));sc.frame_end=int(os.environ.get('NPC005_END','258'))
bpy.ops.render.render(animation=True)
