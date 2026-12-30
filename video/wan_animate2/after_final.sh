#!/usr/bin/env bash
# waits for the final render, then outlines, finishing, videos, checks and private backup without a pause
W=/workspace/wa2; V=/workspace/qira-valen/video/wan_animate2; P=/workspace/facev/bin/python; cd $W; t(){ echo "$1 at $(( $(date +%s) - $(cat $W/t4) )) s"; }
until grep -q "RUN_DONE\|rror\|STOPPED" runf.log; do sleep 1; done; cat runf.log; grep -q RUN_DONE runf.log || { echo NO_RUN; exit 1; }; t render
pkill -f "port 8402"; R=base/output/final_seed830101; mkdir -p review_final
$P -B $V/keys_transfer.py base/output/preview3_seed830101 fin3_check/track.json $R 150 keys_final.json; $P -B $V/finish.py $R finf keys_final.json /workspace/sg/lay4 | tail -2; t finish
C="-pix_fmt yuv420p -movflags +faststart -color_primaries bt709 -color_trc bt709 -colorspace bt709"; X="scale=out_color_matrix=bt709:out_range=tv"
ffmpeg -y -loglevel error -framerate 30 -i finf/f_%05d_.png -frames:v 150 -vf $X -c:v libx264 -crf 12 -preset slow $C final/final_720x1280_30fps.mp4
ffmpeg -y -loglevel error -i final/final_720x1280_30fps.mp4 -c:v libx264 -crf 17 -preset slow $C final/final_720x1280_30fps_web.mp4; ls -l final/final_720* | cut -c24-; sha256sum final/final_720x1280_30fps_web.mp4; ffprobe -v error -show_entries stream=nb_frames,duration,r_frame_rate,width,height -of csv final/final_720x1280_30fps_web.mp4; t VIDEO_OK
(cd $V; $P -B final_check.py $W/finf $W/$R 150 30 /workspace/sg/out_v4/driver_30fps.mp4 $W/start/start_photo4.png $W/fin3 120 $W/review_final/final 2>&1 | grep -v -i pkg_) > review_final/check.txt; t CHECK_OK
cp after.log review_final/ 2>/dev/null; /venv/main/bin/python -B $V/backup_final.py post 2>&1 | tail -1; t ALL_DONE
