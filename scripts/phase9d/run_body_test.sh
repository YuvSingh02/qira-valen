#!/usr/bin/env bash
# Exactly 3 images, once each, then proof and private backup.
set -euo pipefail
W=/workspace/p9dq_body; A=/workspace/acfs; C=/workspace/acfs-env/ComfyUI; PY=$C/venv/bin/python; mkdir -p $W/run $W/logs; cd /workspace/qira-valen; [ ! -s $W/run/results.jsonl ] || { echo "STOP: already run"; exit 1; }
$PY scripts/phase9d/body_test.py build; COMFY=$C PORT=8388 LOG=$W/logs bash $A/scripts/setup/start_comfyui.sh
/workspace/pw-venv/bin/python $A/scripts/eval/run_ui_batch.py --plan $W/plan.json --evidence $W/run
echo "lora key not loaded: $(cat $W/logs/comfy_start_*.log | grep -c 'lora key not loaded' || true)"; $PY scripts/phase9d/body_test.py post
/venv/main/bin/python3 scripts/backup/hf_push_verify.py $W/result:evaluation/body_wording_test/result $W/run:evaluation/body_wording_test/run 2>/dev/null | tail -1; echo BODY_ALL_DONE
