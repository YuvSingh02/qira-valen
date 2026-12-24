#!/usr/bin/env bash
# Exactly 12 candidates: build copies, editor check, queue through the real ComfyUI editor, validate, crop, sheets.
set -euo pipefail
QIRA=${QIRA:-/workspace/qira-valen}; SRC=/workspace/acfs; PY=/workspace/acfs-env/ComfyUI/venv/bin/python; PW=/workspace/pw-venv/bin/python
ROUND=${1:-1}; CFG=configs/candidates_round$ROUND.json; R=/workspace/qira-run/round$ROUND; mkdir -p "$R"; cd "$QIRA"
$PY scripts/generation/build_candidates.py --config $CFG --out "$R/workflows"
$PW $SRC/scripts/validation/editor_prompt_check.py --workflow "$(ls "$R"/workflows/Q*.json | head -1)" --out "$R/preflight" | tee "$R/preflight.log"; grep -q EDITOR_PROMPT_OK "$R/preflight.log"
$PW $SRC/scripts/eval/run_ui_batch.py --plan "$R/workflows/plan.json" --evidence "$R/evidence"
$PY scripts/generation/post_candidates.py --config $CFG --ev "$R/evidence" --out "$R/result" $([ "$ROUND" = 1 ] || echo --compare /workspace/qira-run/round1/result)
echo QIRA_CANDIDATES_OK
