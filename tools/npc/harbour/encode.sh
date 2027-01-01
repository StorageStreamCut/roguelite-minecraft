#!/usr/bin/env bash
# One client capture. No generated frames and no change of the game's tick rate.
set -euo pipefail
frames=${1:?Pass the frames directory from a full npc-harbour capture}
out=${2:-docs/handoff/npc/harbour}
mkdir -p "$out"
python3 - "$frames" <<'PY'
from pathlib import Path
import sys
files=sorted(Path(sys.argv[1]).glob('*.png'))
if [f.name for f in files]!=[f'{i:05}.png' for i in range(2544)]:
    sys.exit('Expected continuous samples 00000.png through 02543.png')
for f in files:
    with f.open('rb') as stream:
        if stream.read(24)[16:]!=bytes.fromhex('00000500000002d0'):
            sys.exit(f'Expected 1280 x 720 in {f}')
PY
options=(-c:v libx264 -preset medium -crf 16 -pix_fmt yuv420p -movflags +faststart -an)
ffmpeg -v error -n -framerate 96 -i "$frames/%05d.png" \
    -filter_complex "[0:v]split=2[a][b];[a]select='not(mod(n,2))',setpts=N/(48*TB)[real];[b]setpts=N/(24*TB)[slow]" \
    -map '[real]' -r 48 -g 48 -force_key_frames 7.5,11.75,15.5,20.75 "${options[@]}" "$out/harbour-1x.mp4" \
    -map '[slow]' -r 24 -g 48 -force_key_frames 30,47,62,83 "${options[@]}" "$out/harbour-025x.mp4"
for file in "$out"/harbour-*.mp4; do
    ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate,nb_frames,duration "$file"
done
