#!/usr/bin/env bash
# second photo batch (same boots, black band from the side), then the four remaining shots
cd /workspace; V=qira-valen/video/grwm_reel; while ! grep -q ALL1_DONE wa2/grwm/wanq.log; do sleep 1; done
pkill -f "port 8402"; sleep 3; (COMFY=/workspace/acfs-env/ComfyUI PORT=8388 LOG=/workspace/wa2/grwm setsid nohup bash /workspace/acfs/scripts/setup/start_comfyui.sh > wa2/grwm/krea_start3.log 2>&1 < /dev/null &)
facev/bin/python $V/refs.py wa2/grwm/plate/plate3_21.png s01,s11,s15,s16; rm -f wa2/grwm/matte_stop; (nohup mat/bin/python $V/matte.py birefnet-portrait > wa2/grwm/matte3.log 2>&1 &)
facev/bin/python $V/kr.py wa2/grwm/refs.json > wa2/grwm/refs3.log 2>&1; sleep 4; touch wa2/grwm/matte_stop; sleep 3; pkill -f "port 8388"; sleep 2
(setsid nohup bash qira-valen/video/wan_animate2/server.sh > wa2/grwm/server3.log 2>&1 < /dev/null &); until curl -s localhost:8402/system_stats >/dev/null; do sleep 1; done; echo WAN_AGAIN >> wa2/grwm/wanq.log
