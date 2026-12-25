#!/usr/bin/env bash
# run_k9.sh check | inspect | run ROUND SCENE...      Klein 9B test in Mick's original CCC 4.01
set -euo pipefail
A=/workspace/acfs; W=/workspace/qira_v2/k9; mkdir -p $W; cd /workspace/qira-valen
if [ "$1" = check ]; then
  sha256sum /workspace/acfs-env/ComfyUI/models/{diffusion_models/flux-2-klein-9b-fp8,text_encoders/qwen_3_8b_fp8mixed,vae/flux2-vae,loras/Flux2-Klein-9B-consistency-V2}.safetensors | tee $W/models.sha256
  /workspace/pw-venv/bin/python $A/scripts/validation/editor_prompt_check.py --workflow $A/workflows/original/260720_MICKMUMPITZ_CCC_4-01_SMPL.json --out $W/check; echo K9_CHECK_DONE
else /workspace/acfs-env/ComfyUI/venv/bin/python scripts/v2/test9b.py "$@"; fi
