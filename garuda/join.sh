#!/bin/bash
# parts (motion.py seg ...) + outro.mp4 + audio/mix.wav -> garuda_isan_1x1.mp4
cd "$(dirname "$0")"; for k in 0 1 2 3 4 5 6 7; do echo "file part_$k.mp4"; done > parts.txt
ffmpeg -v error -y -f concat -safe 0 -i parts.txt -i outro.mp4 -i audio/mix.wav -filter_complex "[0:v][1:v]concat=n=2:v=1:a=0[v];[2:a]loudnorm=I=-15:TP=-1.5[a]" -map "[v]" -map "[a]" -c:v libx264 -preset faster -crf 22 -maxrate 4M -bufsize 8M -pix_fmt yuv420p -ar 48000 -c:a aac -b:a 192k -movflags +faststart garuda_isan_1x1.mp4; rm parts.txt
