#!/usr/bin/env bash
# One CCC batch through the real ComfyUI editor (F05 runner, unmodified), job proof against F05 Option A, face crops, audit panels.
set -euo pipefail
B=${1:-batch1}; SRC=/workspace/acfs; C=/workspace/acfs-env/ComfyUI; PY=$C/venv/bin/python; PW=/workspace/pw-venv/bin/python
R=/workspace/qira-run/dataset/$B; W=/workspace/qira-run/dataset_prep/CCC_4-01__QIRA-C5__$B.json; mkdir -p "$R"; cp "$W" "$R/"
cmp /workspace/qira-run/master/master_QIRA_C5_final.png $C/input/master_QIRA_C5.png && echo "input = approved master"
F=$SRC/workflows/working/260720_MICKMUMPITZ_CCC_4-01_SMPL__F05-photoreal__closefront-s2608003.json
$PW $SRC/scripts/validation/editor_prompt_check.py --workflow "$F" --out "$R/f05_optionA_reference" | tail -1 || true   # not queued
[ -f "$R/run/outputs.json" ] || $PW $SRC/scripts/generation/run_ccc_original_ui.py --workflow "$W" --evidence "$R/run"
$PY scripts/validation/ccc_job_proof.py "$R/f05_optionA_reference/prompt_editor_would_send.json" "$R/run/prompt_sent_by_editor.json" "$R/job_proof.json"
$PY scripts/validation/collect_ccc_qira.py --evidence "$R/run" --out "$R/images"
echo CCC_BATCH_OK
