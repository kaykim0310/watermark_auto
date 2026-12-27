#!/bin/bash
# make.sh n ... : render Shorts n ... -> $LF_WORK/v/<n>/final.mp4   (needs serve.js of the long form, and its pip.mp4 / pip_mask.png / pip_ring.png)
set -e; cd "$(dirname "$0")"; export NODE_PATH=$(npm root -g); W=${LF_WORK:?}/v; L=../../longform/src
for n in "$@"; do if [ -f skit$n.py ]; then python3 skit.py $n plan | head -1; node still.js $n & python3 skit.py $n; else python3 plan.py $n | head -1; node still.js $n & python3 base.py $n; fi; wait $!; done
page() { [ -f skit$1.py ] && echo "../../shorts/src/skit.html?t=t$1.json" || echo "../../shorts/src/t$1.json"; }
jobs=(); for n in "$@"; do N=$(python3 -c "import json; print(round(json.load(open('t$n.json'))['total'] * 30))"); H=$(( N / 2 )); jobs+=("0 $H $W/$n/p0.mp4 $W/$n/base.mp4 $(page $n)" "$H $N $W/$n/p1.mp4 $W/$n/base.mp4 $(page $n)"); done
printf '%s\n' "${jobs[@]}" | xargs -P 4 -L 1 node $L/render.js
for n in "$@"; do (python3 $L/mix.py $W/$n/mix.wav t$n.json sfx$n.json; printf "file '%s'\n" $W/$n/p0.mp4 $W/$n/p1.mp4 > $W/$n/parts.txt
  ffmpeg -v error -y -f concat -safe 0 -i $W/$n/parts.txt -i $W/$n/mix.wav -map 0:v -map 1:a -c:v copy -bsf:v h264_metadata=sample_aspect_ratio=1/1 -aspect 9:16 -c:a aac -b:a 192k -movflags +faststart $W/$n/final.mp4; ffprobe -v error -count_packets -show_entries stream=codec_type,nb_read_packets,duration:format=size -of csv=p=0 $W/$n/final.mp4) & done; wait
