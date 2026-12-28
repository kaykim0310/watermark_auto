#!/bin/bash
# EP=1|2|3|4 SHORT=<finished Short> LF_WORK=... ./ending.sh out.mp4 : new closing scenes joined to it (needs the long form's serve.js and pip files)
set -e; cd "$(dirname "$0")"; export EP=${EP:-1} NODE_PATH=$(npm root -g) CRF=12 EXACT=1; O=${LF_WORK:?}/v/end$EP; J=ending$EP.json; R=../../longform/src/render.js; P="../../shorts/src/ending.html?e=$J"
python3 ending.py plan; export FPS=$(python3 -c "import json; print(json.load(open('$J'))['fps'])"); N=$(python3 -c "import json; e=json.load(open('$J')); print(round((e['total']-e['cut'])*e['fps']))"); A=$((N/3)); B=$((N*2/3)); python3 ending.py sound & P1=$!; python3 ending.py old & P2=$!; python3 ending.py base; wait $P1; wait $P2
node $R 0 $A $O/n0.mp4 $O/base.mp4 "$P" & node $R $A $B $O/n1.mp4 $O/base.mp4 "$P" & node $R $B $N $O/n2.mp4 $O/base.mp4 "$P" & wait
printf "file '%s'\n" $O/n0.mp4 $O/n1.mp4 $O/n2.mp4 > $O/list.txt; ffmpeg -v error -y -f concat -safe 0 -i $O/list.txt -c copy $O/new.mp4; python3 ending.py join "$1"
