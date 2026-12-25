#!/usr/bin/env bash
set -euo pipefail
cd /workspace/qira-valen; Q=/workspace/qira_v2; /workspace/acfs-env/ComfyUI/venv/bin/python scripts/v2/profile_refs.py "$@" $Q/masters/final/QIRA_V2_master_front.png $Q/face_refs $Q/profile_refs; echo "STAGE_OK $(grep -w oom /sys/fs/cgroup/memory.events)"
