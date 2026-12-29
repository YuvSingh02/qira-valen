#!/usr/bin/env bash
set -euo pipefail
umask 077
here="$(realpath "$(dirname "$0")")"; cfg="$here/train.yaml"
src="${1:-/workspace/qira-run/dataset/training_final36}"
root=/workspace/qira-wan
toolkit="${AITK:-/workspace/acfs-env/ai-toolkit}"
python="${PYTHON_BIN:-/workspace/acfs-env/ai-toolkit/venv/bin/python}"
expected=ace0c213820ecdf8d5156a7defab397a5d84404ee3d298b1ae667c8f22fd0059
export LC_ALL=C
verify() {
  local digest
  digest=$(cd "$1" && sha256sum -- * | sort -k2 | sha256sum)
  [[ "$digest" == "$expected  -" ]] || { echo "Wrong V2 dataset fingerprint" >&2; exit 1; }
}
verify "$src"
if [[ "${2:-}" == --check-data ]]; then echo "V2 fingerprint OK"; exit 0; fi
[[ $(git -C "$toolkit" rev-parse HEAD) == 5686b55* ]] || { echo "Check AI Toolkit revision"; exit 1; }
"$python" -c 'import torch, yaml, sys, diffusers, transformers, torchao, bitsandbytes, optimum.quanto, PIL
assert torch.cuda.is_available() and "6000 Ada" in torch.cuda.get_device_name(0)
assert yaml.safe_load(open(sys.argv[1]))["config"]["name"] == "qira_v2_wan22_pilot01"' "$cfg"
nvidia-smi
df -h /workspace
[[ $(df --output=avail -BG /workspace | tail -1 | tr -dc 0-9) -ge 90 ]] || { echo "Need 90 GB free (about 69 GB of model files, plus checkpoints)"; exit 1; }
mkdir -p "$root"
[[ ! -e "$root/output/qira_v2_wan22_pilot01" ]] || { echo "Existing run, inspect before resuming"; exit 1; }
mkdir "$root/data36"
cp -- "$src"/* "$root/data36/"
verify "$root/data36"
cd "$toolkit"
"$python" -u "$here/run_wan.py" "$cfg" 2>&1 | tee "$root/pilot01.log"
