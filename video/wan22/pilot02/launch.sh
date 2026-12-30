#!/usr/bin/env bash
# Pilot 02, full training: 3,000 steps, about 3.5 hours. Starts only with APPROVED=yes, set after the owner agreed to the cost.
set -euo pipefail
umask 077
[[ "${APPROVED:-}" == yes ]] || { echo "Full training needs the owner's approval: APPROVED=yes bash $0"; exit 1; }
here="$(realpath "$(dirname "$0")")"; cfg="$here/train.yaml"; src=/workspace/qira-run/dataset/training_final36; root=/workspace/qira-wan02; toolkit=/workspace/acfs-env/ai-toolkit; python=$toolkit/venv/bin/python
expected=ace0c213820ecdf8d5156a7defab397a5d84404ee3d298b1ae667c8f22fd0059; export LC_ALL=C
verify() { [[ "$(cd "$1" && sha256sum -- * | sort -k2 | sha256sum)" == "$expected  -" ]] || { echo "Wrong V2 dataset fingerprint" >&2; exit 1; }; }
verify "$src"
[[ $(git -C "$toolkit" rev-parse HEAD) == 5686b55* && -z "$(git -C "$toolkit" status --short)" ]] || { echo "Check AI Toolkit revision"; exit 1; }
[[ $(df --output=avail -BG /workspace | tail -1 | tr -dc 0-9) -ge 25 ]] || { echo "Need 25 GB free"; exit 1; }
[[ $(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits) -le 3000 ]] || { echo "GPU is in use, about 39 GB are needed"; exit 1; }
[[ ! -e "$root/data36" ]] || { echo "Existing run, inspect before resuming"; exit 1; }
mkdir -p "$root/data36"; cp -- "$src"/* "$root/data36/"; verify "$root/data36"
cd "$toolkit"; "$python" -u "$here/../run_wan.py" "$cfg" 2>&1 | tee "$root/pilot02.log"
