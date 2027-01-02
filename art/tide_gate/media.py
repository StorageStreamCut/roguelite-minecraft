"""Package real client captures, without compositing, interpolation, audio or added overlays."""
import argparse
from hashlib import sha256
from pathlib import Path
import re
import struct
import subprocess as sp

import imageio_ffmpeg as ff

ROOT = Path(__file__).resolve().parents[2] / "build/QA-B02"
FFMPEG = ff.get_ffmpeg_exe()
ANGLES = {
    "plain": ("front", "west", "stairs", "marker", "side", "return"),
    "noon": ("front", "relief", "high", "hall"),
}


def session(name):
    if not re.fullmatch(r"[a-z0-9-]+", name):
        raise ValueError(name)
    return ROOT / ("view-" + name)


def encode(source, output, *options):
    output.parent.mkdir(exist_ok=True, parents=True)
    sp.run([FFMPEG, "-hide_banner", "-nostdin", "-loglevel", "error", "-n", "-xerror",
            "-threads", "3", "-i", str(source), *options, "-pix_fmt", "yuv420p",
            "-map_metadata", "-1", "-an", str(output)], check=True)
    print(sha256(output.read_bytes()).hexdigest(), " " + output.name, output.stat().st_size)


def stills(profile, name):
    home = session(name)
    for angle in ANGLES[profile]:
        source = home / (angle + ".png")
        if struct.unpack(">II",source.read_bytes()[16:24]) != (1600, 900):
            raise ValueError("Wrong size " + source.name)
        output = ROOT / "frames" / f"{profile}-{angle}.webp"
        encode(source, output, "-vf", "scale=1120:630:flags=lanczos", "-frames:v", "1",
               "-c:v", "libwebp", "-quality", "85", "-compression_level", "5")


def movie(profile, name, scale):
    label = "1x" if scale == 1 else "0.25x"
    output = ROOT / "release" / f"tidewatch-{profile}-{label}.mp4"
    source = session(name) / "source.mp4"
    encode(source, output, "-c:v", "libx264", "-threads", "3", "-preset", "medium",
           "-crf", "26", "-movflags", "+faststart")
    # Decode the entire final file and count actual frames. Do not repair corrupt takes.
    run = sp.run([FFMPEG, "-hide_banner", "-nostdin", "-xerror", "-threads", "3",
                  "-i", str(output), "-progress", "pipe:1", "-nostats", "-f", "null", "-"],
                 check=True, capture_output=True, text=True, encoding="utf-8", errors="replace")
    frames = int(re.findall(r"^frame=(\d+)", run.stdout, re.M)[-1])
    if frames != 480*scale or "Audio:" in run.stderr or not re.search(
            r"Video: h264.*yuv420p.*1280x720.*30 fps",run.stderr):
        raise ValueError("Check movie " + output.name)
    print("PASS", output.name, "H.264 720p30, frames", frames)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("profile", choices=ANGLES)
    cli.add_argument("name")
    cli.add_argument("--movie", type=int, choices=[1,4], help="1 = 20 TPS, 4 = 5 TPS")
    args = cli.parse_args()
    if args.movie:
        movie(args.profile, args.name, args.movie)
    else:
        stills(args.profile, args.name)
