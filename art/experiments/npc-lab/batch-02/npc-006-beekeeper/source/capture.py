"""Render every authored Blender frame. No interpolation or optical flow."""
import bpy,sys,os
from pathlib import Path
w=Path(os.environ["NPC_REVIEW_OUTPUT"]).resolve();s=bpy.context.scene
w.joinpath('frames').mkdir(exist_ok=True);s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=93;s.render.resolution_percentage=100;s.render.resolution_x=960;s.render.resolution_y=720;s.display.render_aa='FXAA'
for f in range(1,s.frame_end+1):
 s.frame_set(f);out=w/'frames'/f'{f:04d}.jpg';s.render.filepath=str(out);bpy.ops.render.render(write_still=True)
