#!/usr/bin/env bash
# Wait for the running 9:16 render, finish it, then render + finish 16:9.
set -euo pipefail
cd "$(dirname "$0")/.."
while pgrep -f "build.py --w 720 --h 1280" >/dev/null; do sleep 20; done
python3 blender/finish.py build/bl_final_9x16 build/pins_9x16.json out/taean_jinsan_blender_9x16.mp4 1080 1920
python3 blender/build.py --w 1280 --h 720 --pins build/pins_16x9.json
python3 blender/build.py --w 1280 --h 720 --samples 20 --frames 1-240 --out build/bl_final_16x9
python3 blender/finish.py build/bl_final_16x9 build/pins_16x9.json out/taean_jinsan_blender_16x9.mp4 1920 1080
echo PIPELINE_DONE
