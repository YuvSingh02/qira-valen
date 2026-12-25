#!/usr/bin/env bash
set -euo pipefail
cd /workspace/qira-valen; Q=/workspace/qira_v2; /workspace/acfs-env/ComfyUI/venv/bin/python scripts/v2/hair_refine.py "$1" $Q/masters/final/QIRA_V2_master_front.png $Q/masters/final/background_plate.png $Q/hair $Q/hair_refined "${@:2}"; echo "STAGE_OK $(grep -w oom /sys/fs/cgroup/memory.events)"
