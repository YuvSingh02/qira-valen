#!/usr/bin/env bash
# low-resolution gate before the full-size render: new grip (0 to 4.97 s in one run) and one-sided smirk (8 to 10 s)
cd /workspace/sg; export HOME=/workspace/sg/home; V=/workspace/qira-valen/video/wan_animate2
C="-c:v libx264 -crf 8 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709"; X="scale=out_color_matrix=bt709:out_range=tv"
while [ "$(grep -c RENDER_DONE ten480b.log)" -lt 1 ]; do sleep 1; done; ffmpeg -y -loglevel error -framerate 30 -i ten480b/%04d.png -vf $X $C out10/driver480b.mp4 </dev/null
python3 -B $V/run.py b_grip480.json; while [ "$(grep -c RENDER_DONE ten480b.log)" -lt 2 ]; do sleep 1; done
ffmpeg -y -loglevel error -framerate 30 -i smk480/%04d.png -vf $X $C out10/smk480.mp4 </dev/null; python3 -B $V/run.py b_smirk480.json; echo TESTS_DONE
