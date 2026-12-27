#!/bin/bash
# final.sh : overlay in 4 parallel parts, sound, mux -> $LF_WORK/final.mp4   (serve.js must be running, base.mp4 ready)
set -e; cd "$(dirname "$0")"; W=${LF_WORK:?}; N=11918; Q=2980; mkdir -p "$W/part"; pids=()
for i in 0 1 2 3; do e=$(( (i+1)*Q )); [ $i = 3 ] && e=$N; node render.js $((i*Q)) $e "$W/part/$i.mp4" & pids+=($!); done
for p in "${pids[@]}"; do wait $p; done
python3 mix.py "$W/mix.wav"
printf "file '%s'\n" "$W"/part/{0,1,2,3}.mp4 > "$W/parts.txt"
ffmpeg -v error -y -f concat -safe 0 -i "$W/parts.txt" -i "$W/mix.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -movflags +faststart "$W/final.mp4"
ffprobe -v error -count_packets -show_entries stream=codec_type,nb_read_packets,duration -of csv=p=0 "$W/final.mp4"; ls -la "$W/final.mp4"
# delivery copy under 100 MB: ffmpeg two-pass, -b:v 1720k -maxrate 6M -bufsize 12M, aac 160k -> ../output/
