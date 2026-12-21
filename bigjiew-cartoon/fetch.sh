#!/bin/bash
# fetch.sh NN URL : save a finished Higgsfield image as img/NN.png
mkdir -p "$(dirname $0)/img" && curl -sSfL -o "$(dirname $0)/img/$1.png" "$2" && echo "saved $1"
