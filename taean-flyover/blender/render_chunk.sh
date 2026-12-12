#!/usr/bin/env bash
# Render one frame range of the 9:16 Blender shot on a separate machine and push it as a
# near-lossless video chunk:   bash taean-flyover/blender/render_chunk.sh <first> <last>
set -euo pipefail
S=$1; E=$2
cd "$(dirname "$0")/.."
BR=claude/dreamy-goodall-d95qpi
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
cp "$OUT" /tmp/chunk.mp4
for i in $(seq 1 10); do   # commit on top of the current remote tip each try (works from a detached/shallow checkout)
  git fetch -q origin "$BR"
  git checkout -q --detach -f FETCH_HEAD
  mkdir -p chunks; cp /tmp/chunk.mp4 "$OUT"
  git add "$OUT"
  git -c user.name="render-worker" -c user.email="noreply@anthropic.com" commit -q -m "Render chunk frames $S-$E"
  if git push -q origin "HEAD:refs/heads/$BR"; then echo "PUSHED $OUT"; exit 0; fi
  sleep $((RANDOM % 8 + 2))
done
echo "PUSH FAILED"; exit 1
