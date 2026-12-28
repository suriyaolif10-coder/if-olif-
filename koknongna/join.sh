#!/bin/bash
# join.sh PARTS_DIR OUT : join the rendered parts, the logo card and the sound (sign-off sound = last 4.5 s of ../garuda/audio/mix.wav)
T=$1; (for i in $(seq -w 0 11); do echo "file '$T/p$i.mp4'"; done; echo "file '$T/outro.mp4'") > $T/l.txt
ffmpeg -v error -y -f concat -safe 0 -i $T/l.txt -i audio/mix.wav -sseof -4.5 -i ../garuda/audio/mix.wav -filter_complex "[1:a]aresample=44100,aformat=channel_layouts=stereo[a];[2:a]aresample=44100,aformat=channel_layouts=stereo,volume=0.85[b];[a][b]concat=n=2:v=0:a=1,loudnorm=I=-14:TP=-1.5:LRA=9,aresample=44100,alimiter=limit=0.8:level=0[s]" -map 0:v -map "[s]" -c:v libx264 -preset fast -crf 22 -maxrate 6000k -bufsize 12000k -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart $2
