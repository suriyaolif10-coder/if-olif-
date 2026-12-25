#!/bin/bash
# get.sh NAME JOB_ID -> img/NAME.jpg
curl -fsS -m 60 -o "$(dirname "$0")/img/$1.jpg" "https://cdn.fuzionhub.co/video-gen-temp/users/${FUZION_UID:?}/outputs/$2.jpg?v=$(date +%s)"   # ?v= avoids a cached 404
