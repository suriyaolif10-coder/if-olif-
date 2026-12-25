#!/bin/bash
# garuda.mp4 + outro.mp4 -> garuda_final.mp4 (phone-sized)
cd "$(dirname "$0")"; ffmpeg -v error -y -i garuda.mp4 -i outro.mp4 -filter_complex "[0:v][0:a][1:v][1:a]concat=n=2:v=1:a=1[v][a]" -map "[v]" -map "[a]" -c:v libx264 -preset veryfast -crf 25 -maxrate 4M -bufsize 8M -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart garuda_final.mp4
