#!/usr/bin/env bash
# Revision 2: exactly 5 images (04, 06, 08, 11, 12), once each. Uses the environment that run.sh prepared; downloads nothing.
set -euo pipefail
W=/workspace/p9dq2; I=/workspace/p9dq/inputs; A=/workspace/acfs; C=/workspace/acfs-env/ComfyUI; PY=$C/venv/bin/python; PW=/workspace/pw-venv/bin/python; L=$W/logs; mkdir -p "$L" "$W/run"; cd /workspace/qira-valen
[ ! -s "$W/run/results.jsonl" ] || { echo "STOP: this run already has results"; exit 1; }
(cd "$I/loras" && find . -name '*.safetensors' -exec sha256sum {} +) | (cd "$C/models/loras" && sha256sum -c --quiet -) && (cd "$C/models" && sha256sum -c --quiet /workspace/qira-valen/configs/models_krea.sha256) && echo HASHES_OK
"$PY" scripts/phase9d/prep_v2.py build "$A" "$I/krea2_controlnet_pose.json" "$W/wf"
COMFY=$C PORT=8388 LOG=$L bash "$A/scripts/setup/start_comfyui.sh"; CL=$(ls -t "$L"/comfy_start_*.log | head -1)
"$PW" "$A/scripts/eval/run_ui_batch.py" --plan "$W/wf/plan.json" --evidence "$W/run"
echo "lora key not loaded: $(grep -c 'lora key not loaded' "$CL" || true) | OOM: $(grep -ci 'out of memory' "$CL" || true)"; grep -o 'Krea2 prepared.*patches attached' "$CL" | sort | uniq -c
"$PY" scripts/phase9d/post_v2.py; H=evaluation/phase9d_v2; /venv/main/bin/python3 scripts/backup/hf_push_verify.py $W/result:$H/result $W/run:$H/run $W/logs:$H/logs $W/wf/v2:$H/workflows 2>/dev/null | tail -1; echo P9DQ2_ALL_DONE
