#!/usr/bin/env bash
# stageB_full.sh [smirk] : full-size run after the low-resolution gate. Section 1, second start photo, section 2, join, finishing, 60 FPS, checks.
cd /workspace/sg; export HOME=/workspace/sg/home; V=/workspace/qira-valen/video/wan_animate2; P="/workspace/facev/bin/python -B"; W=/workspace/wa2
C="-c:v libx264 -preset slow -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart"; X="scale=out_color_matrix=bt709:out_range=tv"; now(){ echo "== $1 $(( $(date +%s) - $(cat $W/t6) )) s"; }
until grep -q LAYER_OK lay10b.log; do sleep 1; done
S=g2.blend; [ "$1" = smirk ] && S=g2s.blend; ./venv/bin/python render_time.py $S ten720 0 30 300 720x1280 40 $(seq -s, 257 299) > ten720c.log 2>&1 </dev/null; ls ten720 | wc -l
ffmpeg -y -loglevel error -framerate 30 -i ten720/%04d.png -vf $X $C -crf 8 out10/driver720.mp4 </dev/null; now driver
cd /workspace; python3 -B $V/run.py b_part1_720.json || exit 1; now part1
O=$W/base/output; $P $V/keys_same.py $W/ten_fin $O/b_part1_720 $W/keys_b1.json 2,20,30,40,50,60,70,80,90,105,114,125,140,147
$P $V/finish10.py $O/b_part1_720 $W/b1_fin $W/keys_b1.json sg/lay10b 30 | tail -2; now finish1
$P $V/photo_b720.py $W/start/photo_b_480.png $W/finf/f_00150_.png $W/b1_fin/f_00148_.png $W/start/photo_b_720.png; now photo_b
python3 -B $V/run.py b_part2_720.json || exit 1; now part2
$P $V/join.py $O/b_part1_720 148 $O/b_part2_720 300 $W/b_raw; now join
$P $V/keys_same.py $W/ten_fin $W/b_raw $W/keys_b.json 2,20,30,40,50,60,70,80,90,105,114,125,140,150,165,180,202,214,232,252,275,290
$P $V/finish10.py $W/b_raw $W/b_fin $W/keys_b.json sg/lay10b 30 | tail -2; now finish; echo FULL_DONE
