#!/usr/bin/env bash
# run_masters.sh STAGE [args]: Qira V2 master references; inputs are the approved body references (read only)
set -euo pipefail
I=/workspace/qira_v2/body3; O=/workspace/qira_v2/masters; mkdir -p $O/yardstick; cd /workspace/qira-valen
[ -f $O/yardstick/qira_19.png ] || /venv/main/bin/python3 - <<P
import os, shutil; os.environ.pop("HF_HUB_OFFLINE", None)
from huggingface_hub import hf_hub_download
for n in ("qira_18", "qira_19"): shutil.copy(hf_hub_download("yuvraj1205/qira-valen-private", f"dataset/final_v2/images/{n}.png", local_dir="/tmp/yard"), "$O/yardstick/" + n + ".png")
P
/workspace/acfs-env/ComfyUI/venv/bin/python scripts/v2/masters.py "$1" $I $O "${@:2}"; echo "STAGE_OK $1 | $(grep -w oom /sys/fs/cgroup/memory.events)"
