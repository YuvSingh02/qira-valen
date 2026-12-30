#!/usr/bin/env bash
# drive.sh ID,ID : movement clips
cd /workspace/sg; export HOME=/workspace/sg/home; for i in ${1//,/ }; do ./venv/bin/python w_shots.py $i drive > reel/$i.log 2>&1 </dev/null; ffmpeg -y -loglevel error -framerate 30 -i reel/drive/$i/%04d.png -vf scale=out_color_matrix=bt709:out_range=tv -c:v libx264 -crf 8 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 reel/$i.mp4 </dev/null; echo "DRV $i $(ls reel/drive/$i | wc -l) $(date +%T)"; done
