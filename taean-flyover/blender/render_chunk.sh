#!/usr/bin/env bash
# Render one frame range of the 9:16 Blender shot on a separate machine and push it as a
# near-lossless video chunk:   bash taean-flyover/blender/render_chunk.sh <first> <last>
set -euo pipefail
S=$1; E=$2
cd "$(dirname "$0")/.."
BR=$(git rev-parse --abbrev-ref HEAD)
pip install -q bpy==5.3.1 numpy pillow opencv-python-headless
pip install -q torch --index-url https://download.pytorch.org/whl/cpu
pip install -q transformers
# identical textures to the main machine (deterministic): satellite tiles + AI upscale + composite
python3 prep.py
python3 real/sat_sr.py
python3 blender/make_ground_hi.py build/sat_island_sr_raw.png
python3 blender/build.py --w 720 --h 1280 --samples 20 --frames "$S-$E" --out build/frames
mkdir -p chunks
OUT=chunks/c$(printf %04d "$S")_$(printf %04d "$E").mp4
ffmpeg -v error -y -framerate 24 -start_number "$S" -i build/frames/f%04d.png -frames:v $((E - S + 1)) \
  -c:v libx264 -preset medium -crf 8 -pix_fmt yuv444p "$OUT"
git add "$OUT"
git -c user.name="render-worker" -c user.email="noreply@anthropic.com" commit -q -m "Render chunk frames $S-$E"
for i in 1 2 3 4 5 6 7 8; do
  if git push -q origin "HEAD:$BR"; then echo "PUSHED $OUT"; exit 0; fi
  sleep $((RANDOM % 10 + 3)); git pull -q --rebase origin "$BR"
done
echo "PUSH FAILED"; exit 1
