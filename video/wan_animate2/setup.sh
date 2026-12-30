#!/usr/bin/env bash
# Wan Animate 2 in its own ComfyUI (newest release), own Python environment. Krea's ComfyUI, packages and models are only read.
set -euo pipefail
B=/workspace/wa2; mkdir -p $B/models/{diffusion_models,clip_vision} $B/base/{input,output,user,temp,custom_nodes} $B/tpl; cd $B
TAG=$(git ls-remote --tags --refs https://github.com/comfyanonymous/ComfyUI.git | sed 's#.*refs/tags/##' | grep -E '^v[0-9]+\.[0-9]+\.[0-9]+$' | sort -V | tail -1)
[ -d ComfyUI ] || git clone -q --depth 1 -b $TAG https://github.com/comfyanonymous/ComfyUI.git ComfyUI; echo "comfyui $TAG $(git -C ComfyUI rev-parse HEAD)"
K=/workspace/acfs-env/ComfyUI/venv
[ -x venv/bin/python ] || { "$(readlink -f $K/bin/python)" -m venv venv; echo "$K/lib/python3.13/site-packages" > venv/lib/python3.13/site-packages/zz_krea_readonly.pth; }
(venv/bin/python -m pip install -q -r ComfyUI/requirements.txt 2>&1 | tail -3; echo PIP_OK) > pip.log 2>&1 &
/venv/main/bin/python - <<'P'
import hashlib,shutil
from pathlib import Path
from huggingface_hub import HfApi,hf_hub_download
R='Comfy-Org/Wan-Animate-2';i=HfApi().model_info(R,files_metadata=True);print('repo',i.sha,'license',(i.card_data or {}).get('license') if i.card_data else None)
for s in i.siblings: print('  ',s.rfilename,s.size)
for want,d in (('wan_animate_2_distill_int8_convrot.safetensors','diffusion_models'),('clip_vision_h.safetensors','clip_vision')):
    s=[s for s in i.siblings if s.rfilename.endswith(want)][0];dst=Path('/workspace/wa2/models')/d/want
    if not dst.exists(): shutil.move(hf_hub_download(R,s.rfilename,local_dir='/workspace/wa2/dl'),dst)
    h=hashlib.sha256()
    with open(dst,'rb') as f:
        while c:=f.read(1<<24): h.update(c)
    assert h.hexdigest()==s.lfs.sha256;print('ok',want,h.hexdigest(),flush=True)
P
wait; cat pip.log
for t in video_wan_animate2 video_wan_animate2_distill; do find venv -name "$t*.json" | head -2; done
echo SETUP_OK
