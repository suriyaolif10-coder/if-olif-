#!/usr/bin/env bash
# Edits the four phone clips into one 16:9 PR clip with titles, captions, the real pledge audio and a music bed.
#   bash build.sh SIGN1.mp4 SIGN2.mp4 GROUP.mp4 PLEDGE.mp4 WORK_DIR OUT.mp4
# SIGN1/SIGN2: leaders signing (4.3 s / 8.6 s), GROUP: holding the signed pledges (7.7 s),
# PLEDGE: the whole village reciting the pledge with the banners (2:35).
set -euo pipefail
# MUSIC=0 bash build.sh ...  -> no music bed: every clip keeps its own sound at full level
MUSIC="${MUSIC:-1}"
HERE="$(cd "$(dirname "$0")" && pwd)"
S1="$1"; S2="$2"; GRP="$3"; PLG="$4"; W="$5"; OUT="$6"
mkdir -p "$W"
node "$HERE/overlays.js" "$W/ov" >/dev/null
VF="scale=1920:1080:flags=lanczos,setsar=1,fps=30,format=yuv420p"
ENC=(-c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k -ar 48000 -ac 2)

# seg NAME SRC START DUR OVERLAY OV_IN OV_OUT AUDIO_GAIN
seg() {
  local name=$1 src=$2 ss=$3 dur=$4 ov=$5 oin=$6 oout=$7 gain=$8
  local fo; fo=$(echo "$dur - $oout" | bc -l)
  [ "$MUSIC" = "0" ] && gain=1.0
  ffmpeg -v error -y -ss "$ss" -t "$dur" -i "$src" -loop 1 -t "$dur" -i "$W/ov/$ov.png" -filter_complex \
    "[0:v]$VF[v];[1:v]format=rgba,fade=in:st=$oin:d=0.4:alpha=1,fade=out:st=$fo:d=0.3:alpha=1[o];[v][o]overlay=0:0:shortest=1,format=yuv420p[vv];[0:a]aresample=48000,volume=$gain,apad,atrim=0:$dur[a]" \
    -map "[vv]" -map "[a]" -t "$dur" "${ENC[@]}" "$W/$name.mp4"
}
seg A "$PLG" 2.0   5.0  title 0.3 0   0.25   # opening title over the banners
seg B "$S1"  0     4.26 lt1   0.5 0   0.35   # leaders sign
seg C "$S2"  0     8.6  lt1   0   0.4 0.35   # group heads sign
seg D "$GRP" 0     7.7  lt2   0.6 0.4 0.35   # showing the signed pledges
seg E "$PLG" 30.9  13.2 lt3   0.5 0.4 1.0    # the pledge, real audio (starts on a pause)
seg F "$PLG" 140.0 14.8 lt4   0.6 0.4 1.0    # end of the pledge and the cheer, fists up
# closing card over a slowly zooming still of the group photo
ffmpeg -v error -y -sseof -0.5 -i "$GRP" -frames:v 1 "$W/last.png"
ffmpeg -v error -y -loop 1 -t 4.5 -i "$W/last.png" -loop 1 -t 4.5 -i "$W/ov/end.png" -f lavfi -t 4.5 -i anullsrc=r=48000:cl=stereo -filter_complex \
  "[0:v]scale=3840:2160,zoompan=z='1+0.0006*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=135:s=1920x1080:fps=30,boxblur=6[v];[1:v]format=rgba,fade=in:st=0:d=0.5:alpha=1[o];[v][o]overlay,format=yuv420p[vv]" \
  -map "[vv]" -map 2:a -t 4.5 "${ENC[@]}" "$W/G.mp4"

printf "file '%s'\n" "$W"/A.mp4 "$W"/B.mp4 "$W"/C.mp4 "$W"/D.mp4 "$W"/E.mp4 "$W"/F.mp4 "$W"/G.mp4 > "$W/list.txt"
ffmpeg -v error -y -f concat -safe 0 -i "$W/list.txt" -c copy "$W/cut.mp4"
TOTAL=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$W/cut.mp4")
if [ "$MUSIC" = "0" ]; then
  ffmpeg -v error -y -i "$W/cut.mp4" -af "loudnorm=I=-14:TP=-1.5:LRA=11" -c:v copy -c:a aac -b:a 192k -ar 48000 -movflags +faststart "$OUT"
  ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT"; exit 0
fi
node "$HERE/music.js" "$W/music.wav" "$TOTAL" >/dev/null
# music: full under the opening and the signing, ducked under the real pledge (E, F), back up for the end card
E0=25.56; F1=53.56
ffmpeg -v error -y -i "$W/cut.mp4" -i "$W/music.wav" -filter_complex \
  "[1:a]volume='if(between(t,$E0-0.6,$F1+0.4),0.22,1)':eval=frame[m];[0:a][m]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]" \
  -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -ar 48000 -movflags +faststart "$OUT"
ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT"
