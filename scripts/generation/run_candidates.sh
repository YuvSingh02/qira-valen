#!/usr/bin/env bash
# Exactly 12 candidates: build copies, editor check, queue through the real ComfyUI editor, validate, crop, sheets.
set -euo pipefail
QIRA=${QIRA:-/workspace/qira-valen}; SRC=/workspace/acfs; PY=/workspace/acfs-env/ComfyUI/venv/bin/python; PW=/workspace/pw-venv/bin/python
R=/workspace/qira-run/round1; mkdir -p "$R"; cd "$QIRA"
$PY scripts/generation/build_candidates.py --out "$R/workflows"
$PW $SRC/scripts/validation/editor_prompt_check.py --workflow "$R/workflows/Q01.json" --out "$R/preflight" | tee "$R/preflight.log"; grep -q EDITOR_PROMPT_OK "$R/preflight.log"
$PW $SRC/scripts/eval/run_ui_batch.py --plan "$R/workflows/plan.json" --evidence "$R/evidence"
$PY scripts/generation/post_candidates.py --ev "$R/evidence" --out "$R/result"
echo QIRA_CANDIDATES_OK
