#!/usr/bin/env bash
# Capture the three independently authored inputs once; never bake a mixed revision.
set -euo pipefail
src="$(cd "$(dirname "$0")" && pwd)"
inshape="$(realpath "$1")"; atlas="$(realpath "$2")"; motion="$(realpath "$3")"; stage="$(realpath -m "$4")"; id="${5:-003}"
mkdir -p "$stage/inputs" "$stage/out" "$stage/private"
cp "$inshape" "$stage/inputs/shape-uv.json"; cp "$atlas" "$stage/inputs/$(basename "$atlas")"; cp "$motion" "$stage/inputs/motion.json"
a=(--shape "$stage/inputs/shape-uv.json" --atlas "$stage/inputs/$(basename "$atlas")" --motion "$stage/inputs/motion.json" --out "$stage/out" --id "$id")
export BLENDER_USER_CONFIG="$stage/private"
python "$src/rigio.py" "${a[@]}"
blender -b -t 1 --python-exit-code 17 -P "$src/build_blend.py" -- "${a[@]}" > "$stage/build.log" 2>&1
blender -b "$stage/out/npc-$id-r2.blend" -t 1 --python-exit-code 17 -P "$src/verify_source.py" -- "${a[@]}" > "$stage/verify.log" 2>&1 || { cat "$stage/verify.log"; exit 1; }
grep '^VERIFICATION' "$stage/verify.log"
(cd "$stage" && sha256sum inputs/* out/* > SHA256SUMS)
