set -eu
d="$PWD"
# All playback frames are native Blender output. The slow cut re-times those same frames.
ffmpeg -v error -hide_banner -threads 1 -filter_complex_threads 1 -framerate 24 -start_number 1 -i "$d/frames/p-%04d.jpg" -loop 1 -framerate 24 -i "$d/card-1x.png" -filter_complex "[1:v][0:v]overlay=0:0:shortest=0:format=auto,format=yuv420p[o]" -map '[o]' -frames:v 258 -c:v libx264 -threads 1 -preset fast -crf 20 -movflags +faststart -y "$d/NPC-005-Glassblower-1x.mp4"
ffmpeg -v error -hide_banner -threads 1 -filter_complex_threads 1 -framerate 6 -start_number 1 -i "$d/frames/p-%04d.jpg" -loop 1 -framerate 6 -i "$d/card-025x.png" -filter_complex "[1:v][0:v]overlay=0:0:shortest=0:format=auto,format=yuv420p[o]" -map '[o]' -t 43 -r 24 -c:v libx264 -threads 1 -preset fast -crf 21 -movflags +faststart -y "$d/NPC-005-Glassblower-025x.mp4"
