#!/usr/bin/env bash
# Checkpoint evaluation through the real ComfyUI editor. Training must be paused (GPU free). Ends with QIRA_EVAL_OK.
set -euo pipefail
cd /workspace/qira-valen; N=Q1r4V4l3n_krea2_v1; O=/workspace/acfs-env/ai-toolkit/output/$N; C=/workspace/acfs-env/ComfyUI; E=/workspace/qira-run/eval1; PY=$C/venv/bin/python
[ "$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits)" -lt 2000 ] || { echo "GPU busy"; exit 1; }
mkdir -p "$C/models/loras/qira" "$E"
for s in 750 1000 1250 1500; do f=${N}_$(printf %09d $s).safetensors; cp "$O/$f" "$C/models/loras/qira/$f"; cmp "$O/$f" "$C/models/loras/qira/$f"; done; echo LORAS_COPIED
COMFY=$C PORT=8388 LOG=/workspace/qira-logs bash /workspace/acfs/scripts/setup/start_comfyui.sh
$PY scripts/evaluation/build_eval.py "$E/workflows"
PWPY=/workspace/pw-venv/bin/python
$PWPY /workspace/acfs/scripts/eval/run_ui_batch.py --plan "$E/workflows/plan.json" --evidence "$E/run"
$PY scripts/evaluation/sheets.py "$E"; echo QIRA_EVAL_OK
