#!/usr/bin/env bash
# run_fix.sh ROW...   waits for a running batch, then starts detached; log in dataset/fix10/run.log
L=/workspace/qira_v2/dataset/fix10; mkdir -p $L; cd /workspace/qira-valen
nohup bash -c 'while pgrep -f "[d]ataset_fix.py" >/dev/null; do sleep 2; done; git pull -q; /workspace/acfs-env/ComfyUI/venv/bin/python scripts/v2/dataset_fix.py "$@"' _ "$@" >> $L/run.log 2>&1 &
