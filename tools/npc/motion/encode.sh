#!/usr/bin/env bash
# D-R03. One Minecraft frame sequence, two playback clocks. No generated in-betweens.
set -euo pipefail
frames=${1:?Pass the frames directory from a full npc-motion capture}
out=${2:-docs/handoff/npc/motion}
mkdir -p "$out"
python - "$frames" <<'PY'
from pathlib import Path
import sys
images = sorted(f.name for f in Path(sys.argv[1]).glob('*.png'))
if images != ['%05d.png' % n for n in range(14*96)]:
    sys.exit('Expected continuous samples 00000.png through 01343.png')
PY
options=(-c:v libx264 -preset veryfast -crf 16 -pix_fmt yuv420p -movflags +faststart -an)
ffmpeg -v error -n -framerate 96 -i "$frames/%05d.png" \
    -filter_complex "[0:v]split=2[a][b];[a]select='not(mod(n,2))',setpts=N/(48*TB)[real];[b]setpts=N/(24*TB)[slow]" \
    -map '[real]' -r 48 -g 48 "${options[@]}" "$out/last-round-1x.mp4" \
    -map '[slow]' -r 24 -g 24 "${options[@]}" "$out/last-round-025x.mp4"
for file in "$out"/last-round-*.mp4; do
    ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate,nb_frames,duration "$file"
done
