#!/usr/bin/env bash
set -euo pipefail
cd /workspace/qira-valen; Q=/workspace/qira_v2; /workspace/acfs-env/ComfyUI/venv/bin/python scripts/v2/faces_v1.py "$1" $Q/faces/v1 $Q/masters/final $Q/faces/out "${@:2}"; echo "STAGE_OK $(grep -w oom /sys/fs/cgroup/memory.events)"
