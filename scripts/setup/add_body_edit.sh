#!/usr/bin/env bash
# Adds only what the tested masked body edit needs: the pinned Flux2Klein-Enhancer pack (IdentityGuidance) and the 4 klein files.
# Licence: FLUX.2 klein 9B is non-commercial (see docs/licensing/RISK_REGISTER.md, Q-R1). HF login is read from the box, never printed.
set -euo pipefail
SRC=/workspace/acfs; COMFY=/workspace/acfs-env/ComfyUI; PY=$COMFY/venv/bin/python; LOG=/workspace/qira-logs
df -h /workspace | tail -1
D=$COMFY/custom_nodes/ComfyUI-Flux2Klein-Enhancer; C=7b8176a2c33d43eaccc96ab19a9c655f18863e90
[ -d "$D/.git" ] || { git init -q "$D"; git -C "$D" remote add origin https://github.com/jonstreeter/ComfyUI-Flux2Klein-Enhancer.git; }
git -C "$D" fetch -q --depth 1 origin $C; git -C "$D" -c advice.detachedHead=false checkout -q FETCH_HEAD
[ "$(git -C "$D" rev-parse HEAD^{tree})" = 9a0238ad57594aaee69e4b28924906f3c16a6bb8 ] && echo "pin ok Flux2Klein-Enhancer"
[ ! -f "$D/requirements.txt" ] || "$PY" -m pip install -q -r "$D/requirements.txt" torch==2.13.0 torchvision==0.28.0
$PY $SRC/scripts/setup/download_models.py $SRC/configs/models_phase3.tsv --comfy $COMFY --report $LOG/downloads_klein.md
COMFY=$COMFY PORT=8388 LOG=$LOG bash $SRC/scripts/setup/start_comfyui.sh
curl -s 127.0.0.1:8388/object_info | $PY -c "import json,sys;d=json.load(sys.stdin);m=[k for k in ('IdentityGuidance','ReferenceLatent','SetLatentNoiseMask','ImageCompositeMasked','Flux2Scheduler') if k not in d];print('missing',m);sys.exit(bool(m))"
echo BODY_EDIT_ENV_OK
