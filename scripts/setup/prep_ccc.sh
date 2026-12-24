#!/usr/bin/env bash
# Phase-3 packs at the F05 pins, model check, then a NO-QUEUE editor check of the 24-pass copy. Generates nothing, downloads no model.
set -euo pipefail
SRC=/workspace/acfs; C=/workspace/acfs-env/ComfyUI; PY=$C/venv/bin/python; LOG=/workspace/qira-logs; R=/workspace/qira-run/dataset_prep; mkdir -p "$R"
bash $SRC/scripts/setup/install_comfyui.sh --dir $C --phases 3,7 > $LOG/ccc_install.log 2>&1 || { tail -15 $LOG/ccc_install.log; exit 1; }
grep -E "^ok|WARN|MISMATCH" $LOG/ccc_install.log
for f in diffusion_models/flux-2-klein-9b-fp8 text_encoders/qwen_3_8b_fp8mixed vae/flux2-vae loras/Flux2-Klein-9B-consistency-V2; do ls -l $C/models/$f.safetensors | awk '{print $5,$9}'; done
$PY scripts/generation/build_ccc_batch1.py --out "$R/CCC_4-01__QIRA-C5__batch1.json"
COMFY=$C PORT=8388 LOG=$LOG bash $SRC/scripts/setup/start_comfyui.sh
/workspace/pw-venv/bin/python $SRC/scripts/validation/editor_prompt_check.py --workflow "$R/CCC_4-01__QIRA-C5__batch1.json" --out "$R/editor_check"
$PY - <<'P'
import json,collections
p=json.load(open('/workspace/qira-run/dataset_prep/editor_check/prompt_editor_would_send.json')); c=collections.Counter(v['class_type'] for v in p.values())
print('api nodes',len(p),{k:c[k] for k in('SamplerCustomAdvanced','SaveImage','LoadImage','UNETLoader','LoraLoaderModelOnly')},[v['inputs']['image'] for v in p.values() if v['class_type']=='LoadImage'])
def up(k,seen):
    if k in seen: return set()
    seen.add(k); v=p[k]
    if v['class_type']=='LoadImage': return {'MASTER'}
    if v['class_type']=='SamplerCustomAdvanced': return {k.split(':')[0]}
    return set().union(*[up(x[0],seen) for x in v['inputs'].values() if isinstance(x,list)] or [set()])
for k,v in p.items():
    if v['class_type']=='SamplerCustomAdvanced': print(k.split(':')[0],'<-',sorted(set().union(*[up(x[0],{k}) for x in v['inputs'].values() if isinstance(x,list)])))
P
echo CCC_PREP_OK
