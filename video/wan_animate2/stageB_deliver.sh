#!/usr/bin/env bash
# stageB_deliver.sh : after the finished 30 FPS pictures (wa2/b_fin) are approved by eye: 60 FPS with RIFE, both videos, checks
cd /workspace; V=qira-valen/video/wan_animate2; P="/workspace/facev/bin/python -B"; W=/workspace/wa2
C="-c:v libx264 -preset slow -crf 14 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart"; X="scale=out_color_matrix=bt709:out_range=tv"
python3 -B $V/rife.py $W/b_fin $W/b_60 300; n=$(ls $W/b_60/*.png | wc -l); [ "$n" = 599 ] && cp $W/b_60/f_00599_.png $W/b_60/f_00600_.png
ffmpeg -y -loglevel error -framerate 30 -i $W/b_fin/f_%05d_.png -frames:v 300 -vf $X $C $W/final/Qira_10s_720x1280_30fps.mp4 </dev/null &
ffmpeg -y -loglevel error -framerate 60 -i $W/b_60/f_%05d_.png -frames:v 600 -vf $X $C $W/final/Qira_10s_720x1280_60fps.mp4 </dev/null; wait
for f in 30 60; do ffprobe -v error -show_entries stream=width,height,r_frame_rate,nb_frames,duration,color_space -of csv $W/final/Qira_10s_720x1280_${f}fps.mp4; done; ls -l $W/final/Qira_10s_720*; echo VIDEOS_OK
$P $V/rife_check.py $W/b_fin $W/b_60 $W/reviewB/rife60; $P $V/check10.py $W/b_fin 30 $W/reviewB/fin 4.93 | grep -v -i pkg_; echo DELIVER_DONE
