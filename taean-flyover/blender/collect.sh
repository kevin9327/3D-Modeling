#!/usr/bin/env bash
# Pull rendered chunks from the branch into the local frame folder; finish when all 240 frames exist.
cd "$(dirname "$0")/.."
BR=claude/dreamy-goodall-d95qpi; FR=build/bl_final_9x16; mkdir -p build/chunks build/chunk_tmp
while true; do
  git fetch -q origin "$BR" 2>/dev/null
  for f in $(git ls-tree --name-only FETCH_HEAD chunks/ 2>/dev/null); do
    b=$(basename "$f"); [ -f "build/chunks/$b" ] && continue
    git show "FETCH_HEAD:taean-flyover/$f" > "build/chunks/$b" 2>/dev/null || git show "FETCH_HEAD:$f" > "build/chunks/$b"
    S=$(echo "$b" | sed -E 's/c0*([0-9]+)_.*/\1/')
    rm -f build/chunk_tmp/*; ffmpeg -v error -i "build/chunks/$b" -start_number "$S" -pix_fmt rgb24 build/chunk_tmp/f%04d.png
    for p in build/chunk_tmp/*.png; do [ -f "$FR/$(basename "$p")" ] || mv "$p" "$FR/"; done
    echo "$(date +%T) got $b"
  done
  n=0; for i in $(seq 1 240); do [ -f "$FR/$(printf f%04d.png "$i")" ] && n=$((n+1)); done
  echo "$(date +%T) frames $n/240"
  if [ "$n" -ge 240 ]; then
    pkill -f "build.py --w 720 --h 1280" || true
    python3 blender/finish.py "$FR" build/pins_9x16.json out/taean_jinsan_blender_9x16.mp4 1080 1920 && echo COLLECT_DONE
    exit 0
  fi
  sleep 30
done
