#!/bin/bash
# SHORT=<finished Short> LF_WORK=... ./ending.sh out.mp4 : new closing scenes joined to it (needs the long form's serve.js and pip files)
set -e; cd "$(dirname "$0")"; export NODE_PATH=$(npm root -g) FPS=24 CRF=12 EXACT=1; O=${LF_WORK:?}/v/end1; R=../../longform/src/render.js; P="../../shorts/src/ending.html?e=ending1.json"
python3 ending.py plan; N=$(python3 -c "import json; e=json.load(open('ending1.json')); print(round((e['total']-e['cut'])*24))"); A=$((N/3)); B=$((N*2/3)); python3 ending.py sound & python3 ending.py base; wait $!
node $R 0 $A $O/n0.mp4 $O/base.mp4 "$P" & node $R $A $B $O/n1.mp4 $O/base.mp4 "$P" & node $R $B $N $O/n2.mp4 $O/base.mp4 "$P" & wait
printf "file '%s'\n" $O/n0.mp4 $O/n1.mp4 $O/n2.mp4 > $O/list.txt; ffmpeg -v error -y -f concat -safe 0 -i $O/list.txt -c copy $O/new.mp4; python3 ending.py join "$1"
