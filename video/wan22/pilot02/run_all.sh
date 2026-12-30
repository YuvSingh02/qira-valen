#!/usr/bin/env bash
# Pilot 02 from launch to scores without idle time: training with backup beside it, a time guard, then the overfitting test. run_all.sh  (needs APPROVED=yes)
set -uo pipefail
export PYTHONDONTWRITEBYTECODE=1 HF_HUB_DISABLE_PROGRESS_BARS=1; Q=/workspace/qira-valen/video/wan22/pilot02; W=/workspace; N=$W/qira-wan02/output/qira_v2_wan22_pilot02; cd $W
date -u +"RUN_START %F %T"; mkdir -p $N
nvidia-smi --query-gpu=timestamp,memory.used,temperature.gpu --format=csv,noheader -l 10 > wan02_gpu.csv & gpu=$!
(sleep 14400; pgrep -f "run_wan.py .*pilot02/train.yaml" > /dev/null && { echo "GUARD: 240 minutes reached, stopping training"; pkill -INT -f "run_wan.py .*pilot02/train.yaml"; }) & guard=$!
(sleep 40; /venv/main/bin/python $Q/backup.py > wan02_backup.log 2>&1) & bak=$!
bash $Q/launch.sh > wan02_launch.log 2>&1; date -u +"TRAIN_END %T exit $?"; kill $guard 2>/dev/null; sleep 5
facev/bin/python $Q/previews.py 2>/dev/null
steps=""; for s in 500 1000 1500 2000 2500; do [ -f $N/qira_v2_wan22_pilot02_$(printf %09d $s)_low_noise.safetensors ] && steps="$steps $s"; done; [ -f $N/qira_v2_wan22_pilot02_low_noise.safetensors ] && steps="$steps 3000"
echo "TESTING$steps"; [ -n "$steps" ] || exit 1
setsid bash $Q/server.sh > wan02_server.log 2>&1 & until curl -s -o /dev/null 127.0.0.1:8399/system_stats; do sleep 1; done
python3 $Q/eval_pilot02.py $steps > wan02_eval2.log 2>&1; tail -1 wan02_eval2.log; date -u +"EVAL_END %T"
(cd acfs-env/ai-toolkit && venv/bin/python $Q/score_copy.py) 2>&1 | tail -1; facev/bin/python $Q/score_pilot02.py 2>/dev/null
kill $gpu; date -u +"ALL_DONE %T"
