#!/usr/bin/env bash
# run_body3.sh STAGE : fetch + verify the twin once, then run one stage of body3.py
set -euo pipefail
O=/workspace/qira_v2/body3; T=$O/twin.png; mkdir -p $O; cd /workspace/qira-valen
[ -f $T ] || /venv/main/bin/python3 - <<P
import os, shutil; os.environ.pop("HF_HUB_OFFLINE", None)
from huggingface_hub import hf_hub_download
shutil.copy(hf_hub_download("yuvraj1205/qira-valen-private", "master/master_QIRA_C5_twin_krea_only.png", local_dir="/tmp/twin"), "$T")
P
sha256sum $T
/workspace/acfs-env/ComfyUI/venv/bin/python scripts/v2/body3.py "$1" $T $O "${@:2}"; echo "STAGE_OK $1 | peak MiB now: $(nvidia-smi --query-gpu=memory.used --format=csv,noheader) | $(grep -w oom /sys/fs/cgroup/memory.events)"
