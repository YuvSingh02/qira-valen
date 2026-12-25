#!/usr/bin/env bash
# run_pilot.sh check | gen ROUND [ids] | faces BOXES | ccc inspect|run
set -euo pipefail
cd /workspace/qira-valen; PY=/workspace/acfs-env/ComfyUI/venv/bin/python
if [ "$1" = ccc ]; then $PY scripts/v2/pilot_ccc.py "$2"; else $PY scripts/v2/pilot.py "$@"; fi; echo "STAGE_OK $(grep -w oom /sys/fs/cgroup/memory.events)"
