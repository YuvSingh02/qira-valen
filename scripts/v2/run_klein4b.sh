#!/usr/bin/env bash
# Download klein 4B (sha256 checked), generate ONE edited copy of C5, check the CCC 4B copy in the editor WITHOUT queueing, back up privately.
set -euo pipefail
W=/workspace/qira_v2/klein4b; A=/workspace/acfs; C=/workspace/acfs-env/ComfyUI; PY=$C/venv/bin/python; L=/workspace/qira-logs; mkdir -p $W; cd /workspace/qira-valen
/venv/main/bin/python3 $A/scripts/setup/download_models.py configs/models_klein4b.tsv --comfy $C --report $L/downloads_klein4b.md
for row in "ComfyUI-KJNodes" "ComfyUI-Easy-Use" "was-node-suite-comfyui" "ComfyUI-Impact-Pack"; do ls -d $C/custom_nodes/$row 2>/dev/null || echo "missing pack $row"; done
COMFY=$C PORT=8388 LOG=$W bash $A/scripts/setup/start_comfyui.sh; CL=$(ls -t $W/comfy_start_*.log | head -1)
( while sleep 1; do nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits; done > $W/vram.txt ) & S=$!
$PY scripts/v2/klein4b_edit.py run /workspace/p9dq/inputs/master_QIRA_C5_final.png $W; kill $S || true
echo "peak VRAM MiB: $(sort -n $W/vram.txt | tail -1) | container RAM limit hits (oom): $(grep -w oom /sys/fs/cgroup/memory.events) | errors: $(grep -ciE 'out of memory|error' $CL || true)"
/venv/main/bin/python3 scripts/backup/hf_push_verify.py $W:v2/feasibility_klein4b 2>/dev/null | tail -1; echo KLEIN4B_ALL_DONE
