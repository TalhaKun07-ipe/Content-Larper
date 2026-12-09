#!/bin/bash
# sheet.sh <slug> <work> <t1,t2,...> <cols>x<rows> [scale] [thumb width]: contact sheet of test stills
rm -f "$2"/still_*; timeout 280 node render.mjs "$1" "$2" still "$3" "${5:-0.35}" && ffmpeg -v error -y -pattern_type glob -i "$2/still_*.jpg" -vf "scale=${6:-270}:-1,tile=$4" -frames:v 1 "$2/sheet.jpg"; rm -f "$2"/still_*
