#!/usr/bin/env bash
# Software only: WAN video node packs at the versions tested in the earlier project (acfs configs/comfyui.lock.tsv), in their own folder.
# The Krea ComfyUI program and its Python are used read-only; extra Python packages go to pydeps, not into the Krea environment. No model files.
set -euo pipefail
B=/workspace/wan_i2v/base; PY=/workspace/acfs-env/ComfyUI/venv/bin/python; mkdir -p $B/custom_nodes $B/models $B/input $B/output $B/user $B/temp; cd $B/custom_nodes
get() { [ -d "$1" ] || git clone -q "$2" "$1"; git -C "$1" checkout -q "$3"; [ "$(git -C "$1" rev-parse HEAD)" = "$3" ] && echo "pin ok $1"; }
get ComfyUI-KJNodes https://github.com/kijai/ComfyUI-KJNodes.git bc8e4ce4254bcd0050383386ee2f9d753dbf1fa5
get RES4LYF https://github.com/ClownsharkBatwing/RES4LYF.git 7750bf7800b6ad9d670308a09989fc0c04c40cec
get ComfyUI-VideoHelperSuite https://github.com/Kosinkadink/ComfyUI-VideoHelperSuite.git 08e8df15db24da292d4b7f943c460dc2ab442b24
$PY -m pip install -q --target /workspace/wan_i2v/pydeps --no-deps imageio-ffmpeg PyWavelets numba llvmlite matplotlib contourpy cycler fonttools kiwisolver pyparsing python-dateutil six color-matcher docutils ddt mss accelerate 2>&1 | grep -v -i "warn\|notice" | tail -3 || true
$PY -c "import sys; sys.path.append('/workspace/wan_i2v/pydeps'); import numpy; print('numpy still from', numpy.__file__.split('/lib/')[0])"; echo SETUP_OK
