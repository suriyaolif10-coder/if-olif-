#!/usr/bin/env bash
# Short news report (~43 s, 16:9): the four phone clips + news-anchor voiceover (voice/raw/L01-L04.wav)
# + the real pledge audio as soundbites. No music.
#   bash news.sh SIGN1.mp4 SIGN2.mp4 GROUP.mp4 PLEDGE.mp4 WORK_DIR OUT.mp4
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
S1="$1"; S2="$2"; GRP="$3"; PLG="$4"; W="$5"; OUT="$6"
mkdir -p "$W"
node "$HERE/../overlays.js" "$W/ov" >/dev/null
VF="scale=1920:1080:flags=lanczos,setsar=1,fps=30,format=yuv420p"
ENC=(-c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k -ar 48000 -ac 2)

# seg NAME SRC START DUR OVERLAY OV_IN OV_OUT
seg() {
  local name=$1 src=$2 ss=$3 dur=$4 ov=$5 oin=$6 oout=$7
  local fo; fo=$(echo "$dur - $oout" | bc -l)
  ffmpeg -v error -y -ss "$ss" -t "$dur" -i "$src" -loop 1 -t "$dur" -i "$W/ov/$ov.png" -filter_complex \
    "[0:v]$VF[v];[1:v]format=rgba,fade=in:st=$oin:d=0.4:alpha=1,fade=out:st=$fo:d=0.3:alpha=1[o];[v][o]overlay=0:0:shortest=1,format=yuv420p[vv];[0:a]aresample=48000,apad,atrim=0:$dur[a]" \
    -map "[vv]" -map "[a]" -t "$dur" "${ENC[@]}" "$W/$name.mp4"
}
seg A "$PLG" 2.0   8.0  title 0.3 0.4   #  0.00 opening title           - L01
seg B "$S1"  0     4.26 lt1   0.4 0     #  8.00 leaders sign            - L02
seg C "$S2"  0     4.6  lt1   0   0.4   # 12.26 group heads sign
seg D "$GRP" 3.0   4.2  lt2   0.4 0.4   # 16.86 fists up, natural sound
seg E "$PLG" 30.9  10.0 lt3   3.6 0.4   # 21.06 pledge soundbite, then L03 over it
seg F "$PLG" 145.0 7.5  lt4   0.6 0.4   # 31.06 the cheer, full sound
ffmpeg -v error -y -sseof -0.5 -i "$GRP" -frames:v 1 "$W/last.png"
ffmpeg -v error -y -loop 1 -t 4.5 -i "$W/last.png" -loop 1 -t 4.5 -i "$W/ov/end.png" -f lavfi -t 4.5 -i anullsrc=r=48000:cl=stereo -filter_complex \
  "[0:v]scale=3840:2160,zoompan=z='1+0.0006*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=135:s=1920x1080:fps=30,boxblur=6[v];[1:v]format=rgba,fade=in:st=0:d=0.5:alpha=1[o];[v][o]overlay,format=yuv420p[vv]" \
  -map "[vv]" -map 2:a -t 4.5 "${ENC[@]}" "$W/G.mp4"   # 38.56 end card - L04
printf "file '%s'\n" "$W"/A.mp4 "$W"/B.mp4 "$W"/C.mp4 "$W"/D.mp4 "$W"/E.mp4 "$W"/F.mp4 "$W"/G.mp4 > "$W/list.txt"
ffmpeg -v error -y -f concat -safe 0 -i "$W/list.txt" -c copy "$W/cut.mp4"

# voice placements (seconds) and the windows where the scene sound ducks under the voice
V1=0.6; V2=8.4; V3=24.6; V4=39.0
DUCK="between(t,0.4,7.9)+between(t,8.2,15.0)+between(t,24.4,31.0)+between(t,38.8,42.3)"
ffmpeg -v error -y -i "$W/cut.mp4" -i "$HERE/voice/raw/L01.wav" -i "$HERE/voice/raw/L02.wav" -i "$HERE/voice/raw/L03.wav" -i "$HERE/voice/raw/L04.wav" -filter_complex \
  "[0:a]volume='if($DUCK,0.16,1)':eval=frame[bg];\
   [1:a]adelay=$(echo "$V1*1000" | bc)|$(echo "$V1*1000" | bc),pan=stereo|c0=c0|c1=c0[v1];\
   [2:a]adelay=$(echo "$V2*1000" | bc)|$(echo "$V2*1000" | bc),pan=stereo|c0=c0|c1=c0[v2];\
   [3:a]adelay=$(echo "$V3*1000" | bc)|$(echo "$V3*1000" | bc),pan=stereo|c0=c0|c1=c0[v3];\
   [4:a]adelay=$(echo "$V4*1000" | bc)|$(echo "$V4*1000" | bc),pan=stereo|c0=c0|c1=c0[v4];\
   [v1][v2][v3][v4]amix=inputs=4:normalize=0,volume=1.6[vo];\
   [bg][vo]amix=inputs=2:duration=first:normalize=0,afade=t=out:st=42.3:d=0.7,loudnorm=I=-14:TP=-1.5:LRA=11[a]" \
  -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -ar 48000 -movflags +faststart "$OUT"
ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT"
