#!/usr/bin/env bash
# Install the 4 pinned packs CCC needs (not the noncommercial Flux2Klein-Enhancer) and ask the editor which job it WOULD send. Nothing is queued.
set -euo pipefail
A=/workspace/acfs; C=/workspace/acfs-env/ComfyUI; PY=$C/venv/bin/python; W=/workspace/qira_v2/ccc4b; mkdir -p $W; $PY -m pip freeze > $W/pip_before.txt
while IFS=$'\t' read -r n u c p _; do case "$n" in ComfyUI-KJNodes|ComfyUI-Easy-Use|was-node-suite-comfyui|ComfyUI-Impact-Pack) D=$C/custom_nodes/$n
  [ -d $D/.git ] || { git init -q $D; git -C $D remote add origin $u; }; git -C $D fetch -q --depth 1 origin $c; git -C $D -c advice.detachedHead=false checkout -q FETCH_HEAD; [ "$(git -C $D rev-parse HEAD)" = "$c" ] && echo "pin ok $n"
  [ ! -f $D/requirements.txt ] || $PY -m pip install -q -r $D/requirements.txt torch==2.13.0 torchvision==0.28.0;; esac; done < $A/configs/comfyui.lock.tsv
$PY -m pip freeze > $W/pip_after.txt; echo "changed packages: $(diff $W/pip_before.txt $W/pip_after.txt | grep -c '^[<]' || true)"
$PY /workspace/qira-valen/scripts/v2/ccc_4b.py $A/workflows/original/260720_MICKMUMPITZ_CCC_4-01_SMPL.json $W/CCC_4-01_klein4B_copy.json
COMFY=$C PORT=8388 LOG=$W bash $A/scripts/setup/start_comfyui.sh
/workspace/pw-venv/bin/python $A/scripts/validation/editor_prompt_check.py --workflow $W/CCC_4-01_klein4B_copy.json --out $W/check; echo CCC4B_CHECK_DONE
