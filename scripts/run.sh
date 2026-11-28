#!/bin/bash
# run.sh name frames keys shots
mkdir -p /root/work/shots/$1
/root/tools/h48 /root/work/src/wormwood.sna $2 "$3" "$4" /root/work/shots/$1/s 5d82 5d8a 5d8b
python3 -I /root/work/scripts/scr2png.py /root/work/png/$1.png /root/work/shots/$1/s_*.scr
