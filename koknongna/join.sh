#!/bin/bash
# join.sh PARTS_DIR OUT : join the rendered parts and add the sound
T=$1; for i in $(seq -w 0 11); do echo "file '$T/p$i.mp4'"; done > $T/l.txt
ffmpeg -v error -y -f concat -safe 0 -i $T/l.txt -i audio/mix.wav -map 0:v -map 1:a -af "loudnorm=I=-14:TP=-1.5:LRA=9,aresample=44100,alimiter=limit=0.8:level=0" -c:v libx264 -preset fast -crf 22 -maxrate 6000k -bufsize 12000k -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart $2
