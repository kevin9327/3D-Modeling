#!/usr/bin/env bash
# Photoreal cut: satellite zoom (A) -> real drone photo parallax (B), crossfaded and graded.
# usage: real/make_video.sh <w> <h> <out.mp4>
set -euo pipefail
cd "$(dirname "$0")/.."
W=$1; H=$2; OUT=$3; T=build/real_$W
mkdir -p "$T"
PAGE="real/index.html?shot=A" node render.mjs "$W" "$H" "$T/A.mp4" 30
PAGE="real/index.html?shot=B" node render.mjs "$W" "$H" "$T/B.mp4" 30
GRADE="eq=contrast=1.06:saturation=1.1:gamma=0.97,colorbalance=rs=0.02:bs=-0.02:rh=0.03:bh=-0.03,vignette=PI/5.5,noise=alls=3:allf=t"
ffmpeg -v error -y -i "$T/A.mp4" -i "$T/B.mp4" -filter_complex \
  "[0:v][1:v]xfade=transition=fade:duration=0.8:offset=7.2,${GRADE},format=yuv420p[v]" \
  -map "[v]" -c:v libx264 -preset slow -crf 19 -maxrate 14M -bufsize 28M -movflags +faststart "$OUT"
echo "done $OUT"
