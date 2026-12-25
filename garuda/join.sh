#!/bin/bash
cd "$(dirname "$0")"; for k in 0 1 2 3; do echo "file part_$k.mp4"; done > parts.txt
ffmpeg -v error -y -f concat -safe 0 -i parts.txt -i audio/mix.wav -map 0:v -map 1:a -c:v copy -af loudnorm=I=-15:TP=-1.5 -ar 48000 -c:a aac -b:a 192k -movflags +faststart garuda.mp4; rm parts.txt
