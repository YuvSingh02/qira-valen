#!/usr/bin/env bash
cd /workspace; V=qira-valen/video/grwm_reel; while ! grep -q ALLB1 wa2/grwm/wanqB.log; do sleep 1; done
pkill -f "port 8402"; sleep 3; (COMFY=/workspace/acfs-env/ComfyUI PORT=8388 LOG=/workspace/wa2/grwm setsid nohup bash /workspace/acfs/scripts/setup/start_comfyui.sh > wa2/grwm/krea_c.log 2>&1 < /dev/null &)
facev/bin/python $V/hipband.py; facev/bin/python $V/kr.py wa2/grwm/hip.json > wa2/grwm/hip.log 2>&1; pkill -f "port 8388"; sleep 2
(setsid nohup bash qira-valen/video/wan_animate2/server.sh > wa2/grwm/serverC.log 2>&1 < /dev/null &); until curl -s localhost:8402/system_stats >/dev/null; do sleep 1; done
python3 -B $V/wanqB.py s15,s16,h2 >> wa2/grwm/wanqB.log 2>&1; echo ALLC1 >> wa2/grwm/wanqB.log
