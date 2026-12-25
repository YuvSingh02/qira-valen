#!/usr/bin/env bash
# Exactly 12 images, once each, then proof and private backup. No downloads.
set -euo pipefail
W=/workspace/flex_control; A=/workspace/acfs; C=/workspace/acfs-env/ComfyUI; PY=$C/venv/bin/python; mkdir -p $W/run $W/logs; cd /workspace/qira-valen; [ ! -s $W/run/results.jsonl ] || { echo "STOP: already run"; exit 1; }
$PY scripts/insta_v1/control.py build $A $W
(cd $C/models && sha256sum -c --quiet /workspace/qira-valen/configs/models_krea.sha256) && (cd /workspace/p9dq/inputs/loras && find . -name '*.safetensors' -exec sha256sum {} +) | (cd $C/models/loras && sha256sum -c --quiet -) && echo HASHES_OK
COMFY=$C PORT=8388 LOG=$W/logs bash $A/scripts/setup/start_comfyui.sh; CL=$(ls -t $W/logs/comfy_start_*.log | head -1); date -u "+start %T"
/workspace/pw-venv/bin/python $A/scripts/eval/run_ui_batch.py --plan $W/plan.json --evidence $W/run; date -u "+end %T"
echo "lora key not loaded: $(grep -c 'lora key not loaded' $CL || true) | OOM: $(grep -ci 'out of memory' $CL || true)"; grep -o "Krea2 prepared.*patches attached" $CL | sort | uniq -c
$PY scripts/insta_v1/control.py post
/venv/main/bin/python3 scripts/backup/hf_push_verify.py $W/result:evaluation/flex_control/result $W/run:evaluation/flex_control/run $W/wf:evaluation/flex_control/workflows 2>/dev/null | tail -1; echo CONTROL_ALL_DONE
