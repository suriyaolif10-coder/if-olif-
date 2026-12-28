#!/bin/bash
# render 4 parts at a time, join, add the sign-off and the sound  (join.sh DIR reuse = only join the parts already in DIR)
cd "$(dirname "$0")"; T=${1:?work dir}; mkdir -p $T; D=$(python3 timeline.py | tail -1); N=16
[ -n "$2" ] || python3 - $D $N <<'P' | xargs -P 4 -L 1 sh -c 'python3 film.py seg $1 $2 '"$T"'/p$0.mp4'
import sys
d,n=float(sys.argv[1]),int(sys.argv[2]); c=[round(d*30*i/n)/30 for i in range(n+1)]
for i in range(n): print(f'{i:02d}',c[i],c[i+1])
P
for i in $(seq -w 0 $((N-1))); do echo "file '$T/p$i.mp4'"; done > $T/l.txt
ffmpeg -v error -y -f concat -safe 0 -i $T/l.txt -i ../garuda/outro.mp4 -i audio/mix.wav -filter_complex "[0:v]fps=30,setsar=1[a];[1:v]fps=30,scale=1080:1080,setsar=1,format=yuv420p[b];[a][b]concat=n=2:v=1:a=0[v];[2:a]loudnorm=I=-14:TP=-1.5:LRA=9,aresample=44100,alimiter=limit=0.8:level=0[s]" -map "[v]" -map "[s]" -c:v libx264 -preset fast -crf 25 -maxrate 3500k -bufsize 7000k -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart taksin.mp4
