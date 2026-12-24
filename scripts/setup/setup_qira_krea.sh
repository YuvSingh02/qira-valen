#!/usr/bin/env bash
# Minimal Krea 2 candidate environment for Qira Valen. Reuses the proven installer, pins and runner of the F05 project
# from a clone at a fixed commit (never pushed). No F05 LoRA, dataset, FLUX, WAN or training files.
# Public downloads only: no HF token needed.
set -euo pipefail
SRC=/workspace/acfs; SRC_COMMIT=d07146c4dc0fc65e853b1b1f134e83c15d64d7f8
QIRA=${QIRA:-/workspace/qira-valen}; BASE=/workspace/acfs-env; COMFY=$BASE/ComfyUI
LOG=/workspace/qira-logs; mkdir -p "$LOG"
step() { echo; echo "== $(date -u +%H:%M:%S) $*"; }
step "0 host"
nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv,noheader | tee "$LOG/gpu.txt"
DRV=$(nvidia-smi --query-gpu=driver_version --format=csv,noheader | head -1); [ "${DRV%%.*}" -ge 580 ] || { echo "driver $DRV < 580"; exit 1; }
step "1 proven pipeline source, pinned"
[ -d "$SRC/.git" ] || git clone -q https://github.com/YuvSingh02/AI-Character-Film-Studio.git "$SRC"
git -C "$SRC" -c advice.detachedHead=false checkout -q "$SRC_COMMIT"
git -C "$SRC" remote set-url --push origin DISABLED_READ_ONLY
[ "$(git -C "$SRC" rev-parse HEAD)" = "$SRC_COMMIT" ]; bash "$SRC/scripts/validation/verify_originals.sh"
step "2 models in the background (18.64 GB)"
dl() { local d="$COMFY/models/$2/$(basename "$1")"; mkdir -p "$(dirname "$d")"; [ -f "$d" ] || { curl -sfL --retry 5 --retry-delay 5 -C - -o "$d.part" "https://huggingface.co/$1" && mv "$d.part" "$d"; }; echo "fetched $(basename "$1")"; }
dl Comfy-Org/Krea-2/resolve/main/diffusion_models/krea2_turbo_fp8_scaled.safetensors diffusion_models & P1=$!
dl Comfy-Org/Krea-2/resolve/main/text_encoders/qwen3vl_4b_fp8_scaled.safetensors text_encoders & P2=$!
dl Comfy-Org/Wan-2.2/resolve/main/split_files/vae/wan_2.1_vae.safetensors vae & P3=$!
(python3 -m venv /workspace/pw-venv && /workspace/pw-venv/bin/pip install -q playwright==1.49.1 && /workspace/pw-venv/bin/playwright install --with-deps chromium) > "$LOG/playwright.log" 2>&1 & P4=$!
step "3 pinned ComfyUI + phase-7 packs"
if [ ! -x "$COMFY/venv/bin/python" ]; then
  python3 -m venv "$BASE/uv-venv"; "$BASE/uv-venv/bin/pip" install -q uv
  export UV_PYTHON_INSTALL_DIR="$BASE/python" UV_CACHE_DIR="$BASE/uv-cache"
  "$BASE/uv-venv/bin/uv" python install 3.13 >/dev/null
  PYTHON="$("$BASE/uv-venv/bin/uv" python find --managed-python 3.13)" bash "$SRC/scripts/setup/install_comfyui.sh" --dir "$COMFY" --phases 7 | tee "$LOG/versions.md"
fi
awk -F'\t' '!/^#/ && ($4=="all" || $4 ~ /(^|,)7(,|$)/) {print $1"\t"$3}' "$SRC/configs/comfyui.lock.tsv" | while IFS=$'\t' read -r n c; do
  d="$COMFY/custom_nodes/$n"; [ "$n" = ComfyUI ] && d="$COMFY"
  [ "$(git -C "$d" rev-parse HEAD)" = "$c" ] && echo "pin ok $n" || { echo "PIN MISMATCH $n"; exit 1; }; done
"$COMFY/venv/bin/python" - <<'P' | tee "$LOG/torch.txt"
import torch
p=torch.cuda.get_device_properties(0); arch=f"sm_{p.major}{p.minor}"
print(torch.__version__,torch.version.cuda,p.name,round(p.total_memory/2**30,1),"GiB",arch)
assert arch in torch.cuda.get_arch_list(), "torch build lacks "+arch
x=torch.randn(2048,2048,device="cuda",dtype=torch.bfloat16); print("bf16 matmul OK", bool(torch.isfinite((x@x).float()).all()))
P
step "4 wait for downloads, sha256"
wait $P1; wait $P2; wait $P3; wait $P4 || { tail -5 "$LOG/playwright.log"; exit 1; }
(cd "$COMFY/models" && sha256sum -c "$QIRA/configs/models_krea.sha256") | tee "$LOG/models_check.txt"
step "5 start ComfyUI"
COMFY=$COMFY PORT=8388 LOG=$LOG bash "$SRC/scripts/setup/start_comfyui.sh"
"$COMFY/venv/bin/python" -m pip freeze > "$LOG/pip-freeze.txt"
echo QIRA_SETUP_OK
