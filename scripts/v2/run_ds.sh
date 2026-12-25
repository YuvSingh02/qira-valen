#!/usr/bin/env bash
# run_ds.sh ATTEMPT ROW...   detached dataset batch, log in /workspace/qira_v2/dataset/run.log
cd /workspace/qira-valen && git pull -q; mkdir -p /workspace/qira_v2/dataset
if [ "$1" = list ]; then /workspace/acfs-env/ComfyUI/venv/bin/python scripts/v2/dataset_gen.py list; exit; fi
nohup /workspace/acfs-env/ComfyUI/venv/bin/python scripts/v2/dataset_gen.py run "$@" >> /workspace/qira_v2/dataset/run.log 2>&1 &
