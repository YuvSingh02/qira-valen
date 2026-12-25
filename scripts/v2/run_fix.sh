#!/usr/bin/env bash
# run_fix.sh ROW...   queued behind a running batch with a lock; log in dataset/fix10/run.log
L=/workspace/qira_v2/dataset/fix10; mkdir -p $L; cd /workspace/qira-valen; git pull -q
nohup flock $L/lock /workspace/acfs-env/ComfyUI/venv/bin/python scripts/v2/dataset_fix.py "$@" >> $L/run.log 2>&1 &
