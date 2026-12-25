#!/usr/bin/env bash
# run.sh FIRST LAST : generate carousels FIRST..LAST, each image once. Refuses to repeat a carousel. No downloads.
set -euo pipefail
W=/workspace/insta_v1; A=/workspace/acfs; C=/workspace/acfs-env/ComfyUI; PY=$C/venv/bin/python; mkdir -p $W/logs; cd /workspace/qira-valen
[ "$(md5sum < configs/insta_v1.json)" = "$(cat $W/config.md5 2>/dev/null || md5sum < configs/insta_v1.json)" ] || echo "NOTE: prompts changed since the last build"
md5sum < configs/insta_v1.json > $W/config.md5; $PY scripts/insta_v1/insta.py build $A $W
(cd $C/models && sha256sum -c --quiet /workspace/qira-valen/configs/models_krea.sha256) && (cd /workspace/p9dq/inputs/loras && find . -name '*.safetensors' -exec sha256sum {} +) | (cd $C/models/loras && sha256sum -c --quiet -) && echo HASHES_OK
COMFY=$C PORT=8388 LOG=$W/logs bash $A/scripts/setup/start_comfyui.sh; CL=$(ls -t $W/logs/comfy_start_*.log | head -1)
for n in $(seq -f %02g $1 $2); do
  [ ! -s $W/run_$n/results.jsonl ] || { echo "STOP: carousel $n already has results"; exit 1; }
  date -u "+CAROUSEL $n start %T"; /workspace/pw-venv/bin/python $A/scripts/eval/run_ui_batch.py --plan $W/plan_$n.json --evidence $W/run_$n | grep -v "editor up"; date -u "+CAROUSEL $n end %T"
  $PY scripts/insta_v1/insta.py post $((10#$n))
done
echo "lora key not loaded: $(grep -c 'lora key not loaded' $CL || true) | OOM: $(grep -ci 'out of memory' $CL || true)"; grep -o "Krea2 prepared.*patches attached" $CL | sort | uniq -c; nvidia-smi --query-gpu=memory.used,memory.total --format=csv,noheader; echo INSTA_RUN_DONE
