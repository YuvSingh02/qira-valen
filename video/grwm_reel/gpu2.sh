#!/usr/bin/env bash
# both previews with Wan Animate 2; run.py stops at USD 0.40
cd /workspace; V=/workspace/qira-valen/video; W=/workspace/wa2; now(){ echo "== $1 $(( $(date +%s) - $(cat $W/t7) )) s"; }
pkill -f "port 8388"; sleep 2; ( setsid nohup bash $V/wan_animate2/server.sh > $W/grwm/server.log 2>&1 < /dev/null & ); until curl -s localhost:8402/system_stats >/dev/null; do sleep 1; done; now wan_up
python3 -B $V/wan_animate2/run.py $V/grwm_reel/w_sway.json; now sway; python3 -B $V/wan_animate2/run.py $V/grwm_reel/w_turn.json; now turn; echo GPU2_DONE
