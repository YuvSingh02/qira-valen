#!/usr/bin/env bash
# Start run.sh as soon as setup and input fetch have both finished correctly. Stops on any failure.
set -euo pipefail
S=/workspace/qira-logs/setup.log; F=/workspace/qira-logs/fetch.log
until grep -q QIRA_SETUP_OK "$S"; do pgrep -f setup_qira_krea.sh >/dev/null || { sleep 2; grep -q QIRA_SETUP_OK "$S" || { echo "STOP: setup failed"; exit 1; }; }; sleep 3; done
while pgrep -f fetch_inputs.py >/dev/null; do sleep 2; done
/venv/main/bin/python3 /workspace/qira-valen/scripts/phase9d/fetch_inputs.py > "$F" 2>&1 || { echo "STOP: fetch failed"; exit 1; }   # re-hashes; finished downloads are reused
grep -q P9DQ_FETCH_OK "$F"; bash /workspace/qira-valen/scripts/phase9d/run.sh
