#!/usr/bin/env bash
# clock starts here: start photos with Krea and both movement clips with Blender at the same time
cd /workspace/sg; export HOME=/workspace/sg/home; W=/workspace/wa2; date +%s > $W/t7; now(){ echo "== $1 $(( $(date +%s) - $(cat $W/t7) )) s"; }
C="-c:v libx264 -crf 8 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709"; X="scale=out_color_matrix=bt709:out_range=tv"
( COMFY=/workspace/acfs-env/ComfyUI PORT=8388 LOG=$W/grwm bash /workspace/acfs/scripts/setup/start_comfyui.sh > $W/grwm/krea_start.log 2>&1 ) & 
./venv/bin/python w_set.py w_turn.blend 1 w_set.png 864x1536 48 | grep _OK; now set
until curl -s localhost:8388/system_stats >/dev/null; do sleep 1; done; now krea_up
( /workspace/facev/bin/python -B /workspace/qira-valen/video/grwm_reel/start_w.py 1; now photos ) &
P=$!; for m in sway:81 turn:113; do n=${m%%:*}; ./venv/bin/python render_time.py w_$n.blend w_$n 0 30 ${m##*:} 576x1024 24 > w_$n.log 2>&1 </dev/null; ffmpeg -y -loglevel error -framerate 30 -i w_$n/%04d.png -vf $X $C w_$n.mp4 </dev/null; now $n; done; wait $P; echo GPU1_DONE
