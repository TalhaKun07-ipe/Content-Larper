#!/bin/bash
# seg.sh <slug> <work> [scale]: render the reel shot by shot (fresh browser per shot keeps GPU memory low), then join into picture.mp4
set -e; S=$(timeout 280 node render.mjs "$1" "$2" still 0 0.2 | sed -n 's/^> shots //p'); rm -f "$2"/still_*; T=($S); D=$(python3 -c "import json;print(json.load(open('$2/timeline.json'))['duration'])")
: > "$2/segs.txt"; for i in "${!T[@]}"; do a=${T[$i]}; b=${T[$((i+1))]:-$D}; o=seg_$(printf %02d $i).mp4
  [ -s "$2/$o" ] || OUT=$o timeout 1500 node render.mjs "$1" "$2" video "${3:-1}" "$a" "$b"; echo "file '$o'" >> "$2/segs.txt"; echo "shot $i done"; done
ffmpeg -v error -y -f concat -safe 0 -i "$2/segs.txt" -c copy "$2/picture.mp4" && rm -f "$2"/seg_*.mp4 "$2/segs.txt"
