#!/bin/bash
# render every scene (2D canvas, fast), mux each with its mix, then join the film
set -e; D=$(cd $(dirname $0) && pwd); cd ~/lemo-opuscar
for S in ${@:-S01 S02 S03 S04 S05 S06 S07 S08}; do
  node $D/mix.mjs $S
  node core/render/video.mjs $D --fps 30 --workers 3 --q "scene=$S" --out $D/out/v_$S.mp4 2>&1 | grep -vE "^\[note\]" | tail -2
  ffmpeg -v error -y -i $D/out/v_$S.mp4 -i $D/out/mix_$S.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest $D/out/$S.mp4
  echo "done $S"
done
