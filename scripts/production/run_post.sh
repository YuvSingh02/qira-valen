#!/usr/bin/env bash
# run_post.sh CONFIG ID [ID...]
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1; cd /workspace/qira-valen; C=$1; PY=/workspace/acfs-env/ComfyUI/venv/bin/python; W=$($PY -c "import json,sys;print(json.load(open(sys.argv[1]))['work'])" $C)
$PY scripts/production/run_post.py build "$@"; date -u +"GEN_START %T"
/workspace/pw-venv/bin/python /workspace/acfs/scripts/eval/run_ui_batch.py --plan $W/plan.json --evidence $W/run > $W/last_run.log 2>&1 || { tail -5 $W/last_run.log; exit 1; }; date -u +"GEN_END %T"; cat $W/last_run.log >> $W/all_runs.log
$PY scripts/production/run_post.py collect "$@"; echo RUN_DONE
