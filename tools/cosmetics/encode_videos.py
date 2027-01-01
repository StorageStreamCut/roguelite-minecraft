"""Encode PNG frame sequences into crisp H.264 MP4 (1280x720, 30 fps) using Blender 5.2 built-in FFmpeg.

Usage:
  blender --background --factory-startup --python-exit-code 1 --python tools/cosmetics/encode_videos.py -- <frames_dir> <out_mp4> [fps]
"""
from __future__ import annotations

import sys
from pathlib import Path
import bpy


def encode(frames_dir: Path, out_mp4: Path, fps: int = 30):
    frames = sorted(p for p in frames_dir.iterdir() if p.suffix.lower() == ".png")
    if not frames:
        raise RuntimeError(f"No PNG frames in {frames_dir}")
    out_mp4.parent.mkdir(parents=True, exist_ok=True)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.resolution_percentage = 100
    scene.render.fps = fps
    scene.render.fps_base = 1.0
    scene.frame_start = 1
    scene.frame_end = len(frames)

    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.0

    # Blender 5.0+ requires media_type before file_format
    img_set = scene.render.image_settings
    if hasattr(img_set, "media_type"):
        img_set.media_type = "VIDEO"
    img_set.file_format = "FFMPEG" if "FFMPEG" in [i.identifier for i in img_set.bl_rna.properties["file_format"].enum_items] else "MPEG4"
    scene.render.ffmpeg.format = "MPEG4"
    scene.render.ffmpeg.codec = "H264"
    scene.render.ffmpeg.constant_rate_factor = "MEDIUM"
    scene.render.ffmpeg.ffmpeg_preset = "GOOD"
    scene.render.ffmpeg.gopsize = fps * 2
    scene.render.filepath = str(out_mp4)

    seq = scene.sequence_editor_create()
    strips = getattr(seq, "strips", None) or getattr(seq, "sequences")
    strip = strips.new_image(
        name="Frames",
        filepath=str(frames[0]),
        channel=1,
        frame_start=1,
    )
    for f in frames[1:]:
        strip.elements.append(f.name)
    strip.frame_final_duration = len(frames)

    bpy.ops.render.render(animation=True)
    print(f"ENCODED {out_mp4} ({len(frames)} frames @ {fps} fps, {out_mp4.stat().st_size} bytes)")


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:]
    fdir = Path(argv[0])
    omp4 = Path(argv[1])
    fps = int(argv[2]) if len(argv) > 2 else 30
    encode(fdir, omp4, fps)
