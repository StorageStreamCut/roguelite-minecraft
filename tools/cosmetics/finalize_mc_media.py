"""Convert Minecraft 1.21.1 exhibit stills to compact WebP and batch-encode 1x/0.25x H.264 MP4s via Blender 5.2."""
from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
BLENDER = r"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
ENC_SCRIPT = ROOT / "tools/cosmetics/encode_videos.py"
MC_FRAMES = ROOT / ".tools/cosmetics/mc_run/frames"
STILLS_IN = MC_FRAMES / "_stills"
DOCS_OUT = ROOT / "docs/handoff/cosmetics"
VID_OUT = ROOT / ".tools/cosmetics/videos"


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    import sys
    only = set()
    if "--only" in sys.argv:
        raw = sys.argv[sys.argv.index("--only") + 1]
        only = {x.strip() for x in raw.split(",") if x.strip()}

    DOCS_OUT.mkdir(parents=True, exist_ok=True)
    VID_OUT.mkdir(parents=True, exist_ok=True)
    manifest = json.loads((ROOT / "docs/cosmetics/prototypes_manifest.json").read_bytes())

    # 1. Convert Minecraft stills to crisp compact WebP
    still_count = 0
    for p in manifest["prototypes"]:
        aid = p["id"]
        if only and aid not in only:
            continue
        src = STILLS_IN / f"mc_{aid}.png"
        if src.exists():
            im = Image.open(src).convert("RGB")
            im.save(DOCS_OUT / f"mc_{aid}.webp", format="WEBP", quality=86, method=6)
            still_count += 1
        else:
            print(f"MISSING STILL: {src}")
    print(f"MC STILLS CONVERTED: {still_count}")

    # 2. Encode animated clip folders (1x and 0.25x) to H.264 MP4 in .tools/cosmetics/videos/ (git-ignored!)
    sha_lines = []
    vid_meta = []
    for clip_dir in sorted(d for d in MC_FRAMES.iterdir() if d.is_dir() and d.name != "_stills" and not d.name.endswith("_still")):
        base_id = clip_dir.name.rsplit("_", 1)[0]
        mp4 = VID_OUT / f"{clip_dir.name}.mp4"
        if not only or base_id in only or not mp4.exists():
            res = subprocess.run([
                BLENDER, "--background", "--factory-startup", "--python-exit-code", "1",
                "--python", str(ENC_SCRIPT), "--", str(clip_dir), str(mp4), "30"
            ], capture_output=True, text=True)
            if res.returncode != 0:
                print(f"ENCODE FAILED {clip_dir.name}:\n{res.stderr[-400:]}")
                continue
        dig = sha256_file(mp4)
        sz = mp4.stat().st_size
        sha_lines.append(f"{dig}  {mp4.name}")
        vid_meta.append({"file": mp4.name, "bytes": sz, "sha256": dig})
        print(f"VIDEO {mp4.name:38s} {sz/1024:7.1f} KiB  {dig[:12]}")

    (DOCS_OUT / "videos.sha256").write_text("\n".join(sha_lines) + "\n", encoding="utf-8")
    (DOCS_OUT / "videos_manifest.json").write_text(json.dumps(vid_meta, indent=2), encoding="utf-8")
    total_mb = sum(v["bytes"] for v in vid_meta) / (1024 * 1024)
    print(f"\nDONE VIDEOS: {len(vid_meta)} MP4 files, {total_mb:.2f} MiB total (kept outside Git per QA-I03)")


if __name__ == "__main__":
    main()
